"""tools/mutate.py: one exact replacement per mutant, run in a copy, restored and compared."""

from __future__ import annotations

import contextlib
import fcntl
import importlib.util
import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
MUTATE = ROOT / "tools" / "mutate.py"
_spec = importlib.util.spec_from_file_location("mutate_under_test", MUTATE)
assert _spec is not None and _spec.loader is not None
mutate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mutate)

CALC = "def add(a, b):\n    return a + b\n"
CHECK = (
    "import unittest\n"
    "from calc import add\n\n"
    "class T(unittest.TestCase):\n"
    "    def test_add(self):\n"
    "        self.assertEqual(add(2, 3), 5)\n"
)
LOOSE = (
    "import unittest\n"
    "from calc import add\n\n"
    "class T(unittest.TestCase):\n"
    "    def test_add(self):\n"
    "        self.assertTrue(add(2, 3) is not None)\n"
)
CMD = f"{sys.executable} -m unittest test_calc"
LOOSE_CMD = f"{sys.executable} -m unittest test_loose"


class MutateTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.proj = Path(self._tmp.name) / "proj"
        self.proj.mkdir()
        (self.proj / "calc.py").write_text(CALC)
        (self.proj / "test_calc.py").write_text(CHECK)
        (self.proj / "test_loose.py").write_text(LOOSE)

    def mutant(
        self, id: str, old: str = "a + b", new: str = "a - b", **extra: Any
    ) -> dict[str, Any]:
        return {"id": id, "file": "calc.py", "old": old, "new": new, "command": CMD, **extra}

    @property
    def lock(self) -> Path:
        """This test's own heavy lock, so no test queues on (or holds) the clone's real one."""
        return Path(self._tmp.name) / "heavy.lock"

    def tool_argv(
        self, mutants: list[dict[str, Any]], *args: str, links: list[str] | None = None
    ) -> list[str]:
        spec = Path(self._tmp.name) / "spec.json"
        spec.write_text(json.dumps({"links": links or [], "mutants": mutants}))
        return [sys.executable, str(MUTATE), "--root", str(self.proj), *args, str(spec)]

    def tool_env(self, env: dict[str, str] | None = None, held: bool = True) -> dict[str, str]:
        """The tool's environment: this test's lock, held by the caller unless `held` is False."""
        env = {**(os.environ if env is None else env), "MCP_LAB_HEAVY_LOCK": str(self.lock)}
        env.pop("MCP_LAB_HEAVY_HELD", None)
        if held:
            env["MCP_LAB_HEAVY_HELD"] = str(self.lock)
        return env

    def run_tool(
        self,
        mutants: list[dict[str, Any]],
        *args: str,
        links: list[str] | None = None,
        env: dict[str, str] | None = None,
        timeout: float = 120,
        held: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            self.tool_argv(mutants, *args, links=links),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=self.tool_env(env, held),
        )

    def python_command(self, code: str, *argv: str) -> str:
        """A test command that runs `code` with Python, one argument per `argv`."""
        return shlex.join([sys.executable, "-c", code, *argv])

    def same_effect(self, id: str, **extra: Any) -> dict[str, Any]:
        """A mutant that changes nothing, signed equivalent, so a run of it exits 0."""
        return self.mutant(
            id, old="return a + b", new="return a + b  # same", equivalent="comment only", **extra
        )

    def test_applies_one_exact_replacement(self) -> None:
        # The replacement reaches the test: the exact-assert test kills it.
        done = self.run_tool([self.mutant("M1")])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("mutants: 1 killed: 1 survived: 0 errors: 0", done.stdout)
        # A replacement that changes nothing observable survives: only the one place is edited.
        same = self.mutant("M2", old="return a + b", new="return a + b  # same")
        done = self.run_tool([same])
        self.assertIn("mutants: 1 killed: 0 survived: 1 errors: 0", done.stdout)

    def test_missing_or_ambiguous_text_is_an_error(self) -> None:
        # The setup check finds each text once in the real tree (see the test below); a copy
        # that differs from it (the tree changed after the check) still gives an error row per
        # mutant, not a run, and the run exits 1. Run in this process, with the copy changed.
        (self.proj / "calc.py").write_text(CALC + "# marker\n")
        real_copy = mutate.make_copy

        def changed_copy(root: Path, dest: Path, links: list[str]) -> None:
            real_copy(root, dest, links)
            target = dest / "calc.py"
            target.write_text(target.read_text().replace("# marker", "# a + b"))

        argv = self.tool_argv([self.mutant("AMB"), self.mutant("GONE", old="# marker", new="x")])
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(mutate, "make_copy", changed_copy),
            mock.patch.object(mutate, "run_under_lock", side_effect=AssertionError("queued")),
            mock.patch.dict(os.environ, self.tool_env(), clear=True),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = mutate.main(argv[1:])
        self.assertEqual(code, 1, err.getvalue())
        self.assertIn("mutants: 2 killed: 0 survived: 0 errors: 2", out.getvalue())
        self.assertRegex(out.getvalue(), r"\| AMB \| calc.py \| error \|.*occurs 2 times")
        self.assertRegex(out.getvalue(), r"\| GONE \| calc.py \| error \|.*occurs 0 times")

    def test_restores_original_and_checks_with_cmp(self) -> None:
        before = (self.proj / "calc.py").read_bytes()
        done = self.run_tool([self.mutant("M1")])
        self.assertEqual((self.proj / "calc.py").read_bytes(), before)
        self.assertIn("restored byte-identical", done.stderr)
        self.assertNotIn("NOT restored", done.stdout + done.stderr)

    def test_refuses_when_runs_dir_has_leftovers(self) -> None:
        (self.proj / "runs").mkdir()
        (self.proj / "runs" / "old-run").mkdir()
        done = self.run_tool([self.mutant("M1")])
        self.assertEqual(done.returncode, 2)
        self.assertIn("runs/", done.stderr)
        self.assertNotIn("| M1 |", done.stdout)

    def test_reports_killed_and_survived(self) -> None:
        loose = self.mutant("LOOSE", command=LOOSE_CMD, note="weak assertion")
        done = self.run_tool([self.mutant("STRONG"), loose])
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("mutants: 2 killed: 1 survived: 1 errors: 0", done.stdout)
        self.assertIn("weak assertion", done.stdout)
        self.assertRegex(done.stdout, r"\| STRONG \| calc.py \| killed \|")
        self.assertRegex(done.stdout, r"\| LOOSE \| calc.py \| survived \|")

    def test_baseline_red_stops_with_2(self) -> None:
        (self.proj / "calc.py").write_text("def add(a, b):\n    return 0\n")
        done = self.run_tool([self.mutant("M1", old="return 0", new="return 1")])
        self.assertEqual(done.returncode, 2)
        self.assertIn("baseline", done.stderr)

    def test_timeout_is_reported_separately(self) -> None:
        (self.proj / "test_slow.py").write_text(
            "import time, unittest\n"
            "from calc import add\n\n"
            "class T(unittest.TestCase):\n"
            "    def test_slow(self):\n"
            "        if add(1, 1) != 2:\n"
            "            time.sleep(30)\n"
        )
        slow = self.mutant("SLOW", command=f"{sys.executable} -m unittest test_slow", timeout=1)
        done = self.run_tool([slow])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, r"\| SLOW \| calc.py \| killed \(timeout\) \|")
        self.assertIn("mutants: 1 killed: 1 survived: 0 errors: 0", done.stdout)

    def test_marked_equivalent_does_not_fail_the_run(self) -> None:
        same = self.mutant(
            "EQ", old="return a + b", new="return a + b  # same", equivalent="comment only"
        )
        done = self.run_tool([self.mutant("STRONG"), same])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, r"\| EQ \| calc.py \| equivalent \|.*comment only")
        self.assertIn("mutants: 2 killed: 1 survived: 0 errors: 0 equivalent: 1", done.stdout)
        # An equivalent mark needs a reason; an empty one is a bad spec.
        bad = self.mutant("EQ2", equivalent="")
        self.assertEqual(self.run_tool([bad]).returncode, 2)

    def test_killed_row_names_failing_tests(self) -> None:
        done = self.run_tool([self.mutant("M1")])
        self.assertIn("test_add", done.stdout)

    def test_only_selects_mutants(self) -> None:
        done = self.run_tool([self.mutant("A"), self.mutant("B")], "--only", "B")
        self.assertIn("mutants: 1 ", done.stdout)
        self.assertNotIn("| A |", done.stdout)

    def test_help_prints_usage(self) -> None:
        done = subprocess.run(
            [sys.executable, str(MUTATE), "-h"], capture_output=True, text=True, timeout=20
        )
        self.assertEqual(done.returncode, 0)
        self.assertIn("Usage:", done.stdout)

    # -- Stage B of phase 8 (D9): the survivors of the mutation of this file ---------------

    def test_a_restore_that_does_not_match_the_original_stops_the_run(self) -> None:
        # C160: the command changes the real file while it runs, so the restored copy differs
        # from it: the run stops at once (exit 2, no table) and says the file was not restored.
        touch = self.python_command(
            f"open({str(self.proj / 'calc.py')!r}, 'a').write('# changed under the run')"
        )
        mutants = [self.mutant("M1", command=touch), self.mutant("M2", command=touch)]
        done = self.run_tool(mutants)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("NOT restored: calc.py", done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertNotIn("M2", done.stderr)

    def test_runs_is_empty_and_present_before_every_command(self) -> None:
        # C161: each command finds an empty runs/ in the copy, so a recording left by the
        # previous command (or the baseline) cannot make it pass or fail; two distinct commands
        # and two mutants of one of them all see a clean folder.
        for name in ("test_runs_a.py", "test_runs_b.py"):
            (self.proj / name).write_text(
                "import os, unittest\n\n"
                "class T(unittest.TestCase):\n"
                "    def test_runs(self):\n"
                "        self.assertEqual(os.listdir('runs'), [])\n"
                "        open('runs/recording', 'w').close()\n"
            )
        mutants = [
            self.same_effect("A1", command=f"{sys.executable} -m unittest test_runs_a"),
            self.same_effect("A2", command=f"{sys.executable} -m unittest test_runs_a"),
            self.same_effect("B1", command=f"{sys.executable} -m unittest test_runs_b"),
        ]
        done = self.run_tool(mutants)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("mutants: 3 killed: 0 survived: 0 errors: 0 equivalent: 3", done.stdout)

    def test_baseline_runs_once_per_distinct_command(self) -> None:
        # C162: three mutants of one command make four runs of it: one baseline and one each.
        log = Path(self._tmp.name) / "log.txt"
        command = self.python_command(f"open({str(log)!r}, 'a').write('x')")
        done = self.run_tool([self.same_effect(f"E{i}", command=command) for i in range(3)])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(log.read_text(), "xxxx")

    def test_a_command_killed_by_a_signal_is_a_kill(self) -> None:
        # C162: a negative exit status (the command died of SIGKILL) is a failure, not a pass.
        code = (
            "import os, signal; from calc import add; "
            "os.kill(os.getpid(), signal.SIGKILL) if add(2, 3) != 5 else None"
        )
        done = self.run_tool([self.mutant("SIG", command=self.python_command(code))])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\| SIG \| calc.py \| killed \|.*exit -9")

    def test_a_signed_mutant_that_is_killed_is_reported_killed_and_says_so(self) -> None:
        # C162: signing a mutant equivalent does not hide a test that kills it.
        signed = self.mutant("SIGNED", equivalent="thought to change nothing")
        done = self.run_tool([signed])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\| SIGNED \| calc.py \| killed \|")
        self.assertIn("marked equivalent but killed", done.stdout)
        self.assertIn("mutants: 1 killed: 1 survived: 0 errors: 0 equivalent: 0", done.stdout)

    def test_copy_of_a_repository_holds_tracked_and_untracked_files_but_not_ignored_ones(
        self,
    ) -> None:
        # C163: a git repository is copied as git sees it: tracked files, files not yet
        # tracked, and not what .gitignore names. The command is the check.
        git = ["git", "-C", str(self.proj)]
        subprocess.run([*git, "init", "-q"], check=True)
        (self.proj / ".gitignore").write_text("ignored.txt\n")
        for name in ("tracked.txt", "untracked.txt", "ignored.txt"):
            (self.proj / name).write_text(name)
        subprocess.run([*git, "add", ".gitignore", "tracked.txt", "calc.py"], check=True)
        check = self.python_command(
            "import os, sys; sys.exit(0 if os.path.exists('tracked.txt') "
            "and os.path.exists('untracked.txt') and os.path.exists('calc.py') "
            "and not os.path.exists('ignored.txt') and not os.path.exists('.git') else 1)"
        )
        done = self.run_tool([self.same_effect("GIT", command=check)])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_folder_inside_a_repository_is_copied_whole_not_by_the_repositorys_list(
        self,
    ) -> None:
        # C163: only a repository's own root is listed by git; a subfolder is walked.
        outer = Path(self._tmp.name) / "outer"
        inner = outer / "inner"
        inner.mkdir(parents=True)
        subprocess.run(["git", "-C", str(outer), "init", "-q"], check=True)
        (outer / ".gitignore").write_text("ignored.txt\n")
        (inner / "ignored.txt").write_text("x")
        (inner / "calc.py").write_text(CALC)
        (inner / "test_calc.py").write_text(CHECK)
        check = self.python_command(
            "import os, sys; sys.exit(0 if os.path.exists('ignored.txt') else 1)"
        )
        done = self.run_tool([self.same_effect("SUB", command=check)], "--root", str(inner))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_plain_copy_leaves_out_git_and_bytecode_folders(self) -> None:
        # C163: outside a repository the copy is a walk that skips .git and __pycache__.
        (self.proj / ".git").mkdir()
        (self.proj / ".git" / "config").write_text("")
        (self.proj / "__pycache__").mkdir()
        (self.proj / "__pycache__" / "calc.pyc").write_text("")
        check = self.python_command(
            "import os, sys; sys.exit(0 if not os.path.exists('.git') "
            "and not os.path.exists('__pycache__') and os.path.exists('calc.py') else 1)"
        )
        done = self.run_tool([self.same_effect("WALK", command=check)])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_linked_paths_are_linked_not_copied_and_a_missing_one_is_refused(self) -> None:
        # C163: a linked path is a symlink to the real one; a sibling that only shares its
        # first letters is copied as usual; a link to nothing stops the run.
        (self.proj / "lib").mkdir()
        (self.proj / "lib" / "a.txt").write_text("a")
        (self.proj / "lib2").mkdir()
        (self.proj / "lib2" / "b.txt").write_text("b")
        check = self.python_command(
            "import os, sys; sys.exit(0 if os.path.islink('lib') "
            "and os.path.exists('lib/a.txt') and not os.path.islink('lib2') "
            "and os.path.exists('lib2/b.txt') else 1)"
        )
        done = self.run_tool([self.same_effect("LINK", command=check)], links=["lib"])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        done = self.run_tool([self.same_effect("GONE", command=check)], links=["nowhere"])
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("link path does not exist: nowhere", done.stderr)

    def test_command_is_split_like_a_shell_and_runs_with_bytecode_off(self) -> None:
        # C164: quoted arguments stay whole; the command gets PYTHONDONTWRITEBYTECODE=1 even
        # when the caller's environment lacks it (so a mutant's bytecode cannot outlive it).
        code = (
            "import os, sys; sys.exit(0 if os.environ.get('PYTHONDONTWRITEBYTECODE') == '1' "
            "and sys.argv[1:] == ['two words'] else 1)"
        )
        env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        done = self.run_tool(
            [self.same_effect("ENV", command=self.python_command(code, "two words"))], env=env
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_command_gets_no_stdin_and_odd_output_does_not_stop_the_tool(self) -> None:
        # C164: a command that reads stdin sees end of file at once, even when the tool's own
        # stdin is an open pipe; output that is not UTF-8 is shown replaced, not a crash.
        reads = self.python_command("import sys; sys.stdin.read()")
        odd = self.python_command("import sys; sys.stdout.buffer.write(b'\\xff\\xfe\\n')")
        spec = Path(self._tmp.name) / "spec.json"
        mutants = [self.same_effect("STDIN", command=reads), self.same_effect("ODD", command=odd)]
        spec.write_text(json.dumps({"mutants": mutants}))
        argv = [sys.executable, str(MUTATE), "--root", str(self.proj), "--timeout", "10", str(spec)]
        with subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=self.tool_env(),
        ) as tool:
            tool.wait(timeout=60)  # stdin stays open until here: only a closed stdin ends it
            assert tool.stdout is not None and tool.stderr is not None
            out, err = tool.stdout.read(), tool.stderr.read()
        self.assertEqual(tool.returncode, 0, out + err)
        self.assertIn("equivalent: 2", out)

    def test_timeout_flag_applies_when_a_mutant_has_none_and_kills_what_the_command_started(
        self,
    ) -> None:
        # C164: --timeout bounds a command, and the whole process group dies with it (a
        # grandchild holding the output pipe open must not make the tool wait for it).
        (self.proj / "test_grandchild.py").write_text(
            "import subprocess, sys, time, unittest\n"
            "from calc import add\n\n"
            "class T(unittest.TestCase):\n"
            "    def test_grandchild(self):\n"
            "        if add(1, 1) != 2:\n"
            "            subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(25)'])\n"
            "            time.sleep(25)\n"
        )
        grandchild = self.mutant(
            "GRAND", command=f"{sys.executable} -m unittest test_grandchild"
        )
        started = time.monotonic()
        done = self.run_tool([grandchild], "--timeout", "1")
        self.assertLess(time.monotonic() - started, 15)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\| GRAND \| calc.py \| killed \(timeout\) \|")

    def own_session_child_test(
        self, name: str, hang: bool, holds_pipe: bool
    ) -> tuple[dict[str, Any], Path]:
        """A mutant whose test starts a child in a session of its own (as the tap starts its
        upstream; one that ignores SIGTERM, and holds the output pipe open if `holds_pipe`)
        and writes its pid to a file; when mutated (`add` is wrong) the test then hangs."""
        pidfile = Path(self._tmp.name) / f"{name}.pid"
        # holding the pipe only when mutated: an unmutated run that left it is a red baseline
        quiet_out = "subprocess.DEVNULL"
        held = f"None if add(1, 1) != 2 else {quiet_out}" if holds_pipe else quiet_out
        quiet = f"stdout={held}, stderr={held}"
        (self.proj / f"test_{name}.py").write_text(
            "import os, subprocess, sys, time, unittest\n"
            "from calc import add\n\n"
            "class T(unittest.TestCase):\n"
            "    def test_child(self):\n"
            "        child = subprocess.Popen(\n"
            "            [sys.executable, '-c', 'import signal, time; "
            "signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(300)'],\n"
            f"            start_new_session=True, {quiet})\n"
            f"        open({str(pidfile)!r}, 'a').write(f'{{child.pid}}\\n')\n"
            f"        if add(1, 1) != 2 and {hang!r}:\n"
            "            time.sleep(300)\n"
            "        self.assertEqual(add(1, 1), 2)\n"
        )
        command = f"{sys.executable} -m unittest test_{name}"
        self.addCleanup(self.reap_pids, pidfile)
        return self.mutant(name.upper(), command=command), pidfile

    @staticmethod
    def pid_alive(pid: int) -> bool:
        try:
            state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        except OSError:
            return False
        return state != "Z"

    def reap_pids(self, pidfile: Path) -> None:
        """Whatever a failed run left alive must not outlive the test."""
        if pidfile.exists():
            for pid in [int(x) for x in pidfile.read_text().split()]:
                if self.pid_alive(pid):
                    os.kill(pid, 9)

    def assert_dead_after(self, pidfile: Path) -> None:
        pids = [int(x) for x in pidfile.read_text().split()]
        self.assertEqual(len(pids), 2, "the baseline and the mutant's run each started one")
        deadline = time.monotonic() + 3
        while any(self.pid_alive(pid) for pid in pids) and time.monotonic() < deadline:
            time.sleep(0.05)
        for pid in pids:
            self.assertFalse(self.pid_alive(pid), f"pid {pid}, started by the command, outlived it")

    @unittest.skipUnless(Path("/proc/self/environ").exists(), "needs /proc")
    def test_a_timeout_kills_a_child_in_a_session_of_its_own(self) -> None:
        # P8-MU-1: the process group is not all of what a command starts. The tap starts its
        # upstream in a group of its own; that child must not outlive the mutant's timeout.
        # The child also holds the command's output open, as a tap's upstream does: the tool
        # must not wait for it after the timeout.
        mutant, pidfile = self.own_session_child_test("hang", hang=True, holds_pipe=True)
        started = time.monotonic()
        done = self.run_tool([mutant], "--timeout", "2", timeout=30)
        self.assertLess(time.monotonic() - started, 20)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\| HANG \| calc.py \| killed \(timeout\) \|")
        self.assert_dead_after(pidfile)

    @unittest.skipUnless(Path("/proc/self/environ").exists(), "needs /proc")
    def test_a_child_left_behind_by_a_command_that_ended_is_killed(self) -> None:
        # P8-MU-1: a command that ends with a child still running leaves it for the next
        # mutant's run to meet; each run ends with nothing of it alive.
        mutant, pidfile = self.own_session_child_test("left", hang=False, holds_pipe=False)
        done = self.run_tool([mutant])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\| LEFT \| calc.py \| killed \|")
        self.assert_dead_after(pidfile)

    @unittest.skipUnless(Path("/proc/self/environ").exists(), "needs /proc")
    def test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output(self) -> None:
        # F3 of the review of P8-MU-1: a test that fails at once and leaves a child holding the
        # output is a plain kill, with its failing test named, not a timeout after the full wait.
        mutant, pidfile = self.own_session_child_test("hold", hang=False, holds_pipe=True)
        started = time.monotonic()
        done = self.run_tool([mutant], "--timeout", "20", timeout=60)
        self.assertLess(time.monotonic() - started, 12)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(
            done.stdout, r"\| HOLD \| calc.py \| killed \| [0-9.]+ \| exit 1; FAIL: test_child"
        )
        self.assert_dead_after(pidfile)

    @unittest.skipUnless(Path("/proc/self/environ").exists(), "needs /proc")
    def test_only_the_processes_of_the_run_are_killed(self) -> None:
        # P8-MU-1: the tag tells this run's processes from any other. A run of the tool inside
        # a mutated test suite is itself under the outer run's tag, and a bystander must live.
        bystander = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(300)"],
            env={**os.environ, "MUTATE_RUN_TAG": "another-run"},
            start_new_session=True,
        )
        self.addCleanup(bystander.wait)
        self.addCleanup(bystander.kill)
        done = self.run_tool([self.mutant("M1")])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIsNone(bystander.poll(), "a process under another run's tag was killed")

    def test_the_command_runs_under_a_tag_of_its_own(self) -> None:
        # P8-MU-1: the tag is in MUTATE_RUN_TAG, a different one for each command.
        tags = Path(self._tmp.name) / "tags.txt"
        code = (
            "import os, sys, unittest; "
            f"open({str(tags)!r}, 'a').write(os.environ['MUTATE_RUN_TAG'] + '\\n'); "
            "unittest.main(module='test_calc', argv=['x'])"
        )
        mutant = self.mutant("M1", command=self.python_command(code))
        done = self.run_tool([mutant])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        seen = tags.read_text().split()
        self.assertEqual(len(seen), 2, "the baseline and the mutant's run")
        self.assertEqual(len(set(seen)), 2)
        self.assertTrue(all(len(t) >= 16 for t in seen), seen)

    def test_a_run_inside_another_run_adds_its_tag_to_the_outer_ones(self) -> None:
        # P8-MU-1: this tool run by a mutated test suite is itself under the outer run's tag; its
        # commands carry both, so the outer run can still find (and kill) what the inner one starts.
        tags = Path(self._tmp.name) / "tags.txt"
        code = (
            "import os, unittest; "
            f"open({str(tags)!r}, 'a').write(os.environ['MUTATE_RUN_TAG'] + '\\n'); "
            "unittest.main(module='test_calc', argv=['x'])"
        )
        mutant = self.mutant("M1", command=self.python_command(code))
        env = {**os.environ, "MUTATE_RUN_TAG": "outer-run"}
        done = self.run_tool([mutant], env=env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        seen = tags.read_text().split()
        self.assertEqual(len(seen), 2)
        for value in seen:
            outer, _, inner = value.partition(":")
            self.assertEqual(outer, "outer-run", value)
            self.assertGreaterEqual(len(inner), 16, value)

    # -- Setup checks before the heavy lock, and the lock (P8-OPS-1, P8-OPS-3, A52) ----------

    def hold_lock(self) -> int:
        """Take this test's heavy lock, as another heavy run would hold it; the descriptor."""
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        return fd

    def tickets(self) -> list[Path]:
        return sorted(Path(f"{self.lock}.queue").glob("*.json"))

    def start_tool(self, mutants: list[dict[str, Any]], *args: str) -> subprocess.Popen[str]:
        """The tool started in the background with this test's lock, not held by the caller."""
        proc = subprocess.Popen(
            self.tool_argv(mutants, *args),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=self.tool_env(held=False),
        )
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    def wait_for_ticket(self, proc: subprocess.Popen[str]) -> None:
        deadline = time.monotonic() + 30
        while not self.tickets():
            self.assertIsNone(proc.poll(), "the tool ended instead of queuing for the lock")
            self.assertLess(time.monotonic(), deadline, "the tool never queued for the lock")
            time.sleep(0.05)

    def marker_command(self, marker: Path) -> str:
        """A passing command that appends the MCP_LAB_HEAVY_HELD it was given to `marker`."""
        return self.python_command(
            "import os, sys; "
            "open(sys.argv[1], 'a').write(os.environ.get('MCP_LAB_HEAVY_HELD', '-') + '\\n')",
            str(marker),
        )

    def test_text_not_found_exactly_once_in_the_tree_is_refused_before_anything_runs(
        self,
    ) -> None:
        # C223: each mutant's text is looked for in the real tree before the copy, the lock and
        # the baseline: twice, never, a file that is not there, and a file under a linked path
        # (the copy would edit the real file through the link) each stop the run with exit 2,
        # and the message names every such mutant, not only the first.
        (self.proj / "calc.py").write_text(CALC + "# a + b\n")
        (self.proj / "lib").mkdir()
        (self.proj / "lib" / "util.py").write_text("x = 1\n")
        marker = Path(self._tmp.name) / "marker.txt"
        command = self.marker_command(marker)
        mutants = [
            self.mutant("AMB", command=command),
            self.mutant("GONE", old="not there", new="x", command=command),
            self.mutant("NOFILE", command=command) | {"file": "nofile.py"},
            self.mutant("LINKED", old="x = 1", new="x = 2", command=command)
            | {"file": "lib/util.py"},
            self.same_effect("FINE", command=command),
        ]
        done = self.run_tool(mutants, links=["lib"])
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn("AMB: old text occurs 2 times in calc.py", done.stderr)
        self.assertIn("GONE: old text occurs 0 times in calc.py", done.stderr)
        self.assertIn("NOFILE: no such file: nofile.py", done.stderr)
        self.assertIn("LINKED: lib/util.py is under a linked path", done.stderr)
        self.assertNotIn("FINE", done.stderr)
        self.assertFalse(marker.exists(), "a command ran")
        self.assertEqual((self.proj / "lib" / "util.py").read_text(), "x = 1\n")

    def test_check_runs_only_the_setup_checks(self) -> None:
        # C224: --check makes every setup check and nothing else: no lock, no copy, no
        # command; exit 0 when they pass, 2 when one fails. Run in this process, with the copy,
        # the commands and the lock replaced by failures.
        argv = self.tool_argv([self.mutant("M1"), self.same_effect("M2")], "--check")
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(mutate, "make_copy", side_effect=AssertionError("copied")),
            mock.patch.object(mutate, "run_command", side_effect=AssertionError("ran")),
            mock.patch.object(mutate, "run_under_lock", side_effect=AssertionError("queued")),
            mock.patch.dict(os.environ, self.tool_env(held=False), clear=True),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            self.assertEqual(mutate.main(argv[1:]), 0, err.getvalue())
            self.assertIn("setup checks passed: 2 mutants", out.getvalue())
            (self.proj / "runs").mkdir()
            (self.proj / "runs" / "old-run").mkdir()
            self.assertEqual(mutate.main(argv[1:]), 2)
            self.assertIn("runs/", err.getvalue())

    def test_check_and_setup_problems_do_not_wait_for_the_lock(self) -> None:
        # C224, P8-OPS-3: while another run holds the lock, --check answers at once, and a
        # run with a setup problem fails at once instead of queuing (and later failing in its
        # turn): an unknown --only id, a root that is not a folder, a link to nothing, and
        # leftovers in runs/.
        self.hold_lock()
        marker = Path(self._tmp.name) / "marker.txt"
        good = [self.same_effect("M1", command=self.marker_command(marker))]
        done = subprocess.run(
            self.tool_argv(good, "--check"),
            capture_output=True, text=True, timeout=30, env=self.tool_env(held=False),
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        file_root = Path(self._tmp.name) / "a-file"
        file_root.write_text("")
        cases = [
            (self.tool_argv(good, "--only", "NOPE"), "--only names unknown ids: NOPE"),
            (self.tool_argv(good, "--root", str(file_root)), "not a directory"),
            (self.tool_argv(good, links=["nowhere"]), "link path does not exist: nowhere"),
        ]
        for argv, message in cases:
            with self.subTest(message=message):
                done = subprocess.run(
                    argv, capture_output=True, text=True, timeout=30,
                    env=self.tool_env(held=False),
                )
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn(message, done.stderr)
        (self.proj / "runs").mkdir()
        (self.proj / "runs" / "old-run").mkdir()
        for args in ((), ("--check",)):
            with self.subTest(args=args):
                done = subprocess.run(
                    self.tool_argv(good, *args), capture_output=True, text=True, timeout=30,
                    env=self.tool_env(held=False),
                )
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("runs/", done.stderr)
        self.assertEqual(self.tickets(), [])
        self.assertFalse(marker.exists(), "a command ran")

    def test_a_run_waits_for_the_heavy_lock_and_its_commands_run_holding_it(self) -> None:
        # C225, P8-OPS-1: a run whose caller does not hold the lock queues for it (through
        # tools/heavy.py) and runs nothing while another run holds it; once it is free the run
        # goes on, and its commands get MCP_LAB_HEAVY_HELD naming the lock, so a heavy run they
        # start (a gate, this tool) does not queue behind the run that started it.
        fd = self.hold_lock()
        marker = Path(self._tmp.name) / "marker.txt"
        proc = self.start_tool([self.same_effect("M1", command=self.marker_command(marker))])
        self.wait_for_ticket(proc)
        time.sleep(0.5)
        self.assertIsNone(proc.poll(), "the tool did not wait for the lock")
        self.assertFalse(marker.exists(), "a command ran before the lock was free")
        fcntl.flock(fd, fcntl.LOCK_UN)
        out, err = proc.communicate(timeout=60)
        self.assertEqual(proc.returncode, 0, out + err)
        self.assertIn("heavy: acquired", err)
        self.assertIn("mutants: 1 killed: 0 survived: 0 errors: 0 equivalent: 1", out)
        held = marker.read_text().splitlines()
        self.assertEqual(held, [os.path.realpath(self.lock)] * 2)  # the baseline, the mutant

    def test_runs_leftovers_that_appear_while_it_waits_stop_the_run(self) -> None:
        # C225, P8-OPS-3: runs/ is checked again once the lock is held, as a run that held it
        # (a failing gate) may have left entries there while this one waited.
        fd = self.hold_lock()
        marker = Path(self._tmp.name) / "marker.txt"
        proc = self.start_tool([self.same_effect("M1", command=self.marker_command(marker))])
        self.wait_for_ticket(proc)
        (self.proj / "runs").mkdir()
        (self.proj / "runs" / "left-by-the-holder").mkdir()
        fcntl.flock(fd, fcntl.LOCK_UN)
        out, err = proc.communicate(timeout=60)
        self.assertEqual(proc.returncode, 2, out + err)
        self.assertIn("heavy: acquired", err)
        self.assertIn("left-by-the-holder", err)
        self.assertFalse(marker.exists(), "a command ran")

    def test_a_run_whose_caller_holds_another_lock_still_queues(self) -> None:
        # C225: MCP_LAB_HEAVY_HELD must name this lock; naming another (a test's, another
        # clone's) does not skip the queue.
        fd = self.hold_lock()
        marker = Path(self._tmp.name) / "marker.txt"
        argv = self.tool_argv([self.same_effect("M1", command=self.marker_command(marker))])
        env = {**self.tool_env(held=False),
               "MCP_LAB_HEAVY_HELD": str(Path(self._tmp.name) / "other.lock")}
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                env=env)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        self.wait_for_ticket(proc)
        self.assertFalse(marker.exists(), "a command ran before the lock was free")
        fcntl.flock(fd, fcntl.LOCK_UN)
        out, err = proc.communicate(timeout=60)
        self.assertEqual(proc.returncode, 0, out + err)
        self.assertEqual(marker.read_text().splitlines(), [os.path.realpath(self.lock)] * 2)

    def stopped_run(self, how: str) -> tuple[int, int, Path]:
        """A run (not held by its caller) whose baseline command sleeps, stopped as `how` says:
        SIGTERM or SIGHUP to the tool, or `heavy.py run --timeout`. Exit code, the command's
        pid, and the TMPDIR the tool used for its copy."""
        tmpdir = Path(self._tmp.name) / "tmpdir"
        tmpdir.mkdir()
        pid_file = Path(self._tmp.name) / "command.pid"
        command = self.python_command(
            "import os, sys, time; open(sys.argv[1], 'w').write(str(os.getpid())); "
            "time.sleep(120)",
            str(pid_file),
        )
        argv = self.tool_argv([self.same_effect("M1", command=command)])
        if how == "timeout":
            argv = [sys.executable, str(MUTATE.parent / "heavy.py"), "run", "--timeout", "3",
                    "--", *argv]
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                env={**self.tool_env(held=False), "TMPDIR": str(tmpdir)})
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        deadline = time.monotonic() + 30
        while not pid_file.exists() or not pid_file.read_text():
            self.assertIsNone(proc.poll(), "the tool ended before its command started")
            self.assertLess(time.monotonic(), deadline, "the command never started")
            time.sleep(0.05)
        command_pid = int(pid_file.read_text())
        if how != "timeout":
            proc.send_signal(getattr(signal, how))
        proc.communicate(timeout=60)
        return proc.returncode, command_pid, tmpdir

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_stopped_run_leaves_no_command_and_no_copy(self) -> None:
        # C226: SIGTERM or SIGHUP to a run, or heavy.py's --timeout (SIGTERM to the run's
        # group), ends it through its cleanup: when it exits, and so before the lock is free,
        # the running command is dead and the temporary copy is gone.
        expected = {"SIGTERM": 128 + signal.SIGTERM, "SIGHUP": 128 + signal.SIGHUP,
                    "timeout": 124}
        for how, code in expected.items():
            with self.subTest(how):
                self.setUp()
                returncode, command_pid, tmpdir = self.stopped_run(how)
                self.assertEqual(returncode, code)
                self.assertFalse(pid_alive(command_pid), "the command outlived the run")
                self.assertEqual(sorted(p.name for p in tmpdir.iterdir()), [], "copy left")

    def test_finished_rows_survive_a_kill_during_a_later_mutant(self) -> None:
        # C226: SIGKILL (an outer `timeout -s KILL`) runs no cleanup and prints no table, so
        # each mutant's row is on stderr as soon as that mutant has finished.
        tmp = Path(self._tmp.name)
        pid_file, log, tmpdir = tmp / "command.pid", tmp / "stderr.log", tmp / "tmpdir"
        tmpdir.mkdir()
        self.addCleanup(self.reap_pids, pid_file)
        # Passes on the baseline; under the mutant, says it runs and then never ends by itself.
        hang = self.python_command(
            "import os, sys, time\n"
            "if 'a * b' in open('calc.py').read():\n"
            "    open(sys.argv[1], 'w').write(str(os.getpid()))\n"
            "    time.sleep(120)",
            str(pid_file),
        )
        argv = self.tool_argv(
            [self.mutant("DONE"), self.mutant("HANGS", new="a * b", command=hang)]
        )
        with log.open("w") as err:
            proc = subprocess.Popen(argv, stdout=subprocess.DEVNULL, stderr=err,
                                    env={**self.tool_env(), "TMPDIR": str(tmpdir)})
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        deadline = time.monotonic() + 30
        while not pid_file.exists() or not pid_file.read_text():
            self.assertIsNone(proc.poll(), "the tool ended before the second mutant ran")
            self.assertLess(time.monotonic(), deadline, "the second mutant never ran")
            time.sleep(0.05)
        proc.kill()
        proc.wait()
        written = log.read_text()
        self.assertRegex(
            written, r"(?m)^mutate: row: \| DONE \| calc.py \| killed \| [0-9.]+ \| exit 1.* \|$"
        )
        self.assertNotIn("| HANGS |", written)

    def test_help_and_check_need_no_heavy_py(self) -> None:
        # C224: the tool alone (no tools/heavy.py beside it) still prints its usage and makes
        # its checks; only a run needs the lock.
        alone = Path(self._tmp.name) / "alone" / "tools"
        alone.mkdir(parents=True)
        shutil.copy2(MUTATE, alone / "mutate.py")
        done = subprocess.run([sys.executable, str(alone / "mutate.py"), "--help"],
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        argv = self.tool_argv([self.mutant("M1")], "--check")
        argv[1] = str(alone / "mutate.py")
        done = subprocess.run(argv, capture_output=True, text=True, timeout=30,
                              env=self.tool_env(held=False))
        self.assertEqual(done.returncode, 0, done.stderr)
        argv.remove("--check")
        done = subprocess.run(argv, capture_output=True, text=True, timeout=30,
                              env=self.tool_env(held=False))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn("heavy.py", done.stderr)

    def test_a_run_whose_caller_holds_the_lock_runs_at_once(self) -> None:
        # C225: MCP_LAB_HEAVY_HELD naming the lock (the gate, or heavy.py run, started this
        # run) means the lock is already held for it: no queue, no wait.
        self.hold_lock()
        done = self.run_tool([self.same_effect("M1")], timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("heavy:", done.stderr)
        self.assertEqual(self.tickets(), [])


def pid_alive(pid: int) -> bool:
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except OSError:
        return False
    return state != "Z"


class KillTest(unittest.TestCase):
    """The kill code of `tools/mutate.py` (C173, C164), called in this process."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def a_gone_pid(self) -> int:
        child = subprocess.Popen([sys.executable, "-c", "pass"])
        child.wait()
        return child.pid

    def test_a_process_that_has_gone_since_the_scan_does_not_stop_the_tool(self) -> None:
        # C173: the scan found a pid that exits before the kill; the kill goes on with the next
        # scan (a raise here would end the whole run, mid-way through its mutants).
        scans = iter([[self.a_gone_pid()], []])
        with mock.patch.object(mutate, "tagged_pids", lambda *_: next(scans)):
            mutate.kill_tagged("t", -1)

    def test_a_system_without_proc_has_no_tagged_pids(self) -> None:
        # C173: where /proc cannot be listed (not Linux) the scan finds nothing and only the
        # process group is killed; the tool does not stop.
        with mock.patch.object(mutate.os, "listdir", side_effect=OSError("no /proc")):
            self.assertEqual(mutate.tagged_pids("t", -1), [])

    def test_the_kill_goes_on_until_a_scan_finds_none(self) -> None:
        # C173: a process that was killed may have forked first; one round is not enough.
        seen: list[int] = []
        scans = iter([[self.a_gone_pid()], [self.a_gone_pid()], []])

        def scan(tag: str, session: int) -> list[int]:
            seen.append(1)
            return next(scans)

        with mock.patch.object(mutate, "tagged_pids", scan):
            mutate.kill_tagged("t", -1)
        self.assertEqual(len(seen), 3)

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_the_session_of_a_process_is_read_from_proc_and_a_gone_one_has_none(self) -> None:
        # C173: the session id is the sixth field of /proc/<pid>/stat.
        self.assertEqual(mutate.session_of(str(os.getpid())), os.getsid(0))
        self.assertIsNone(mutate.session_of(str(self.a_gone_pid())))

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_process_is_found_by_its_session_without_the_tag(self) -> None:
        # C173: a child that cleared its environment (env -i) has lost the tag but is still in
        # the command's session; it is found by that.
        child = subprocess.Popen(
            ["env", "-i", sys.executable, "-c", "import time; time.sleep(60)"],
            start_new_session=True,
        )
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.assertEqual(mutate.tagged_pids("no-such-tag", child.pid), [child.pid])
        self.assertEqual(mutate.tagged_pids("no-such-tag", -1), [])

    def test_a_timeout_in_a_spec_must_be_a_positive_number(self) -> None:
        # D8: a setting that is silently ignored is a defect: "1" used to give the default.
        spec = self.dir / "spec.json"
        mutant: dict[str, Any] = {"id": "M", "file": "f", "old": "o", "new": "n", "command": "c"}
        bads: list[Any] = ["1", "abc", True, None, [], 0, -5, float("nan"), float("inf")]
        for bad in bads:
            mutant["timeout"] = bad
            spec.write_text(json.dumps({"mutants": [mutant]}))
            with self.assertRaises(mutate.SetupError, msg=repr(bad)) as raised:
                mutate.load_spec(spec)
            self.assertIn("'timeout'", str(raised.exception))
        for good in (1, 2.5, 300):
            mutant["timeout"] = good
            spec.write_text(json.dumps({"mutants": [mutant]}))
            mutate.load_spec(spec)
            self.assertEqual(mutate.timeout_of(mutant, 9.0), float(good))
        del mutant["timeout"]
        self.assertEqual(mutate.timeout_of(mutant, 9.0), 9.0)

    def run_command(self, script: str, timeout: float) -> tuple[int | None, float, list[str]]:
        (self.dir / "cmd.py").write_text(script)
        done: tuple[int | None, float, list[str]] = mutate.run_command(
            f"{sys.executable} cmd.py", self.dir, timeout
        )
        return done

    def child_pid(self) -> int:
        pid = int((self.dir / "child.pid").read_text())
        self.addCleanup(lambda: os.kill(pid, 9) if pid_alive(pid) else None)
        return pid

    def assert_dies(self, pid: int, message: str) -> None:
        # The SIGKILL is pending when killpg returns; the process is gone when it is next
        # scheduled. Poll to a deadline: a fixed pause turns red on a loaded machine.
        deadline = time.monotonic() + 5
        while pid_alive(pid) and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertFalse(pid_alive(pid), message)

    def child_script(self, popen_args: str) -> str:
        return (
            "import subprocess, sys, time\n"
            "c = subprocess.Popen(['env', '-i', sys.executable, '-c',"
            f" 'import time; time.sleep(60)'], {popen_args})\n"
            f"open({str(self.dir / 'child.pid')!r}, 'w').write(str(c.pid))\n"
            "time.sleep(60)\n"
        )

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_group_member_that_cleared_its_environment_dies_with_a_timeout(self) -> None:
        # C164: the whole process group dies, not only the command. The child has lost the tag
        # (env -i, as scripts/record.sh starts the server) but is in the command's group; the
        # run must also end well before the child would.
        started = time.monotonic()
        code, _, _ = self.run_command(self.child_script(""), 2.0)
        self.assertLess(time.monotonic() - started, 20)
        self.assertIsNone(code)
        self.assertFalse(pid_alive(self.child_pid()), "a member of the group outlived the timeout")

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_timeout_kills_the_group_with_one_signal(self) -> None:
        # C164: the group dies by one signal (killpg), which a member cannot outrun by forking
        # a successor; the scan of /proc is a second line, not a substitute. With the scan out
        # of the way, a sleeping env -i member of the command's group must still be dead.
        with mock.patch.object(mutate, "kill_tagged", lambda *_: None):
            code, _, _ = self.run_command(self.child_script(""), 2.0)
        self.assertIsNone(code)
        self.assert_dies(self.child_pid(), "a member of the group outlived the timeout")

    def test_a_timeout_ends_the_command_even_when_the_group_kill_fails(self) -> None:
        # R3-1: the timeout does not rest on the group kill alone. If killpg finds no group or is
        # refused (here patched), the leader is still killed and reaped: the tool does not wait
        # for the command to end by itself (it would here, after 8 s).
        for error in (ProcessLookupError(), PermissionError()):
            with self.subTest(error=type(error).__name__):
                started = time.monotonic()
                with mock.patch.object(mutate.os, "killpg", side_effect=error):
                    code, _, _ = self.run_command("import time\ntime.sleep(8)\n", 1.0)
                self.assertIsNone(code)
                self.assertLess(time.monotonic() - started, 6)

    def test_a_group_kill_that_fails_does_not_stop_the_tool(self) -> None:
        # C164: after a command that ended, the group may be empty (ProcessLookupError) or its id
        # taken by another user's group (PermissionError); neither ends the run.
        for error in (ProcessLookupError(), PermissionError()):
            with self.subTest(error=type(error).__name__):
                with mock.patch.object(mutate.os, "killpg", side_effect=error):
                    code, _, _ = self.run_command("pass\n", 20.0)
                self.assertEqual(code, 0)

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_the_group_of_a_command_that_ended_is_killed_with_one_signal(self) -> None:
        # C164: the same on the way out of a command that ended by itself: its group is killed
        # by signal, not only found by the scan.
        script = (
            "import subprocess, sys\n"
            "c = subprocess.Popen(['env', '-i', sys.executable, '-c',"
            " 'import time; time.sleep(60)'], stdout=subprocess.DEVNULL)\n"
            f"open({str(self.dir / 'child.pid')!r}, 'w').write(str(c.pid))\n"
        )
        with mock.patch.object(mutate, "kill_tagged", lambda *_: None):
            code, _, _ = self.run_command(script, 20.0)
        self.assertEqual(code, 0)
        self.assert_dies(self.child_pid(), "a member of the group outlived the command")

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed(self) -> None:
        # C173: no tag and no shared group (as the tap starts its upstream, under record.sh's
        # env -i), but still in the command's session: it does not outlive the run.
        started = time.monotonic()
        code, _, _ = self.run_command(self.child_script("process_group=0"), 2.0)
        self.assertLess(time.monotonic() - started, 20)
        self.assertIsNone(code)
        self.assertFalse(pid_alive(self.child_pid()), "a child in a group of its own survived")

    @unittest.skipUnless(Path("/proc/self/stat").exists(), "needs /proc")
    def test_a_timeout_reaps_the_command(self) -> None:
        # C164: the killed command is waited for, not left a zombie until the tool ends.
        started: list[subprocess.Popen[Any]] = []
        real = subprocess.Popen

        def popen(*args: Any, **kwargs: Any) -> subprocess.Popen[Any]:
            started.append(real(*args, **kwargs))
            return started[-1]

        with mock.patch.object(mutate.subprocess, "Popen", popen):
            code, _, _ = self.run_command("import time\ntime.sleep(60)\n", 1.0)
        self.assertIsNone(code)
        self.assertIsNotNone(started[0].returncode, "the killed command was not waited for")


if __name__ == "__main__":
    unittest.main()
