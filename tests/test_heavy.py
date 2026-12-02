"""tools/heavy.py: heavy runs take one machine-wide lock in priority order, and can be seen.

Every test uses its own temporary lock (MCP_LAB_HEAVY_LOCK) and removes MCP_LAB_HEAVY_HELD from
the child's environment: the suite may itself run inside a gate that holds the real lock.
Ordering is never decided by a sleep: a job waits on a gate file the test creates, and the test
waits (under a deadline) for a ticket, a log line or the lock itself.
"""

from __future__ import annotations

import fcntl
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Callable
from pathlib import Path

from tools import heavy

ROOT = Path(__file__).resolve().parent.parent
HEAVY = ROOT / "tools" / "heavy.py"
DEADLINE = 30.0

# A job: appends "start <name> <pid>" to the log, waits for the gate file if one is given, then
# appends "end <name>". Another process in its group, if asked, writes its pid to a file.
JOB = """\
import os, subprocess, sys, time
from pathlib import Path
name, log, gate = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
held = os.environ.get("MCP_LAB_HEAVY_HELD", "")
with log.open("a") as f:
    f.write(f"start {name} {os.getpid()} held={held}\\n")
if len(sys.argv) > 4:
    sub = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    Path(sys.argv[4]).write_text(str(sub.pid))
while gate and not Path(gate).exists():
    time.sleep(0.02)
with log.open("a") as f:
    f.write(f"end {name}\\n")
"""

# Stands in for a mutation run: its argv is `python3 <dir>/tools/mutate.py`. It writes its pid
# to the file named in argv, then waits until its stdin closes.
FAKE_MUTATE = """\
import os, sys
from pathlib import Path
Path(sys.argv[1]).write_text(str(os.getpid()))
sys.stdin.read()
"""


def wait_for(check: Callable[[], bool], what: str, deadline: float = DEADLINE) -> None:
    end = time.monotonic() + deadline
    while not check():
        if time.monotonic() > end:
            raise AssertionError(f"timed out waiting for {what}")
        time.sleep(0.02)


def gone(pid: int) -> bool:
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return True
    return stat.rsplit(")", 1)[1].split()[0] == "Z"


class HeavyCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.lock = self.tmp / "heavy.lock"
        self.queue = Path(f"{self.lock}.queue")
        self.log = self.tmp / "log"
        self.log.touch()
        self.job = self.tmp / "job.py"
        self.job.write_text(JOB)
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("MCP_LAB_HEAVY_HELD", "MCP_LAB_HEAVY_PRIORITY")}
        self.env["MCP_LAB_HEAVY_LOCK"] = str(self.lock)
        self.procs: list[subprocess.Popen[bytes]] = []
        self.gates: list[Path] = []
        self.addCleanup(self._stop)

    def _stop(self) -> None:
        for g in self.gates:
            g.touch()
        for p in self.procs:
            if p.poll() is None:
                p.kill()
            p.wait()

    def gate(self, name: str) -> Path:
        path = self.tmp / f"gate-{name}"
        self.gates.append(path)
        return path

    def start(self, name: str, *opts: str, gate: Path | None = None, extra: list[str] | None = None,
              env: dict[str, str] | None = None) -> subprocess.Popen[bytes]:
        cmd = [sys.executable, str(HEAVY), "run", "--label", name, *opts, "--",
               sys.executable, str(self.job), name, str(self.log), str(gate or ""), *(extra or [])]
        err = (self.tmp / f"{name}.err").open("wb")
        self.addCleanup(err.close)
        proc = subprocess.Popen(cmd, env=env or self.env, cwd=self.tmp, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=err)
        self.procs.append(proc)
        return proc

    def finish(self, proc: subprocess.Popen[bytes]) -> int:
        return proc.wait(timeout=DEADLINE)

    def lines(self) -> list[str]:
        return [" ".join(x.split()[:2]) for x in self.log.read_text().splitlines()]

    def started(self, name: str) -> bool:
        return f"start {name}" in self.lines()

    def tickets(self) -> list[dict[str, object]]:
        if not self.queue.is_dir():
            return []
        found = []
        for p in sorted(self.queue.iterdir()):
            if p.name.startswith(".") or p.suffix != ".json":
                continue
            try:
                found.append(json.loads(p.read_text()))
            except (OSError, ValueError):
                continue
        return found

    def queued(self, name: str) -> bool:
        return any(t.get("label") == name for t in self.tickets())

    def lock_is_free(self) -> bool:
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        finally:
            os.close(fd)
        return True

    def err(self, name: str) -> str:
        return (self.tmp / f"{name}.err").read_text()


