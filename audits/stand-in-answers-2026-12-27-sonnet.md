> Answers of an agent (sonnet) standing in for the owner on 2026-12-27, not the owner's answers; the text below is unchanged (A57).

# Stand-in ruling (Sonnet), 2026-12-27, main at 01ed03a

A stand-in's answers, not the owner's. Nothing in `audits/owner-review-pack.md` was filled, the
learning check was not attempted, and `learning-check-final` was not opened. Read-only; the gate and
the test suite were not run. Two small live probes of my own ran from the session scratchpad
against the built pinned server (Q1, Q2); the processes they started were stopped.

## Q1. The `tap --http` leak

**Decision: accept as a limit in `tap/http.py`; do not fix it now. Separately, fix the one path where
the project's own tooling triggers it (`tools/check_lessons.py`).**

Reason:
- The server has no stdin (`tap/http.py:692`) and is in a process group of its own
  (`tap/http.py:697`). It survives only a SIGKILL of the tap; SIGINT, SIGTERM, SIGHUP and SIGQUIT are
  forwarded (`tap/http.py:679-686`). The leftover listens on a Unix socket in a private directory, on
  no network interface (`tap/http.py:6-8`, `664`).
- A learner following lesson 07 stops the tap with SIGINT (`docs/lessons/07-streamable-http.md:198`,
  `:188` gives the recovery command). The test leak this once caused is already fixed (P8-R7-3,
  `e211e4f`).
- A fix adds process-lifecycle code to the file that teaches the HTTP proxy, needs a test, a C row and
  a re-run of 102 `tap/http.py` mutants (`audits/mutation-final-pass.md:207-211`), and moves `main`
  under the sitting and under the final fault branch. It buys nothing the mission asks for
  (`specs/mission.md:7-9`).
- **New, verified.** `tools/check_lessons.py:110` SIGKILLs a block's process group. The server is not
  in that group. I started `tap --http` in a background job inside a session of its own, SIGKILLed the
  group as the checker does, and the tap died while the server stayed alive 2 s later. So a lesson 07
  block that times out (or fails before its `kill`) leaves a server behind on the gate machine, and
  C142's "leaves no process behind" (`specs/phases/08-final-pass/validation.md`, row C142) is not true
  for `tap --http`. Its test (`tests/test_lessons.py:232`) uses a child that stays in the group.
  This needs no change to claim code: have `check_lessons` also kill what is left in the block's
  session, as `tools/mutate.py` does (C173), with a test; C142 is `not claim code (RP3)`, so no
  mutation re-run. CI hides it because the runner reaps orphans.

If the owner later wants the product fix: a watchdog that outlives the tap (a small child in its own
session reading a pipe from the tap; on end-of-file it kills the server's group and removes the
temporary directory). It works on Linux and macOS. `PR_SET_PDEATHSIG` is shorter but Linux only, and
the README supports macOS too (A12). Giving the child a stdin pipe does nothing: the HTTP server does
not read stdin.

Also worth doing with the records change: add the harness path to the limit's wording, and one
Troubleshooting line in `README.md` (`README.md:126`) on stopping a leftover server.

Confidence: medium-high on accept; high on the harness finding.
If wrong: idle `node` processes and temporary directories accumulate on a learner's or developer's
machine until killed or rebooted. No data or network exposure beyond the same user.

## Q2. The phase 6 *Era choice* bullet

**Decision: yes, correct it, and widen it: it is about any message without a protocol-version claim,
notifications included. Correct the walkthrough too.**

Checked against the pinned `@modelcontextprotocol/server` 2.3.1, `dist/stdio.mjs`:
- `classifyOpeningMessage` (`:235-270`): `initialize` without a valid modern envelope is legacy;
  otherwise any message with no claim (`:245`, no `io.modelcontextprotocol/protocolVersion` in
  `params._meta`) is legacy.
- `processMessage` (`:427`), `case "legacy"` (`:505`) does not require a request; after a
  `server/discover` probe it discards the probe instance (`:511`) and pins 2025. A claim-bearing
  *notification* after a probe is delivered without pinning (`:480`).

Measured live (stdlib script, built server, stdio):

| Sent first | Then | Result |
| --- | --- | --- |
| `tools/list`, no `_meta` | modern `server/discover` | 2025 result, then `-32601` |
| `notifications/cancelled`, no envelope | modern `tools/list` | served as 2025 (no `resultType`) |
| modern discover, then that notification | modern `tools/list` | served as 2025 |
| `server/discover`, no `_meta` | modern `tools/list` | `-32601`, then 2025 result |
| claim without `clientCapabilities` | claimless `ping` | `-32602`, then 2025 result (nothing pinned by the first) |
| modern `tools/list` (pins 2026) | `tools/list`, no `_meta` | `-32602` |

