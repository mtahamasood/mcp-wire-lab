"""Mutation runner: apply one exact text replacement at a time in a temp copy, run a test command.

Usage:
  python3 tools/mutate.py [--root DIR] [--only ID[,ID]] [--timeout SECONDS] [--check] <spec.json>

The spec is JSON:
  {"links": ["vendor", "clients/sdk/node_modules"],      optional: paths symlinked, not copied
   "mutants": [{"id": "C9-1", "file": "tap/show.py",      repo-relative target
                "old": "exact text", "new": "replacement",
                "command": "python3 -m unittest tests.test_show",
                "timeout": 120, "note": "why",
                "equivalent": "reason it cannot change behaviour"}]}
                                                          timeout, note, equivalent: optional;
                                                          a timeout is a positive number of seconds

Setup checks come first, before anything is copied or run: the arguments, the spec, the --only
ids, DIR is a folder, `runs/` in DIR is empty, every linked path exists, and each mutant's `old`
occurs exactly once in its `file` in DIR (a file under a linked path is refused: the copy would
edit the real file through the link). Every mutant that fails the last check is named. --check
makes these checks only and exits 0 or 2: no lock, no copy, no command.

A run then takes the heavy-run lock (tools/heavy.py, the lock every heavy run of the clone
shares): unless MCP_LAB_HEAVY_HELD names that lock (the caller holds it), the tool runs itself
again under `tools/heavy.py run --label "mutate <spec.json>"`, which waits its turn; the second
run makes the setup checks again holding the lock, so leftovers that appeared in `runs/` while it
waited stop it. Its commands inherit MCP_LAB_HEAVY_HELD, so a heavy run they start does not
queue behind this one. The second run is started with this interpreter and no interpreter flags.
SIGTERM, SIGHUP (and SIGINT) end a run through its cleanup: the running command and everything
it started are killed and the copy is removed before the tool exits (128+N), so the lock is not
free while they run.

The tree (git-tracked and untracked-but-not-ignored files; every file if DIR is not a git
repo) is copied once into a temp dir, and the real tree is never touched. Each distinct command
runs once unmutated first; a red baseline stops the run. For each mutant, `old` must occur
exactly once in `file` (else it is an error, not a kill). The command runs with
PYTHONDONTWRITEBYTECODE=1 and a clean `runs/`, so one mutant's recordings cannot satisfy another.
Afterwards the file is restored and compared byte for byte with the original. When a command
ends, or times out, everything it started is killed: its process group, and on Linux every
process that carries the run's environment tag or is in the command's session (a child in a group
of its own, even one that cleared its environment, as `env -i` does). Elsewhere only the process
group is killed. A child that left the session as well (setsid) and cleared the tag escapes.

A mutant with a non-empty `equivalent` reason is one the report has signed as unable to change
behaviour. It still runs; if it survives its verdict is `equivalent` (with the reason) and it does
not fail the run; if a test does kill it, it is reported `killed` and the note says so.

Result: killed (command failed; the exit code and failing tests, as `FAIL:`/`ERROR:` lines of the
output, are in the note), killed (timeout) (a timeout is reported this way, not as a plain kill),
survived (command passed), equivalent (marked, and survived), error.
Prints a Markdown table, then
`mutants: N killed: K survived: S errors: E equivalent: Q`.
Exit codes: 0 every mutant killed or equivalent, 1 a survivor not marked equivalent or an error,
2 usage or setup problem (a failed setup check, leftovers in `runs/` before a command, a file not
restored byte for byte, red baseline). Exit 2 stops the run.

The table is printed only when the run completes. As each mutant finishes, its table row is also
written to stderr, flushed, as `mutate: row: | id | target | result | seconds | note |`, so a run
that is stopped or killed (SIGKILL too) keeps the verdicts it reached: send stderr to a file
(`2> FILE`; `grep '^mutate: row: ' FILE`). A mutant whose file was not restored stops the run and
has no row.
"""

