"""Phase 8: the gate's shape. Each Python test module runs in exactly one of G4 and G5.

The gate takes the heavy lock (tools/heavy.py) after G1-G3, and cleans up the run output that
appeared during it. No test here runs the real checks: GateStubTest runs a copy of the gate and of
tools/heavy.py in a temporary tree, with `python3`, `uvx` and `node` replaced by stubs that log
their arguments (`python3 tools/heavy.py` runs the real interpreter), and a lock of its own; the
cleanup functions are also run on their own by sourcing the gate.
"""

from __future__ import annotations

import contextlib
import fcntl
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts/gate.sh"


class GateTest(unittest.TestCase):
    def test_e2e_runs_once(self) -> None:
        done = subprocess.run([str(GATE), "--list"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        listed = dict(line.split(" ", 1) for line in done.stdout.splitlines())
        unit, e2e = set(listed["G4"].split()), set(listed["G5"].split())
        every = {f"tests.{p.stem}" for p in (ROOT / "tests").glob("test_*.py")}
        self.assertEqual(unit & e2e, set(), "a module runs in both G4 and G5")
        self.assertEqual(unit | e2e, every, "a test module runs in neither gate")
        self.assertEqual(e2e, {m for m in every if m.startswith("tests.test_e2e")})
        self.assertIn("tests.test_gate", unit)
        # The gate runs what --list prints, not its own discovery.
        script = GATE.read_text()
        self.assertNotIn("unittest discover", script)
        self.assertRegex(script, r"gate G4 python3 -m unittest -v \$\(modules unit\)")
        self.assertRegex(script, r"gate G5 python3 -m unittest -v \$\(modules e2e\)")

    def test_ci_uploads_runs_on_failure(self) -> None:
        # Phase 8 D3: a failed CI run keeps each run folder's trace.jsonl and stderr.txt, and
        # nothing else from runs/ (bin/ links point at the runner's interpreters; home/ is the
        # server's). The step is read as text: the gate has no YAML parser.
        workflow = (ROOT / ".github/workflows/ci.yml").read_text().splitlines()
        uses = [i for i, line in enumerate(workflow) if "actions/upload-artifact@" in line]
        self.assertEqual(len(uses), 1, "one upload step")
        start = max(i for i in range(uses[0] + 1) if workflow[i].lstrip().startswith("- "))
        indent = len(workflow[start]) - len(workflow[start].lstrip())
        end = next((i for i in range(start + 1, len(workflow))
                    if workflow[i].strip() and len(workflow[i]) - len(workflow[i].lstrip())
                    <= indent), len(workflow))
        step = [line.strip() for line in workflow[start:end]]
        gate = next(i for i, line in enumerate(workflow)
                    if line.strip() == "- run: scripts/gate.sh")
        self.assertGreater(start, gate, "the upload runs after the gate")
        self.assertIn("if: failure()", step)
        self.assertIn("retention-days: 7", step)
        at = step.index("path: |")
        paths = [line for line in step[at + 1:] if line and ":" not in line]
        self.assertEqual(paths, ["runs/*/trace.jsonl", "runs/*/stderr.txt"])

    def test_usage_states_the_split_and_a_duration(self) -> None:
        done = subprocess.run([str(GATE), "--help"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("tests/test_e2e*.py", done.stdout)
        self.assertRegex(done.stdout, re.compile(r"takes about \d+ minutes"))


class GateLockTest(unittest.TestCase):
    def test_list_takes_no_lock_and_is_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if k != "MCP_LAB_HEAVY_HELD"}
            env["MCP_LAB_HEAVY_LOCK"] = os.path.join(tmp, "heavy.lock")
            done = subprocess.run([str(GATE), "--list"], cwd=ROOT, env=env, capture_output=True,
                                  text=True, timeout=30)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stderr, "")
            self.assertEqual([line.split()[0] for line in done.stdout.splitlines()], ["G4", "G5"])
            self.assertEqual(os.listdir(tmp), [], "--list touched the lock")

    def test_usage_says_how_the_gate_queues(self) -> None:
        done = subprocess.run([str(GATE), "--help"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("python3 tools/heavy.py status", done.stdout)
        self.assertIn("MCP_LAB_HEAVY_PRIORITY=high", done.stdout)
        self.assertIn("--after-preflight", done.stdout)


class GateRunsCleanupTest(unittest.TestCase):
    """runs_list and runs_finish, sourced from the gate and run in a temporary directory."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "runs" / "old-run").mkdir(parents=True)
        (self.dir / "runs" / "old-run" / "trace.jsonl").touch()
        (self.dir / "runs" / "old-file").touch()

    def finish(self, status: int) -> subprocess.CompletedProcess[str]:
        body = ('source "$1"; cd "$2"; before=$(runs_list); '
                "mkdir runs/new-run; touch runs/new-run/trace.jsonl runs/new-file; "
                'runs_finish "$3" "$before"')
        return subprocess.run(["bash", "-c", body, "gate-test", str(GATE), str(self.dir),
                               str(status)],
                              capture_output=True, text=True, timeout=30)

    def entries(self) -> list[str]:
        return sorted(p.name for p in (self.dir / "runs").iterdir())

    def test_success_removes_only_the_new_entries(self) -> None:
        done = self.finish(0)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        self.assertEqual(self.entries(), ["old-file", "old-run"])
        self.assertTrue((self.dir / "runs" / "old-run" / "trace.jsonl").exists())

    def test_failure_keeps_new_entries_and_says_how_many(self) -> None:
        done = self.finish(1)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.entries(), ["new-file", "new-run", "old-file", "old-run"])
        self.assertIn("gate: left 2 new entries in runs/ (tools/mutate.py will not start until "
                      "they are removed)", done.stderr)

    def test_no_runs_folder_is_not_an_error(self) -> None:
        body = 'source "$1"; cd "$2"; before=$(runs_list); runs_finish 0 "$before"; echo ok'
        empty = self.dir / "empty"
        empty.mkdir()
        done = subprocess.run(["bash", "-c", body, "gate-test", str(GATE), str(empty)],
                              capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "ok\n", ""))


# python3: `tools/heavy.py` runs for real; anything else is logged, and a unit test run (`-m
# unittest`) leaves an entry in runs/ as a recording would, and fails if STUB_FAIL is set.
PYTHON_STUB = """#!/usr/bin/env bash
if [ "$1" = tools/heavy.py ]; then exec {python} "$@"; fi
echo "python3 $*" >> {log}
case "$*" in
  "-m unittest"*) mkdir -p "runs/new-$$"; if [ -n "${{STUB_FAIL:-}}" ]; then exit 1; fi ;;
esac
exit 0
"""
OTHER_STUB = """#!/usr/bin/env bash
echo "$(basename "$0") $*" >> {log}
"""


class GateStubTest(unittest.TestCase):
    """The gate's order, lock and cleanup, run for real on a copy with stubbed checks."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.tree = self.tmp / "tree"
        for rel in ("scripts/gate.sh", "tools/heavy.py"):
            (self.tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, self.tree / rel)
        (self.tree / "tests").mkdir()
        (self.tree / "tests" / "test_unit.py").touch()
        (self.tree / "tests" / "test_e2e_x.py").touch()
        (self.tree / "runs" / "old-run").mkdir(parents=True)
        self.log = self.tmp / "log"
        self.log.touch()
        stubs = self.tmp / "stubs"
        stubs.mkdir()
        (stubs / "python3").write_text(PYTHON_STUB.format(python=sys.executable, log=self.log))
        for name in ("uvx", "node"):
            (stubs / name).write_text(OTHER_STUB.format(log=self.log))
        for stub in stubs.iterdir():
            stub.chmod(0o755)
        self.lock = self.tmp / "heavy.lock"
        self.env = {k: v for k, v in os.environ.items() if k != "MCP_LAB_HEAVY_HELD"}
        self.env.update(PATH=f"{stubs}:{os.environ['PATH']}", MCP_LAB_HEAVY_LOCK=str(self.lock))

    def hold_lock(self) -> int:
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        return fd

    def start(self, *args: str, env: dict[str, str] | None = None) -> subprocess.Popen[str]:
        proc = subprocess.Popen(["bash", str(self.tree / "scripts/gate.sh"), *args],
                                env=env or self.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        self.addCleanup(self.kill_locked_part)
        return proc

    def kill_locked_part(self) -> None:
        """G4 onward run in a session of their own (heavy.py's command): kill that group too."""
        try:
            child = json.loads(Path(f"{self.lock}.holder").read_text()).get("child")
            cwd = os.readlink(f"/proc/{child}/cwd")
        except (OSError, ValueError):
            return
        if isinstance(child, int) and cwd == os.path.realpath(self.tree):  # this test's gate
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(child, signal.SIGKILL)

    def calls(self) -> list[str]:
        return self.log.read_text().splitlines()

    def unit_runs(self) -> list[str]:
        return [c for c in self.calls() if c.startswith("python3 -m unittest")]

    def tickets(self) -> list[Path]:
        return sorted(Path(f"{self.lock}.queue").glob("*.json"))

    def runs(self) -> list[str]:
        return sorted(p.name for p in (self.tree / "runs").iterdir())

    def test_g1_to_g3_run_before_the_gate_queues_for_the_lock(self) -> None:
        # C220: G1-G3 run unlocked and first; then the gate queues, and G4 waits for the lock.
        fd = self.hold_lock()
        gate = self.start()
        deadline = time.monotonic() + 30
        while not self.tickets():
            self.assertIsNone(gate.poll(), "the gate ended without queuing for the lock")
            self.assertLess(time.monotonic(), deadline, "the gate never queued")
            time.sleep(0.05)
        self.assertEqual(self.calls(), [
            "python3 tools/check_provenance.py", "uvx ruff@0.17.1 check .", "uvx mypy@2.4.0",
            "node clients/sdk/node_modules/typescript/bin/tsc -p clients/sdk"])
        time.sleep(0.5)
        self.assertEqual(self.unit_runs(), [], "G4 ran while another run held the lock")
        fcntl.flock(fd, fcntl.LOCK_UN)
        out, err = gate.communicate(timeout=60)
        self.assertEqual(gate.returncode, 0, out + err)
        self.assertIn("heavy: acquired", err)
        self.assertEqual(len(self.unit_runs()), 2, self.calls())  # G4, then G5
        self.assertIn("gate: all green", out)

    def test_gate_lists_runs_before_g4_and_cleans_up_on_exit(self) -> None:
        # C221: a passing gate removes the entries that appeared in runs/ during it and keeps
        # the older ones; a failing gate keeps them and says how many.
        out, err = self.start().communicate(timeout=60)
        self.assertIn("gate: all green", out, err)
        self.assertEqual(len(self.unit_runs()), 2, self.calls())
        self.assertEqual(self.runs(), ["old-run"])
        failing = self.start(env={**self.env, "STUB_FAIL": "1"})
        out, err = failing.communicate(timeout=60)
        self.assertEqual(failing.returncode, 1, out + err)
        self.assertEqual(len(self.runs()), 2, self.runs())
        self.assertIn("gate: left 1 new entries in runs/", err)

    def test_after_preflight_refuses_to_run_without_the_lock(self) -> None:
        # C220: --after-preflight is internal: without MCP_LAB_HEAVY_HELD naming the lock it
        # runs nothing and exits 2; with it, it runs G4 onward at once.
        self.hold_lock()
        done = self.start("--after-preflight").communicate(timeout=60)
        self.assertIn("internal", done[1])
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.tickets(), [])
        other = {**self.env, "MCP_LAB_HEAVY_HELD": str(self.tmp / "other.lock")}
        refused = self.start("--after-preflight", env=other)
        refused.communicate(timeout=60)
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(self.calls(), [])
        held = {**self.env, "MCP_LAB_HEAVY_HELD": str(self.lock)}
        run = self.start("--after-preflight", env=held)
        out, err = run.communicate(timeout=60)
        self.assertEqual(run.returncode, 0, out + err)
        self.assertEqual(len(self.unit_runs()), 2, self.calls())
        self.assertNotIn("check_provenance", self.log.read_text())


if __name__ == "__main__":
    unittest.main()
