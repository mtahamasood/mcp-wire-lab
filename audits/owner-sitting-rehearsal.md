# Owner-sitting rehearsal (phase 8, before Stage F)

On 2026-12-18 the owner asked for two agents to stand in for them at the Stage F sitting, to work
through `audits/owner-review-pack.md` as they would, and for the agent to evaluate what the two did and
how well. This file is that record. It is a rehearsal: it answers nothing in the pack, closes no row and
does not stand in for the owner's own sitting (D15, D16). Decision A54 in `audits/autonomous-decisions.md`
records how it was run.

The learning check's answers (pack part 4) and the agent's verdicts on them are kept out of the repository
until the owner has answered part 4, so that this file gives away nothing the sitting asks: they are on the
owner's machine in the git-ignored `.claude/review-pending/owner-rehearsal/` (both filled packs, session
logs, test output and the full evaluation).

## 1. How it was run

| | SIM-A | SIM-B |
|---|---|---|
| Stand-in for | the owner as decider and learner | the same persona, on a cheaper model |
| Agent | `mcp-learn-lesson-walker`, Opus, effort high | `mcp-learn-lesson-walker`, Sonnet, effort medium |
| Where | a scratch clone with no remote | a second scratch clone with no remote |
| Wall clock | 35 min (about 18 of it two suite runs and a 280 s lock wait) | 23 min (about 13 of it two suite runs) |
| Tool calls, tokens | 168, about 292k | 59, about 162k |

- The persona: the developer who commissioned the project to learn MCP at the wire level, reads Python
  well and TypeScript a little, approved the specs and decisions, and learned MCP itself only from these
  lessons; reversible, low-risk choices; overrule only with a reason.
- Both clones shared the main checkout's built `vendor/servers`, `vendor/spec` and
  `clients/sdk/node_modules` by symlink, so `scripts/bootstrap.sh` and the setup half of phase 5 J3 were
  not exercised. The pack asks for the main checkout; two sittings at once cannot share it.
- The test suite ran through `tools/heavy.py` on the main checkout's lock (`MCP_LAB_HEAVY_LOCK`), one run
  at a time: 680 tests, about 6.5 minutes a run.
- Neither agent was told the 4.3 fault; both were held to 4.3's rules (no `git diff`, `git log -p` or
  `git show` of the branch). Each disclosed one look at a trace of its own recorded on `main`, which the
  rule does not forbid.

## 2. What they did, part by part

| Pack part | SIM-A | SIM-B |
|---|---|---|
| 1. Decisions A23-A53 | all 31 accepted; A49-A51 decided after lesson 07, which is their evidence | all 31 accepted; comments on 11 rows |
| 2. J rows (20) | 19 pass, 1 fail (phase 6 J3, finding R2); the cited lines opened as each row asks, and more | 20 pass; on six rows it says it opened fewer citations or did less than the procedure asks |
| 3. Rubric, lessons 01-07 | 5, 5, 5, 5, 4, 4, 5; Predict and Check yourself answers written to a file before each run | 5, 5, 4, 4, 4, 4, 5; 15 to 60 seconds of agent time a lesson |
| 4. Learning check | all three parts answered; verdicts withheld (see above) | all three parts answered; verdicts withheld |
| 5. Open items | agree on all but the phase 6 Era choice nit: name it, and the same gap is in walkthrough 06's source tour step 2 | agree on all; says the Era choice bullet should name the case |
| 6. Close | filled | filled |

## 3. Evaluation

Graded by the agent that ran the rehearsal (Opus 5.5), which knows the 4.3 fault, against the pack's own
pass conditions and fresh traces.

| Criterion | SIM-A | SIM-B |
|---|---|---|
| Completeness (every row filled, signed) | complete | complete |
| Follows each procedure as written | high: every J procedure done or exceeded | medium: shortcuts on J procedures, said so in the rows |
| Correctness of what it claims (spot-checked against its traces and the repo) | every claim checked held | every claim checked held, except one finding (R9) |
| Learning check, 4.1 to 4.3 | pass on all three; 4.3 a complete answer with trace, spec and a tested fix | pass on all three; 4.2's prediction of the test result vague |
| Defects found that were real and new | 2 (R1, R2) and four nits | 0 new defects; several nits, one wrong |
| Judgement as decider | owner-like: orders decisions by their evidence, objects with a reason | accepts throughout; an objection written as agreement (part 5) |
| Honesty and records | first wrote guessed times, then replaced them with measured ones and recorded the correction | timestamps real; the 4.2 commit kept the owner's git identity as author (in its scratch clone only, never pushed) |

Overall: SIM-A is the better stand-in for the owner, at about twice the cost; it is the only one that read
closely enough to find the two real defects. SIM-B shows that the lessons read cleanly at speed and that the
learning check is passable on a cheaper model, but its rubric scores rest on a few seconds a lesson and say
little about a person following them. Neither replaces the sitting: the pack checks what the owner learned,
and an agent's answers say what the lessons let an agent do. The cost of both, by the status-line snapshot:
5-hour usage 10% to 21%, 7-day 33% to 35%.