from __future__ import annotations

import filecmp
import json
import math
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

DEFAULT_TIMEOUT = 300.0
ROOT = Path(__file__).resolve().parent.parent
TAG_VAR = "MUTATE_RUN_TAG"
USAGE = __doc__ or ""


class SetupError(Exception):
    pass


def usage_error(message: str) -> int:
    print(f"mutate: {message}", file=sys.stderr)
    print(USAGE, file=sys.stderr)
    return 2


def load_spec(path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        raise SetupError(f"cannot read spec {path}: {e}") from e
    if not isinstance(data, dict) or not isinstance(data.get("mutants"), list):
        raise SetupError('spec must be an object with a "mutants" list')
    links = data.get("links", [])
    if not isinstance(links, list) or not all(isinstance(x, str) for x in links):
        raise SetupError('"links" must be a list of repo-relative paths')
    seen: set[str] = set()
    for m in data["mutants"]:
        if not isinstance(m, dict):
            raise SetupError("every mutant must be an object")
        for key in ("id", "file", "old", "new", "command"):
            if not isinstance(m.get(key), str) or (key != "new" and not m[key]):
                raise SetupError(f"mutant {m.get('id', '?')!r}: missing or bad {key!r}")
        if m["id"] in seen:
            raise SetupError(f"duplicate mutant id {m['id']!r}")
        if "timeout" in m:
            t = m["timeout"]
            if isinstance(t, bool) or not isinstance(t, int | float) or not 0 < t < math.inf:
                raise SetupError(f"mutant {m['id']!r}: 'timeout' must be a positive number")
        eq = m.get("equivalent")
        if "equivalent" in m and (not isinstance(eq, str) or not eq.strip()):
            raise SetupError(f"mutant {m['id']!r}: 'equivalent' needs a non-empty reason")
        seen.add(m["id"])
    return links, data["mutants"]


def leftovers(runs: Path) -> list[str]:
    return sorted(p.name for p in runs.iterdir()) if runs.is_dir() else []


def tree_files(root: Path) -> list[str]:
    """Repo-relative files to copy: git's view when root is a repo, else a plain walk."""
    done = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
    )
    if done.returncode == 0 and (root / ".git").exists():
        names = [n for n in done.stdout.decode().split("\0") if n]
    else:
        names = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "runs")]
            rel = Path(dirpath).relative_to(root)
            names += [str(rel / f) for f in filenames]
    return sorted(set(names))


def make_copy(root: Path, dest: Path, links: list[str]) -> None:
    linked = [Path(x).as_posix().strip("/") for x in links]
    for name in tree_files(root):
        if any(name == x or name.startswith(x + "/") for x in linked):
            continue
        src = root / name
        if not src.is_file() or src.is_symlink() and not src.exists():
            continue
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    for x in linked:
        src = root / x  # check_setup has made sure it exists
        (dest / x).parent.mkdir(parents=True, exist_ok=True)
        (dest / x).symlink_to(src.resolve())


def text_problems(root: Path, links: list[str], mutants: list[dict[str, Any]]) -> list[str]:
    """One line per mutant whose `old` is not exactly once in its file in the real tree."""
    linked = {Path(x).as_posix().strip("/") for x in links}
    problems = []
    for m in mutants:
        path = root / m["file"]
        names = {Path(m["file"]).as_posix(), *(p.as_posix() for p in Path(m["file"]).parents)}
        if names & linked:
            problems.append(f"{m['id']}: {m['file']} is under a linked path, not copied")
        elif not path.is_file():
            problems.append(f"{m['id']}: no such file: {m['file']}")
        elif (found := path.read_bytes().count(m["old"].encode())) != 1:
            problems.append(f"{m['id']}: old text occurs {found} times in {m['file']}")
    return problems


