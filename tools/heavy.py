"""Heavy-run lock: one heavy job at a time per clone, waiters served by priority, all visible.

Usage:
  python3 tools/heavy.py run [--priority high|normal|low] [--label TEXT] [--timeout SECONDS]
                             -- CMD ...
  python3 tools/heavy.py status
  python3 tools/heavy.py held

run: queues a ticket, waits until it is first among the live tickets (by priority, then by the
time it queued), takes the lock, and runs CMD. CMD inherits the locked file descriptor, as with
flock(1), so the lock lasts until CMD and everything it started that still holds the descriptor
have exited, even if heavy.py is killed; the kernel releases it on their death. A running holder
is never pre-empted: priority only orders the waiters, and a waiter that is stopped (Ctrl-Z) is
served after the running ones. CMD runs in its own session with MCP_LAB_HEAVY_HELD set to the
lock path (and MCP_LAB_HEAVY_LOCK to it, made absolute); a heavy.py that sees MCP_LAB_HEAVY_HELD
naming its own lock runs CMD at once, without queuing. SIGINT, SIGTERM, SIGHUP and SIGQUIT are
passed on to CMD's process group (so Ctrl-C or closing the terminal reaches CMD through
heavy.py); before CMD starts they end heavy.py (128+N). As CMD has a session of its own,
SIGKILL or SIGSTOP to heavy.py does not reach it: `status` names the command's pid.
--priority defaults to MCP_LAB_HEAVY_PRIORITY, else normal (use high for a short run that blocks
a merge). --label names the run in status lines (default: the command). --timeout counts from
CMD's start: SIGTERM to its process group, then SIGKILL after 5 seconds, and exit 124.

status: the holder, the queue in order, and (Linux) every running tools/mutate.py or
scripts/gate.sh whose environment lacks MCP_LAB_HEAVY_HELD, flagged UNLOCKED.

held: exits 0 if MCP_LAB_HEAVY_HELD names this clone's lock (the caller holds it), else 1.

Lock file: MCP_LAB_HEAVY_LOCK if set; else mcp-lab-heavy.lock in the git common directory (one
lock for every worktree of a clone); else .heavy.lock in the repo root. Beside it: `<lock>.queue/`
(one JSON ticket per waiter) and `<lock>.holder` (JSON: the current holder).

Exit codes: run exits with CMD's status (128+N if CMD died of signal N; 124 on timeout); status
exits 0; held exits 0 or 1; 2 usage or setup problem (bad option, no command, lock file cannot
be opened).
"""

from __future__ import annotations

import errno
import fcntl
import json
import os
import shlex
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from types import FrameType
from typing import Any

USAGE = __doc__ or ""
PRIORITIES = {"high": 0, "normal": 1, "low": 2}
POLL = 0.2
KILL_GRACE = 5.0
HELD = "MCP_LAB_HEAVY_HELD"
FORWARDED = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT)
NO_HOLDER = "none recorded; a process the last command left running may hold the lock"
WATCHED = ("tools/mutate.py", "scripts/gate.sh")
INTERPRETERS = ("python", "bash", "sh")
ROOT = Path(__file__).resolve().parent.parent


def usage_error(message: str) -> int:
    print(f"heavy: {message}", file=sys.stderr)
    print(USAGE, file=sys.stderr)
    return 2


def lock_path(env: Mapping[str, str], root: Path) -> Path:
    """The lock file: env MCP_LAB_HEAVY_LOCK, else the git common dir's, else the root's."""
    named = env.get("MCP_LAB_HEAVY_LOCK", "")
    if named:
        return Path(os.path.realpath(named))
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--git-common-dir"],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        done = None
    if done is not None and done.returncode == 0 and done.stdout.strip():
        return Path(os.path.realpath(root / done.stdout.strip())) / "mcp-lab-heavy.lock"
    return Path(os.path.realpath(root)) / ".heavy.lock"


def queue_dir(lock: Path) -> Path:
    return Path(f"{lock}.queue")


def holder_file(lock: Path) -> Path:
    return Path(f"{lock}.holder")


def start_time(pid: int) -> int | None:
    """The process's start time in clock ticks (Linux), to tell a reused pid from the original."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return None
    fields = stat.rsplit(")", 1)[1].split()
    return int(fields[19]) if len(fields) > 19 else None


def alive(pid: object, start: object = None) -> bool:
    """True if pid runs (not a zombie) and, when a start time was recorded, is that process."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return not Path("/proc/self/stat").exists()
    fields = stat.rsplit(")", 1)[1].split()
    if fields[0] == "Z":
        return False
    return not isinstance(start, int) or len(fields) <= 19 or int(fields[19]) == start


