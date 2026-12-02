# WIP status: phase-08-mutants-07 (D9 phase 7 mutation, third stop: graceful stop ordered 2026-12-03)

Delete this file in the first real commit. Branch is based on `2b6baec`; main is at `173a2d0`
(docs only since, four files: walkthrough 06, phase 6 requirements and validation, phase 8
validation). Merge main before the squash.

## Results of the clean runs (no code or test change since the WIP commit 92a3d08)

Tap part, 102 mutants (`tap/http.py`): 99 killed + 3 equivalent, 0 survived, 0 errors.
- b1 54: 51 killed + 3 equivalent (`p7-sse-strip-without-colon`, `p7-sse-retry-ascii-test`,
  `p7-sse-finish-scanned-kept`); b2 24: 24 killed; b3 24: 24 killed. All exit 0.
Client part, 109 mutants (`client/http_wire.py` 106, `client/modern_http.py` 3):
- c1 54: 50 killed + 4 equivalent; c2 55: 50 killed + 5 equivalent. Both exit 0, 0 survived, 0 errors.
  Total 100 killed + 9 equivalent.
- Equivalent: `p7-sse-client-comment-test`, `p7-wire-refused-null-id`, `p7-wire-by-request-kept`,
  `p7-wire-carrier-kept`, `p7-abandon-pop-kept`, `p7-era-edge-whitespace-set`,
  `p7-era-version-preset`, `p7-wire-receivers-kept`, `p7-wire-join-stream-dropped`.

## UNRESOLVED before the report: six "marked equivalent but killed" rows

mutate.py reports these as `killed` although `audits/mutants/phase-07.json` carries an `equivalent` mark:
- tap `p7-watch-poll-error`, `p7-watch-period`, `p7-open-stop-on-fail`, `p7-relay-finally-stop`
  (all in b3): each killed (about 30 s) only by `tests.test_tap_http.HttpRecordTest.test_trace_loads_in_show_and_check_unchanged`.
  That test is slow and timing-sensitive; b3 ran in parallel with b1 in the earlier session, so
  these four kills are probably load flakes. Next step: re-run these four alone under the lock
  (`--only` the four ids). If they survive, they are `equivalent` (marks stay); if the same test
  kills them again alone, find out why and either drop the mark and say what kills them or fix
  the test.
- client `p7-wire-session-any-status` (c1): killed by
  `HttpStreamTest.test_get_stream_delivers_requests_and_notifications` alone; re-run it alone.
- client `p7-sse-client-empty-yield`: killed by the new `SseDataTest.test_only_data_lines_count_and_comments_are_skipped`;
  this is a real kill: drop its `equivalent` mark in the json and report it as killed.
Also check that the kills in the tables are for the mutant's reason (a kill by
`HttpModesTest.test_manual_posts_typed_line_verbatim` alone is the old flake).

## Where the result files are (gitignored, not in the tree)

`.claude/review-pending/session6-scratch/phase-08-mutants-07/` (relative to the main checkout):
`b1.md b2.md b3.md c1.md c2.md` (tables), `*.err` (logs), `final_tap.md`, `final_client.md`
(concatenated tables), `gen.py` (report generator: `python3 gen.py <that dir>`, run from the
worktree, writes `report_rows.md` and prints totals and problems), `crows.py` (which new test
kills which mutant, for the C rows), `run_batch.sh`, `STATUS.md`. The older
`session5-scratch/phase-08-mutants-07/` holds the first b1/b3 copies.

## Next steps

1. Resolve the six rows above (re-runs under `flock <session6-scratch>/HEAVY.lock timeout <secs>`).
   The runs need the symlinks `vendor/servers`, `vendor/spec` (rmdir the empty dirs first) and
   `clients/sdk/node_modules` from the main checkout, even for the tap part (mutate.py's `links`),
   and node 24.22.0 on PATH (`~/.nvm/versions/node/v24.22.0/bin`). Remove the symlinks and restore
   the empty dirs before committing. After runs kill `tests/fake_servers/http_upstream.py` whose
   `/tmp/mutate-*/tree` is gone.
2. Merge main (`173a2d0`); regenerate rows: `python3 gen.py <scratch dir>`; edit if needed.
3. C rows C180 upward in `specs/phases/08-final-pass/validation.md` (after C142, before C200;
   style of C100-C107): one per group of the new tests (tap SSE parser; forwarder order, end
   and type; completed flag and write failures; watch; lifecycle: nodelay, drain, daemon
   threads; client version/initialize; `sse_data`; error status and session end; GET stream;
   close and cancel; era 2026 headers; C203 bound and C205 order). The mutants each test kills
   come from `crows.py`.
4. Phase 7 section of `audits/mutation-final-pass.md` between the phase 7 markers, the summary
   row (7: 211 mutants = 199 killed + 12 equivalent if the six rows settle as above, adjust),
   the sentence "Sections for phases 7 and 8 ...", and the phase 7 Result line in
   `specs/phases/07-streamable-http/validation.md` (like phase 5's line 71).
5. `uvx ruff@0.17.1 check .` and `uvx mypy@2.4.0` (both green on this tree), tsc, then
   `scripts/gate.sh` once (under the lock), remove the symlinks, delete this file, squash into
   clean commits ending with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`, check
   that no committed file has a home path, `git push --force-with-lease`. Do not merge to main.
6. Opus review of the claims.

## Earlier notes (kept short)

The new tests (all in the tree) and the 211-mutant file `audits/mutants/phase-07.json` are
committed. New test modules and classes: `tests/test_tap_http_pump.py` (in-process
`ProxyHandler.exchange` with a fake upstream), `tests/test_tap_sse.py` (2 tests),
`tests/test_tap_http.py` (2 tests), `tests/test_client_http.py` (`HttpWireDetailTest`,
`HttpWireDetailTwoTest`, `SseDataTest`, `Era2026DetailTest`). `tools/mutate.py` leak: a tap mutant
that hangs the tests and is timed out leaves its `http_upstream.py` child alive (own process group).
