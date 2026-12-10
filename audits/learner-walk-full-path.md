# Learner walk: the whole path (README, lessons 01 to 07, gate)

A newcomer's walk (knows JSON, a terminal and Python/TypeScript; nothing of JSON-RPC or MCP)
through the README, lessons 01 to 07 in order, and the clean-clone gate, on a fresh clone of
`main` (commit 173a2d0) in a fresh clone in a temp dir. Node on this machine was v26.12.0;
the Node 24.22.0 install's `bin` directory was put first on PATH, which the README tells you to do
(`nvm install 24.22.0 && nvm use 24.22.0`; I used the existing install). I did not read `specs/` or
source code except where a lesson says to.

**Reached the end: yes** (lessons 01 to 07 every command run; gate: see the gate section).

## Part A: clean-clone bootstrap

| Step | Exit code | Wall time | Note |
| --- | --- | --- | --- |
| clone with submodules | 0 | about 20 s | Lands on `main` |
| `scripts/bootstrap.sh` under Node 26 | 1 | under 1 s | "bootstrap: need node v24.22.0, found v26.12.0": clear, and the README says the same |
| `scripts/bootstrap.sh` under Node 24.22.0 | 0 | 18 s | "bootstrap: ok (v24.22.0)" |

## Effort per lesson

| Lesson | Blocks run | Stalls | Wrong answers vs lesson | Time (approx.) |
| --- | --- | --- | --- | --- |
| 01 | 7 | 0 | 0 | 2 min |
| 02 | 8 plus the interactive-free experiments | 0 | 0 | 3 min |
| 03 | 8 | 0 | 0 | 3 min |
| 04 | 8 plus the table of five fixtures and a delay run | 0 | 0 | 4 min |
| 05 | 12 plus experiment 4 edit | 0 | 0 | 5 min |
| 06 | 10 plus experiments 2 and 4 | 0 | 0 | 5 min |
| 07 | 11 (two start the tap by hand) | 0 | 0 | 4 min |

Every runnable block printed what its `expect` block says. Every measured outcome in the
*Experiments* and in the answer boxes I re-measured (the exp 4 edits of lessons 05 and 06, lesson
03 exp 3, lesson 02 exp 3, lesson 04's `--delay`, `--timeout 1`) came out as stated, including
`check: ok (77 frames)`, `37 pairs, 1 differs, 4 only in a`, step 21 and step 24 failures. I undid
every edit with `git checkout` and `git status` was clean.
"Wrong answers vs lesson" counts commands whose output differed from the lesson. The walker could
not write Predict answers blind (the walker already held them), so where an answer could not be
derived from the text above the question, that is recorded as an unclear question, not a wrong
answer: findings 2 to 5. Those are not in the column.

## Findings

1. **README / Set up: wrong, severity unclear.** It says the SDK client's `npm` install "should
   report `found 0 vulnerabilities`". On this clone the `clients/sdk` install reports "1 critical
   severity vulnerability" (`cross-spawn 7.0.0 - 7.1.0`, Windows-only advisories; `npm audit` in
   `clients/sdk`), and the server's install reports 10. A learner who follows the README
   literally sees the sentence contradicted and may stop. Suggested fix: bump the lockfile
   (`npm audit fix` in `clients/sdk`) or reword to "the SDK client's install may also report
   advisories in a development dependency; none is reachable here".

