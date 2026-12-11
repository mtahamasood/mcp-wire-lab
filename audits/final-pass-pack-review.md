# Phase 8 D17: the review before the owner's sitting

- Reviewer: independent adversarial reviewer (Opus 5.5, xhigh), not a builder of phase 8.
- Date: 2026-12-11.
- Scope: `main` at `15fee0b` (Merge phase-08-owner-pack). The phase 8 result, Stages A to E,
  against `specs/phases/08-final-pass/requirements.md` (D1 to D17, Build order, Stage exits) and
  `validation.md` (C rows, E. Not-done conditions, Result); the review pack
  `audits/owner-review-pack.md`; every CI run ID the Results of Stages A to E cite; the logs of
  Stage A's three runs; whether any committed file or commit message on `main` hints at the
  final fault.
- Contract: requirements.md D17 (and D2, D6, D15, D16), validation.md C5, C17, C18, C20, C21 and
  E. Not-done conditions.
- Rule followed for the fault (D16, C21): this report names neither the fault nor its file nor
  its place. Section 3 says only whether a hint was found on `main`.

## Disposition (D17, as D10's: fixed with a commit and a test, or signed with a reason)

Branch `phase-08-d17-fixes`, on the review's commit. Every finding is fixed; none is signed as an
accepted limit. The reviewer's text below stands as written; this section is the only addition.
Per-finding commits are those of the branch (`git log phase-08-d17-fixes`); the merge commit and
its CI run are cited in Stage E's Result.