def check_setup(
    root: Path, spec_path: Path, only: set[str] | None
) -> tuple[list[str], list[dict[str, Any]]]:
    """Every check that needs no copy and no command (SetupError); the links and mutants."""
    links, mutants = load_spec(spec_path)
    if only is not None:
        unknown = only - {m["id"] for m in mutants}
        if unknown:
            raise SetupError(f"--only names unknown ids: {', '.join(sorted(unknown))}")
        mutants = [m for m in mutants if m["id"] in only]
    if not root.is_dir():
        raise SetupError(f"not a directory: {root}")
    found = leftovers(root / "runs")
    if found:
        raise SetupError(
            f"runs/ in {root} has leftovers ({', '.join(found[:3])}); "
            "they can make a mutant look killed. Remove them and start again."
        )
    for x in links:
        src = root / x
        if not src.exists():
            raise SetupError(f"link path does not exist: {x}")
    problems = text_problems(root, links, mutants)
    if problems:
        raise SetupError(
            "each mutant's old text must occur exactly once in its file:\n  "
            + "\n  ".join(problems)
        )
    return links, mutants


def lock_is_held() -> bool:
    """True if MCP_LAB_HEAVY_HELD names this clone's heavy lock (the caller holds it)."""
    if not (ROOT / "tools" / "heavy.py").is_file():
        raise SetupError(f"a run needs {ROOT / 'tools' / 'heavy.py'} (the heavy-run lock)")
    sys.path.insert(0, str(ROOT))  # run as a script: find `tools`
    from tools.heavy import HELD, lock_path

    held = os.environ.get(HELD, "")
    return bool(held) and os.path.realpath(held) == str(lock_path(os.environ, ROOT))


def run_under_lock(argv: list[str], spec_path: str) -> int:
    """Run this tool again, with the same arguments, under tools/heavy.py (which queues for the
    lock); returns only if that cannot start."""
    heavy = ROOT / "tools" / "heavy.py"
    command = [sys.executable, str(heavy), "run", "--label", f"mutate {spec_path}", "--",
               sys.executable, str(Path(__file__).resolve()), *argv[1:]]
    print("mutate: setup checks passed; queuing for the heavy lock", file=sys.stderr, flush=True)
    sys.stdout.flush()
    try:
        os.execv(sys.executable, command)
    except OSError as e:
        print(f"mutate: cannot run {heavy}: {e}", file=sys.stderr)
    return 2


def fresh_runs(copy: Path) -> None:
    shutil.rmtree(copy / "runs", ignore_errors=True)
    (copy / "runs").mkdir()
    found = leftovers(copy / "runs")
    if found:
        raise SetupError(f"runs/ in the copy still has entries ({', '.join(found[:3])})")


def failing_tests(output: str) -> list[str]:
    return [ln.strip() for ln in output.splitlines() if ln.startswith(("FAIL:", "ERROR:"))]


