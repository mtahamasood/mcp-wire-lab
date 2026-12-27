# Phase 8 owner review pack

Reviewed before the sitting (D17: `audits/final-pass-pack-review.md`, findings fixed). Rehearsed by two agent stand-ins on 2026-12-18 (A54, `audits/owner-sitting-rehearsal.md`); it answers nothing here. One sitting of about 3 to 4 hours, split by lesson as you like.
You write every answer, mark and score by hand. The agent never edits your words: it adds one
line under an answer in the places marked `Agent verdict:`, after you have answered.

Suggested split (about 3.5 to 4 hours), in the order to do it. Leave section 1 until after the
lessons: the decisions give some lesson answers away.

| Section below | What | Time |
|---|---|---|
| 2 and 3 | Lessons 01 to 07: follow each, fill its rubric (section 3), mark its J rows (section 2) | 7 x 15-20 min |
| 4 | The combined learning check | 60 min |
| 1 | Decisions A23 onward: accept or overrule | 25 min |
| 5 and 6 | Open items and accepted limits, then close | 10 min |

Where a part says "mark", write `pass` or `fail` (decisions: `accept` or `overrule`) and your
initials and date. A comment is welcome on any row; a fail or an overrule needs one.

## 1. Decisions A23 onward

Source: `audits/autonomous-decisions.md`. A1 to A22 are settled (A2 to A22 approved, A1 needs no review; owner review section
of that file). Overrule means: say what you want instead; the agent writes the register row.
All rows below are on `main`; each one-liner is read from its row in that file, where the reason,
confidence, risk and way back are in full (A34 to A39 give only the decision and what prompted it; each followed your direct instruction or approval). The records sweep of 2026-12-11 (register row, phase 8
D14) names every closed record corrected in place during the phase; it is a register row, not an
A row, so it has no place to accept here. A45 and A46 below were among the rows it corrected.

