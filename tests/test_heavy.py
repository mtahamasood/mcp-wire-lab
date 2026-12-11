"""tools/heavy.py: heavy runs take one lock per clone in priority order, and can be seen.

Every test uses its own temporary lock (MCP_LAB_HEAVY_LOCK) and removes MCP_LAB_HEAVY_HELD from
the child's environment: the suite may itself run inside a gate that holds the real lock.
Ordering is never decided by a sleep: a job waits on a gate file the test creates, and the test
waits (under a deadline) for a ticket, a log line or the lock itself.
"""

from __future__ import annotations

import fcntl
import functools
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
from typing import Any
from unittest import mock

from tools import heavy

ROOT = Path(__file__).resolve().parent.parent
HEAVY = ROOT / "tools" / "heavy.py"
DEADLINE = 30.0

# A job: appends "start <name> <pid>" to the log, waits for the gate file if one is given, then
# appends "end <name>". Another process in its group, if asked, writes its pid to a file. It
# exits if its gate's folder is gone (the test's temporary folder was removed).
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
    if not Path(gate).parent.exists():
        sys.exit(0)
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
        """Open every gate, let each run end, and make sure no job outlives the test (D6)."""
        for g in self.gates:
            g.touch()
        for p in self.procs:
            try:
                p.wait(timeout=DEADLINE)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        left = []
        for pid in self.job_pids():
            try:
                wait_for(functools.partial(gone, pid), f"job {pid} to end", deadline=10)
            except AssertionError:
                left.append(pid)
                if str(self.job) in Path(f"/proc/{pid}/cmdline").read_text(errors="replace"):
                    os.kill(pid, signal.SIGKILL)
        self.assertEqual(left, [], "jobs outlived the test")

    def job_pids(self) -> list[int]:
        """The pids of the `start <name> <pid>` lines of the log."""
        found = []
        for line in self.log.read_text().splitlines():
            words = line.split()
            pid = next((w for w in words[2:] if w.isdigit()), None)
            if words[:1] == ["start"] and pid is not None:
                found.append(int(pid))
        return found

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
        self.assertFalse(Path(f"{self.lock}.holder").exists(), "the holder record was left")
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
        wait_for(lambda: "position 3 of 3" in self.err("third"), "third to print its position")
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
        partial = self.queue / f".{stale.name}.{dead.pid}.tmp"  # a writer killed mid-write
        partial.write_text("{")
        run = self.start("alive")
        self.assertEqual(self.finish(run), 0, self.err("alive"))
        self.assertEqual(self.lines(), ["start alive", "end alive"])
        self.assertFalse(stale.exists(), "the dead pid's ticket was not removed")
        self.assertFalse(partial.exists(), "a dead writer's partial ticket was not removed")

    def stale_ticket(self, pid: int, start: object) -> Path:
        """A high-priority ticket, first in the queue, for `pid` with the start time `start`."""
        self.queue.mkdir(exist_ok=True)
        path = self.queue / f"0-{1:020d}-{pid}.json"
        path.write_text(json.dumps({"pid": pid, "label": "stale", "cmd": ["x"], "cwd": "/",
                                    "priority": "high", "queued": 1.0, "queued_ns": 1,
                                    "start": start}))
        return path

    def test_tickets_of_a_reused_pid_or_a_zombie_are_pruned(self) -> None:
        # C216: a ticket whose pid now names another process (this test's, with another start
        # time) or a zombie (a child not yet reaped) does not hold the queue.
        zombie = subprocess.Popen([sys.executable, "-c", "pass"])
        self.addCleanup(zombie.wait)
        wait_for(lambda: gone(zombie.pid), "the child to become a zombie")
        cases = {"reused": (os.getpid(), (heavy.start_time(os.getpid()) or 0) + 1),
                 "zombie": (zombie.pid, heavy.start_time(zombie.pid))}
        for name, (pid, start) in cases.items():
            with self.subTest(name):
                stale = self.stale_ticket(pid, start)
                run = self.start(name)
                self.assertEqual(self.finish(run), 0, self.err(name))
                self.assertIn(f"start {name}", self.lines())
                self.assertFalse(stale.exists(), "the stale ticket was not removed")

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
        run = self.start("slow", "--timeout", "3", gate=self.gate("never"),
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

    def test_timeout_kills_a_command_that_ignores_sigterm(self) -> None:
        # C218: SIGKILL follows SIGTERM after the grace, so --timeout bounds a command that
        # ignores SIGTERM.
        job = self.tmp / "stubborn.py"
        job.write_text("import os, signal, sys, time\n"
                       "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                       "open(sys.argv[1], 'w').write(str(os.getpid()))\n"
                       "time.sleep(600)\n")
        pid_file = self.tmp / "stubborn.pid"
        began = time.monotonic()
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--timeout", "2", "--",
                               sys.executable, str(job), str(pid_file)], env=self.env,
                              capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 124, done.stderr)
        self.assertLess(time.monotonic() - began, 2 + heavy.KILL_GRACE + 10)
        self.assertTrue(gone(int(pid_file.read_text())), "the command outlived the timeout")

    def test_timeout_gives_the_command_its_grace_before_sigkill(self) -> None:
        # C218: SIGTERM first; a command that cleans up within the grace gets to finish.
        job = self.tmp / "tidy.py"
        job.write_text("import signal, sys, time\n"
                       "def stop(signum, frame):\n"
                       "    time.sleep(1)\n"
                       "    open(sys.argv[1], 'w').write('clean')\n"
                       "    sys.exit(0)\n"
                       "signal.signal(signal.SIGTERM, stop)\n"
                       "time.sleep(600)\n")
        done_file = self.tmp / "tidy.done"
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--timeout", "2", "--",
                               sys.executable, str(job), str(done_file)], env=self.env,
                              capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 124, done.stderr)
        self.assertTrue(done_file.exists(), "SIGKILL came before the grace")

    def test_a_signal_while_queued_stops_the_waiter(self) -> None:
        # C218: SIGTERM or SIGHUP to a waiter ends it with 128+N; its ticket goes and its
        # command never starts.
        release = self.gate("holder")
        holder = self.start("holder", gate=release)
        wait_for(lambda: self.started("holder"), "the holder to start")
        for signum in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=signum.name):
                name = f"queued-{signum.name}"
                waiter = self.start(name)
                wait_for(functools.partial(self.queued, name), f"{name} to queue")
                waiter.send_signal(signum)
                self.assertEqual(self.finish(waiter), 128 + signum)
                self.assertFalse(self.queued(name), "the ticket was left")
                self.assertFalse(self.started(name))
        release.touch()
        self.assertEqual(self.finish(holder), 0)

    def test_sighup_is_forwarded_to_the_command(self) -> None:
        # C218: closing the terminal (SIGHUP to heavy.py) reaches the command in its session.
        run = self.start("hup", gate=self.gate("never"))
        wait_for(lambda: self.started("hup"), "the command to start")
        job_pid = self.job_pids()[0]
        run.send_signal(signal.SIGHUP)
        self.assertEqual(self.finish(run), 128 + signal.SIGHUP)
        wait_for(lambda: gone(job_pid), "the command to die")

    def test_a_relative_lock_path_is_the_same_lock_for_a_nested_run(self) -> None:
        # C217: MCP_LAB_HEAVY_LOCK is passed on as an absolute path, so a nested run in another
        # folder sees the lock its caller holds.
        (self.tmp / "sub").mkdir()
        nested = f"cd sub && {sys.executable} {HEAVY} run -- true"
        env = {**self.env, "MCP_LAB_HEAVY_LOCK": "rel.lock"}
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--", "bash", "-c", nested],
                              cwd=self.tmp, env=env, capture_output=True, text=True,
                              timeout=DEADLINE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr.count("heavy: acquired"), 1, done.stderr)
        self.assertFalse((self.tmp / "sub" / "rel.lock").exists(), "the nested run took a lock")

    def test_a_stopped_waiter_at_the_head_does_not_block_the_queue(self) -> None:
        # C216: a waiter that was stopped (Ctrl-Z) is served after the running ones.
        release = self.gate("holder")
        holder = self.start("holder", gate=release)
        wait_for(lambda: self.started("holder"), "the holder to start")
        stopped = self.start("stopped", "--priority", "high")
        wait_for(lambda: self.queued("stopped"), "stopped to queue")
        stopped.send_signal(signal.SIGSTOP)
        self.addCleanup(stopped.send_signal, signal.SIGCONT)
        after = self.start("after")
        wait_for(lambda: self.queued("after"), "after to queue")
        release.touch()
        self.assertEqual(self.finish(holder), 0)
        self.assertEqual(self.finish(after), 0, self.err("after"))
        self.assertNotIn("start stopped", self.lines())
        stopped.send_signal(signal.SIGCONT)
        self.assertEqual(self.finish(stopped), 0, self.err("stopped"))
        self.assertEqual([x for x in self.lines() if x.startswith("start")],
                         ["start holder", "start after", "start stopped"])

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
        low = self.start("waiter low", "--priority", "low")
        wait_for(lambda: self.queued("waiter low"), "the low waiter to queue")
        high = self.start("waiter high", "--priority", "high")
        wait_for(lambda: self.queued("waiter high"), "the high waiter to queue")
        out = self.status()
        self.assertIn("lock: held", out)
        self.assertRegex(out, rf"holder: long batch, pid {holder.pid} alive")
        self.assertIn(str(self.job), out)
        queue = out[out.index("queue:"):]
        self.assertRegex(queue, r"1\. \[high\] waiter high, pid \d+")
        self.assertRegex(queue, r"2\. \[low\] waiter low, pid \d+")
        release.touch()
        for p in (holder, high, low):
            self.assertEqual(self.finish(p), 0)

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


    def test_status_says_when_the_lock_is_held_with_no_holder_recorded(self) -> None:
        # C219, P8-OPS-5: a background child of an ended command keeps the lock (as with
        # flock(1)); status and waiters say so instead of only "none recorded".
        child_pid = self.tmp / "child.pid"
        script = f"sleep 60 >/dev/null 2>&1 & echo $! > {child_pid}"
        done = subprocess.run([sys.executable, str(HEAVY), "run", "--", "bash", "-c", script],
                              env=self.env, capture_output=True, text=True, timeout=DEADLINE)
        self.assertEqual(done.returncode, 0, done.stderr)
        pid = int(child_pid.read_text())

        def stop_child() -> None:
            if not gone(pid):
                os.kill(pid, signal.SIGKILL)

        self.addCleanup(stop_child)
        out = self.status()
        self.assertIn("lock: held", out)
        self.assertIn("holder: none recorded; a process the last command left running may hold"
                      " the lock", out)