| Finding | Severity | Disposition | Test (C row) |
| --- | --- | --- | --- |
| D17-1 | major | reproduced, fixed. In both `except BaseException:` branches of `client/http_wire.py` (the POST reader in `_write`, the GET stream thread in `open_stream`) the carrier is removed from `_carriers` (and, for a request, from `_by_request`) and closed before the error goes on. Tests first: the two failed-start tests now also assert that the carrier was closed, its connection object closed (`conn.sock is None`) and `_carriers` and `_by_request` empty, and a third covers a request; all three were red on the old wire (`AssertionError: False is not true` on `carrier.closed`), green after. `python3 -W error::ResourceWarning -m unittest tests.test_client_http`: 2 `ResourceWarning`s before (one socket for each failed-start test), 0 after. CI evidence of the defect: 4 `ResourceWarning`s in every `main` log from run 48688427758 (`7722722`) to run 48729730352 (`15fee0b`); D6 has no mechanical guard (D6 rejected one), so the check of the fix's own CI log for `ResourceWarning` is by reading it, once the merge's run has finished. D6 held for Stage A's three runs and broke after them; Stage A's Result says so in a note | `tests/test_client_http.py::HttpStreamTest::test_join_after_a_reader_failed_to_start`, `::test_a_request_whose_reader_failed_to_start_is_not_left_registered`, `::test_join_after_the_stream_thread_failed_to_start` (C227) |
| D17-2 | minor | fixed in the pack: 4.3 now tells the owner to work in the main checkout (which has `vendor/` and the SDK's `node_modules`), `git switch learning-check-final`, the test and record commands, and `git switch main` afterwards. The worktree that held the branch was removed by the controller (the branch stays, local only). The check "no worktree on the branch, and one `scripts/record.sh --client tour` that exits 0 on it" is the controller's, when it re-cuts the branch (section 3, note) | none mechanical |
| D17-3 | minor | fixed by dropping the part the evidence cannot support: no tour, lesson command or fresh trace produces an `http-end` for an abandoned non-stream exchange, so J4 of phase 7 now asks about `http-end` as a fresh `http-tour` trace shows it (five `by server`, one `by client`, lesson 07's cancelled call), and A49's row in part 1 says there is no trace to read and names the test whose trace holds the case. Walkthrough 07's legend now says an `http-end` by `client` also ends a non-stream exchange the client abandoned, and that no tour shows it. No test anchors on the changed wording (grep of `tests/` for each phrase; G4 run on the branch) | none mechanical |
| D17-4 | minor | fixed. (1) The `tap --http` open item is in `validation.md`'s *Accepted limits* ("Open, owner decision"). (2) P8-MU-3's remainder and P8-MU-7 are in *Accepted limits*, one entry each. (3) Part 5 of the pack lists P8-R7-9, P8-R7-13, P8-MU-3 and P8-MU-7, and says plainly that the limits of method are not repeated there, and why. (4) The Era choice nit's source is recorded: the session-5 Stage E docs review (R-nit, "Optional nit"), in `final-pass-review.md` section 3 as an open optional item, in *Accepted limits*, and in the pack's row | none mechanical (a consistency read) |
| D17-5 | minor | fixed. Stage E's Result now says D15 merged in `15fee0b` (run 48729730352, `success`, attempt 1, on that commit: checked here), A23 to A53, D16's local branch exists and was never pushed, D17 and its dispositions. The pack's first line no longer says "Draft". Stage E has no closing run until the merge of this branch passes CI: the Result says so, and the merge commit and run ID are added in a follow-up commit (C20) | C20 at Stage E's close |
| D17-6 | nit | fixed: C173's Mutation cell no longer names `p8-mutate-timeout-kill-late`; it says what replaced it (`p8-mutate-timeout-reap-dropped`, C164). The optional script (each backticked mutant id of a `yes` cell exists in `audits/mutants/*.json`) was not written | none |
| D17-7 | nit | fixed. (a) The pack says A1 to A22 are settled (A2 to A22 approved, A1 needs no review). (b) 4.2 step 3 gives the same test command as 4.3. (c) C120 and P8-R7-2 say "A row A49" and that `specs/mission.md` has no register row for it, written if the owner accepts it | none |

Not in the findings but asked by section 3's note: after this branch merges, the fault branch is
re-cut from the new `main` and section 3's search is repeated on it (the controller's step).

## What I ran

- `gh run view <id> --json conclusion,headSha,attempt,event,workflowName,headBranch,createdAt`
  for each of the 28 run IDs cited in the Result (Stages A to E), from a checkout of the repo.
- `gh run list --branch main --workflow ci --limit 200` to check "consecutive" and that every
  failed run on `main` during the phase is named in the Result.
- `gh run view <id> --log | grep -ci ResourceWarning` for Stage A's three runs, and the same on
  later runs of `main` (D6 is a standing requirement, not only a Stage A measurement).
- One local reproduction under the lock:
  `python3 tools/heavy.py run --label d17 --timeout 120 -- env PYTHONTRACEMALLOC=5 python3 -W
  error::ResourceWarning -m unittest -v tests.test_client_http.HttpStreamTest.test_join_after_a_reader_failed_to_start
  tests.test_client_http.HttpStreamTest.test_join_after_the_stream_thread_failed_to_start`.
- Reading: the spec files, the pack, `audits/autonomous-decisions.md`, `audits/final-pass-review.md`,
  `audits/mutation-final-pass.md`, `audits/mutants/*.json`, the C rows' named tests (spot-checks).

## 1. CI run IDs (D2, C20) and Stage A's logs (D6, C5)

All 28 run IDs cited in the Results of Stages A to E exist, and each is a run of workflow `ci`,
event `push`, branch `main`, attempt 1, on exactly the commit the text names. The 21 the text calls
passed have conclusion `success`; the 7 it calls failed (43502193359 `6125b1c`, 43502214336
`7f19ead`, 43503402930 `7d560f9`, 43755100566 `04f03e2`, 43755533169 `68d1aa7`, 48677148660
`de06fb1`, 48682756549 `0a37f46`) have conclusion `failure`. No mismatch.

| Run ID | Commit | Conclusion | Cited as |
| --- | --- | --- | --- |
| 43500601371 | 5a26e0d | success | D8 merge |
| 43501338680 | 6565d6a | success | Stage C work complete |
| 43502057680 | 357538a | success | D10 fix |
| 43502193359 | 6125b1c | failure | failed, Stage B |
| 43502214336 | 7f19ead | failure | failed, Stage B |
| 43503195064 | 334dfc4 | success | D10 fix |
| 43503297179 | 9ed8910 | success | walk 1 fixes |
| 43503402930 | 7d560f9 | failure | failed, before Stage A |
| 43504784333 | fe40e63 | success | Stage A run 1; Stage C close |
| 43505293870 | ab8f24e | success | Stage A run 2; D9 phases 5, 6 |
| 43506668076 | 156a1fd | success | Stage A run 3 |
| 43755100566 | 04f03e2 | failure | failed after Stage A |
| 43755533169 | 68d1aa7 | failure | failed after Stage A |
| 43757523531 | 313a19b | success | D10 fix |
| 43813192866 | 3b8fb09 | success | repeat walk |
| 43819129596 | 2b6baec | success | D10 fix |
| 45497316337 | 173a2d0 | success | D14 phase 6 |
| 48669608190 | b925d04 | success | D14 sweep |
| 48676821262 | d212c8c | success | stress evidence merge |
| 48677148660 | de06fb1 | failure | failed, Stage D |
| 48677819850 | 7731723 | success | Stage D close |
| 48682756549 | 0a37f46 | failure | failed, Stage B |
| 48684617541 | 9e93b0a | success | D10 fix |
| 48688427758 | 7722722 | success | D10 fix |
| 48692332008 | 9cbb720 | success | D9 phase 8 code |
| 48713917159 | fcf7225 | success | D9 phase 7 |
| 48718416652 | 733c316 | success | D9 p8-cancel mutants |
| 48723798230 | b5793f7 | success | Stage B close |

- Stage A's three runs are consecutive in `gh run list --branch main` (no run between them), the
  first is on `fe40e63`, the merge of D3 to D6, and the run before them (43503402930) failed, as
  the Result says.
- Every failed `ci` run on `main` from the phase 8 spec merge (`baf25c0`, run 43500398650) to
  `15fee0b` is one of the seven above, and each is read in the Result. None was re-run (every run
  is attempt 1).
- Two later runs on `main` are not cited and need not be: 48728542456 (`068a994`, the merge of
  `phase-08-stage-results`) and 48729730352 (`15fee0b`), both `success`. Stage E has no closing
  run yet (it is open; see D17-3).
- D6: `gh run view <id> --log | grep -ci ResourceWarning` gives 0 for 43504784333 (916 lines),
  43505293870 (953) and 43506668076 (928). Each log holds the whole gate (G4 "Ran 432/444
  tests", G5 "Ran 52 tests", "gate: all green"), so the zero is not a truncated log. Stage A's D6
  evidence holds.
- But D6 is a standing rule ("no test module run by G4 or G5 emits a `ResourceWarning`"), and it
  no longer holds on `main`: D17-1.

### D17-1 (major): `main` emits `ResourceWarning` again since `7722722`; a reader that cannot start leaks its connection

- Where: `client/http_wire.py:265-270` (POST reader) and `client/http_wire.py:441-447` (GET
  stream thread), the `except BaseException:` branches added by `7722722` (C222 follow-ups);
  exposed by `tests/test_client_http.py:774` `test_join_after_a_reader_failed_to_start` and
  `:782` `test_join_after_the_stream_thread_failed_to_start`.
- Claim broken: requirements D6 ("no test module run by G4 or G5 emits a `ResourceWarning` ...
  Each leak found is fixed where it starts ... not silenced"); validation C5's claim is still
  literally true (it names Stage A's three runs), but the D6 deliverable is not true at `15fee0b`.
- Evidence (CI): `ResourceWarning` count in the `gh run view --log` of later `main` runs:
  48677819850 (`7731723`) 0; 48684617541 (`9e93b0a`) 0; 48688427758 (`7722722`) 4;
  48692332008 4; 48713917159 4; 48718416652 4; 48723798230 (Stage B's closing run) 4;
  48729730352 (`15fee0b`, current `main`) 4. In 48729730352:
  `threading.py:293: ResourceWarning: unclosed <socket.socket fd=6, family=2, type=1, proto=6,
  laddr=('127.0.0.1', 33284)>` while `tests.test_client_http.HttpStreamTest` runs; the fake
  server's `BrokenPipeError` traceback for the request from port 33284 is printed in
  `test_join_after_the_stream_thread_failed_to_start`.
- Reproduction (local, under the lock, command in "What I ran"): both tests pass, then
  `ResourceWarning: unclosed <socket.socket fd=5 ...>` and `... fd=6 ...`, one socket per test.
- Cause: when `Thread.start` raises, the branch unregisters the thread but leaves the `Carrier`
  open in `_carriers` (and, for a request, in `_by_request`). Only the reader thread ever calls
  `carrier.close()`; `close_connections` calls `hang_up`, which shuts the socket down and does
  not close it. So the connection object is left to the garbage collector. This is a product-code
  leak on a rare path (no thread can be started), not only a test-cleanup gap.
- Suggested fix: in both `except BaseException:` branches, `carrier.close()` and discard it from
  `_carriers` (and the request's `_by_request` entry) before re-raising. Then the two tests are
  clean without changing them.
- Test that should catch it: the two tests above, asserting that the carrier is closed after the
  failed start (for example `wire._carriers` is empty and the fake sees EOF), or run with
  `-W error::ResourceWarning` and a `gc.collect()` in the test. A gate-level guard is out of D6's
  scope (D6 rejected making the gate fail on a `ResourceWarning`), so the repo has no check that
  catches a regression of D6; the note under D17-1's disposition should say that this check is by
  reading logs only.

## 2. The review pack (`audits/owner-review-pack.md`, D15, C17)

What holds:

- Part 1 has a row for every decision A23 to A53 (31 rows; `audits/autonomous-decisions.md` ends
  at A53, so none is missing), each with an *Accept / overrule* cell and a comment cell. I read
  each one-liner against its row's *Decision* column: all 31 are accurate summaries. The flagged
  rows say so (A49, A51), A51's numbers (frame counts 41, 74, 77; HTTP tours 1.3 to 2.7 s; medium
  confidence) and A52's departure from D8 (exit 2 for the whole run, not an error row and exit 1)
  match their rows. A45 and A46 carry the D14 correction (flake closed by D4).
- Part 2 has J rows for phases 2 to 7 (3, 3, 3, 3, 4, 4 rows) in phase 1's form (Question,
  Evidence, Procedure, Pass, Verdict; `specs/phases/01-wire-tap/validation.md:64`). The commands
  and anchors they name exist: `scripts/record.sh --client <mode> [name]` prints the run folder;
  `python3 -m client matrix -- node vendor/servers/src/everything/dist/index.js stdio` is lesson
  03's command (`docs/lessons/03-server-initiated.md:68`); `## source-tour` is an anchor of
  `docs/walkthrough/06-era-2026.md:66`; lesson 04's drop experiment is at
  `docs/lessons/04-edge-lab.md:136-166`; lesson 07 shows `scripts/record.sh --http --client
  tour-2026` (`docs/lessons/07-streamable-http.md:306-313`).
- Part 3 has a rubric for each lesson 01 to 07 with the five items D15 names (clarity, did
  *Predict* work, where I stalled, score 1-5, comment).
- Part 4 is the combined check as D15 words it: *Explain* fresh traces of lessons 02 and 03 from
  `tap.show` alone; *Change* the client in one stated way (`PROTOCOL_VERSION` in
  `client/session.py:17`, which exists and is the value `initialize` sends, `:82`), predict in
  writing first, commit on a branch of the owner's own; *Debug* `learning-check-final` from test
  output and a fresh trace, without `git diff` or `git log -p`. No prompt states its answer. Each
  answer has an agent-verdict line the agent fills afterwards, and the Debug section has the place
  for the fault, model answer and verdict after the owner answers (D16).
- I checked, by reading the branch locally, that the Debug prompt is answerable from test output
  and a fresh trace on the branch as it stands, once D17-2 is dealt with. (No detail here: this
  file is committed before the sitting; see section 3's rule.)

### D17-2 (minor): the Debug prompt cannot be run as written: the branch is held by a worktree that has no built server

- Where: `audits/owner-review-pack.md:237-245` ("Check it out. Run the test suite ...").
- Reproduction: `git switch learning-check-final` in any other checkout of the clone gives
  `fatal: 'learning-check-final' is already used by worktree at
  '<repo>/.claude/worktrees/lc-final'`. In that worktree,
  `vendor/servers` and `vendor/spec` are empty directories, `clients/sdk/node_modules` does not
  exist and `vendor/servers/src/everything/dist/index.js` is missing. So the owner either cannot
  check the branch out in the main checkout, or runs the suite where every test that needs the
  pinned server or the SDK fails for a reason unrelated to the fault, which buries the one signal
  the exercise depends on, and `scripts/record.sh` cannot record a trace there.
- Suggested fix: before the sitting, `git worktree remove .claude/worktrees/lc-final` (the branch
  stays; it is local only), and say in 4.3 where to run it: "in your main checkout: `git switch
  learning-check-final`; afterwards `git switch main`". Alternatively populate the worktree, but
  the main checkout is the simpler instruction.
- Check: the agent's "it is ready" step should include `git worktree list` showing no worktree on
  the branch, and one `scripts/record.sh --client tour` on the branch that exits 0.

### D17-3 (minor): J4 of phase 7 asks about a record no tour produces and no learner text describes

- Where: `audits/owner-review-pack.md:120` (phase 7 J4: "Is the new tap record (`http-end`,
  including A49's abandoned non-stream case) explained well enough ..."; procedure: "Find an
  `http-end` record"); `docs/walkthrough/07-streamable-http.md:28` ("`http-end`: the end of an
  event stream, and who ended it").
- Reproduction: `grep -rn -i "http-end" docs/ README.md` finds only stream cases (walkthrough 07's
  legend at line 28 and six `tap.http-end.<n>` notes, lesson 07 lines 117 and 349). A49's case
  (`tap/http.py:454-464`: `http-end` by `client` for a non-stream exchange the client abandoned)
  is described in no lesson or walkthrough, and no tour or lesson command abandons a non-stream
  exchange, so the owner cannot find such a record from what they have. The walkthrough's legend
  is now incomplete: since A49 an `http-end` is not only the end of an event stream.
- Suggested fix: either drop "including A49's abandoned non-stream case" from J4 and leave A49 to
  part 1 (where it is already flagged), or give J4 a way to see one (for example, name the test
  `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_during_a_json_body_closes_upstream`
  and what its trace holds). Widen the legend at `docs/walkthrough/07-streamable-http.md:28` to say
  an `http-end` by `client` also ends a non-stream exchange the client abandoned (a doc edit:
  run G4 before merging, since lesson tests anchor on phrases).
- Check: none mechanical; the J row itself, once it names evidence the owner can produce.

### D17-4 (minor): Accepted limits and open owner items differ between `validation.md`, `final-pass-review.md` and the pack

- Where: `specs/phases/08-final-pass/validation.md:347-387` (*Accepted limits*);
  `audits/final-pass-review.md:1278` (open item), `:1290` (P8-MU-3), `:1294` (P8-MU-7);
  `audits/owner-review-pack.md:254-266` (part 5).
- Reproduction (by reading; `grep -o -E "P8-(MU|OPS|FL|R[3-7])-[0-9]+"` per file):
  1. The `tap --http` open item (a SIGKILLed `tap --http` leaves the real server running; left
     for the owner because the fix touches `tap/http.py`, a mutated file) is in
     `final-pass-review.md` section 3 and in the pack, but nowhere in `validation.md` (neither
     *Accepted limits* nor the Stage B or E Result), so the phase record does not show that an
     owner decision is pending.
  2. P8-MU-3's remainder (a descendant that clears the tag and calls `setsid` escapes the kill)
     and P8-MU-7 (pid reuse between scan and kill; an on-demand daemon killed with the command)
     are "accepted" in `final-pass-review.md` and written into row C173, but are not in
     `validation.md`'s *Accepted limits* list, which D10 names as the place for them ("other
     minors and nits to *Accepted limits* in one line each").
  3. Part 5 of the pack asks the owner to `agree` or `object` to "open items and accepted
     limits", but omits P8-R7-9 and P8-R7-13 (both in `validation.md`'s *Accepted limits*), and
     P8-MU-3 and P8-MU-7; it says "Full texts: Accepted limits in `validation.md`", so a reader
     may take the table as the complete list it is not.
  4. "Phase 6 Era choice nit" is in the pack only; no audit or Result records where it came from.
- Suggested fix: add one line each for the `tap --http` open item, P8-MU-3's remainder and P8-MU-7
  to `validation.md`'s *Accepted limits* (the first marked "open: owner decision"); in part 5
  either list every limit of phase 8 or say plainly that it lists only those needing the owner's
  attention and why the rest are not there; give the Era choice nit its source (the audit or
  session that found it).
- Check: a consistency read at Stage G's close; no mechanical check exists.

## 3. The final fault (D16, C21)

- `git ls-remote origin learning-check-final` prints nothing (exit 0), `git ls-remote origin`
  has no ref whose name contains `learning`, `lc-` or `fault`, and the branch has no upstream in
  the clone's config. Not pushed.
- The branch is one commit on `15fee0b` (the current `main`). Its message
  ("Final learning check: branch for the owner's debug exercise") names no fault.
- No hint found on `main`: I searched every committed file (`git grep` for the fault branch's
  name, "planted fault", "model answer", "the fault is", and for terms specific to the fault)
  and every commit message on `main` since the phase 8 spec merge. The branch is named in
  `requirements.md` D15 to D16, `validation.md` C21 and E, phase 7's superseded learning check
  and pack part 4.3; none of these says what or where the fault is. No memory or scratch file is
  tracked (`git ls-files` holds only `.claude/agents/mcp-learn-lesson-walker.md` under `.claude/`).
- The fault and its answer are outside the repository, in the agent's project memory, as D16
  requires; the memory index line names only the branch.
- Note for disposition: D16 cuts the branch "once the rest of Stages A-E is merged" and D17's
  fixes will land on `main` after it. When they do, re-cut the branch from the new `main` (the same fault, a
  neutral message, still never pushed), so that the only difference between
  `main` and the branch is the fault, and re-run this section's search on the new `main` (the
  D17 fixes and this report included).

## 4. The phase 8 result against the spec (Stages A to E)

Deliverables on `main` at `15fee0b`, each checked by reading the file it names and, where marked,
by running something:

| D | On `main` and claimed honestly? | How checked |
| --- | --- | --- |
| D1 | yes: G12 still lists `02,03,04,05,06,07` (`scripts/gate.sh:110`); `python3 tools/check_claims.py --phases 08` gives `claims: ok` in this worktree, where this report exists (C5, C18, C20, C21 name it) | ran |
| D2 | yes: section 1 | `gh` |
| D3 | yes: `.github/workflows/ci.yml` uploads only `runs/*/trace.jsonl` and `runs/*/stderr.txt`, `if: failure()`, `retention-days: 7`; C1's test exists | read |
| D4 | yes: `clients/sdk/src/order.ts`, `order.test.ts`; stress evidence in the Result | ran two `order.ts` mutants, below |
| D5 | yes: `scripts/gate.sh --list` gives 31 G4 modules and G5 `tests.test_e2e tests.test_e2e_http`; `tests/` has 33 `test_*.py` | ran |
| D6 | true for Stage A's three runs; **not true at `15fee0b`** | D17-1 |
| D7 | yes: three consecutive passed runs, the first on `fe40e63` | section 1 |
| D8 | yes: `tools/mutate.py`; A52 records its departure from D8's error-row wording | read; ran `--check` and a re-run, below |
| D9 | yes: counts match the JSON files exactly | below |
| D10 | yes: 29 disposition rows (4 majors, 25 others), each fixed or fixed with a part accepted | read |
| D11, D12 | yes, by their rows C9-C14 (named tests exist; `check_claims` ok) | not re-run |
| D13 | yes: the three walk audits; the repeat walk of lesson 06 | read |
| D14 | yes: every phase 2-7 learning check marked superseded; no `to be filled` or `not yet dispositioned` left in `specs/phases/`; `learning-check-07-fault` named only in the D14 text and register row; `learning-check-02-fault` gone locally and on `origin`; the closing register row is `specs/mission.md:218` | `git grep` |
| D15 | yes, with D17-2 to D17-4 | section 2 |
| D16 | yes | section 3 |

E. Not-done conditions, at `15fee0b`: no run output tracked (`git ls-files runs` is empty; the one
tracked `.jsonl` is a fixture), nothing under `vendor/` changed since the phase 8 spec merge
(`git diff --stat baf25c0 15fee0b -- vendor` is empty), no GitHub Release, no `v1.0.0` or
`lesson-08` tag on `origin`, `learning-check-final` not pushed, every mutant has a verdict, no
D10 blocker or major unfixed.

### Mutation records (D9, C7)

- Mutant counts per file, from the JSON: phase 5 31 (0 signed equivalent), phase 6 68 (3), phase
  7 211 (13), phase 8 253 (26): 563 in all. `audits/mutation-final-pass.md` has a row for every
  id, and its verdicts give 31/0, 65/3, 198/13 and 227/26 killed/equivalent, which is what its
  Summary table and the Stage B Result say. Every row signed `equivalent` in the report carries an
  `equivalent` field in the JSON and the reverse.
- `python3 tools/mutate.py --check` exits 0 on each of the four files (every mutant's text occurs
  once), as the Stage B Result says.
- Every `yes` C row of phase 8 that names mutant ids names ids that exist, except D17-6.
- Re-run of claim-code mutants on a temp copy, under the lock:
  `python3 tools/mutate.py --only p8-order-response-at-once,p8-order-setimmediate
  audits/mutants/phase-08.json`: both killed, both restored byte-identical. By hand on a copy,
  the pre-fix order (`p8-order-response-at-once`) fails `clients/sdk/test/order.test.ts` with
  `onprogress saw []; sdk said ["sdk: Received a progress notification for an unknown token ...`,
  the measured race of D4, so C3's guard is behavioural, not a compile error.
- Re-run of four `tools/mutate.py` mutants (C6, C160, C161, the sole guard of D9's results), under
  the lock: `python3 tools/mutate.py --only p8-mutate-cmp-skipped,p8-mutate-mismatch-continues,
  p8-mutate-runs-not-recreated,p8-mutate-count-many-ok audits/mutants/phase-08.json`: 4 killed, each
  restored byte-identical, each by the test the report names
  (`test_a_restore_that_does_not_match_the_original_stops_the_run` twice,
  `test_runs_is_empty_and_present_before_every_command`, `test_missing_or_ambiguous_text_is_an_error`).

### D17-5 (minor): Stage E's Result is stale on `main`

- Where: `specs/phases/08-final-pass/validation.md:314` and `:340-345`.
- Reproduction: the heading says "D15, D16, D17 open" and the bullet says D15 is on
  `phase-08-owner-pack`, "not merged; it lists A23 to A52, and A53 and the row above are to be
  added". On `main` the pack is merged (`15fee0b`) and lists A23 to A53 and the D14 register
  row's note; D16's branch exists. The pack's first line still reads "Draft, not yet reviewed
  (D17)" (`audits/owner-review-pack.md:3`).
- Suggested fix: when D17's dispositions merge, rewrite Stage E's Result: D15 merged in `15fee0b`
  (run 48729730352, `success`, attempt 1, on that commit: checked here), D16 cut on that commit
  (or re-cut, section 3), D17 deposited with its dispositions; cite the closing run; change the
  pack's first line.
- Check: C20 at Stage E's close (`gh run view` of the cited run).

### D17-6 (nit): C173 names a mutant that no longer exists

- Where: `specs/phases/08-final-pass/validation.md:101` (C173's Mutation cell names
  `p8-mutate-timeout-kill-late`).
- Reproduction: the id is not in `audits/mutants/phase-08.json`; `audits/mutation-final-pass.md:560`
  says "the `p8-mutate-timeout-kill-late` line no longer exists". `check_claims.py` does not read
  the Mutation column, so G12 cannot catch it.
- Suggested fix: drop the id from C173's cell, or name the mutant that replaced it.
- Check: a script like the one used here (each backticked `p[5-8]-...` id in a `yes` cell must be
  an id of `audits/mutants/*.json`) could join `tests/test_provenance.py`; optional.

### D17-7 (nit): small wording points in the pack and one C row

- (a) `audits/owner-review-pack.md:21` says "A1 to A22 are already approved"; the record
  (`audits/autonomous-decisions.md:65-67`) has A2 to A22 approved and A1 as needing no review.
  Say "A1 to A22 are settled (A2 to A22 approved, A1 needs none)".
- (b) Part 4.2 step 3 says "Run the tests" with no command, where 4.3 gives
  `python3 -m unittest discover -s tests -t .`. Give the same command in 4.2 (or
  `scripts/gate.sh`), so both answers are judged on the same run.
- (c) C120 (`validation.md:81`) and P8-R7-2 (`final-pass-review.md:589`) call A49 a "register
  row"; it is an A row, and `specs/mission.md` has no row for it, though it extends phase 7 D1's
  record list and the A file's header says spec-level decisions also get a register row. Say "A
  row A49", and if the owner accepts it, write the register row then.

## Counts by severity

| Severity | Count | Ids |
| --- | --- | --- |
| blocker | 0 | |
| major | 1 | D17-1 |
| minor | 4 | D17-2, D17-3, D17-4, D17-5 |
| nit | 2 | D17-6, D17-7 |

Disposition as D10's (requirements D17): D17-1 is a major, so it is fixed before the pack goes to
the owner (two lines in `client/http_wire.py` and a test, with a C row; then re-check the
`ResourceWarning` count in the fix's CI log). D17-2 is cheap and blocks the Debug part of the
sitting, so fix it too. D17-3 to D17-5 are cheap record and pack edits. The nits are optional.
After the fixes merge, re-cut `learning-check-final` from the new `main` and repeat section 3's
search (section 3, note).

## Not covered

- I did not run the gate or the full test suite (locally or on the fault branch); the D6 check of
  later runs was by CI logs, and the one local run was two tests.
- C rows: I checked that every named check exists (`check_claims.py --phases 08`) and spot-read
  C3, C5, C6, C120-C123 and C173; I did not read every other row's test against its claim.
- Mutation: four files' counts and `--check`, two `order.ts` mutants and four `tools/mutate.py`
  mutants re-run; no other mutant was re-run, and no equivalent sign was re-judged.
- D11 and D12 (lesson polish, README, atlas): trusted to rows C9-C14 and their passing CI runs;
  no lesson was walked.
- D13 walks and D14's register row: read for presence and claims only.
- Stage A's stress evidence (20 + 20 loaded recordings, 10 loaded `SdkClientTest` runs) was not
  repeated.
- The lessons' *Predict* answers and the J rows' pass conditions were not judged for teaching
  quality (that is the owner's sitting).

## Verdict

READY AFTER FIXES: the CI record, the fault branch and the pack's structure hold; fix D17-1
(major) and D17-2 (blocks the Debug exercise), bring Stage E's Result and the limits lists in line
(D17-4, D17-5), then re-cut the fault branch from the new `main` and repeat section 3's check.