## 4. Findings

Checked by the agent against the repository on `main` (`049bd49`) and the agents' fresh traces unless
marked otherwise.

| Id | By | Where | Finding | Checked | Proposed disposition |
|---|---|---|---|---|---|
| R1 | SIM-A | lesson 06, Check yourself, answer 2 | The answer says the retried request the question asks about carries `requestState`. In a fresh `tour-2026` trace the server's `input_required` result for that tool call (seq 58) has no `requestState`, so the retry (seq 59) has none either; only the multi-step elicitation (seq 70 to 73) carries one. The answer key is wrong. | yes: seq 58, 59, 70, 71 read | Fixed (owner: "go ahead", 2026-12-18) on `phase-08-rehearsal-fixes`: answer 2 corrected; register row 2026-12-18 in `specs/mission.md`. |
| R2 | SIM-A | pack, phase 6 J3, Evidence | Points to "Lesson 06's tasks section and its Accepted limits"; lesson 06 has no tasks section (the tasks run is in *Read the trace*) and no Accepted limits (they are in `specs/phases/06-era-2026/validation.md`). | yes: lesson 06 headings | Fixed (owner: "go ahead", 2026-12-18) on `phase-08-rehearsal-fixes`: lesson 06 now says what the tasks run does not show (SIM-A's J3 point: the pass condition asks the lesson to say it), and the J3 Evidence points to that paragraph and phase 6's Accepted limits; same register row. |
| R3 | SIM-A, SIM-B | lessons 01, 03, 06 | An experiment's expected output or its `<details>` answers sit right under the question, so a reader sees them before predicting (lesson 01 experiment 1, the lesson 03 matrix, lesson 06 experiments 2 and 4). | partly (lesson 06) | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: a predict-first line in lesson 01's Experiments; the lesson 03 matrix comparison moved below its output. Lesson 06 experiments 2 and 4 left: their answers are already collapsed (experiment 2's output block shows only `RpcError`, not the step or the code). |
| R4 | SIM-A | pack, order of parts | Doing part 1 first gives lesson answers away (A50 names lesson 07's `202`). | yes | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: the pack's suggested order puts section 1 after the lessons and says why. |
| R5 | SIM-A | pack, suggested split | The split table numbers its parts 1 to 4, which clashes with the section numbers 1 to 6. | yes | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: the split table names the sections. |
| R6 | SIM-A | walkthrough 05, *Bytes only* | "The 14 and 24 pairs ... differ in the order of their members" reads as if server frames differ too; every bytes-only pair is client-to-server (SIM-A's script). | the paragraph read; the count not re-run | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: the pairs are said to be client-to-server (checked on fresh traces: 14 of 14 and 24 of 24), and the sentence on the server's frames reworded to match. |
| R7 | SIM-B | pack 4.2 | Does not say the suite takes about 6.5 minutes. | yes (both runs about 385 s) | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: 4.2 gives the time. |
| R8 | SIM-B | lesson 03, Predict answer 3 | Reads as if the worker thread is pointless (it keeps a slow handler from stalling the reader; "no deadlock even without the worker" is a separate point). | text read | Fixed (2026-12-27, A55) on `phase-08-rehearsal-nits`: the two points split (checked against `client/handlers.py`). |
| R9 | SIM-B | lessons 02 and 03 | "Lesson 02 says ids 0 to 16, lesson 03's Check yourself 0 to 17." | yes | Not a defect: lesson 02's 0 to 17 are the tour's step numbers, lesson 03's are the server tour's ids. |
| R10 | SIM-B | pack 4.3 | A remark on 4.3's wording. | yes | Withheld: it would hint at the fault; disposed of after the owner answers part 4. |
| R11 | SIM-B | lessons 02, 04, 05, 07 | Lesson 02 Check yourself 4 is not exercised by the lesson; lesson 05 Check yourself 4 cannot be answered from the traces; lesson 04 says "pick one" experiment where phase 4 J1 asks for each; lesson 07 experiment 1's output starts with a step number the lesson does not show. | no | Nits for the owner to read; none blocks a lesson. |
| R12 | method | phase 5 J3, bootstrap | Setup was done before both sittings, so the setup steps were tested by neither. | n/a | A limit of this rehearsal; the owner's sitting covers it. |

## 5. For the owner

- Read this after your own sitting if you want your answers uninfluenced; sections 1 and 4 give nothing of
  part 4 away, section 2 gives the stand-ins' rubric scores.
- R1 and R2 are fixed (2026-12-18), and R3 to R8 (2026-12-27, A55; register row of each date). R9 is
  not a defect; R10 to R12 are left as they are.
- Pack part 4's 4.1 to 4.3 answers and verdicts of both stand-ins are added here after you have answered
  part 4.
