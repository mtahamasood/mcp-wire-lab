# WIP: heavy-run lock, part A (branch phase-08-heavy-lock)

Stopped on the owner's graceful stop before the full gate ran. Delete this file when the work
is finished.

## Built (per design item)

1. `tools/heavy.py` (stdlib, ruff and mypy clean): `run` (tickets in `<lock>.queue/`, priority
   then queue time, dead pids pruned, non-blocking flock when first, `.holder` json, CMD in its own
   session inheriting the locked fd, `MCP_LAB_HEAVY_HELD`, `--timeout` group kill and exit 124,
   SIGINT/SIGTERM forwarded, waiting/position/acquired lines on stderr) and `status` (holder,
   queue, UNLOCKED mutate.py/gate.sh from /proc). Lock path: `MCP_LAB_HEAVY_LOCK`, else the git
   common dir, else `.heavy.lock` in the root (gitignored). Usage errors exit 2.
2. `scripts/gate.sh`: G1-G3 unlocked, then `exec python3 tools/heavy.py run --label "gate <dir>"
   -- scripts/gate.sh --after-preflight`; runs/ listed before G4; trap removes new entries on
   success, keeps them and prints the count on failure. `--list`, `--help` kept; usage updated.
3. Tests: `tests/test_heavy.py` (17), `tests/test_gate.py` (+7: GateLockTest, GateRunsCleanupTest).
4. Records: A52; `audits/final-pass-review.md` section 4 (P8-OPS-1..4); C215-C221 (provisional)
   in `specs/phases/08-final-pass/validation.md`; README tools row and paragraph.

## Tests run

- Red first: `tests.test_heavy` import error (no tool); `tests.test_gate` 4 failures, 3 errors.
- Green: `python3 -m unittest tests.test_heavy` 17 OK, three runs in a row; `tests.test_gate` 10 OK.
- Hand mutants of heavy.py (priority rank, queue-time order, pruning, pass_fds, reentrancy,
  group kill) each turn the matching test red.
- ruff 0.17.1 and mypy 2.4.0 clean; check_provenance, check_no_run_output, test_provenance,
  test_check_claims, LearnerTextTest OK; `check_claims --phases 08` reports nothing for C215-C221.

## Not run

The full `scripts/gate.sh` (cancelled twice in the queue, never started).

## Departures from the design

- gate.sh always execs heavy.py; heavy.py itself runs CMD directly when `MCP_LAB_HEAVY_HELD`
  names the lock (same behaviour, one place for the check).
- heavy.py prints `Usage:` like tools/mutate.py (not lowercase `usage:`).
- status adds a note to an unlocked gate.sh without `--after-preflight` (it may be in its
  unlocked G1-G3 preflight).

## Next steps

1. Symlink vendor/servers, vendor/spec, clients/sdk/node_modules from the main checkout; node
   24.22.0; run `scripts/gate.sh` once under the shared lock; remove the symlinks; fix anything red.
2. Delete this file, commit, push.
3. Part B (after mutants-08 merges), in `tools/mutate.py`: do every setup check first (arguments,
   spec load, `--only` ids, root is a dir, `runs/` leftovers, link paths exist, each mutant's `old`
   occurs exactly once in the real tree), then take the lock unless `MCP_LAB_HEAVY_HELD` names it
   (re-exec under `tools/heavy.py run --label "mutate <spec>"`, or import tools.heavy), and
   re-check `runs/` once the lock is held. `--check` runs only those setup checks and exits 0 or 2
   without taking the lock, copying the tree or running any command.
