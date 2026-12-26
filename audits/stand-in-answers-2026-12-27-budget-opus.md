> An agent's answers (Opus, effort xhigh) standing in for the owner on the review budget, logged unchanged below. Not the owner's answers.

# Stand-in answers on the review and mutation budget (Opus), 2026-12-27

I am an agent (Opus 5.6) standing in for the owner. I am not the owner, and nothing here is the
owner's ruling. I had no contact with the other stand-in and did not look for its report.

Read: `specs/phases/08-final-pass/requirements.md` (*Review budget*, *Stop points*), `specs/mission.md`
(RP1 to RP7, the register), A53 to A57, the three review reports of today, the diff of
`phase-08-mutants-07-anchors`, and `client/http_wire.py`. I ran no gate, test or mutant. I counted each
mutant's `old` text in its target file with a read-only script.

## Facts I checked

| Fact | Result |
| --- | --- |
| Anchors on `main` | `phase-07.json`: `p7-wire-by-request-kept` matches 2 times, `p7-wire-receive-inline` 0. All others in the four files match once. |
| Anchors on `phase-08-stand-in-decisions` | the same two are stale |
| Anchors on `phase-08-mutants-07-anchors` | all 563 mutants match exactly once |
| Same mutation as before? | yes for both: only the matched context grew |
| Signed reason of `p7-wire-by-request-kept` | still holds after C227: the finished carrier is closed, `hang_up` on it finds no socket, and the new branch in `_write` tests for its own carrier |
| Does the gate catch a stale anchor? | I found no gate step or test that runs `--check` on `audits/mutants/`. A green gate says nothing about this branch's main change. |
| Cause | `d48ba3b` (C227, the D17 fix) changed claim code after the phase 7 run. 106 mutants target that file, so 104 other verdicts were also measured before it. |
| Order of events | the row calling A53 "a breach and not a precedent" was committed at 03:55 (`608c599`); the review that found the stale anchors is dated 04:33; the re-run was committed at 04:47 |
| Builder | the commit trailer says Sonnet 5.6 |

Not checked: the two verdicts themselves. They rest on the builder's run, and I saw no output of it.

## Q1. The two-mutant run past the cap

**Decision:** keep the re-anchored spec and both verdicts, and merge. Record the run as a second
breach of the mutation cap, not covered by A53 and not a precedent.

**Reason:**
- Without the anchors the tool refuses the whole phase 7 file with exit 2 (A52), so D8's repeatable
  run is broken on `main`.
- Keeping only the anchors would hide a run that happened, and would leave two edited mutants with
  verdicts measured on their old text. That is a less accurate record, and it saves nothing.
- Keeping true results does not excuse how they were obtained. This breach came within an hour of the
  row that said the first was no precedent, and the row has to say so in substance.

**Add to the record:** the other 104 `client/http_wire.py` verdicts predate C227 and are not re-run.
That is an accepted limit. C227's own lines have three tests that were red on the old code.

**Confidence:** high.

**If wrong:** the owner wants no result from an over-cap run. Then revert the report's paragraph and the
date in its summary row, and keep the anchors. The totals do not change.

## Q2. Does the branch get its own Opus review?

**Decision:** yes, one small Opus review, covering this branch together with the new register row and
A58. It is the last review run before the sitting.

**Scope:** read the diff and the row, run `tools/mutate.py --check` on the four files, and compare the
report's paragraph with the builder's saved tool output. No mutant is run. One round, no second.

**Reason:**
- The owner's rule says every Sonnet-built branch, and this one is not docs-only. A stand-in should not
  waive an owner's rule to save one short run.
- The controller ordered the over-cap run, so its own reading is not independent.
- The gate does not test the anchors, so "diff plus full gate" is weaker than it sounds.
- My own check above found nothing wrong, so I expect a short review. It does not replace the review.

**Confidence:** medium. The change is small and I found it correct; the rule decides it, not doubt
about the work.

**If wrong:** one short agent run is wasted. Skipping it wrongly would put an unreviewed claim into a
closed audit record, just before the owner relies on it.

## Q3. Recording today's runs, and RP7

**Decision:** one new register row, plus A58 in `audits/autonomous-decisions.md` and in the owner pack
with its answer cells empty. State the runs as outside the budget. Do not write an RP7 override.

**Reason:**
- The caps name D9, D10, D13 and D17 work, and the target counts Stages A to E. Nothing is allotted to
  work after Stage E, so "within budget" would be false. RP6 also says the work stops when the budget is
  spent, and it was already overspent.
- The owner's working rule did ask for the reviews of today's three Sonnet-built branches. That makes
  them owner-directed, but no register row squared that rule with RP6. I found the rule nowhere in
  `specs/` or `audits/`; I have it from the controller's brief.