So the bullet's "the first other message pins: `initialize` without an envelope..." list
(`specs/phases/06-era-2026/requirements.md:27-33`) omits the case, and the *Envelope* bullet next to
it (`:43`, "A request without `_meta` gets `-32602`") is true only after a 2026 pin.

Wording for `requirements.md:29-33`:

> a `server/discover` claiming `2026-07-28` only probes (an `initialize` without an envelope after it
> still gets the 2025 era). The first other message pins: an `initialize` without a valid 2026
> envelope, or any other message, request or notification, whose `params._meta` has no
> `io.modelcontextprotocol/protocolVersion` → 2025 era (a `server/discover` without one included,
> which is then answered `-32601`; after a probe, such a message discards the probe); a request whose
> envelope claims `2026-07-28` → 2026-07-28; one claiming another version is refused `-32022`, and one
> with a claim but a malformed envelope `-32602`, and neither pins anything.

For `:43`: "On a connection pinned to 2026-07-28 a request without `_meta` gets `-32602` (before the
pin it pins the 2025 era instead); without `clientCapabilities`, `-32602`."

Learner text (matters more than the closed record): `docs/walkthrough/06-era-2026.md:35` says the era
"is pinned by its first request other than `server/discover`", and step 2 of the source tour
(`:74-80`) lists only `initialize` and claiming requests. Suggested for `:35`: "A stdio connection is
pinned by whichever comes first: a request other than `server/discover` whose `_meta` claims
2026-07-28 (2026-07-28), or any message with no claim, a notification included (2025)."

One new register row covers both (and points to the 2026-11-25 correction). Run the gate: walkthrough
wording can break tests that anchor on phrases.

Confidence: high. If wrong: a closed record and a walkthrough gain an inaccurate rule; reversible by a
new row. If left alone: a learner believes a notification cannot pick the era; typing one in manual
mode after the discover silently turns the connection into a 2025 one.

## Q3. Decisions A23 to A54

32 rows. **15 checked against evidence** (A27, A28, A31, A32, A33, A42, A45, A47, A48, A49, A50, A51,
A52, A53, A54); **17 accepted on the record alone** (A23-A26, A29, A30, A34-A41, A43, A44, A46).
Accept 28 outright. Doubts or conditions on four:

| Row | Ruling | Reason and evidence | Confidence | If wrong |
| --- | --- | --- | --- | --- |
| A49 | **Accept**, with its promised paperwork | Code does it (`tap/http.py:452-464`), test-backed (C120), and walkthrough 07 already says it (`docs/walkthrough/07-streamable-http.md:28-31`). But C120 says the register row is written "if the owner accepts it", and phase 7 D1 still gives `http-end` for streams only (`specs/phases/07-streamable-http/requirements.md:92-99`). Write both. | high | a reader of D1 does not expect the record |
| A51 | **Accept**, with a register row | Code is as described (`client/tour.py:29-34`, `clients/sdk/src/tour.ts:16`, `era.ts:25`). Three specs still say the cancelled call is "the same call again" after a `duration` 1 call: phase 2 `requirements.md:70-72`, phase 5 `:83-84`, phase 6 `:258-260`. No register row names the change. | high | spec and tours disagree; a later rebuild restores the race |
| A52 | **Accept** behaviour, with a register row | It departs from D8's text (A52 says so); `specs/phases/08-final-pass/requirements.md:186-187, 193-195` still says error row and exit 1. `audits/autonomous-decisions.md:3-6` says spec-level decisions also get a register row; this one has none. | high | approved spec and tool disagree |
| A53 | **Overrule in part.** Keep the re-run verdicts in the reports; do not accept the precedent | The cap was a stop point: "When a cap is reached with work left, the work stops and a register row records why; the owner decides" (`requirements.md:437-440`, also `:455`; `specs/mission.md:99-103`). RP7 (`:105-106`) makes an override a register row naming rule and phase. Write it now. Dropping true verdicts would only make the record worse. The git log also shows extra review rounds on the mutation and lock branches (`9cbb720` rounds 1-3, `b5793f7` rounds 1-2, `fcf7225` rounds 1-2) that the budget's review line (`requirements.md:433-434`) and RP2 do not provide for; I found no register row for them, and A53 covers mutation runs only. Name them in the same row. | medium | if the owner meant caps as soft targets, one unneeded row |

Checked and accepted without condition: A27/A28 (`scripts/record.sh`, final lines: warning, client
status kept), A31 (`scripts/gate.sh:110`, `tools/check_claims.py:141-142`), A32/A33
(`client/handlers.py:183-193` against `vendor/spec/.../2025-11-25/client/elicitation.mdx:700` and
`roots.mdx:144`; A33's "no capability at all is also `-32602`" is a reading, not spec text, but a
sound one), A42 (private Unix socket, `tap/http.py:664-697`), A45 (bound 30 s,
`tests/test_client_wire.py:285`), A47 (artifact: two file patterns, failure only, 7 days,
`.github/workflows/ci.yml`), A48 (`clients/sdk/src/order.ts:43-53`), A50 (`client/http_wire.py:233`,
`client/server_tour.py:85`), A54 (`audits/owner-sitting-rehearsal.md:3-7`).

