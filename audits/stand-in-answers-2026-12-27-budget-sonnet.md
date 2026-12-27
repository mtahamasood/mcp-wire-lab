> An agent's answers (Sonnet, effort high) standing in for the owner on the review budget, logged unchanged below. Not the owner's answers.

# Stand-in answers: review budget (Sonnet, high), 2026-12-27

I am an agent standing in for the owner, not the owner. Read-only apart from this file. I ran
no gate, test or mutation run.

Checked myself: counting each mutant's `old` text in its target file, `main` has 2 of 211
phase 7 anchors wrong (`p7-wire-by-request-kept` matches twice, `p7-wire-receive-inline`
nowhere); `phase-08-mutants-07-anchors` has 0. I did not use `mutate.py --check` for this: it
exits 2 here (leftovers in `runs/`; a clean export lacks `vendor`). I did not re-run the two
verdicts, so they rest on the builder's run. `scripts/gate.sh` only mentions `mutate.py` in a
comment and a message, so a gate pass would not show that the anchors are right.

## Q1. The two-mutant run past the cap

- **Decision:** keep the branch: re-anchored spec, verdicts and the record. Record the run as a
  second RP6 breach, not a precedent.
- **Reason:** the run happened and its result is a fact. Keeping only the anchors would hide
  it or leave new anchors with no run behind them. Dropping the branch leaves `main` with a
  spec that the tool refuses as a whole (A52). No verdict or count changes.
- **Confidence:** high.
- **If wrong:** keeping the verdicts could be read as "run first, record later is allowed".
  The row says it is not. The owner can strike the branch's commit at no cost to any code.

## Q2. Own Opus review before merge?

- **Decision:** yes. One Opus review run at high effort, no mutation run by the reviewer, at
  most one fix round, no review of the fix.
- **Reason:** the owner's rule covers every Sonnet-built branch. This one adds claims to a
  closed record. The builder's own controller reading is not the independent read the rule
  asks for, and the gate does not check this file.
- **Confidence:** medium-high.
- **If wrong:** one more agent run over a budget already exceeded.

## Q3. Today's runs against RP6, and RP7

- **Decision:** record them as runs outside the budget, breaching RP6. No RP7 override.
- **Reason:** the budget names no run for this work, so it is not within budget. The owner's
  Sonnet-then-Opus rule asks for a review but does not raise the cap; the right step was to
  stop and ask before starting the branches. RP7 is the owner's own instrument. A stand-in
  override written after the fact would turn a breach into permission.
- **Confidence:** high.
- **If wrong:** the record shows a breach the owner may consider authorised; the owner can
  add the RP7 row at the sitting.
- **For the owner:** the review rule and RP6 conflict once a budget is spent. Settle which
  wins. I fill no answer cell.

## Q4. Limit for the rest of this session

- **Decision:** no new branch and no new scope. Only finish `phase-08-stand-in-decisions` and
  `phase-08-mutants-07-anchors`. One Opus review (mutants branch only) and at most one fixer
  run for it. No further review of `stand-in-decisions`. No mutation run of any kind,
  `--only` included; `--check` is allowed. New findings are written down for the owner
  sitting, not fixed. A blocker or major that the one fix round cannot close leaves that
  branch unmerged. Before every agent launch or mutation command the controller checks the
  cap first and puts that check in the launch note.
- **Reason:** both overruns came from starting work before looking at the cap.
- **Confidence:** high.
- **If wrong:** a real defect waits for the owner sitting.

## Register row I would accept

Add it after the A49 to A53 row (merge `stand-in-decisions` first, then this row goes on the
mutants branch). Take the next free A id if A58 is used. Change the review sentence if the
review has not happened or ends differently.

| 2026-12-27 | **Runs outside the phase 8 review budget on 2026-12-27 (A58, decided under the owner's delegation of 2026-12-27, open to overrule).** After Stage E closed, three branches (`phase-08-rehearsal-nits`, `phase-08-mutate-rows`, `phase-08-stand-in-decisions`) each had one Opus review and one round of fixes. Phase 8's *Review budget* (RP6) names no run for this work, so these breach it. Separately, the controller had two phase 7 mutants, stale since `d48ba3b`, re-anchored and run without first checking the mutation cap; A53 does not cover that run. Both verdicts are unchanged (`p7-wire-by-request-kept` equivalent, `p7-wire-receive-inline` killed) and are kept with the anchors. None of this is a precedent, and no RP7 override is made: that is the owner's. For the rest of the session: no new branch or scope; one Opus review and at most one fix round for `phase-08-mutants-07-anchors`, outside the budget too, under the owner's rule that Sonnet-built branches get an Opus review before merge; no mutation run (`mutate.py --check` is allowed); other findings wait for the owner sitting. | The owner's rule on reviewing Sonnet branches and RP6 conflict once the budget is spent; the owner decides which wins |