class WaitTurnTest(unittest.TestCase):
    """`wait_turn` in this process: only the head of the queue tries the lock (no barging)."""

    def test_a_waiter_behind_the_head_never_tries_the_lock(self) -> None:
        # C216: a waiter at position 2 never takes a free lock while the head lives, however
        # its polls line up with the head's.
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "heavy.lock"
            queue = heavy.queue_dir(lock)
            queue.mkdir()
            me = os.getpid()
            head: dict[str, Any] = {"pid": me, "start": heavy.start_time(me), "label": "head",
                                    "priority": "high", "queued_ns": 1}
            heavy.write_json(queue / f"0-{1:020d}-{me}.json", head)
            mine = {**head, "label": "mine", "priority": "normal", "queued_ns": 2}
            ticket = queue / f"1-{2:020d}-{me}.json"
            heavy.write_json(ticket, mine)
            polls = iter(range(5))

            def sleep(_seconds: float) -> None:
                if next(polls, None) is None:
                    raise TimeoutError("still waiting, as it should")

            with (mock.patch.object(heavy, "try_lock", return_value=True) as tried,
                  mock.patch.object(time, "sleep", sleep),
                  mock.patch.object(sys, "stderr")):
                with self.assertRaises(TimeoutError):
                    heavy.wait_turn(lock, -1, ticket, mine)
            tried.assert_not_called()


class LockPathTest(unittest.TestCase):
    def test_env_names_the_lock(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.lock"
            self.assertEqual(heavy.lock_path({"MCP_LAB_HEAVY_LOCK": str(path)}, ROOT),
                             Path(os.path.realpath(path)))

    def test_two_worktrees_of_one_clone_share_the_lock(self) -> None:
        # C215: the default lock is per clone, so every worktree of it gets the same file.
        with tempfile.TemporaryDirectory() as tmp:
            main, other = Path(tmp) / "main", Path(tmp) / "other"
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-C",
                   str(main)]
            subprocess.run(["git", "init", "-q", str(main)], check=True)
            subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
            subprocess.run([*git, "worktree", "add", "-q", "--detach", str(other)], check=True)
            self.assertEqual(heavy.lock_path({}, main), heavy.lock_path({}, other))
            self.assertNotEqual(heavy.lock_path({}, other).parent, Path(os.path.realpath(other)))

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
