"""G9: every lesson has the L1 sections, and its runnable blocks run and print what they say.

A runnable block is a ```console block preceded by `<!-- run -->`; an expected block is a
```text block preceded by `<!-- expect -->` right after it (tech-stack.md, conventions).

Usage: python3 tools/check_lessons.py [--min-lessons N] [repo-root]
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import IO

SECTIONS = (
    "Goal",
    "Predict",
    "Run",
    "Read the trace",
    "Read the source",
    "Experiments",
    "Check yourself",
)
BLOCK = re.compile(
    r"<!-- run -->[ \t]*\n```console\n(?P<cmd>.*?)\n```"
    r"(?:[ \t]*\n+<!-- expect -->[ \t]*\n```text\n(?P<expect>.*?)\n```)?",
    re.DOTALL,
)
TIMEOUT_S = 120


def _normalize(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().split("\n"))


def _script(block: str) -> str:
    lines = block.split("\n")
    return "\n".join(line[2:] if line.startswith("$ ") else line for line in lines)


OPEN_FENCE = re.compile(r"^(`{3,}|~{3,})")


def _strip_fences(text: str) -> str:
    """Drop fenced code (CommonMark): three or more backticks or tildes open a fence; only a
    line of the same character, at least as long, with nothing after it but spaces or tabs,
    closes it. A fence never closed runs to the end of the text."""
    kept: list[str] = []
    fence: str | None = None
    for line in text.split("\n"):
        if fence is None:
            m = OPEN_FENCE.match(line)
            if m:
                fence = m.group(1)
            else:
                kept.append(line)
        else:
            body = line.rstrip(" \t")
            if len(body) >= len(fence) and body == fence[0] * len(body):
                fence = None
    return "\n".join(kept)


def check_sections(label: str, text: str) -> list[str]:
    """The seven L1 headings must exist, outside code fences, in this order."""
    prose = _strip_fences(text)
    headings = [h.strip().lower() for h in re.findall(r"^##\s+(.+)$", prose, re.MULTILINE)]
    errors: list[str] = []
    positions: list[int] = []
    for s in SECTIONS:
        at = next((i for i, h in enumerate(headings) if h.startswith(s.lower())), None)
        if at is None:
            errors.append(f"{label}: missing section '{s}'")
        else:
            positions.append(at)
    if positions != sorted(positions):
        errors.append(f"{label}: sections are out of order (expected {' -> '.join(SECTIONS)})")
    return errors


def _capture() -> IO[str]:
    return tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace")


def _session_members(sid: int) -> list[int]:
    """Pids of the live processes of session `sid` (Linux, read from /proc; else none)."""
    found = []
    for stat in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = stat.read_bytes().rsplit(b")", 1)[1].split()
        except OSError:
            continue  # gone
        if fields[0] != b"Z" and int(fields[3]) == sid:
            found.append(int(stat.parent.name))
    return found


def _kill_session(sid: int) -> None:
    """SIGKILL all of session `sid`, until none is left (a dying one may fork)."""
    for _ in range(10):
        members = _session_members(sid)
        if not members:
            return
        for pid in members:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        time.sleep(0.02)


def run_block(script: str, root: Path) -> tuple[int | None, str]:
    """Run one block with `bash -eo pipefail` in its own session, and kill every process of that
    session when the block ends, however it ends: its process group, and (Linux) any in a group
    of its own, such as the server under `tap --http`. A block that starts a tap or a server with
    `&` and fails (or times out) before its `kill` leaves nothing running, unless that process
    started a session of its own (off Linux, a group of its own); a background child holding the
    block's output open cannot keep the check waiting. Returns the exit code (None for a
    timeout) and what the block printed, stdout then stderr."""
    with _capture() as out, _capture() as err:
        proc = subprocess.Popen(
            ["bash", "-eo", "pipefail", "-c", script],
            cwd=root,
            stdout=out,
            stderr=err,
            start_new_session=True,
        )
        try:
            code: int | None = proc.wait(timeout=TIMEOUT_S)
        except subprocess.TimeoutExpired:
            code = None
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)  # the group id is the pid: new session
            except ProcessLookupError:
                pass  # nothing of the group is left
            _kill_session(proc.pid)  # the session id is the pid too
            proc.wait()
        out.seek(0)
        err.seek(0)
        return code, out.read() + err.read()


def check_blocks(root: Path, label: str, text: str) -> list[str]:
    errors: list[str] = []
    for n, m in enumerate(BLOCK.finditer(text), start=1):
        script = _script(m.group("cmd"))
        where = f"{label}: runnable block {n}"
        code, printed = run_block(script, root)
        if code is None:
            errors.append(f"{where}: timed out after {TIMEOUT_S}s")
            continue
        if code != 0:
            errors.append(f"{where}: exited {code}: {script.splitlines()[0]}")
            continue
        expect = m.group("expect")
        if expect is not None and _normalize(expect) not in _normalize(printed):
            errors.append(f"{where}: expected output not found: {_normalize(expect)[:60]!r}")
    return errors


def check(root: Path, min_lessons: int) -> tuple[int, list[str]]:
    lessons = sorted((root / "docs" / "lessons").glob("*.md"))
    if len(lessons) < min_lessons:
        return len(lessons), [f"found {len(lessons)} lessons in docs/lessons, need {min_lessons}"]
    errors: list[str] = []
    for lesson in lessons:
        text = lesson.read_text(encoding="utf-8")
        label = str(lesson.relative_to(root))
        errors += check_sections(label, text)
        errors += check_blocks(root, label, text)
    return len(lessons), errors


def main(argv: list[str]) -> int:
    args = argv[1:]
    min_lessons = 1
    if args[:1] == ["--min-lessons"]:
        min_lessons = int(args[1])
        args = args[2:]
    root = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    count, errors = check(root, min_lessons)
    for e in errors:
        print(f"lessons: {e}", file=sys.stderr)
    if errors:
        return 1
    print(f"lessons: ok ({count} checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