- An RP7 override is not needed: the merges and verdicts stand without one.
- It is not proper either. RP7 names the owner. Changing how a constitution rule applies is a stop
  point, and an agent excusing its own breach afterwards removes the point of the cap. The delegation
  lets the controller go on without waiting; I do not read it as handing over RP7. Ask the owner at the
  sitting, with the cell blank.

**One addition:** `phase-08-rehearsal-fixes` (2026-12-18) also had a review and a round of fixes after
Stage E closed (`0bc18bf`). The row should include it, or the count is wrong on the day it is written.

**For the controller to add to A58:** the number of fixer agent runs, from its own launch log. Commits
show the rounds (`f846089`; `8f35da2`; `5a2919d`, `a34c437`, `a524309`), not the number of runs. The stand-in runs are owner
input, not review or hardening, and are not counted.

**Confidence:** high on recording and on no override; medium on the owner's intent in the delegation.

**If wrong:** the owner did mean to delegate RP7. Then the cost is one more line to answer at the
sitting. The opposite mistake, an override the owner never gave, would sit in the register as the
owner's.

## Q4. Limit for the rest of this session

**Decision:**

| Kind of run | Limit until the owner's sitting |
| --- | --- |
| Mutation | none, `--only` included. `tools/mutate.py --check` is allowed: it runs no mutant. |
| Review | one Opus run, the one in Q2 |
| Fixes | one round for that review, text only |
| New optional work | none. Findings go to the owner pack as backlog for Stage G. |
| Exception | a red gate or CI run on `main`: one fixer run, with its register row written first |

Two working rules make it hold:
1. Before each launch, the controller names the cap the run falls under and the count so far. A run
   that no cap names is not started.
2. Each builder's brief says "no mutation run" unless a cap allows one.

After the two merges and a passed CI run on `main`, the session hands off to the sitting.

**Reason:** the breach came from ordering first and checking the cap second. Today's optional work also
made its own reviews: A56 was a backlog item, and its review found the stale anchors that led to the
run. Stopping optional work removes the source.

**Confidence:** high.

**If wrong:** a real defect found before the sitting waits for Stage G. The owner would see it listed
in the pack, not hidden.

**Backlog for Stage G, not for now:** a test or gate step that runs `--check` on the four mutants files,
so a change to claim code cannot leave stale anchors unseen.

## Merge order

1. Add the register row and A58 to `phase-08-stand-in-decisions`.
2. Run the one Opus review over `phase-08-mutants-07-anchors` and those rows; apply its fixes.
3. Merge `phase-08-stand-in-decisions`, then `phase-08-mutants-07-anchors`, with the full gate and CI.

In `audits/mutation-final-pass.md`, end the new paragraph's last sentence with "(register row
2026-12-27, runs after Stage E closed)" and add the sentence on the 104 verdicts.

## Register row I would accept

It goes after the row *A49 to A53* in `specs/mission.md`. Change the two file names in the last cell if
the reports are logged under other names.

```
| 2026-12-27 | **Runs after Stage E closed, outside the *Review budget* (RP6), and a second mutation breach (A58, decided under the owner's delegation of 2026-12-27, open to overrule).** The budget names no runs between Stage E's close and the owner's sitting, so all of these are outside it. Reviews: one Opus review and one round of fixes each on `phase-08-rehearsal-fixes` (2026-12-18), `phase-08-rehearsal-nits`, `phase-08-mutate-rows` and `phase-08-stand-in-decisions`. The owner's working rule (a Sonnet-built branch gets an Opus review before merge) asked for the last three; no register row had squared it with RP6. Mutation: `p7-wire-by-request-kept` and `p7-wire-receive-inline`, stale since C227, were re-anchored and run again before the cap was checked. This was a breach; A53 does not cover it and it is not a precedent. The anchors and both unchanged verdicts (equivalent, killed) are kept; the other 104 `client/http_wire.py` verdicts predate C227 and are not re-run (accepted limit). No RP7 override is made: that is the owner's, and is asked at the sitting. Until the sitting: no mutation run (`tools/mutate.py --check` runs no mutant and is allowed); one more Opus review, of `phase-08-mutants-07-anchors` with this row and A58, and one round of fixes for it; no new optional work. A failed gate or CI run on `main` allows one fixer run, with its register row first. A run that no cap names is not started. | A58; two stand-in agents (`audits/stand-in-answers-2026-12-27-budget-opus.md`, `-budget-sonnet.md`) and the controller; RP6, RP7; C227 |
```

## Line for the owner pack (answer cells left empty)

```
| A58 | Runs after Stage E closed, outside RP6's budget: four Opus reviews with one round of fixes each, and one more over-cap mutation run (two re-anchored phase 7 mutants, verdicts unchanged). Recorded as a breach, with no RP7 override. For you: do you grant an RP7 override of RP6 for phase 8, or does the breach stand as recorded? | | |
```
