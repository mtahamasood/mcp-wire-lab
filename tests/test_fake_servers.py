"""Phase 8, P8-FL-5 follow-up: a test fake does not outlive the process that started it."""

from __future__ import annotations

import os
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "tests/fake_servers/http_upstream.py"
WAIT = 10.0  # seconds a fake may take to notice that its parent is gone

# A stand-in for the tap: starts the fake with nothing on its stdin, as the tap does for an
# upstream under --http, prints its number, and waits to be killed. With a second argument it
# also names itself to the fake in FAKE_PARENT_PID and starts the fake through a startup that
# takes 1 s (a loaded machine, made certain).
PARENT = (
    "import os, subprocess, sys, time\n"
    "argv = [sys.executable, sys.argv[1], os.devnull]\n"
    "env = dict(os.environ)\n"
    "if len(sys.argv) > 2:\n"
    "    env['FAKE_PARENT_PID'] = str(os.getpid())\n"
    "    env['PYTHONPATH'] = sys.argv[2]\n"
    "child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, env=env)\n"
    "print(child.pid, flush=True)\n"
    "time.sleep(600)\n"
)
SLOW_START = "import time\ntime.sleep(1.0)\n"  # sitecustomize.py: runs before the fake's own code
LISTENING = "fake upstream listening on"
START = 10.0  # seconds the fake may take to start listening


def alive(pid: int) -> bool:
    """True while `pid` runs (a zombie waiting to be reaped is not running)."""
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8") as stat:
            return stat.read().rpartition(")")[2].split()[0] != "Z"
    except OSError:
        return False


class OrphanTest(unittest.TestCase):
    def start(self, tmp: str, *extra: str) -> tuple[subprocess.Popen[str], int]:
        """Start the stand-in; return it and the fake's number (killed at the end if still up)."""
        env = {**os.environ, "PORT": str(Path(tmp) / "upstream.sock")}
        parent = subprocess.Popen(
            [sys.executable, "-c", PARENT, str(UPSTREAM), *extra], stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=env, text=True)
        assert parent.stdout is not None and parent.stderr is not None
        self.addCleanup(parent.stdout.close)
        self.addCleanup(parent.stderr.close)
        self.addCleanup(parent.wait)
        self.addCleanup(parent.kill)
        child = int(parent.stdout.readline())
        self.addCleanup(lambda: os.kill(child, signal.SIGKILL) if alive(child) else None)
        return parent, child

    def wait_exit(self, child: int) -> None:
        deadline = time.monotonic() + WAIT
        while alive(child) and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertFalse(alive(child), f"the fake outlived its killed parent by {WAIT:g} s")

    def test_http_upstream_exits_when_its_parent_is_killed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent, child = self.start(tmp)
            stderr = parent.stderr
            assert stderr is not None
            seen = b""  # the fake prints this once it is up and has noted its parent
            deadline = time.monotonic() + START
            while LISTENING.encode() not in seen:
                ready, _, _ = select.select([stderr], [], [], max(0.0, deadline - time.monotonic()))
                if not ready:
                    self.fail(f"the fake did not print {LISTENING!r} within {START:g} s")
                chunk = os.read(stderr.fileno(), 4096)
                if not chunk:
                    self.fail(f"the fake ended without printing {LISTENING!r}")
                seen += chunk
            self.assertTrue(alive(child), "the fake should run while its parent does")
            parent.kill()
            parent.wait()
            self.wait_exit(child)

    def test_http_upstream_exits_when_its_parent_dies_while_it_starts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as slow:
            (Path(slow) / "sitecustomize.py").write_text(SLOW_START, encoding="utf-8")
            parent, child = self.start(tmp, slow)
            self.assertTrue(alive(child), "the fake should be starting")
            parent.kill()  # right after the fake's number came: it has not run its own code yet
            parent.wait()
            self.wait_exit(child)


if __name__ == "__main__":
    unittest.main()
