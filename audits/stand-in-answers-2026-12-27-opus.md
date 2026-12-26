> Answers of an agent (opus) standing in for the owner on 2026-12-27, not the owner's answers; the text below is unchanged (A57).

# Stand-in for the owner, Opus: answers to Q1 to Q5

2026-12-27, read on `main` at `01ed03a`. Written by an agent standing in for the owner on the
owner's instruction of the same date. It is advice for the controller to weigh. It is not the
owner's own answer, mark or approval, and nothing here fills a cell of `audits/owner-review-pack.md`.

Not opened: the branch `learning-check-final`, the agent's memory, the held part 4 material of the
rehearsal, the other stand-in's report. Not run: the gate, the test suite. What I ran was small and
outside the repository: scripts that drove the pinned server directly, and the real tap with its
trace in a scratch folder. Every process I started was stopped.

| Q | Decision | Confidence |
| --- | --- | --- |
| Q1 | Accept the leak as a limit. Correct its stated cause and add a README troubleshooting line. No change to `tap/http.py`. | medium |
| Q2 | Yes, name it, more widely than the pack says. Correct the *Envelope* bullet and walkthrough 06 too. | high |
| Q3 | Overrule none of the 32. A53 broke a stop point, and A49 to A53 need a register row they do not have. | high on the outcomes, medium on the form of the row |
| Q4 | Agree to all, with two objections of wording (the leak's cause; the Era choice nit). | high |
| Q5 | Stand-ins can settle part 1 provisionally and part 5. They cannot do the rubric, J rows, learning check, D16 reveal or the tag approval. Phase 8 stays open; no `lesson-08`, no `v1.0.0`. | high |

## Q1. The `tap --http` leak

**Decision: accept as a limit, and document it for the learner.**

### What I measured

The real tap in front of the real server, then SIGKILL to the tap:

| Question | Result |
| --- | --- |
| Does the server survive? | yes, still alive 3 s later, about 103 MB resident |
| Does it hold a network port? | no TCP listener (`ss -ltnp`); only its Unix socket, in a directory of mode 0700 |
| Does it block the next recording? | no: a new tap on the same port started and stopped normally |
| What else is left? | the private temporary directory |
| Can the learner end it? | yes, SIGINT ends it at once |
| **Would a pipe on stdin fix it?** | **no**: started with a stdin pipe that was then closed, the server was still running 4 s later |
| Would `PR_SET_PDEATHSIG` fix it? | yes: the server was gone within 2 s of its parent's SIGKILL (Linux only) |

### The recorded cause is misleading

The pack (`audits/owner-review-pack.md:281`), `audits/final-pass-review.md:1278` and *Accepted
limits* (`specs/phases/08-final-pass/validation.md:394-397`) all explain the leak by the server
getting nothing on stdin (`tap/http.py:692`). That reads as if giving it a stdin would fix it. It
would not: in `streamableHttp` mode the server never reads stdin and only handles SIGINT
(`vendor/servers/src/everything/transports/streamableHttp.ts`, `startStreamableHttpServer`). The
stdio server ends on end of file; this one has nothing to end on.

### Why accept

- The harm is small: one idle process, no port, no exposure, nothing blocked. Ctrl-C, SIGTERM,
  SIGHUP and SIGQUIT are all forwarded, so only an outright kill does this.
- RP4 fixes a minor "only when the fix is cheap or the finding touches claim code"
  (`specs/mission.md:90-91`). This is not claim code: phase 7 names the SSE parser, the forwarder,
  the record order and the header rule, not the lifecycle.
- The fix works on Linux only and leaves the temporary directory, so a limit stays on the list
  either way.
- It would put `ctypes` and `preexec_fn` into a file learners are asked to read.
- It would change product code after the D17 review and just before the sitting.

### What to do now

1. Reword the limit in *Accepted limits*, no longer "Open, owner decision": "Under `tap --http` a tap killed with SIGKILL leaves the server running: it is in
   its own process group and, in this mode, watches neither its stdin nor its parent. It holds no
   network port; SIGINT ends it."
2. Add to README *Troubleshooting*: "If an HTTP recording's tap was killed outright (`kill -9`, out
   of memory), its server keeps running, with no network port. Find it with
   `pgrep -af 'index.js streamableHttp'` and end it with `kill -INT <pid>`."

Neither edit touches `tap/http.py`, so no mutation run is needed.

### If the controller chooses to fix it instead