def stopped(pid: object) -> bool:
    """True if pid is stopped (state T or t in /proc/<pid>/stat), as a Ctrl-Z leaves it."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return False
    return stat.rsplit(")", 1)[1].split()[0] in ("T", "t")


def holds(lock: Path, env: Mapping[str, str]) -> bool:
    """True if env's MCP_LAB_HEAVY_HELD names `lock`: the caller already holds it."""
    held = env.get(HELD, "")
    return bool(held) and os.path.realpath(held) == str(lock)


def write_json(path: Path, data: dict[str, Any]) -> None:
    """Write atomically: readers see the old file or the new one, never a part."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data))
    os.replace(tmp, path)


def read_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def live_tickets(queue: Path) -> list[tuple[Path, dict[str, Any]]]:
    """The live tickets in serving order; a ticket whose process is gone is removed."""
    found: list[tuple[Path, dict[str, Any]]] = []
    try:
        names = sorted(queue.iterdir())
    except OSError:
        return []
    for path in names:
        if path.name.startswith(".") and path.suffix == ".tmp":
            writer = path.name.rsplit(".", 2)[-2]  # .<ticket>.<pid>.tmp, by write_json
            if writer.isdigit() and not alive(int(writer)):
                path.unlink(missing_ok=True)  # its writer was killed mid-write
            continue
        if path.name.startswith(".") or path.suffix != ".json":
            continue
        ticket = read_json(path)
        if ticket is None:
            continue
        if not alive(ticket.get("pid"), ticket.get("start")):
            path.unlink(missing_ok=True)
            continue
        found.append((path, ticket))

    def order(item: tuple[Path, dict[str, Any]]) -> tuple[bool, int, int, int]:
        t = item[1]
        rank = PRIORITIES.get(str(t.get("priority")), PRIORITIES["normal"])
        queued = t.get("queued_ns")
        pid = t.get("pid")
        return (stopped(pid), rank, queued if isinstance(queued, int) else 0,
                pid if isinstance(pid, int) else 0)

    return sorted(found, key=order)


def clock(epoch: object) -> str:
    return time.strftime("%H:%M:%S", time.localtime(epoch)) if isinstance(epoch, float) else "?"


def holder_line(lock: Path) -> str:
    holder = read_json(holder_file(lock))
    child, pid = (None, None) if holder is None else (holder.get("child"), holder.get("pid"))
    if holder is not None and alive(child, holder.get("child_start")):
        shown = child
    elif holder is not None and alive(pid, holder.get("start")):
        shown = pid
    else:
        return NO_HOLDER if lock_state(lock) == "held" else "none recorded"
    assert holder is not None
    return f"{holder.get('label')} pid {shown} since {clock(holder.get('since'))}"


def try_lock(fd: int) -> bool:
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as e:
        if e.errno in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
            return False
        raise
    return True


class Stop(Exception):
    """SIGINT or SIGTERM before CMD has started."""

    def __init__(self, signum: int) -> None:
        super().__init__(signum)
        self.signum = signum


class Signals:
    """Before CMD starts, the FORWARDED signals stop heavy.py; after, they go to CMD's group."""

    def __init__(self) -> None:
        self.group: int | None = None
        for signum in FORWARDED:
            signal.signal(signum, self.handle)

    def handle(self, signum: int, _frame: FrameType | None) -> None:
        if self.group is None:
            raise Stop(signum)
        signal_group(self.group, signum)


def signal_group(pgid: int, signum: int) -> None:
    try:
        os.killpg(pgid, signum)
    except (ProcessLookupError, PermissionError):
        pass


def wait_turn(lock: Path, fd: int, ticket: Path, info: dict[str, Any]) -> float:
    """Wait until the ticket is first and the lock is ours; the seconds it took."""
    began = time.monotonic()
    last: int | None = None
    while True:
        paths = [p for p, _ in live_tickets(ticket.parent)]
        if ticket not in paths:
            write_json(ticket, info)
            continue
        position = paths.index(ticket) + 1
        if last is None and position == 1 and try_lock(fd):
            return time.monotonic() - began
        if position != last:
            print(
                f"heavy: waiting, position {position} of {len(paths)}, "
                f"holder: {holder_line(lock)}",
                file=sys.stderr, flush=True,
            )
            tried, last = last is None, position
            if position == 1 and not tried and try_lock(fd):
                return time.monotonic() - began
        elif position == 1 and try_lock(fd):
            return time.monotonic() - began
        time.sleep(POLL)