class HeavyRunTest(HeavyCase):
    def test_two_runs_never_overlap(self) -> None:
        release = self.gate("a")
        a = self.start("a", gate=release)
        wait_for(lambda: self.started("a"), "a to start")
        b = self.start("b")
        wait_for(lambda: self.queued("b"), "b to queue")
        self.assertFalse(self.started("b"), "b started while a held the lock")
        self.assertFalse(self.lock_is_free())
        release.touch()
        self.assertEqual(self.finish(a), 0, self.err("a"))
        self.assertEqual(self.finish(b), 0, self.err("b"))
        self.assertEqual(self.lines(), ["start a", "end a", "start b", "end b"])
        self.assertEqual(self.tickets(), [])
        self.assertIn("heavy: waiting, position 1 of 1, holder: a pid", self.err("b"))
        self.assertRegex(self.err("b"), r"heavy: acquired after \d+s")

    def test_command_gets_the_held_lock_path_and_its_exit_status_is_returned(self) -> None:
        job = self.tmp / "exit3.py"
        job.write_text("import os, sys\n"
                       "open(sys.argv[1], 'w').write(os.environ['MCP_LAB_HEAVY_HELD'])\n"
                       "sys.exit(3)\n")
        out = self.tmp / "held"
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--", sys.executable, str(job),
                               str(out)], env=self.env, capture_output=True, text=True,
                              timeout=DEADLINE)
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertEqual(os.path.realpath(out.read_text()), os.path.realpath(self.lock))
        self.assertTrue(self.lock_is_free())

    def test_high_waiter_runs_before_an_earlier_normal_waiter(self) -> None:
        release = self.gate("holder")
        holder = self.start("holder", gate=release)
        wait_for(lambda: self.started("holder"), "the holder to start")
        normal = self.start("normal")
        wait_for(lambda: self.queued("normal"), "normal to queue")
        high = self.start("high", "--priority", "high")
        wait_for(lambda: self.queued("high"), "high to queue")
        self.assertFalse(self.started("high"), "priority pre-empted the holder")
        release.touch()
        for p in (holder, normal, high):
            self.assertEqual(self.finish(p), 0)
        self.assertEqual(self.lines(), ["start holder", "end holder", "start high", "end high",
                                        "start normal", "end normal"])

    def test_priority_comes_from_the_environment(self) -> None:
        release = self.gate("holder")
        self.start("holder", gate=release)
        wait_for(lambda: self.started("holder"), "the holder to start")
        low = self.start("low", "--priority", "low")
        wait_for(lambda: self.queued("low"), "low to queue")
        env = {**self.env, "MCP_LAB_HEAVY_PRIORITY": "high"}
        high = self.start("envhigh", env=env)
        wait_for(lambda: self.queued("envhigh"), "envhigh to queue")
        self.assertEqual([t["priority"] for t in self.tickets() if t["label"] == "envhigh"],
                         ["high"])
        release.touch()
        self.assertEqual(self.finish(low), 0)
        self.assertEqual(self.finish(high), 0)
        self.assertEqual(self.lines()[2:], ["start envhigh", "end envhigh", "start low", "end low"])

    def test_equal_priority_waiters_run_in_queue_order(self) -> None:
        release = self.gate("holder")
        holder = self.start("holder", gate=release)
        wait_for(lambda: self.started("holder"), "the holder to start")
        first = self.start("first", "--priority", "low")
        wait_for(lambda: self.queued("first"), "first to queue")
        second = self.start("second", "--priority", "low")
        wait_for(lambda: self.queued("second"), "second to queue")
        third = self.start("third", "--priority", "low")
        wait_for(lambda: self.queued("third"), "third to queue")
        self.assertIn("position 3 of 3", self.err("third"))
        release.touch()
        for p in (holder, first, second, third):
            self.assertEqual(self.finish(p), 0)
        self.assertEqual([x for x in self.lines() if x.startswith("start")],
                         ["start holder", "start first", "start second", "start third"])
        self.assertIn("position 1 of 1", self.err("third"), "position changes are reported")

    def test_dead_tickets_are_pruned(self) -> None:
        dead = subprocess.Popen([sys.executable, "-c", "pass"])
        dead.wait()
        self.queue.mkdir()
        stale = self.queue / f"0-{1:020d}-{dead.pid}.json"
        stale.write_text(json.dumps({"pid": dead.pid, "label": "dead", "cmd": ["x"], "cwd": "/",
                                     "priority": "high", "queued": 1.0, "queued_ns": 1,
                                     "start": 0}))
        run = self.start("alive")
        self.assertEqual(self.finish(run), 0, self.err("alive"))
        self.assertEqual(self.lines(), ["start alive", "end alive"])
        self.assertFalse(stale.exists(), "the dead pid's ticket was not removed")

    def test_killed_holder_keeps_the_lock_until_its_command_exits(self) -> None:
        release = self.gate("orphan")
        holder = self.start("orphan", gate=release)
        wait_for(lambda: self.started("orphan"), "the command to start")
        job_pid = int(self.log.read_text().split()[2])
        holder.kill()
        holder.wait()
        self.assertFalse(gone(job_pid), "killing heavy.py killed its command")
        self.assertFalse(self.lock_is_free(), "the lock went with heavy.py, not its command")
        waiter = self.start("next")
        wait_for(lambda: self.queued("next"), "next to queue")
        self.assertFalse(self.started("next"))
        status = subprocess.run([sys.executable, str(HEAVY), "status"], env=self.env,
                                capture_output=True, text=True, timeout=DEADLINE)
        self.assertRegex(status.stdout, rf"command pid {job_pid} alive")
        release.touch()
        self.assertEqual(self.finish(waiter), 0, self.err("next"))
        self.assertEqual(self.lines(), ["start orphan", "end orphan", "start next", "end next"])

    def test_same_lock_path_runs_directly(self) -> None:
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        env = {**self.env, "MCP_LAB_HEAVY_HELD": str(self.lock)}
        inner = self.start("inner", env=env)
        self.assertEqual(self.finish(inner), 0, self.err("inner"))
        self.assertEqual(self.lines(), ["start inner", "end inner"])
        self.assertEqual(self.tickets(), [])

    def test_different_lock_path_still_locks(self) -> None:
        fd = os.open(self.lock, os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        env = {**self.env, "MCP_LAB_HEAVY_HELD": str(self.tmp / "other.lock")}
        outer = self.start("outer", env=env)
        wait_for(lambda: self.queued("outer"), "outer to queue")
        self.assertFalse(self.started("outer"))
        fcntl.flock(fd, fcntl.LOCK_UN)
        self.assertEqual(self.finish(outer), 0, self.err("outer"))
        self.assertEqual(self.lines(), ["start outer", "end outer"])
        held = self.log.read_text().split("held=")[1].split()[0]
        self.assertEqual(os.path.realpath(held), os.path.realpath(self.lock))

    def test_timeout_kills_the_group_and_exits_124(self) -> None:
        sub_pid = self.tmp / "sub.pid"
        run = self.start("slow", "--timeout", "1", gate=self.gate("never"),
                         extra=[str(sub_pid)])
        self.assertEqual(self.finish(run), 124, self.err("slow"))
        self.assertTrue(sub_pid.exists())
        wait_for(lambda: gone(int(sub_pid.read_text())), "the group's other process to die")
        job_pid = int(self.log.read_text().split()[2])
        wait_for(lambda: gone(job_pid), "the command to die")
        self.assertNotIn("end slow", self.lines())
        self.assertIn("timeout", self.err("slow"))
        wait_for(self.lock_is_free, "the lock to be free")

    def test_sigterm_is_forwarded_to_the_command(self) -> None:
        run = self.start("term", gate=self.gate("never"))
        wait_for(lambda: self.started("term"), "the command to start")
        job_pid = int(self.log.read_text().split()[2])
        run.send_signal(signal.SIGTERM)
        self.assertEqual(self.finish(run), 128 + signal.SIGTERM)
        wait_for(lambda: gone(job_pid), "the command to die")

    def test_usage_errors_exit_2(self) -> None:
        for args in (["run", "--priority", "urgent", "--", "true"], ["run", "--timeout", "x",
                     "--", "true"], ["run", "--"], ["run"], ["bogus"], []):
            with self.subTest(args=args):
                done = subprocess.run([sys.executable, str(HEAVY), *args], env=self.env,
                                      capture_output=True, text=True, timeout=DEADLINE)
                self.assertEqual(done.returncode, 2)
                self.assertIn("Usage:", done.stderr)
        env = {**self.env, "MCP_LAB_HEAVY_PRIORITY": "urgent"}
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--", "true"], env=env,
                              capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 2)
        done = subprocess.run([sys.executable, str(HEAVY), "--help"], env=self.env,
                              capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 0)
        self.assertIn("Usage:", done.stdout)