- In `run_http`, on Linux only, pass a `preexec_fn` that calls `prctl(PR_SET_PDEATHSIG, SIGINT)` and
  then exits if `os.getppid()` is no longer the tap (the tap died first). It is safe there: no
  thread has started yet, and the main thread, whose death triggers the signal, lives as long as
  the tap.
- **Test trap:** `tests/fake_servers/http_upstream.py` already exits when its parent goes
  (`exit_with_parent`), so a test that uses it passes without the fix. The test needs an upstream
  without that watch, or the real server.
- It amends phase 7 D2, so it needs a register row and a C row.
- The re-run costs less than recorded: 0 of the 102 `tap/http.py` mutants lie in `run_http`, and
  each still matches exactly once. `tools/mutate.py --check` would show they still apply; running
  the 102 again would be caution, not a need.

**If this is wrong:** someone whose tap is killed outright has an idle process to find. The README
line covers it, and the fix can be made later at the same cost.

## Q2. The Era choice bullet

**Decision: yes, name it.** The gap is wider than the pack says, and one neighbouring sentence is
false as written.

### What the pinned source does

`vendor/servers/node_modules/@modelcontextprotocol/server/dist/stdio.mjs`:

- `classifyOpeningMessage` (line 235) returns `legacy`, reason `no-claim` (line 247), for **any**
  message without a claim. It runs before the `server/discover` check (line 443), and on
  notifications as well as requests.
- A "claim" is the key `io.modelcontextprotocol/protocolVersion` in `params._meta`
  (`hasEnvelopeClaim`, `src-Cqbh3MYc.mjs:4267`). A `_meta` without that key is no claim.
- The `legacy` case (line 505) discards a probe instance (line 511) and pins the 2025 era.

### What the server did

Measured over stdio on the project's Node, 24.22.0 (as were the Q1 results). "2025 shape" means no
`resultType`; the list has 16 tools, not 22.

| Opening | Result |
| --- | --- |
| bare `tools/list`, then `tools/list` claiming 2026 | both answered in 2025 shape; a later discover gets `-32601` |
| bare `ping`, then `tools/list` claiming 2026 | 2025 shape |
| **bare `server/discover`**, then `tools/list` claiming 2026 | `-32601`, then 2025 shape: it pinned 2025 |
| **bare notification**, then `tools/list` claiming 2026 | 2025 shape: a notification pins too |
| discover 2026, then bare `tools/list` | 2025 shape: the probe does not protect the era |
| `_meta` holding only a `progressToken` | 2025 shape |
| claim without `clientCapabilities`, then a good 2026 request | `-32602`, then 2026: pinned nothing |
| claim of `2099-01-01`, then `initialize` | `-32022`, then 2025-11-25: pinned nothing |
| `tools/list` claiming 2026, then bare `tools/list` | 2026, then `-32602` |

### The false neighbour

The *Envelope* bullet says "A request without `_meta` gets `-32602`"
(`specs/phases/06-era-2026/requirements.md`, recon section). That holds only once 2026-07-28 is
pinned. Before the pin the request is served and pins 2025. So this is more than the "omission, not
a contradiction" that the pack records.

### Wording

*Era choice*, replacing "the first other message pins: ... and pins nothing":

> the first message that is not such a probe pins: an `initialize` without a valid envelope, or any
> other message with no version claim (no `io.modelcontextprotocol/protocolVersion` in
> `params._meta`), → 2025 era, whatever it is (a bare `tools/list`, `ping`, `server/discover` or
> notification, after a probe too); a request whose envelope is complete and claims `2026-07-28` →
> 2026-07-28; a request (not `initialize`) that claims a version but lacks a required envelope key
> is refused `-32602`, one claiming another version `-32022`, and neither pins.

*Envelope*, first sentence:

> Once 2026-07-28 is pinned, a request without `_meta` gets `-32602` (before that it is served as
> 2025 traffic and pins that era, see *Era choice*); one that claims the version without
> `clientCapabilities` gets `-32602` either way.

Walkthrough 06, `## source-tour` step 2 (`docs/walkthrough/06-era-2026.md:77`), replacing "an
`initialize` without an envelope pins the 2025 era":

> a message with no envelope pins the 2025 era, whether it is `initialize` or something else (a bare
> `tools/list` is answered as 2025 traffic, even after a discover)

The walkthrough matters most: phase 6 J2 asks the owner whether that text makes clear "what pins a
connection's era" (`audits/owner-review-pack.md:110`). Fix it before the sitting.