| Id | Decision, one line | Accept / overrule | Comment |
|---|---|---|---|
| A23 | Review profile: RP1 to RP7 live in `mission.md`; a C row that checks no claim code says `not claim code (RP3)`; unfixed minors go on the Accepted limits list. | | |
| A24 | Lean profile: two spec files kept, review round at phase 2 only, phase 4 built beside phase 2, atlas moved to the final pass. | | |
| A25 | Parallel work: only the atlas is added early (phase 3); the SDK client and early review are not. | | |
| A26 | Atlas: `InputRequest` counted as a fifth direction source; a method in both unions reads "client to server and server to client". | | |
| A27 | Phase 4 builder calls accepted (`--explain file#section`, `record.sh` exits 0 with a warning on a non-zero server exit, extra `ping` in `batch-array`, fault record fields). | | |
| A28 | Phase 2 builder calls accepted (G12 explicit phase list, `tap.check` result-type derivation, manual mode sends `{` lines verbatim, cancelled-step wait). | | |
| A29 | Phase 2 learning-check prompts: explain the cancelled call, change ids to 100 step 10, debug a planted fault; the fault kept out of the repo. | | |
| A30 | Phase 2 review: fix all of P2-R1 to P2-R9 on `phase-02-fixes`; phase 3 merges first. | | |
| A31 | Incident: G12's list was written `02 04`, so phase 4 was never checked; gate corrected to `02,04` and `check_claims.py` rejects a bad root. | | |
| A32 | Phase 3 builder calls accepted (`int(default)` for float defaults, `:sample`, 50 ms debounce); one reversed: undeclared elicitation mode is `-32602`. | | |
| A33 | Phases 2 and 3 closed and tagged `lesson-02`, `lesson-03`; `elicitation/create` with no capability also gets `-32602`. | | |
| A34 | Learner-walk triage owner-approved: stalls and wrong findings fixed, nits fixed as notes; Predict answers blocks added to lessons 02 and 03. | | |
| A35 | Phase 2 learning check run by a fresh agent on your instruction; recorded apart from your `Answers:`, does not close your check. | | |
| A36 | You took all recommendations after A35: your learning check stays open and does not gate use; prompt wording fixes; evidence branch removed. | | |
| A37 | README and help texts made self-explanatory (text only): Start here, tools table, trace legend, option descriptions. | | |
| A38 | `-h` and `--help` added to `tap`, `tap.show`, `tap.check`, `client`, `record.sh`, in SDD order with 12 failing tests first. | | |
| A39 | Newcomer walk of the README (lessons 01 to 04, about 25-30 min): N1 to N7 fixed, N8 to N10 accepted limits. | | |
| A40 | Three stale texts fixed (phase 2 to 4 Accepted limits, phase 2 learning-check header); wording only. | | |
| A41 | Phases 5 to 7 specs written by three parallel Opus agents in separate worktrees; heavy local work one job at a time. | | |
| A42 | Batch approval calls: `sdk` citation root pinned by lockfile, `wire-lab-sdk` identity, discovery first with no fallback, bind address from `PORT`. | | |
| A43 | Lean build of phases 5 to 7: tests for every C row and the gate on every merge kept; red-run evidence, mutation and review dropped. | | |
| A44 | Phase 5 merged and closed (`lesson-05`); three builder departures accepted. | | |
| A45 | Phase 6 merged and closed (`lesson-06`); large-write test bound widened, reader unchanged; `SdkClientTest` setup flake left open then, closed later by phase 8 D4 (SDK tour race fixed, flake gone in 10 loaded runs). | | |
| A46 | Phase 7 merged and closed (`lesson-07`); SDK `server-tour` race fixed in the client, the SDK's missing `Mcp-Method` on cancel documented, not patched; the `SdkClientTest` flake is closed by D4 as in A45. | | |
| A47 | Phase 8 spec calls: tests-first returns (LP7 off), phase 08 joins G12 only at close, new mechanical checks make Stages C and E binary, learner walkers on Sonnet, CI artifact holds only `trace.jsonl` and `stderr.txt`, kept 7 days, on failure. | | |
| A48 | Stage A build: SDK tour race fixed by delaying a response one microtask in `clients/sdk/src/order.ts`; `gate.sh --list`; SIGINT-then-kill for the test tap. | | |
| A49 | Stage B: the tap records `http-end` by client for an abandoned non-stream exchange too (extends phase 7 D1). Flagged for this sitting. No tour or lesson produces such an exchange, so there is no trace to read; the evidence is the test `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_during_a_json_body_closes_upstream`, whose trace holds `http-request`, `c2s`, `http-response`, a cut-off `s2c` body marked `partial`, and `http-end` by `client`. | | |
| A50 | Stage A flakes: where Streamable HTTP guarantees no order, the raw client waits for what it depends on; no test accepts both orders, the tap is unchanged. | | |
| A51 | Cancel-step race (P8-FL-5): the cancelled `trigger-long-running-operation` call becomes `duration` 4, `steps` 2 in the raw tour (the 2026 tour inherits it) and both SDK tours, so the cancel has 2 s before the tool ends; frame counts (41, 74, 77) and walkthrough frame numbers unchanged, stdio tours about 3 s longer, the HTTP tours 1.3 to 2.7 s; no tour accepts a late reply. Medium confidence; changes what the tours teach about timing (a 4 s call). Flagged for this sitting. | | |
| A52 | Heavy runs on the shared machine (P8-OPS-1 to P8-OPS-4): `tools/heavy.py`, a stdlib queue with priorities and a status view in front of one `flock` per clone (shared by every worktree); `scripts/gate.sh` runs G1-G3 unlocked, then re-locks itself and cleans up the `runs/` entries it made; `tools/mutate.py` (part B) makes its setup checks first, then re-runs itself under `heavy.py`, with `--check` for the checks alone. Departs from phase 8 D8's wording: a mutant whose text is missing or ambiguous refuses the whole run with exit 2 before anything is queued, not one error row and exit 1. High confidence; development tooling only. | | |
| A53 | Mutation re-runs past RP6's cap (one run per mutants file plus one re-run after its survivors): phase 8 and phase 7 each re-ran the ids a review finding or a load-affected verdict touched (one verdict changed, `p8-httpwire-receivers-not-discarded` killed to equivalent), all under the shared lock; the work did not stop at the cap because an unverified finding is a claim the report cannot make (RP3). Medium confidence. Overrule means dropping the re-run rows from the two mutation reports and keeping first-run verdicts. | | |
| A54 | Owner-sitting rehearsal: two agent stand-ins (Opus high, Sonnet medium) filled copies of this pack in scratch clones; evaluated in `audits/owner-sitting-rehearsal.md`; it answers nothing here, and their part 4 answers stay out of the repo until you have answered part 4. | | |
| A55 | Rehearsal findings R3 to R8 fixed before the sitting (wording only: predict-first order in lessons 01 and 03, lesson 03's Predict answer 3, walkthrough 05's bytes-only pairs, this pack's suggested order, split table and 4.2 run time). | | |
| A56 | `tools/mutate.py` writes each finished mutant's table row to stderr at once, flushed (`mutate: row: ...`), so a run cut off by a timeout or a kill keeps the verdicts it reached; stdout, exit codes and the command line are unchanged (C226). Controller decision on 2026-12-27 to do this optional backlog item under the owner's standing instruction to decide high-confidence, low-risk items: tooling only, no lab behaviour changes, and it stops a timeout from losing a long run's verdicts. | | |
| A57 | Stand-in decisions (two agents answering for the owner, not the owner): leak accepted with corrected cause; lesson checker fixed; era wording corrected; A23 to A54 and the part 5 limits accepted provisionally (A53's verdicts only: passing the cap was a breach and not a precedent) (you may overrule any); phase 8 stays open, no `lesson-08`, no `v1.0.0`. Reports: `audits/stand-in-answers-2026-12-27-opus.md`, `-sonnet.md`. | | |
| A58 | Runs after Stage E closed, outside RP6's budget: four agent reviews with one round of fixes each, a fifth review for the last branch, and one more mutation run over the cap (two re-anchored phase 7 mutants, verdicts unchanged). Recorded as a breach, with no RP7 override. For you: do you grant an RP7 override of RP6 for phase 8, or does the breach stand as recorded? And once the budget is spent, which rule wins: RP6, or your rule that a Sonnet-built branch gets an Opus review? | | |

Overall comment on part 1:

## 2. Judgement checks (J rows) for phases 2 to 7

Same form as phase 1's J rows (`specs/phases/01-wire-tap/validation.md`): question, evidence,
procedure, pass condition, verdict. At the closing step the agent copies each marked row into
its phase's `validation.md`. Write `pass` or `fail`, your initials, the date, and a note.
Frame-by-frame coverage of a walkthrough is checked by the C rows; these rows ask whether it
teaches.

### Phase 2 (lesson 02, raw client)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | Does the walkthrough let you explain, for each frame the raw client sends, why it is sent and how its reply is matched? | `docs/walkthrough/02-raw-client-tour.md`, and a fresh `scripts/record.sh --client tour` run read with `python3 -m tap.show <trace> --explain docs/walkthrough/02-raw-client-tour.md` | Read every frame with its note; open at least two cited source locations in `client/` and one cited spec section | The cited lines say what the walkthrough claims; you can say, for each frame, how `client/wire.py` classifies and matches it | |
| J2 | Can you follow the cancelled call (progress after cancel, no response) without help from outside the repo? | Lesson 02, the same fresh trace | Do the lesson's Predict, Run and Check yourself sections; note every stall or wrong guess | You reach the end unaided; every stall is fixed in the lesson or you accept it as a limit | |
| J3 | Could you change the client (for example a request field) and predict what the trace will show? | `client/` source tour in lesson 02, a fresh trace | Pick one field in `client/session.py`, write the expected change, then read the trace | The reading of the source gave you a correct prediction, or the miss is traceable to unclear text | |

### Phase 3 (lesson 03, server-initiated)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | Does the walkthrough make clear why the server may ask the client things, and what the client's declared capabilities decide? | `docs/walkthrough/03-server-initiated.md`, and a fresh `scripts/record.sh --client server-tour` run read with `python3 -m tap.show <trace> --explain docs/walkthrough/03-server-initiated.md` | Read every frame with its note; open two cited source locations and one cited spec section | The cited lines say what the walkthrough claims; you can say which declared capability allowed each server-initiated request | |
| J2 | Does the capability matrix (`python3 -m client matrix -- node vendor/servers/src/everything/dist/index.js stdio`) teach the rule, not just show a table? | Lesson 03, the matrix output | Run `python3 -m client matrix -- node vendor/servers/src/everything/dist/index.js stdio 2>/dev/null`, predict from lesson 03 what each capability set unlocks before reading the table | Your prediction was right, or the lesson text explains why not | |
| J3 | Can you answer a sampling request by hand from the lesson alone? | Lesson 03's manual-mode section | Follow it in manual mode | You send a valid reply the server accepts, unaided | |

### Phase 4 (lesson 04, edge lab)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | For each edge experiment, can you predict the server's reply from the spec before running it? | `docs/walkthrough/04-edge-lab.md`, lesson 04's Predict section, fresh recordings of the fixtures | Write your predictions first, then record and compare | You can say, for each, where the server follows the spec, where it is stricter or looser, and why | |
| J2 | Do the walkthrough's spec citations support its claims about what the spec requires? | Cited spec sections for at least three experiments | Open each citation | Each cited section says what the walkthrough claims | |
| J3 | Do the tap's fault mode (delay, drop) and the timeout and cancellation explanation make sense from one run? | Lesson 04's fault-mode section | Run its drop experiment and read the fault records | You can say what the tap did and what the client or server then did | |

### Phase 5 (lesson 05, SDK client)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | After the lesson, can you say which bytes the SDK chose for you? | `docs/walkthrough/05-sdk-client.md`, fresh raw and SDK tour traces, `python3 -m tap.diff` over them | Read the diff; explain each difference before reading the note | Each explained difference matches the walkthrough | |
| J2 | Does the SDK source tour take you from `client.callTool` to the bytes on stdin, with citations that hold? | Lesson 05's source tour, the `sdk` citation root | Follow it; open at least three cited SDK locations | Each location says what the tour claims | |
| J3 | Is the lesson usable by someone who has not written TypeScript? | Lesson 05, the setup steps | Follow the setup and the Run section | You get a trace without outside help, or each stall is fixed or accepted | |

### Phase 6 (lesson 06, 2026-07-28 era)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | Can you say what each 2025 message became in the new era (discovery, per-request envelope, input requests in results, subscriptions, tasks)? | `docs/walkthrough/06-era-2026.md`, a fresh `scripts/record.sh --client tour-2026` trace, the era diff | Read the walkthrough, then explain each change from the trace alone | Your account matches the walkthrough and the cited spec text | |
| J2 | Does the source tour's era choice make clear what pins a connection's era? | The era choice in the source tour (`docs/walkthrough/06-era-2026.md`, `## source-tour`) and lesson 06's *Read the source*, with the cited source lines | Read it, then open the cited lines | The lines say what the text claims; you can state the rule in your own words | |
| J3 | Does the tasks run (reduced) teach tasks as an extension without overclaiming? | Lesson 06's tasks run (in *Read the trace*, from "Last, the tasks run", with the paragraph "What this run and its check do not show") and phase 6's Accepted limits (`specs/phases/06-era-2026/validation.md`) | Read both | The lesson says what is not shown; you can say what a task is and how it is polled | |
| J4 | Does the SDK side of the era (`docs/walkthrough/06-sdk-2026.md`) explain the differences from the raw client honestly? | That walkthrough, a fresh SDK 2026 trace | Compare with the raw 2026 trace | Each difference is explained and the SDK gap it names is real | |

### Phase 7 (lesson 07, Streamable HTTP)

| Row | Question | Evidence | Procedure | Pass | Verdict |
| --- | --- | --- | --- | --- | --- |
| J1 | Can you explain, from `tap.show` alone, what HTTP adds on top of the same messages (one POST per message, JSON or SSE reply, session id, GET stream, status codes)? | `docs/walkthrough/07-streamable-http.md`, a fresh `scripts/record.sh --http --client http-tour` trace | Read the trace before the notes, then compare | Your explanation matches the walkthrough and the cited spec text | |
| J2 | Does the lesson make clear why a reply is sometimes a stream and why the server's own requests use a different exchange? | Lesson 07, the same trace | Do Predict, Run and Check yourself | You answer both without outside help | |
| J3 | Does the walkthrough's account of how 2026-07-28 drops sessions and the GET stream hold against a recording? | The 2026 tour over HTTP, the era section of the walkthrough | Record it and compare | The recording shows what the walkthrough says | |
| J4 | Is the new tap record (`http-end`) explained well enough to read a trace? | `tap.show` over a fresh `scripts/record.sh --http --client http-tour` trace, the walkthrough's record list and its `tap.http-end.<n>` notes | Find the `http-end` records, say what each means, and which one is `by client` | You can say who ended each stream and why it matters; the walkthrough's list says what the record is | |

Comment on part 2:

## 3. Teaching rubric, lessons 01 to 07

Follow each lesson as a learner (README, then the lesson). Scores: 1 = could not follow,
3 = followed with effort, 5 = clear. "Did Predict work" means: did writing answers first make the
run teach more than just reading would have.

### Lesson 01: the wire and the handshake

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 02: a client with no library

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 03: when the server speaks first

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 04: the edge lab

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 05: what an SDK hides

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 06: the same client, a new era

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

### Lesson 07: the same messages over HTTP

- Clarity (1-5):
- Did Predict work (yes / partly / no, and why):
- Where I stalled (step, command or sentence):
- Score (1-5):
- Comment:

## 4. The combined learning check

About 60 minutes. Only you write answers. The agent adds one line under each answer, after
checking it against a fresh trace, and never edits your words. The agent also reveals the
Debug fault and its answer afterwards, in this file.

### 4.1 Explain (lessons 02 and 03)

Record a fresh trace of each tour:

```
scripts/record.sh --client tour pack-explain-02
scripts/record.sh --client server-tour pack-explain-03
```

Open each with `python3 -m tap.show <trace>` alone: no `--explain`, no walkthrough, no lesson
open. Then answer, in your own words:

1. From the lesson 02 trace: pick one request and say which frames belong to it, how its reply
   is told apart from every other line, and what would happen if two requests shared an id.
2. From the lesson 03 trace: pick one request the server sent to the client, say which declared
   capability allowed it, how the client's reply was matched to it, and which frames were
   notifications nobody asked for.
3. One thing in either trace you could not explain from `tap.show` alone:

Answer:

Agent verdict (one line, agent only):

### 4.2 Change (the client)

The change, the same for everyone: in `client/session.py`, make the client offer the protocol
version `2025-06-18` instead of `2025-11-25` in `initialize` (the `PROTOCOL_VERSION` value used
for the `initialize` request). Nothing else changes.

1. On a branch of your own (`git switch -c <your-name>-change`), before running anything, write
   your prediction of the new tour trace: which frames change, which stay the same, what the
   server answers to `initialize`, and whether the tour still completes. Give your reasons.
2. Make the change and commit it yourself on that branch (it is evidence you authored it; do
   not merge it, do not let the agent commit it).
3. Run the tests (`python3 -m unittest discover -s tests -t .`, the same command 4.3 uses; the
   suite takes about 6.5 minutes) and `scripts/record.sh --client tour pack-change`, compare, and explain every
   difference from your prediction, including the result of the tests.

Prediction (written before running):

Result and explanation of each difference:

Branch name and commit id:

Agent verdict (one line, agent only):

### 4.3 Debug (`learning-check-final`)

The local branch `learning-check-final` holds one fault, and the agent tells you when it is
ready. Work in your main checkout (the one that has `vendor/` and `clients/sdk/node_modules`
built, as for the lessons); no other worktree holds the branch. Check it out with
`git switch learning-check-final`, run the test suite with
`python3 -m unittest discover -s tests -t .`, and record a fresh trace of a tour or fixture of
your choice, for example `scripts/record.sh --client tour pack-debug` (lesson 02's tour) or
`scripts/record.sh --client server-tour pack-debug` (lesson 03's). When you have answered,
`git switch main` takes you back. Work from the test output and the
trace only. Do not use `git diff` or `git log -p`, and skip any walkthrough note a failing test
prints. Say what is wrong, what in the output and trace shows it, where in the code the cause
is, and how you would fix it.

Answer:

Agent verdict (one line, agent only):

Fault, model answer and verdict (the agent fills this in only after you have answered):

## 5. Open items and accepted limits

Not decisions to accept or overrule, but things the project leaves as they are. Read them; write
`agree` or `object` and a comment if you object. Full texts: Accepted limits in
`specs/phases/08-final-pass/validation.md` and `audits/final-pass-review.md`.

The table lists every limit of behaviour or tooling that phase 8 leaves as it is, and the two items
that were open, ruled provisionally on 2026-12-27 (A57). The limits of method in *Accepted limits* (the CI artifact kept 7 days, hand-written
mutants, phases 3 and 4 reviewed on claim code only, learner-walk agents standing in for
newcomers, the combined check giving evidence across the whole path, phase 8's rows guarded by
G12 from its close) restate the plan's own terms and are not repeated here.

| Id | What is left | Agree / object | Comment |
|---|---|---|---|
| P8-FL-7 | A reply to a server request written by a handler thread at the moment the session closes can start its reader after the wire took its list, so it can print late as the program exits; a window of microseconds, never seen in a run. | | |
| P8-MU-8 | The raw client cannot hang up a close-delimited event stream (neither `Content-Length` nor chunking): after close, a GET stream reader may still run. The tap and the pinned server never produce one, so lessons and tours are unaffected. | | |
| P8-R7-9 | A lone CR that ends a piece of an event stream is held until the next byte, so an event completed by it is recorded after that piece is forwarded; the pinned server writes LF only. | | |
| P8-R7-13 | Without `POLLRDHUP` (anything but Linux) a client hang-up behind a pipelined request is not passed on to the server. | | |
| P8-MU-3 | `tools/mutate.py` does not kill a descendant that cleared the run's tag and also started a session of its own (`setsid`); no phase 8 mutant command does. | | |
| P8-MU-7 | A pid can be reused between the scan and the kill (microseconds), and a daemon started on demand by a mutant command (gpg-agent, ssh-agent) is killed with it; no phase 8 command starts one. | | |
| P8-OPS-1 to P8-OPS-4 | Fixed by A52 (the lock, its queue and priorities, G1-G3 before queuing and the `runs/` cleanup, the status view); listed so you can see what A52 answers. | | |
| P8-OPS-5 | A process a command leaves running with the lock's descriptor (a shell `&` job) keeps the lock after the command ends, as with `flock(1)`; `heavy.py status` now says so. | | |
| P8-OPS-6 | A signal to `heavy.py` in the few microseconds after its command starts stops `heavy.py` without reaching the command. | | |
| `tap --http` leak | A tap killed with SIGKILL leaves the server running: it is in its own process group and, in this mode, watches neither its stdin nor its parent. It holds no TCP port; SIGINT ends it (README, *Troubleshooting*). Accepted as a limit under A57, provisionally. | | |
| Phase 6 Era choice nit | Done under the stand-in decision (A57, register row 2026-12-27): the *Era choice* and *Envelope* bullets and walkthrough 06 now say that any message with no version claim pins the 2025 era. Listed so you can see it, and object if you want it otherwise. | | |

## 6. Close

- Total time spent:
- Anything the pack asked that you could not answer, or that was unclear:
- Signed: (initials, date)