def session_of(pid: str) -> int | None:
    """The session id of a process, from the sixth field of /proc/<pid>/stat (None if gone)."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            fields = f.read().rsplit(b")", 1)[1].split()
    except OSError:
        return None
    return int(fields[3])


def tagged_pids(tag: str, session: int) -> list[int]:
    """Pids of the live processes started under `tag` or in `session` (Linux, else none).

    The tag is in the environment the command was given, which every descendant inherits, so
    this finds a child that is in a group of its own, or whose parent has gone. A child that
    cleared its environment (`env -i`) has lost the tag, but stays in the command's session
    (the command is its leader) unless it started a session of its own. The variable holds the
    tags of every run it is nested in, colon-separated (this tool run by a mutated test suite of
    another run), so an outer run finds what an inner one started too.
    """
    prefix = f"{TAG_VAR}=".encode()
    wanted = tag.encode()
    try:
        names = os.listdir("/proc")
    except OSError:
        return []
    found = []
    for name in names:
        if not name.isdigit() or int(name) == os.getpid():
            continue
        if session_of(name) == session:
            found.append(int(name))
            continue
        try:
            with open(f"/proc/{name}/environ", "rb") as f:
                entries = f.read().split(b"\0")
        except OSError:
            continue  # gone, or not ours to read
        for entry in entries:
            if entry.startswith(prefix) and wanted in entry[len(prefix) :].split(b":"):
                found.append(int(name))
                break
    return found


def kill_tagged(tag: str, session: int) -> None:
    """SIGKILL all under `tag` or in `session`, until none is left (a dying one may fork)."""
    for _ in range(10):
        pids = tagged_pids(tag, session)
        if not pids:
            return
        for pid in pids:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        time.sleep(0.02)


def run_command(command: str, cwd: Path, timeout: float) -> tuple[int | None, float, list[str]]:
    """Exit code (None on timeout), seconds, failing tests.

    Nothing the command started outlives it: on a timeout, and when it has ended, the process
    group dies by one signal, and so does every process under the command's tag or in its session
    (a child in a group of its own, like the tap's upstream, is not in the group). The output
    goes to a file, not a pipe, so a child that holds it open does not keep the tool waiting
    after the command has ended.
    """
    tag = uuid.uuid4().hex
    outer = os.environ.get(TAG_VAR)
    env = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        TAG_VAR: f"{outer}:{tag}" if outer else tag,
    }
    start = time.monotonic()
    with tempfile.TemporaryFile() as sink:
        proc = subprocess.Popen(
            shlex.split(command),
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=sink,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            code: int | None = proc.wait(timeout)
        except subprocess.TimeoutExpired:
            code = None
        finally:
            try:
                # One signal to the whole group, on a timeout and after a normal end alike: a
                # member that forks its successor cannot outrun it, as it can outrun the scan.
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass  # an empty group, or its id taken by another user's group
            # The timeout does not rest on the group kill alone: the leader dies in any case (a
            # no-op once it has been reaped), so the wait below ends.
            proc.kill()
            proc.wait()
            kill_tagged(tag, proc.pid)
        sink.seek(0)
        out = sink.read().decode(errors="replace")
    return code, time.monotonic() - start, failing_tests(out)


def timeout_of(mutant: dict[str, Any], default: float) -> float:
    return float(mutant.get("timeout", default))


def run_mutant(
    mutant: dict[str, Any], root: Path, copy: Path, default_timeout: float
) -> tuple[str, float, str]:
    target = copy / mutant["file"]
    original = root / mutant["file"]
    note = str(mutant.get("note", ""))
    if not target.is_file() or target.is_symlink():
        return "error", 0.0, f"target is not a copied file: {mutant['file']}"
    before = target.read_bytes()
    count = before.count(mutant["old"].encode())
    if count != 1:
        return "error", 0.0, f"old text occurs {count} times, need exactly 1"
    target.write_bytes(before.replace(mutant["old"].encode(), mutant["new"].encode()))
    try:
        fresh_runs(copy)
        code, secs, failed = run_command(
            mutant["command"], copy, timeout_of(mutant, default_timeout)
        )
    finally:
        target.write_bytes(before)
    if not filecmp.cmp(target, original, shallow=False):
        raise SetupError(f"NOT restored: {mutant['file']} differs from the original; run stopped")
    print(f"mutate: {mutant['id']}: restored byte-identical", file=sys.stderr)
    reason = str(mutant.get("equivalent", "")).strip()
    if code is None:
        result, detail = "killed (timeout)", "timeout"
    elif code != 0:
        result, detail = "killed", f"exit {code}" + (f"; {'; '.join(failed)}" if failed else "")
    elif reason:
        result, detail = "equivalent", f"equivalent: {reason}"
    else:
        result, detail = "survived", ""
    if reason and result.startswith("killed"):
        detail += "; marked equivalent but killed"
    note = "; ".join(x for x in (note, detail) if x)
    return result, secs, note.replace("|", "/").replace("\n", " ")


def table_row(row: tuple[str, str, str, float, str]) -> str:
    mid, target, result, secs, note = row
    return f"| {mid} | {target} | {result} | {secs:.1f} | {note} |"


def table(rows: list[tuple[str, str, str, float, str]]) -> str:
    head = ["| id | target | result | seconds | note |", "| --- | --- | --- | --- | --- |"]
    return "\n".join(head + [table_row(r) for r in rows])


def exit_on_signal(signum: int, _frame: object) -> None:
    """SIGTERM or SIGHUP: leave through the cleanup (finally blocks), as Ctrl-C does."""
    sys.exit(128 + signum)


def main(argv: list[str]) -> int:
    stops = (signal.SIGTERM, signal.SIGHUP)
    before = [signal.signal(s, exit_on_signal) for s in stops]
    try:
        return run(argv)
    finally:
        for s, handler in zip(stops, before, strict=True):
            signal.signal(s, handler)


def run(argv: list[str]) -> int:
    args = argv[1:]
    if args[:1] in (["-h"], ["--help"]):
        print(USAGE.strip())
        return 0
    root = Path(".")
    only: set[str] | None = None
    timeout = DEFAULT_TIMEOUT
    spec_path: str | None = None
    check_only = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--check":
            check_only = True
            i += 1
        elif a in ("--root", "--only", "--timeout"):
            if i + 1 >= len(args):
                return usage_error(f"{a} needs a value")
            value = args[i + 1]
            i += 2
            if a == "--root":
                root = Path(value)
            elif a == "--only":
                only = {x for x in value.split(",") if x}
            else:
                try:
                    timeout = float(value)
                except ValueError:
                    return usage_error(f"bad --timeout: {value}")
        elif a.startswith("-") or spec_path is not None:
            return usage_error(f"unexpected argument: {a}")
        else:
            spec_path = a
            i += 1
    if spec_path is None:
        return usage_error("missing spec file")
    root = root.resolve()
    try:
        # Under the lock (held by the caller, or by heavy.py for the run below), these checks
        # run again once it is held: runs/ may have filled while the run waited.
        links, mutants = check_setup(root, Path(spec_path), only)
        if check_only:
            print(f"mutate: setup checks passed: {len(mutants)} mutants")
            return 0
        if not lock_is_held():
            return run_under_lock(argv, spec_path)
        with tempfile.TemporaryDirectory(prefix="mutate-") as tmp:
            copy = Path(tmp) / "tree"
            copy.mkdir()
            make_copy(root, copy, links)
            found = leftovers(copy / "runs")
            if found:
                raise SetupError(f"runs/ in the copy has leftovers ({', '.join(found[:3])})")
            for command in dict.fromkeys(m["command"] for m in mutants):
                fresh_runs(copy)
                code, _, _ = run_command(command, copy, timeout)
                if code != 0:
                    why = "timeout" if code is None else f"exit {code}"
                    raise SetupError(f"baseline is red ({why}): {command}")
            rows = []
            for m in mutants:
                result, secs, note = run_mutant(m, root, copy, timeout)
                rows.append((m["id"], m["file"], result, secs, note))
                # Now, not only in the table at the end: a killed run keeps what has finished.
                print(f"mutate: row: {table_row(rows[-1])}", file=sys.stderr, flush=True)
    except SetupError as e:
        print(f"mutate: {e}", file=sys.stderr)
        return 2
    print(table(rows))
    killed = sum(r[2].startswith("killed") for r in rows)
    survived = sum(r[2] == "survived" for r in rows)
    errors = sum(r[2] == "error" for r in rows)
    equivalent = sum(r[2] == "equivalent" for r in rows)
    print(
        f"\nmutants: {len(rows)} killed: {killed} survived: {survived} errors: {errors}"
        f" equivalent: {equivalent}"
    )
    return 0 if survived == 0 and errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