It needs one new register row, naming both files, since phase 6 is closed and learner text cannot
carry a pointer (C10). The pattern is the row of 2026-12-18. The changed wording is not covered by a
test; run the gate as for any doc edit.

**If this is wrong:** a more detailed sentence than a reader needs, in a recon section. Nothing
depends on the old wording.

## Q3. Decisions A23 to A54

**Decision: overrule none.** 32 rows: 22 checked against code, tests, specs or a run; 10 accepted
on the record alone.

- **Checked (22):** A26, A27, A28, A31, A32, A33, A34, A36, A38, A40, A42, A44, A45, A46, A47, A48,
  A49, A50, A51, A52, A53, A54. "Checked" means the main claim was found where the row says, not
  that every clause was re-tested.
- **On the record (10):** A23, A24, A25, A29, A30, A35, A37, A39, A41, A43. These are process
  choices, now history, or superseded by later rows.

Some of the checks: A31, `check_claims.py --phases 02 04` now exits 2 and `scripts/gate.sh:110`
lists 02 to 07; A42, the server under the tap has no TCP listener; A47, `ci.yml` uploads only the
two files, on failure, for 7 days; A49, `tap/http.py:460-464`; A51, `duration` 4 and `steps` 2 in
all three tours.

### Doubts

**A53 (mutation re-runs past the cap): accept the result, object to how it was decided.** RP6 says
that when the budget is spent "the work stops and a register row records why, instead of another
round starting; the owner decides what follows" (`specs/mission.md:101-103`). Phase 8 lists "a budget
cap reached with work left" as a stop point (`requirements.md:455`). The agent did not stop, and
`specs/mission.md` has no row about it. Dropping the re-runs would restore verdicts known to be
wrong, so the results stay. The breach should be recorded as an RP7 override that names RP6 and
phase 8.

**A49, A50, A51, A52: accept, but the register row is missing.** Each changes or departs from an
approved D record, and the register mentions none of them (nor A48 or A53). The delegation row of 2026-10-21
asks for one: "a decision that changes a requirement, validation row or gate also gets its own
register row".

| Row | What it changes |
| --- | --- |
| A49 | phase 7 D1 lists `http-end` for streams only. C120 already says a register row is "written if the owner accepts it" |
| A50 | phase 7 D8, *Sending*: the next POST now waits up to 10 s for the answer to a POST that carried no request |
| A51 | phase 2 D3, phase 5 D2 and phase 6 D6 say "the same call" is cancelled. It is now a different call (4 s, not 1 s), so those records are out of date |
| A52 | phase 8 D8, line 187: a mutant whose text is missing or ambiguous is an error and is not run. The whole run is now refused with exit 2 |

One register row can cover A49 to A53. C203 and C206 call A50 and A51 a "register row"; they are A
rows, and that wording should be fixed at the same time (D17-7 fixed the same slip for A49).

**A34 to A39: a gap in the record.** These six rows have three cells, not six: no confidence, no "if
wrong", no way back. The pack says all of that is there "in full" (`owner-review-pack.md:23-24`).
All six followed direct owner instructions, so I accept them. Correct the pack's sentence.

**A36 is superseded in part.** It let the project be called complete with the learning check open.
The row of 2026-11-14 reversed that. Accept it as history only; it is no basis for tagging now.

**If this is wrong:** an accepted decision the owner dislikes stays in force until the sitting. Each
is reversible, and the register row would say the ruling was delegated.

## Q4. The part 5 limits

| Item | Ruling |
| --- | --- |
| P8-FL-7, P8-MU-8, P8-R7-9, P8-R7-13 | agree |
| P8-MU-3, P8-MU-7 | agree |
| P8-OPS-1 to P8-OPS-4 (fixed), P8-OPS-5, P8-OPS-6 | agree |
| `tap --http` leak | agree to leave it; **object to the stated cause** (Q1) |
| Phase 6 Era choice nit | **object to leaving it**, and to "an omission, not a contradiction" (Q2) |

Checked for these: the pinned SDK writes events with LF only (`dist/index.mjs:208`, `:671-673`), so
P8-R7-9 cannot arise from it; the README already says macOS is untested (line 32), which covers
P8-R7-13; the mutation and lock limits touch development tools only.

**If this is wrong:** a rare late print, or a stray process in a developer's mutation run. No lesson
or tour is affected. Confidence high.

## Q5. Stages F and G, the close and the tag

**Decision: stand-ins settle decisions; they cannot supply evidence about the owner. Phase 8 stays
open and `v1.0.0` is not tagged.**

### The text I rely on