@unittest.skipUnless(Path("/proc/self/environ").exists(), "reads /proc")
class HeavyStatusTest(HeavyCase):
    def status(self) -> str:
        done = subprocess.run([sys.executable, str(HEAVY), "status"], env=self.env,
                              capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_status_shows_holder_and_queue(self) -> None:
        self.assertIn("lock: free", self.status())
        release = self.gate("holder")
        holder = self.start("long batch", gate=release)
        wait_for(lambda: self.started("long"), "the holder to start")
        self.start("waiter low", "--priority", "low")
        wait_for(lambda: self.queued("waiter low"), "the low waiter to queue")
        self.start("waiter high", "--priority", "high")
        wait_for(lambda: self.queued("waiter high"), "the high waiter to queue")
        out = self.status()
        self.assertIn("lock: held", out)
        self.assertRegex(out, rf"holder: long batch, pid {holder.pid} alive")
        self.assertIn(str(self.job), out)
        queue = out[out.index("queue:"):]
        self.assertRegex(queue, r"1\. \[high\] waiter high, pid \d+")
        self.assertRegex(queue, r"2\. \[low\] waiter low, pid \d+")

    def test_status_flags_an_unlocked_mutation_run(self) -> None:
        tools = self.tmp / "tools"
        tools.mkdir()
        (tools / "mutate.py").write_text(FAKE_MUTATE)
        unlocked_pid, locked_pid = self.tmp / "unlocked.pid", self.tmp / "locked.pid"
        fakes = []
        for pid_file, held in ((unlocked_pid, None), (locked_pid, str(self.lock))):
            env = dict(self.env)
            if held:
                env["MCP_LAB_HEAVY_HELD"] = held
            fake = subprocess.Popen([sys.executable, str(tools / "mutate.py"), str(pid_file)],
                                    env=env, stdin=subprocess.PIPE)
            fakes.append(fake)
            self.addCleanup(fake.wait)
            self.addCleanup(fake.stdin.close)  # type: ignore[union-attr]
        wait_for(lambda: unlocked_pid.exists() and locked_pid.exists(), "the fakes to start")
        out = self.status()
        flagged = [x for x in out.splitlines() if "UNLOCKED" in x]
        self.assertTrue(any(f"pid {fakes[0].pid}:" in x for x in flagged), out)
        self.assertFalse(any(f"pid {fakes[1].pid}:" in x for x in flagged), out)


class LockPathTest(unittest.TestCase):
    def test_env_names_the_lock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.lock"
            self.assertEqual(heavy.lock_path({"MCP_LAB_HEAVY_LOCK": str(path)}, ROOT),
                             Path(os.path.realpath(path)))

    def test_default_lock_is_in_the_git_common_dir(self) -> None:
        common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--git-common-dir"],
                                capture_output=True, text=True, check=True).stdout.strip()
        expected = Path(os.path.realpath(ROOT / common)) / "mcp-lab-heavy.lock"
        self.assertEqual(heavy.lock_path({}, ROOT), expected)

    def test_outside_git_the_lock_is_in_the_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(os.path.realpath(tmp))
            self.assertEqual(heavy.lock_path({}, root), root / ".heavy.lock")


if __name__ == "__main__":
    unittest.main()
