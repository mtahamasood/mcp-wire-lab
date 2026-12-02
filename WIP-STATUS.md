# WIP-STATUS: mutants-08 review fixes (unverified)

Graceful stop ordered by the owner. Scratch folder (not committed):
`.claude/review-pending/session6-scratch/phase-08-mutants-08-fix/` (relative to the main checkout).
Delete this file when the work is finished.

## Per finding

| Finding | Written | Verified | Not done |
| --- | --- | --- | --- |
| F1 (five wrongly signed equivalent) | `KillTest` in `tests/test_mutate.py` (gone pid, no /proc, rounds, session, timeout check, env -i group member, reap); `equivalent` marks dropped in `audits/mutants/phase-08.json`; `load_spec` rejects a bad `timeout` (C175); `p8-mutate-timeout-bool` retargeted, new `-text`, `-zero`, `-inf` | Patch-based tests green on the new code (run by hand, no lock). First `run_all.sh` attempt: `prev/green.log` (52 tests, 1 failure, a regex in the F3 test, fixed since) and `prev/red-old.log` (old tool: the 5 patch tests and the timeout test red; the two child tests passed on the old tool only because the child's 60 s sleep ended; a time bound was added to the second since) | Red on each mutant and green on the final tests under the lock; not re-run after the fixes |
| F2 (env -i escape) | `session_of`, `tagged_pids(tag, session)` and `kill_tagged(tag, session)` kill the command's session too; limit (setsid plus cleared tag) written in the docstring, C173, audit row P8-MU-3 | `test_a_process_is_found_by_its_session_without_the_tag` green by hand | child tests under the lock |
| F3 (ended command waits the timeout) | Output goes to a temp file, `proc.wait(timeout)`; test `MutateTest::test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output` | Red on the old tool (`prev/red-old.log`); its regex was wrong on the new tool in the first green run, fixed, not re-run | green run |
| F4 (version reset) | `HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version`; `equivalent` removed from `p8-httpwire-version-reset` | Green on the code; red on the mutant (temp copy, `None != '2025-11-25'`) | the `mutate.py --only` verdict |
| F5 (stream test error) | audit row P8-MU-6, open | n/a | the 50 runs under stress |
| F6 (pid reuse, daemons) | audit row P8-MU-7, accepted; also in C173 | n/a | n/a |
| F7 (120 s guard) | now 30 s in C173 and the audit row | grep | n/a |

Also written: validation.md rows C64, C164, C173 (rewritten), C175 (new); audit rows P8-MU-2 to P8-MU-7
(commit placeholder `FIXSHA` in them, to replace by the code commit's SHA); `p8-mutate-timeout-kill-late`
replaced by `p8-mutate-timeout-reap-dropped` (its line no longer exists), five `p8-mutate-session-*`
mutants added; the spec now has 200 mutants (was 193).

Checks run on the written tree: ruff, mypy, tsc all clean.

## Not done

- `audits/mutation-final-pass.md` (phase 8 section, summary row, the rows of the changed mutants, the
  table of survivors/findings text mentioning kill-late and the equivalent count of 32): untouched.
  Counts to come from the re-run.
- The gate; the lock was held by mutants-07 for the whole time.

## Next step

1. Symlink `vendor/servers`, `vendor/spec`, `clients/sdk/node_modules` from the main checkout (rmdir the
   empty dirs first); `runs/` must be empty (the gate leaves entries; move them, do not delete).
2. `flock .claude/review-pending/session6-scratch/HEAVY.lock timeout 6000 <scratch>/run_all.sh`
   (red on the old tool in `oldtree/`, green on the new, then `tools/mutate.py --only <ids.txt>`: the 83
   `p8-mutate-*` ids and `p8-httpwire-version-reset`). Logs: `red-old.log`, `green.log`, `mutants.md/.err`.
3. Merge the verdicts into `full.md` in `../phase-08-mutants-08/` (replace the rows of these ids, plus add
   the new ids), update the counts in `audits/mutation-final-pass.md` and its summary row.
4. `scripts/gate.sh` once under the lock; replace `FIXSHA`; remove the symlinks; commit; push; narrow re-review.