- The phase's objective: "the owner has judged the teaching and shown, in one combined learning
  check, that they can explain, change and debug the system" (`requirements.md`, *Learning
  objective*).
- D15: "Only the owner writes answers" (`requirements.md:340`). LP6: "only the owner writes the
  answers" and "The *change* answer is a commit the owner authors" (`specs/mission.md:147-148`).
- Register row 2026-11-14, learning check superseded: "`v1.0.0` is tagged only after it is answered"
  (`specs/mission.md:215`).
- D19: "The owner approves the list and the tags in one answer (the third touchpoint, a stop point)"
  (`requirements.md:386-387`).
- Not done if "`v1.0.0` is tagged before the owner approves the disposition and the tag", or if the
  fault or its answer is in a committed file "before the owner has answered" (`validation.md:145-147`).
- *Accepted limits*: "Learner-walk agents stand in for newcomers; the owner's sitting is the human
  check" (`validation.md:383`).

### Why today's instruction does not cover it

The instruction covers places where the project needs the owner's **input**: a choice someone must
make. The learning check is not a choice. It measures what the owner has learned, and an agent's
answer measures something else. The rehearsal said so: "Neither replaces the sitting"
(`audits/owner-sitting-rehearsal.md:64-65`).

The project has met this twice. In A35 an agent did the phase 2 check on the owner's instruction, and
it "does not close the owner's check". In A54 two agents rehearsed this sitting, and it "answers
nothing in the pack". A54 also names what would change that: "at the owner's word ... treat SIM-A's
pack as the owner's answers". Today's instruction does not say that.

The owner can drop the condition, as they did on 2026-10-21 before restoring it on 2026-11-14. Both
times it took an explicit decision about the check itself. A general instruction should not be read
as a third.

### What can and cannot be settled

| Part | Through stand-ins? | Why |
| --- | --- | --- |
| Part 1, A23 to A54 | provisionally | They are decisions. But agents approving an agent's decisions is weak review, so record them as delegated and open to overrule, as A2 and A3 were. C19 still needs the owner's marks |
| Part 5, Q1 and Q2 | yes | Reversible, in-scope choices |
| Part 2, J rows | no | Most ask "can you explain" or "can you predict". An agent can check the factual half (citations hold, traces match), as evidence beside the row |
| Part 3, rubric | no | It records a person's stalls and scores. The agent walks (D13) are already done |
| Part 4, learning check | no | D15, LP6; the *change* answer must be the owner's own commit |
| D15 verdict lines, D16 reveal | no | They follow the owner's answers. An early reveal spoils the exercise for good |
| D19 triage | in part | Triage the rehearsal and stand-in findings now. The final list needs the owner's own comments |
| D19 approval, `lesson-08`, `v1.0.0` | no | A named stop point, outward-facing, and its precondition is unmet |

### What should happen now

1. Phase 8 keeps `Status: open`. Stages A to E are closed, F is open, G has not started.
2. Create neither tag, and no substitute such as `v0.8.0`: a version tag is made at the owner's
   request (row 2026-10-23).
3. Record both reports, the controller's evaluation and the rulings in a file of their own, with a new
   A row and a register row that says "decided under the owner's delegation of 2026-12-27, open to
   overrule". Leave the pack's answer cells empty and add one line pointing to the record.
4. Apply Q1 to Q3 and any rehearsal nits now, and close them on a passed CI run (D2).
5. Then have whoever holds the fault re-cut `learning-check-final` from the final `main`. Stage E
   asks that "the fault is the only difference from `main`" (`validation.md`, Stage E, D16), and any merge
   breaks that. I did not look at the branch, so I cannot say whether it is current.
6. Prepare Stage G without closing it: `CHANGELOG.md` has an empty `[Unreleased]` section although
   phase 8 has merged a great deal. Fill it now; D19 renames it to `[1.0.0]`.
7. Do not take `check_claims.py --phases 08` as proof that the phase is done. It already prints
   `claims: ok`, because C19 names files that exist; it cannot see that the owner's cells are empty.
8. Leave the owner a short note: parts 1 and 5 are ruled provisionally and need a glance; parts 2, 3
   and 4 are theirs. To close without the sitting, they need to say so about the learning check and
   the tag by name.

This needs no waiting. The lab is usable today, and the README says the lessons are built and checked.

**If this is wrong:** if the owner did mean stand-ins to close the phase, the cost is one more message
from them. The opposite mistake costs more: a public `v1.0.0` that claims a check the owner never did,
and a debug exercise spoiled for good.