def run_command(cmd: list[str], env: dict[str, str], timeout: float | None, fd: int | None,
                signals: Signals, on_start: Callable[[int], None] | None = None) -> int:
    """Run CMD in its own session (keeping fd open in it); its exit status, 124 on timeout."""
    try:
        proc = subprocess.Popen(cmd, env=env, start_new_session=True,
                                pass_fds=(fd,) if fd is not None else ())
    except OSError as e:
        print(f"heavy: cannot run {shlex.join(cmd)}: {e}", file=sys.stderr)
        return 127 if isinstance(e, FileNotFoundError) else 126
    signals.group = proc.pid
    if on_start is not None:
        on_start(proc.pid)
    try:
        code = proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f"heavy: timeout after {timeout:g}s; stopping the command's process group",
              file=sys.stderr, flush=True)
        signal_group(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=KILL_GRACE)
        except subprocess.TimeoutExpired:
            pass
        signal_group(proc.pid, signal.SIGKILL)
        proc.wait()
        return 124
    return 128 - code if code < 0 else code


def cmd_run(args: list[str]) -> int:
    priority = os.environ.get("MCP_LAB_HEAVY_PRIORITY", "") or "normal"
    label: str | None = None
    timeout: float | None = None
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            i += 1
            break
        if a in ("-h", "--help"):
            print(USAGE.strip())
            return 0
        if a in ("--priority", "--label", "--timeout"):
            if i + 1 >= len(args):
                return usage_error(f"{a} needs a value")
            value = args[i + 1]
            i += 2
            if a == "--priority":
                priority = value
            elif a == "--label":
                label = value
            else:
                try:
                    timeout = float(value)
                except ValueError:
                    return usage_error(f"bad --timeout: {value}")
                if not timeout > 0:
                    return usage_error(f"bad --timeout: {value}")
        elif a.startswith("-"):
            return usage_error(f"unexpected argument: {a}")
        else:
            break
    cmd = args[i:]
    if not cmd:
        return usage_error("missing command")
    if priority not in PRIORITIES:
        return usage_error(f"bad priority: {priority} (high, normal or low)")
    lock = lock_path(os.environ, ROOT)
    # Absolute, so a nested run in another folder finds the same lock.
    env = {**os.environ, HELD: str(lock), "MCP_LAB_HEAVY_LOCK": str(lock)}
    signals = Signals()
    try:
        if holds(lock, os.environ):
            return run_command(cmd, env, timeout, None, signals)
        return locked_run(lock, cmd, env, label or shlex.join(cmd), priority, timeout, signals)
    except Stop as e:
        return 128 + e.signum


def locked_run(lock: Path, cmd: list[str], env: dict[str, str], label: str, priority: str,
               timeout: float | None, signals: Signals) -> int:
    try:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o644)
        queue = queue_dir(lock)
        queue.mkdir(exist_ok=True)
    except OSError as e:
        print(f"heavy: cannot open the lock {lock}: {e}", file=sys.stderr)
        return 2
    me = os.getpid()
    queued_ns = time.time_ns()
    info: dict[str, Any] = {
        "pid": me, "start": start_time(me), "label": label, "cmd": cmd, "cwd": os.getcwd(),
        "priority": priority, "queued": queued_ns / 1e9, "queued_ns": queued_ns,
    }
    ticket = queue / f"{PRIORITIES[priority]}-{queued_ns:020d}-{me}.json"
    try:
        try:
            write_json(ticket, info)
            waited = wait_turn(lock, fd, ticket, info)
            holder = {**info, "since": time.time(), "child": None, "child_start": None}
            write_json(holder_file(lock), holder)
        finally:
            ticket.unlink(missing_ok=True)
        print(f"heavy: acquired after {waited:.0f}s", file=sys.stderr, flush=True)

        def started(pid: int) -> None:
            write_json(holder_file(lock), {**holder, "child": pid, "child_start": start_time(pid)})

        return run_command(cmd, env, timeout, fd, signals, started)
    finally:
        current = read_json(holder_file(lock))
        if current is not None and current.get("pid") == me:
            holder_file(lock).unlink(missing_ok=True)
        os.close(fd)