2. **Lesson 01 / Predict 1 to 4: unclear, severity unclear.** Question 1 ("how many lines does
   the client send") and 2 ("which have an `id`") cannot be answered before running anything:
   nothing before them says what the handshake contains, what an `id` or a notification is, or
   that the fixture sends a `ping`. The answers sit in the *Predict answers*, which is where the
   definitions first appear. Also never defined in the lessons: *JSON-RPC*, *frame*, *tap* (README
   and lesson 05 do, lesson 01 does not), *capabilities*. Suggested fix: two sentences before
   Predict (a request has an `id` and gets a reply with the same `id`; a notification has none
   and gets none; "frame" is one line on the wire), or mark Predict 1 and 2 as "guess".

3. **Lesson 02 / Predict 1 and Check yourself 1 to 2: unclear, severity unclear.** Predict 1 asks
   which request never gets an answer and why. Nothing before it introduces cancellation
   (`notifications/cancelled`), so a newcomer cannot get "id 16, cancelled" except by guessing
   that something is cancelled. The tour output says "cancelled" only after you run it.
   Suggested fix: add "(the tour cancels one call; which?)" or move this to Check yourself.

4. **Lesson 03 / Predict 3 and its answer: unclear, severity unclear.** The question implies a
   deadlock if one thread both reads and answers; the answer says "No deadlock in this client",
   and *Read the source* says "That is the answer to Predict 3" with a different claim (a slow
   handler stalls the reader). Three framings for one question. Suggested fix: reword the
   question to what the answer says ("what does the worker thread buy?").

5. **Lesson 04 / Predict 2 (JSON-RPC batch): undefined term, severity unclear.** "A JSON array of
   two requests on one line (a JSON-RPC batch)": a newcomer has no idea whether batches are
   legal in MCP, and the answer ("silence") rests on that. The Run section explains afterwards.
   Suggested fix: one clause, "(JSON-RPC allows batches; ask what this server does)".

6. **Lesson 06 / Goal is long: nit.** Five shifts plus three terms (envelope, MRTR, SEP) before the
   first command, and Predict 5 asks about `tap.check` on a schema gap before the learner has seen
   `tap.check` output for the 2026 era. It worked for me because the lesson says what the answer
   is in the Run section, but it took a second read. Suggested fix: none required; consider
   moving Predict 5 after the tasks run.

7. **Lesson 07 / Experiments 1 and 4: nit.** Each is a ten-line block that starts a background
   process and stops it. Pasted line by line in an interactive shell it works; if a learner stops
   half way, a tap and a server stay running and nothing says how to find them. Suggested fix:
   one sentence "if a block stops half way, `kill` the PID the shell printed for the `&` job".

8. **README / How it is checked: nit.** "about 5 minutes; it is not hung" matches the measured
   run (about 6 minutes of work once the lock was free, in the clone that already had lessons run
   in it). Nothing to fix; keep it in step if the gate grows.

No stalls: every command in every lesson ran as written, every cited line I opened
(`stdio.ts:49`, `lifecycle.mdx:170`) was where it said, and every `--explain` / `tap.diff
--explain` check passed.

## Clean-clone bootstrap and gate (G6)

The clone had been used for the lesson walk (`runs/` present, ignored by git; the two lesson edits
undone; `git status --short` empty) before the gate. Command, under the shared lock, PATH with Node
24.22.0 first:

`flock <lock file> timeout 3600 scripts/gate.sh > gate.log 2>&1`

- Exit code: **0**.
- Wait for the lock: about 21 minutes (other jobs held it); the gate itself then ran about 6 minutes
  (started 04:29, finished 04:35 local time).
- Steps run: G1, G2 (ruff), G3 (mypy, tsc), G4 (Python unittest, node tests), G5, G8, G9, G10, G11, G12.
- Last lines of `gate.log`:

```text
== G9: python3 tools/check_lessons.py
lessons: ok (7 checked)
== G10: python3 tools/atlas.py --check
atlas: ok
== G11: python3 tools/check_no_run_output.py
no-run-output: ok (tracked files)
== G12: python3 tools/check_claims.py --phases 02,03,04,05,06,07
claims: ok
gate: all green
```

The full log stays out of git (A5).

## Disposition

| # | Finding | Disposition | What changed |
| --- | --- | --- | --- |
| 1 | README says npm reports "found 0 vulnerabilities" | Fixed | Re-checked in `clients/sdk` (`npm install`, `npm audit`): advisories print, all of the SDK client's Windows-only. README names no package and no count: it says counts change, that nothing is exposed (stdio, a private Unix socket, the tap on 127.0.0.1 only), and not to run `npm audit fix` because it rewrites the pinned lockfiles. Lockfiles and dependencies untouched. |
| 2 | Lesson 01 Predict 1 to 2 use undefined terms | Fixed | Paragraph before Predict defines JSON-RPC (as MCP uses it), frame, request, notification, `ping` and the tap; Predict 2 now asks which id each reply carries and whether order could differ, so the definitions do not answer it. |
| 3 | Lesson 02 Predict 1 asks about a cancellation never introduced | Fixed | Question says the tour cancels one request and what that means, then asks which one and whether the server still replies; the answer is not in the question. |
| 4 | Lesson 03 Predict 3 and answer disagree | Fixed | Question reworded to "What does the worker thread buy?", which is what the answer says; *Read the source* now says "without the worker". |
| 5 | Lesson 04 Predict 2, "batch" undefined | Fixed | One clause: JSON-RPC allows batches, so ask what this server does. |
| 6 | Lesson 06 Goal long; Predict 5 early | Signed | Nit. The Run section says what the answer is, and moving a Predict after the tasks would defeat predicting. No change. |
| 7 | Lesson 07 experiments 1 and 4 leave processes if stopped | Fixed | Parenthesis: run `kill -INT "$tap_pid"; rm -r "$dir"`. |
| 8 | README gate time | Signed | "About 5 minutes" matches the measured run (about 6 minutes in a used clone); not misleading. Keep it in step if the gate grows. |

Checks after the edits: `python3 -m unittest tests.test_lessons` (27 tests, ok), `tools/check_lessons.py`
(ok, 7 checked), `tools/check_citations.py` (ok, 523 checked), `tools/check_claims.py` (ok).