## Q4. Part 5 limits

**Agree with all of P8-FL-7, P8-MU-8, P8-R7-9, P8-R7-13, P8-MU-3, P8-MU-7, P8-OPS-1 to P8-OPS-4,
P8-OPS-5 and P8-OPS-6.** No objections. The last two table rows are Q1 and Q2. Each is a
microsecond window, a case the pinned server never produces, or development tooling.
Confidence: medium-high (accepted on the record; not re-reproduced). If wrong: a rare hang or a
stray process in development, or a late print at exit.

One omission from the table, not an objection to a row: the harness path of the `tap` leak (Q1).

## Q5. Stages F and G

**Decision: stand-ins may settle the decisions; they cannot produce the owner's evidence. Phase 8 does
not close and `v1.0.0` is not tagged.**

Spec text relied on:
- D18: "The owner, in one sitting of about 3–4 hours ... follows each lesson 01–07 as a learner and
  fills its rubric; does the combined learning check; marks the J rows; accepts or overrules A23–A46
  (and A47 onward)." (`requirements.md:373-375`)
- D15: "Only the owner writes answers. The agent checks each answer against a fresh trace" (`:340-341`)
- Register row 2026-11-14, learning check superseded: "`v1.0.0` is tagged only after it is answered"
  (`specs/mission.md:215`)
- D19: "The owner approves the list and the tags in one answer (the third touchpoint, a stop point)."
  (`:385-387`); stop points include "pushing a tag before the Stage G approval" (`:452-453`)
- Not done if "`v1.0.0` is tagged before the owner approves the disposition and the tag"
  (`validation.md:146-147`)
- Roadmap exit: "the owner has filled the rubric ... answered the combined learning check, marked the
  J rows of phases 2–7 and ruled on A23 onward" (`specs/roadmap.md:32`)

**Can be settled through stand-ins** (under the 2026-12-27 instruction, which delegates the owner's
*input*; recorded as a stand-in's ruling, reversible, never in the owner's cells):
- Part 1 decisions (A23 onward) and part 5 (agree/object, Q1, Q2).
- Pack wording nits such as R4, R5, R7 of the rehearsal.
- D19-style triage of what these rulings raise, and applying those fixes with their register rows and
  a passed CI run.
- Checks of fact inside J rows (do the cited lines say what is claimed), kept as agent evidence, not as
  a J verdict.

**Cannot:**
- The lesson rubric and the J rows: they ask what the owner could follow, explain and predict. A
  stand-in's score says what an agent can do (`audits/owner-sitting-rehearsal.md:62-66`: "Neither
  replaces the sitting: the pack checks what the owner learned").
- The combined learning check, including the owner-authored commit (`mission.md:148-149`), and so D15's
  verdicts and D16's reveal. Delegating input cannot delegate learning.
- The D19 tag approval, in practice: its precondition (the answered check) cannot be met by stand-ins.
  The instruction does not say "drop the condition"; only an explicit owner register row can.

**Now:**
1. Log both stand-ins' rulings and the controller's evaluation in git as *stand-in, not the owner*
   (a new `audits/` file plus A55 onward), with one register row recording the 2026-12-27 delegation
   and that it does not cover the rubric, J rows, learning check or tags. Leave the pack's cells blank.
2. Apply the accepted fixes (Era wording, A49/A51/A52/A53 rows, the `check_lessons` kill) through
   branch, gate and CI.
3. Keep phase 8 `Status: open` (`validation.md:153`), Stage F open, phase 08 out of G12, no
   `[1.0.0]` changelog section, no `lesson-08`, no `v1.0.0`. No interim version tag either: tags are
   outward-facing and none was asked for.
4. After the last merge to `main`, whoever holds the fault re-cuts `learning-check-final` so the fault
   is its only difference from `main` (`validation.md:352-355`). `main` has moved since Stage E
   closed; I did not look at the branch.
5. Tell the owner plainly that the sitting is the one thing left, about 3.5 to 4 hours, splittable.

Confidence: high on check, rubric, J rows and tags; medium on treating A-row rulings as delegable
(D18 names them as the owner's, the new instruction covers them, and each has a way back).
If too strict: `v1.0.0` waits for a sitting; nothing else is lost. If too loose: a public tag asserts
that the owner showed they can explain, change and debug the system when an agent did, which defeats
the phase's learning objective (`requirements.md:12-15`).