def lock_state(lock: Path) -> str:
    try:
        fd = os.open(lock, os.O_RDONLY)
    except OSError:
        return "free"
    try:
        if not try_lock_shared(fd):
            return "held"
        return "free"
    finally:
        os.close(fd)


def try_lock_shared(fd: int) -> bool:
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except OSError as e:
        if e.errno in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
            return False
        raise
    return True


def watched_script(argv: list[str]) -> str | None:
    """The tools/mutate.py or scripts/gate.sh this argv runs, if it runs one."""
    if not argv:
        return None
    rest = argv
    if os.path.basename(argv[0]).startswith(INTERPRETERS):
        rest = [a for a in argv[1:] if not a.startswith("-")][:1]
    else:
        rest = argv[:1]
    for a in rest:
        for name in WATCHED:
            if a == name or a.endswith("/" + name):
                return name
    return None


def unlocked_processes() -> list[str]:
    """Running mutate.py or gate.sh processes whose environment lacks MCP_LAB_HEAVY_HELD."""
    lines: list[str] = []
    proc = Path("/proc")
    if not proc.is_dir():
        return lines
    for entry in sorted(proc.iterdir(), key=lambda p: int(p.name) if p.name.isdigit() else 0):
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            argv = [a.decode(errors="replace")
                    for a in (entry / "cmdline").read_bytes().split(b"\0") if a]
        except OSError:
            continue
        script = watched_script(argv)
        if script is None:
            continue
        try:
            environ = (entry / "environ").read_bytes().split(b"\0")
        except OSError:
            lines.append(f"  unknown pid {entry.name}: {shlex.join(argv)} (environment unreadable)")
            continue
        if any(v.startswith(HELD.encode() + b"=") for v in environ):
            continue
        note = ""
        if script == "scripts/gate.sh" and "--after-preflight" not in argv:
            note = " (or in its G1-G3 preflight, which runs before it queues)"
        lines.append(f"  UNLOCKED pid {entry.name}: {shlex.join(argv)}{note}")
    return lines


def cmd_status() -> int:
    lock = lock_path(os.environ, ROOT)
    now = time.time()
    print(f"heavy: lock {lock}")
    print(f"lock: {lock_state(lock)}")
    holder = read_json(holder_file(lock))
    if holder is None:
        print(f"holder: {NO_HOLDER if lock_state(lock) == 'held' else 'none recorded'}")
    else:
        pid_state = "alive" if alive(holder.get("pid"), holder.get("start")) else "dead"
        line = f"holder: {holder.get('label')}, pid {holder.get('pid')} {pid_state}"
        child = holder.get("child")
        if child is not None:
            child_state = "alive" if alive(child, holder.get("child_start")) else "dead"
            line += f", command pid {child} {child_state}"
        since = holder.get("since")
        ago = f" ({now - since:.0f}s ago)" if isinstance(since, float) else ""
        print(f"{line}, since {clock(since)}{ago}")
        print(f"  cmd: {shlex.join(str(c) for c in holder.get('cmd', []))}")
        print(f"  cwd: {holder.get('cwd')}")
    tickets = live_tickets(queue_dir(lock))
    print(f"queue: {len(tickets)} waiting")
    for n, (_, t) in enumerate(tickets, 1):
        state = " (stopped)" if stopped(t.get("pid")) else ""
        print(f"  {n}. [{t.get('priority')}] {t.get('label')}, pid {t.get('pid')}{state}, "
              f"since {clock(t.get('queued'))}: {shlex.join(str(c) for c in t.get('cmd', []))}")
    unlocked = unlocked_processes()
    if unlocked:
        print("heavy runs outside the lock:")
        for line in unlocked:
            print(line)
    return 0


def main(argv: list[str]) -> int:
    args = argv[1:]
    if args[:1] in (["-h"], ["--help"]):
        print(USAGE.strip())
        return 0
    if not args:
        return usage_error("missing subcommand (run or status)")
    if args[0] == "run":
        return cmd_run(args[1:])
    if args[0] == "status" and len(args) == 1:
        return cmd_status()
    if args[0] == "held" and len(args) == 1:
        return 0 if holds(lock_path(os.environ, ROOT), os.environ) else 1
    return usage_error(f"unexpected argument: {' '.join(args)}")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
