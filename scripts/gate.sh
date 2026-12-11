#!/usr/bin/env bash
# One entry point for the automated quality gates (D7); CI runs exactly this.
# Stops at the first failure. Gate numbers are in specs/tech-stack.md.
set -euo pipefail

usage() {
  echo "usage: scripts/gate.sh [--list]"
  echo "  Runs every automated check (needs uv); takes about 5 minutes and stops at the first failure."
  echo "  Each Python test runs once: G4 runs the unit tests, every tests/test_*.py except"
  echo "  tests/test_e2e*.py; G5 runs those end-to-end tests against the built server."
  echo "  G1-G3 (provenance, lint, types) run first. Then the gate waits its turn for the heavy lock,"
  echo "  which lets one heavy run at a time use the machine (one lock per clone, shared by its"
  echo "  worktrees), and runs G4 onward holding it: python3 tools/heavy.py status shows the holder"
  echo "  and the queue; MCP_LAB_HEAVY_PRIORITY=high puts a short merge-blocking run ahead of waiting"
  echo "  batches (it never stops the run that holds the lock). G4 onward run in a session of their"
  echo "  own: heavy.py passes SIGINT, SIGTERM, SIGHUP and SIGQUIT on to them (Ctrl-C, closing the"
  echo "  terminal), but SIGKILL or SIGSTOP to heavy.py does not reach them: heavy.py status names the"
  echo "  command's pid."
  echo "  On success the gate removes the entries that appeared in runs/ while it ran; on failure it"
  echo "  keeps them."
  echo "  --list prints the Python test modules G4 and G5 run, one gate per line, and runs nothing."
  echo "  --after-preflight (internal) runs G4 onward only: the gate passes it to itself under the"
  echo "  lock, and it refuses to run unless MCP_LAB_HEAVY_HELD names the lock."
}

# runs_list: the entries of ./runs, one per line, sorted (nothing if there is no runs/).
runs_list() {
  if [ -d runs ]; then (cd runs && ls -A) | LC_ALL=C sort; fi
}

# runs_finish <status> <entries before>: after the gate, remove the runs/ entries that were not
# there before it if it passed; if it failed, keep them and say how many there are, since
# tools/mutate.py refuses to start while runs/ has entries.
runs_finish() {
  local status="$1" before="$2" new count name
  new=$(LC_ALL=C comm -13 <(printf '%s\n' "$before" | LC_ALL=C sort) <(runs_list))
  count=$(printf '%s' "$new" | grep -c . || true)
  if [ "$status" -eq 0 ]; then
    while IFS= read -r name; do
      if [ -n "$name" ]; then rm -rf -- "runs/$name"; fi
    done <<< "$new"
  elif [ "$count" -gt 0 ]; then
    echo "gate: left $count new entries in runs/ (tools/mutate.py will not start until they are removed)" >&2
  fi
}

# Sourced (tests/test_gate.py runs the functions above on their own): stop here.
if (return 0 2>/dev/null); then return 0; fi

cd "$(dirname "${BASH_SOURCE[0]}")/.."

# modules <unit|e2e>: the dotted test modules one of the two Python test gates runs.
modules() {
  local file module
  for file in tests/test_*.py; do
    module="${file%.py}"
    module="${module//\//.}"
    case "$file" in
      tests/test_e2e*) if [ "$1" = e2e ]; then echo "$module"; fi ;;
      *) if [ "$1" = unit ]; then echo "$module"; fi ;;
    esac
  done
}

after_preflight=
case "${1:-}" in
  "") ;;
  --after-preflight) after_preflight=1 ;;
  -h|--help) usage; exit 0 ;;
  --list)
    echo "G4" $(modules unit)
    echo "G5" $(modules e2e)
    exit 0
    ;;
  *) echo "gate: unexpected argument: $1" >&2; usage >&2; exit 1 ;;
esac

gate() { local id="$1"; shift; echo "== $id: $*"; "$@"; }

if [ -n "$after_preflight" ] && ! python3 tools/heavy.py held; then
  echo "gate: --after-preflight is internal: the gate passes it to itself once it holds the heavy" \
    "lock (MCP_LAB_HEAVY_HELD). Run scripts/gate.sh." >&2
  exit 2
fi

if [ -z "$after_preflight" ]; then
  gate G1 python3 tools/check_provenance.py
  gate G2 uvx ruff@0.17.1 check .
  gate G3 uvx mypy@2.4.0
  gate G3 node clients/sdk/node_modules/typescript/bin/tsc -p clients/sdk
  # G1-G3 are cheap and fail fast before the lock. The rest is heavy: queue for the lock and run
  # it holding the lock. heavy.py runs it at once, without queuing, if MCP_LAB_HEAVY_HELD says
  # the caller already holds this lock.
  exec python3 tools/heavy.py run --label "gate $(basename "$PWD")" -- scripts/gate.sh --after-preflight
fi

# Run output: remember what runs/ held; on success remove what this gate added (see runs_finish).
runs_before=$(runs_list)
trap 'status=$?; runs_finish "$status" "$runs_before" || true; exit "$status"' EXIT
# shellcheck disable=SC2046 # one argument per module name
gate G4 python3 -m unittest -v $(modules unit)
gate G4 node --test "clients/sdk/test/*.test.ts"
# shellcheck disable=SC2046
gate G5 python3 -m unittest -v $(modules e2e)
gate G8 python3 tools/check_citations.py
gate G9 python3 tools/check_lessons.py
gate G10 python3 tools/atlas.py --check
gate G11 python3 tools/check_no_run_output.py
# Phases are listed as they are built; a phase that is only specified names tests not yet written.
gate G12 python3 tools/check_claims.py --phases 02,03,04,05,06,07

echo "gate: all green"
