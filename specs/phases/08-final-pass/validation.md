# Phase 8 — Final pass: validation

Every C row names its checks in the G12 form (LP2). Most do not exist yet: phase 08 is added to
the G12 list in `scripts/gate.sh` at Stage G's close, when every check named here exists
(`requirements.md` D1; phase 2 D7 as amended). Until then a builder closing a stage runs
`python3 tools/check_claims.py --phases 08` and shows that every error left belongs to a later
stage's row. Inherited gates: G1–G5, G7–G12 through `scripts/gate.sh`, locally and in CI; a stage
closes only on a passed GitHub CI run whose ID the Result cites (D2). G6 is Stage D's full-path
walk (D13). Rows are grouped by stage. The test names below are the ones the builders use; a
builder who must rename one changes the row in the same commit.

## Claim code (RP3)

`tools/mutate.py`: applying one exact replacement, the exactly-once rule, the restore and its
byte comparison, the `runs/` contamination guard, and the verdict (D8). These decide whether a
mutation run can be believed, so they are the sole guard of D9's results.
`clients/sdk/src/order.ts`, D4's fix where Stage A's measurement pointed: `inWireOrder()` hands
each response to the SDK one microtask after it is read, so a progress notification read in the
same chunk reaches its handler before the call settles; this decides whether the SDK tours'
long-running step passes under load. Mutation testing runs on both, from
`audits/mutants/phase-08.json`: on `tools/mutate.py` with itself, in a temporary copy; on
`order.ts`, a response handed over at once (the pre-fix order) is the mutant, and
`clients/sdk/test/order.test.ts` must fail on it.

Not claim code: the e2e helpers' failure messages, the CI workflow, the gate's split of G4 and
G5, lessons, walkthroughs, README and audit files. D9 mutates the claim code of phases 5–7,
named in their own `validation.md`; D10 reviews phases 3–7.

## C. Phase-specific correctness

| Row | Claim | Checks | Mutation |
| --- | --- | --- | --- |
| C1 | Stage A (D3). When `scripts/record.sh` exits non-zero in an e2e test of either module (one shared helper), the assertion message holds `record.sh`'s stderr and the run folder's `stderr.txt` (its last 200 lines when longer), or says no run folder was reported | `tests/test_e2e.py::RecordFailureTest::test_failed_record_shows_run_stderr` | not claim code (RP3) |
| C2 | Stage A (D3). CI uploads each run folder's `trace.jsonl` and `stderr.txt`, and nothing else from `runs/`, as an artifact only when a step fails, kept 7 days | `tests/test_gate.py::GateTest::test_ci_uploads_runs_on_failure`, `.github/workflows/ci.yml` | not claim code (RP3) |
| C3 | Stage A (D4). The SDK tours survive the measured race: a progress notification read in one chunk with its response reaches `onprogress` before the call settles. The node test (run by G4's `node --test`) holds a fake server that writes both in one write; it fails on the pre-fix code (failing run recorded) and passes after the fix, and 20 recordings under load pass (Result); the tour's trace is unchanged, so walkthroughs 02 and 05 still explain it | `clients/sdk/test/order.test.ts`, `tests/test_e2e.py::SdkClientTest::test_sdk_tour_runs_the_raw_tour_steps`, `tests/test_e2e.py::SdkClientTest::test_raw_walkthroughs_explain_sdk_traces`, `tests/test_e2e.py::SdkClientTest::test_tour_diff_is_explained` | yes (a response handed over at once is the mutant) |
| C4 | Stage A (D5). The gate runs each e2e module once: G4's run excludes `tests.test_e2e` and `tests.test_e2e_http`, G5 runs both, and every other test module is still run by G4 | `tests/test_gate.py::GateTest::test_e2e_runs_once` | not claim code (RP3) |
| C5 | Stage A (D6). No tap, server or client process started by a recording outlives it, and the logs of Stage A's three passed CI runs hold no `ResourceWarning` (Result; re-checked by D17) | `tests/test_e2e_http.py::RecordHttpTest::test_no_tap_process_left_after_record`, `audits/final-pass-pack-review.md` | not claim code (RP3) |
| C6 | Stage B (D8). `tools/mutate.py` applies each mutant as one exact replacement in a temporary copy, never in the real tree; a text that occurs zero or several times is an error, not a run; after each mutant the file is restored and compared byte for byte, and a mismatch stops the run; an entry left in the copy's `runs/` before a command stops the run; each mutant is reported `killed`, `survived`, `equivalent` or `error`, and the exit is 0 only when every mutant is killed or marked equivalent | `tests/test_mutate.py::MutateTest::test_applies_one_exact_replacement`, `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error`, `tests/test_mutate.py::MutateTest::test_restores_original_and_checks_with_cmp`, `tests/test_mutate.py::MutateTest::test_refuses_when_runs_dir_has_leftovers`, `tests/test_mutate.py::MutateTest::test_reports_killed_and_survived`, `tests/test_mutate.py::MutateTest::test_marked_equivalent_does_not_fail_the_run` | yes |
| C7 | Stage B (D9). Every mutant of the phase 5–7 claim code and of this phase's is killed or signed equivalent with its reason; each `yes` row of phases 5–7 and 8 has at least one mutant; the mutants files are committed | `audits/mutation-final-pass.md`, `audits/mutants/phase-05.json`, `audits/mutants/phase-06.json`, `audits/mutants/phase-07.json`, `audits/mutants/phase-08.json`, `tools/mutate.py` | not claim code (RP3; this row is the mutation run) |
| C8 | Stage B (D10). The review of phases 3–7 is deposited, each finding reproduced or marked not reproduced, and disposed; each fix's test is named in a new row added below in the disposing commit | `audits/final-pass-review.md` | not claim code (RP3) |
| C9 | Stage C (D11). Every lesson's *Predict* section points to answers, and the answers are in the lesson | `tests/test_lessons.py::LearnerTextTest::test_every_lesson_has_predict_answers` | not claim code (RP3) |
| C10 | Stage C (D11). No lesson or walkthrough names a spec record id (D, C, G, J, L, A, M, LP or RP followed by a number, alone or as `phase N D<n>`) outside code blocks and citations | `tests/test_lessons.py::LearnerTextTest::test_no_spec_ids_in_learner_text` | not claim code (RP3) |
| C11 | Stage C (D11). Every lesson has the L1 sections and its runnable blocks pass, including lesson 05's new experiments and its server-tour section | `tools/check_lessons.py`, `tests/test_lessons.py` | not claim code (RP3) |
| C12 | Stage C (D11). After the polish every walkthrough still explains every frame of its fresh traces, walkthrough 06b included, and every citation resolves | `tests/test_e2e.py::E2ETest::test_c14_explain_covers_a_fresh_run`, `tests/test_e2e.py::RawClientTest::test_tour_walkthrough_explains_fresh_trace`, `tests/test_e2e.py::ServerTourTest::test_server_tour_trace_checks_and_is_explained`, `tests/test_e2e.py::EdgeLabTest::test_every_edge_fixture_is_explained`, `tests/test_e2e.py::SdkClientTest::test_raw_walkthroughs_explain_sdk_traces`, `tests/test_e2e.py::SdkClientTest::test_tour_diff_is_explained`, `tests/test_e2e.py::SdkClientTest::test_server_tour_diff_is_explained`, `tests/test_e2e.py::ModernTourTest::test_tour_2026_walkthrough_explains_fresh_trace`, `tests/test_e2e.py::ModernTourTest::test_era_diff_is_explained`, `tests/test_e2e.py::TasksTest::test_tasks_2026_runs_and_is_explained`, `tests/test_e2e.py::SdkModernTourTest::test_raw_vs_sdk_2026_diff_is_explained`, `tests/test_e2e_http.py::HttpTourTest::test_walkthrough_explains_fresh_trace`, `tools/check_citations.py` | not claim code (RP3) |
| C13 | Stage C (D12). The README links every lesson, every walkthrough (06b included) and the atlas on the learning path, and its gate list names G10; the feedback issue template exists | `tests/test_lessons.py::LearnerTextTest::test_readme_links_every_lesson_walkthrough_and_atlas`, `.github/ISSUE_TEMPLATE/feedback.md` | not claim code (RP3) |
| C14 | Stage C (D12). The generated atlas says why its tasks rows are `unexercised`, and regenerating it still gives the committed file | `tests/test_atlas.py::AtlasTest::test_tasks_rows_carry_their_reason`, `tests/test_atlas.py::AtlasTest::test_regenerated_atlas_matches_committed` | not claim code (RP3) |
| C15 | Stage D (D13). Both learner walks are recorded with every stall and wrong answer fixed or signed; the full-path walk includes the clean-clone bootstrap and gate (G6) | `audits/learner-walk-lessons-05-07.md`, `audits/learner-walk-full-path.md` | not claim code (RP3) |
| C16 | Stage E (D14). No closed phase's `validation.md` Result holds a placeholder (`to be filled`, `not yet dispositioned`), and every *Owner learning check* section of phases 2–7 is marked superseded by phase 8 | `tests/test_provenance.py::RecordsSweepTest::test_closed_results_have_no_placeholders`, `tests/test_provenance.py::RecordsSweepTest::test_owner_learning_checks_marked_superseded` | not claim code (RP3) |
| C17 | Stage E (D15). The review pack holds A23 onward one line each, J rows for phases 2–7, the rubric for lessons 01–07 and the combined learning check | `audits/owner-review-pack.md` | not claim code (RP3) |
| C18 | Stage E (D17). The review before the sitting is deposited and its findings disposed before the pack goes to the owner | `audits/final-pass-pack-review.md` | not claim code (RP3) |
| C19 | Stages F and G (D18, D19). The owner's rubric, answers, J-row marks and A-row rulings are in the pack with the agent's verdicts; the disposition list is owner-approved; the changelog has the `[1.0.0]` section | `audits/owner-review-pack.md`, `CHANGELOG.md` | not claim code (RP3) |
| C20 | Every stage (D1, D2, D7, D19). Each stage's Result names the commit it closed on and cites passed run IDs (a `ci` push run on `main`, attempt 1, conclusion `success`, on that commit), Stage A three consecutive; D17 checks the IDs of Stages A–E with `gh run view`, and the closing commit's run is checked the same way before the tags; at the close, phase 08 is in G12's `--phases` list and the gate passes | `scripts/gate.sh`, `audits/final-pass-pack-review.md` | not claim code (RP3) |
| C21 | Stage E (D16). The final fault is on the local branch `learning-check-final`, cut from `main` once the rest of Stages A–E is merged, and never pushed; its commit message names no fault; the fault and its answer are in the agent's project memory and in no committed file until the owner has answered (checked by D17), and then the pack records the fault, the answer and the verdict | `audits/final-pass-pack-review.md`, `audits/owner-review-pack.md` | not claim code (RP3) |
| C22 | Stage B (D10, P8-R5-2). Phase 5 C1: a second response to an already answered request is a non-message frame (`<dir>.non-message#n`), not paired again with the request it answered, so a duplicate reply in one trace is reported and not silently dropped by `compare` | `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` | yes (mutant `p5-diff-pop-to-get`: `pending.pop` to `pending.get`, killed by this test) |
| C23 | Stage B (D10, P8-R6-1). Phase 6 C5: an error reply to `subscriptions/listen` that comes before its acknowledgment is raised as the `RpcError` the server sent, at once, and is not reported as a five-second timeout for a missing acknowledgment; no `notifications/cancelled` is sent for the answered request | `tests/test_client_modern.py::ListenTest::test_listen_error_is_raised_not_timed_out` | yes (the old `listen`, which waited only for the acknowledgment, fails it) |
| C24 | Stage B (D10, P8-R6-2). Phase 6 C2: a `-32022` reply to `server/discover` whose `data` is not an object (a list, a string) still raises `UnsupportedVersion`, naming `data` as sent, and does not raise `AttributeError` | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_with_malformed_data_still_says_what_was_sent` | yes (the old `(data or {}).get(...)` fails it) |
| C25 | Stage B (D10, P8-R6-3a). Phase 6 C4: a retry carries only the previous round's `inputResponses` and a `requestState` only when that round's result had one; it inherits nothing from earlier rounds | `tests/test_client_modern.py::InputRequiredTest::test_retry_does_not_inherit_a_previous_rounds_state` | yes (mutant `p6-modern-stale-retry`, `current = dict(current)`, killed by this test) |
| C26 | Stage B (D10, P8-R6-3b). Phase 6 C5: `Subscription.wait_for` returns only a notification of the method asked for; a tools change on the stream does not satisfy a wait for a prompts change and is not consumed by it | `tests/test_client_modern.py::ListenTest::test_wait_for_takes_only_the_method_asked_for` | yes (mutant `p6-modern-wait-method`, the method test dropped, killed by this test) |
| C27 | Stage B (D10, P8-R6-5). Phase 6 C14: walkthrough 06 says nothing false about the pinned spec where the review found it: a cancelled `subscriptions/listen` is not a departure (a server sends nothing for a cancelled request), and `notifications/roots/list_changed` is not given the `-32601` that only requests can receive; its citations still resolve | `tests/test_walkthrough_06.py::EraDocTest::test_cancelled_listen_is_not_a_departure`, `tests/test_walkthrough_06.py::EraDocTest::test_notification_is_never_given_an_error_code`, `tools/check_citations.py` | not claim code (RP3) |
| C28 | Stage B (D10, P8-R7-1). The tap's SSE parser takes time linear in its input: one 4 MB event fed in 16 KiB pieces, and 80,000 lines fed in one chunk, take under 8 times what a quarter of that takes (with a one-second noise floor), where the old parser took about 16 times (a 1 MB event: 0.53 s then, 0.01 s now, fed in 64 KiB pieces); the framing is unchanged: LF, CRLF and CR line ends, a CR at a chunk end, multi-line data, an event split at any byte, comments counted, an unterminated last event returned as `partial` | `tests/test_tap_sse.py::SseParserScalingTest::test_large_event_in_small_pieces_scales_linearly`, `tests/test_tap_sse.py::SseParserScalingTest::test_many_lines_in_one_chunk_scale_linearly`, `tests/test_tap_sse.py::SseParserScalingTest::test_many_small_events_scale_linearly`, `tests/test_tap_sse.py::SseParserScalingTest::test_large_event_is_parsed_whole`, `tests/test_tap_sse.py::SseParserFramingTest::test_line_ends_lf_crlf_cr_all_frame_events`, `tests/test_tap_sse.py::SseParserFramingTest::test_mixed_line_ends_in_one_event`, `tests/test_tap_sse.py::SseParserFramingTest::test_multi_line_data_joined_with_newline`, `tests/test_tap_sse.py::SseParserFramingTest::test_event_split_at_every_byte_boundary`, `tests/test_tap_sse.py::SseParserFramingTest::test_cr_at_chunk_end_waits_for_a_possible_lf`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial`, `tests/test_tap_sse.py::SseParserFramingTest::test_comments_are_counted_and_not_events` | not claim code (RP3) |
| C60 | Stage B (D10, P8-R7-5). `HttpSession.close` bounds the wait for the DELETE's answer by the session's grace: a server that never answers it ends `close` with `None` and the report `no answer to DELETE` | `tests/test_client_http.py::HttpStreamTest::test_unanswered_delete_is_bounded` | yes |
| C61 | Stage B (D10, P8-R7-6). A 2026-07-28 request refused for its `Mcp-Name` (non-ASCII) leaves no entry in the pending table: `start_request` removes it on any exception from the write, not only `OSError` | `tests/test_client_http.py::Era2026Test::test_non_ascii_name_is_refused` | yes |
| C62 | Stage B (D10, P8-R7-7). A name with a leading or trailing space or tab is refused before anything is sent, as a non-ASCII name is (the spec has such a value sent in Base64, out of scope by phase 7 D14); a space inside a name is sent as is | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` | yes |
| C63 | Stage B (D10, P8-R7-8). A non-200, non-202 status whose body is a JSON-RPC reply to a different id fails the posted request at once with `HttpStatusError`; only a body with the posted request's own id is its reply (C12's reading, tightened) | `tests/test_client_http.py::HttpWireTest::test_error_status_with_another_id_fails_the_request_at_once`, `tests/test_client_http.py::HttpWireTest::test_error_status_fails_the_request_at_once` | yes |
| C64 | Stage B (D10, P8-R7-10). After a server negotiates a version other than the one the client asked for, every later POST, the GET and the DELETE carry the negotiated `MCP-Protocol-Version`; kills mutant M07-09 | `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one` | yes |
| C65 | Stage B (D10, P8-R7-11). The GET stream is sent with `Accept: text/event-stream`; kills mutant M07-10 | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` | yes |
| C66 | Stage B (D10, P8-R7-15). The HTTP tour's docstring, `TourFailure`, `run_http_tour` and lesson 07 say the tour expects what the pinned server does (`200` `text/event-stream` for a request, `200` for DELETE) and that the transport also allows `application/json` for a request and `405` for DELETE: the claim is corrected, the tour's checks stay strict (the tour is written for the pinned server, phase 7 M3-M11) | `tools/check_lessons.py`, `tests/test_lessons.py` | not claim code (RP3) |
| C80 | Stage B (D10, P8-R3-1). Phase 3 C1: a server request whose `params` is not an object, or an elicitation whose schema property is not an object, is answered with `-32602` under the request's own id, and the worker thread raises nothing (before, no reply was sent at all); a plain `ping` still gets `{}` | `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` | yes (the old `answer` raised `AttributeError` on the worker thread and the test's `ask` got no reply) |
| C81 | Stage B (D10, P8-R3-2). Phase 3 C14: lesson 03's Predict answer 3 does not call the worker thread's absence a deadlock for this client (nothing in the answer path waits for the reader; the tour passes with the reply sent inline); it says what the thread buys, a slow handler that does not stall the reader | `tests/test_walkthrough_03_04.py::Doc03Test::test_lesson_03_predict_3_is_not_a_deadlock`, `tools/check_lessons.py` | not claim code (RP3) |
| C82 | Stage B (D10, P8-R3-3). Phase 3 C14: walkthrough 03 says `ElicitResult` values are `string \| number \| boolean \| string[]` in `schema.ts` (checked against the pinned file) and that only the generated JSON schema, which `tap.check` uses, says `integer`; its citations still resolve | `tests/test_walkthrough_03_04.py::Doc03Test::test_walkthrough_03_elicit_number_matches_schema_ts`, `tools/check_citations.py` | not claim code (RP3) |
| C83 | Stage B (D10, P8-R4-1). Phase 4 C14: lesson 04's answer 1 does not say an array has nothing to reply to; it says no id can be read and that the schema allows an error without an id, which this server does not send | `tests/test_walkthrough_03_04.py::Doc04Test::test_lesson_04_array_has_a_reply_form`, `tools/check_lessons.py` | not claim code (RP3) |
| C84 | Stage B (D10, P8-R4-2). Phase 4 C14: walkthrough 04's note on `missing-jsonrpc` says the message has an `id` (1, checked in the fixture) and that the SDK drops it at validation, not for want of an id | `tests/test_walkthrough_03_04.py::Doc04Test::test_walkthrough_04_missing_jsonrpc_has_an_id` | not claim code (RP3) |
| C100 | Stage B (D9, phase 5 C2). `tap.diff` treats a member or an array item that only one side has as a difference, whichever side it is on, and lists its path with `(absent)` for the missing side; a longer array is not equal to its prefix | `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` | yes (mutants `p5-diff-same-keys`, `p5-diff-same-list-length`, `p5-diff-list-extra-item`, killed by this test) |
| C101 | Stage B (D9, phase 5 C1; the near-equivalent `p5-diff-cancel-method-gate`). Only `notifications/cancelled` has its `params.requestId` replaced by the key of the request it names (phase 5 D4); the `requestId` of any other notification is compared as written | `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` | yes (mutant `p5-diff-cancel-method-gate`, killed by this test) |
| C102 | Stage B (D9, phase 6 C2). A `server/discover` reply whose `supportedVersions` is not a list holding `2026-07-28` (a string that contains the era, an object, no member) stops the session with `UnsupportedVersion`, and a reply that is `input_required` is an `InvalidResult`; the session is not ready and sends nothing more | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` | yes (mutants `p6-modern-version-not-list`, `p6-modern-discover-input-required`) |
| C103 | Stage B (D9, phase 6 C3). A `resultType: "task"` result is accepted only when the request declared the tasks extension itself: declaring another extension, or an empty `extensions` object, does not count | `tests/test_client_modern.py::ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` | yes (mutant `p6-modern-declares-tasks`) |
| C104 | Stage B (D9, phase 6 C4). `requestState` is echoed byte for byte whatever it holds (the empty string, padding, a CR LF); no answer is computed for the round that would exceed `max_rounds`, and a last round nobody could answer is `TooManyRounds`; input requests with no answer function raise `CannotAnswer` after one request | `tests/test_client_modern.py::InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds`, `tests/test_client_modern.py::InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent`, `tests/test_client_modern.py::InputRequiredTest::test_input_requests_without_an_answer_function_cannot_be_answered` | yes (mutants `p6-modern-state-truthy`, `p6-modern-state-reencoded`, `p6-modern-round-limit-break`, `p6-modern-unanswerable`) |
| C105 | Stage B (D9, phase 6 C5). A subscription wait takes the first notification its `match` accepts and leaves the others filed; a waiter is woken when its notification is filed, not at its timeout; a `listen` whose acknowledgment never comes times out and sends `notifications/cancelled` with its id | `tests/test_client_modern.py::ListenTest::test_wait_for_takes_the_notification_its_match_accepts`, `tests/test_client_modern.py::ListenTest::test_a_waiter_is_woken_when_its_notification_arrives`, `tests/test_client_modern.py::ListenTest::test_a_listen_with_no_acknowledgment_times_out_and_is_cancelled` | yes (mutants `p6-modern-wait-match`, `p6-modern-feed-no-notify`, `p6-modern-listen-timeout-cancel`) |
| C106 | Stage B (D9, phase 6 C9). The `input_required` rule applies only where the revision's schema defines `InputRequiredResult`: a 2025-11-25 result carrying that `resultType` is checked against its method's own definition, as before, and does not crash the check | `tests/test_check.py::CheckTest::test_input_required_rule_does_not_apply_where_the_schema_has_no_such_definition` | yes (mutant `p6-check-input-required-2025`) |
| C107 | Stage B (D9, phase 6 C16). A `$ref` in the extension schema that is not `#/$defs/<a definition>` (another prefix, a bare name, a missing definition) stops `tap.check` with exit 2 when the file is loaded, even for a trace no frame of which reaches it | `tests/test_check.py::ExtensionCheckTest::test_an_unresolved_ref_in_the_extension_stops_at_load_whatever_the_trace` | yes (mutant `p6-check-ref-prefix`) |
| C120 | Stage B (D10, P8-R7-2). Phase 7 C-tap: a client that hangs up before the response head, or during a JSON (non-stream) body, is passed on: the tap shuts the upstream socket down at once (the server sees the disconnect), sends no 502 to the gone client, records the body cut short as a frame with `partial: true`, and records `http-end` `{by: client}` for the exchange. Recording `http-end` for a non-stream exchange extends phase 7 D1's record list (D1 lists it for streams only); the choice is register row A49 in `audits/autonomous-decisions.md`, flagged for the owner's Stage F sitting | `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_before_response_head_closes_upstream`, `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_during_a_json_body_closes_upstream`; and, for a client that closes after a whole answer (no hang-up, no end record), `tests/test_tap_http.py::ClientHangUpTest::test_closing_after_a_whole_answer_is_not_a_hang_up` | yes (the old watch, started only for a stream after the head, fails the first two) |
| C121 | Stage B (D10, P8-R7-13). A client hang-up behind a pipelined request is passed on: the watch uses `POLLRDHUP`, so a request already queued on the connection does not end it | `tests/test_tap_http.py::ClientHangUpTest::test_hang_up_behind_a_pipelined_request_is_passed_on` | yes (the old peek-and-stop watch fails it) |
| C122 | Stage B (D10, P8-R7-12). The tap answers 200 simultaneous connections: `Proxy.request_queue_size` is 128, not `socketserver`'s 5 | `tests/test_tap_http.py::HttpForwardTest::test_many_simultaneous_connections_are_all_answered` | yes (backlog 5 fails it: 71 of 200 connections reset) |
| C123 | Stage B (D10, P8-R7-9). An event stream whose last line end is a lone CR is a whole event, not `partial: true`: `SseParser.finish()` takes a last lone CR as a line end (a CR at a piece end is still held for the next byte, C28) | `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_takes_a_lone_cr_at_the_end_as_a_line_end` | yes (the old `finish` fails both) |
| C140 | Stage B (D10, P8-R7-14). Phase 5/7: over `--url` the SDK client's close step is bounded and reported as a step failure. A DELETE answered 500 gives a `FAILED` line and exit 1, with no stack trace; a DELETE never answered gives up after `CLOSE_WAIT` (5 s) and does the same; the SDK client is closed in both cases (`tour`, `server-tour` and `Lab.close`; the 2026 tour sends no DELETE, and its `client.close()` is reported the same way). The node tests are the first six of `close.test.ts`: Lab.close with a DELETE answered 500 throws after closing the client; Lab.close with a DELETE never answered gives up after the wait, and closes the client; and for `tour` and `server-tour` each, a DELETE answered 500 and a DELETE never answered is a failed close step, not a crash | `clients/sdk/test/close.test.ts` | yes (the old `close` threw out of `runTour`, or waited without end: 6 of the file's 8 tests failed on the pre-fix code, recorded in the commit message) |
| C141 | Stage B (D10, P8-R6-4). Phase 6 D6/D11: the SDK 2026 tour reads the id of its `subscriptions/listen` request from the transport and fails a list change or a resource update that is tagged with another id or with none; the step lines still print the id. The node tests in `listen.test.ts`: the 2026 tour fails a list change tagged with another subscription; fails a list change with no subscription tag at all; fails a resource update tagged with another subscription (list changes right); passes when every notification carries the listen id; and `ListenTag` reads the id from the listen request on its way to the transport. The new source names no wire format, which phase 5's source test keeps true | `clients/sdk/test/listen.test.ts`, `tests/test_sdk_client.py::SourceTest::test_only_the_sdk_speaks` | yes (the old tour passed all three wrong-tag cases: 3 of the file's 6 tests failed on the pre-fix code) |
| C142 | Stage B (D10, Stage A's note on G9). `tools/check_lessons.py` runs each runnable block in its own session and kills its process group when the block ends: a block that fails, times out or forgets its `kill` after starting something with `&` leaves no process behind, and a background child holding the output open does not delay the check | `tests/test_lessons.py::BackgroundChildTest::test_failing_block_leaves_no_background_child`, `tests/test_lessons.py::BackgroundChildTest::test_timed_out_block_leaves_no_background_child`, `tests/test_lessons.py::BackgroundChildTest::test_passing_block_that_forgets_its_kill_leaves_no_background_child`, `tests/test_lessons.py::BackgroundChildTest::test_output_of_a_block_with_a_background_child_is_still_checked` | not claim code (RP3) |
| C200 | Stage A follow-up (P8-FL-1). `scripts/record.sh --http` opens the tap's stderr for appending, as the client's, so a client's stderr lines stay in the run's `stderr.txt` after later server lines (with `>` each server line was written at the tap's own offset, over the client's, and a failed run's report showed only the server) | `tests/test_e2e_http.py::RecordHttpStderrTest::test_client_lines_survive_later_server_lines` | not claim code (RP3) |
| C201 | Stage A follow-up (P8-FL-1). Phase 3/7: over Streamable HTTP the everything server sends a list change or a resource update on the standalone GET stream and the tool's result on the POST's own stream, so the result can arrive first; the server tour's list-change and resource-update steps wait (up to `SETTLE`) for the notification before they settle and check. A notification's re-request is queued before its count moves, so a step that waits for the count and then for idle also waits for the re-request | `tests/test_client_server_tour.py::LateNotificationTest::test_list_change_seen_after_the_tool_result`, `tests/test_client_server_tour.py::LateNotificationTest::test_resource_update_seen_after_the_tool_result`, `tests/test_client_handlers.py::NotificationsTest::test_counted_notification_is_already_queued` | yes (the pre-fix tour and handlers fail all three: recorded in the commit message) |
| C202 | Stage A follow-up (P8-FL-2). The test fake of `tests/test_client_http.py` orders what it logs by the order it accepted the connections (the client's write order: one POST per connection, each sent in full before the next opens), not by the order its handler threads read the bodies | `tests/test_client_http.py::FakeOrderTest::test_log_follows_connection_order`, `tests/test_client_http.py::HttpModesTest::test_manual_posts_typed_line_verbatim` | not claim code (RP3) |
| C203 | Stage A follow-up (P8-FL-3). Phase 7: after a POST that carries no request (a notification, a reply to the server, a junk line), the raw client's next POST waits (up to `CONNECT_TIMEOUT`) for its answer (`202` or an error status), so the server takes them in the order written and `ping` cannot overtake `initialized`; a request's answer, which may be a long stream, is still never waited for. The choice is register row A50 in `audits/autonomous-decisions.md` | `tests/test_client_http.py::HttpWireTest::test_next_post_waits_for_a_notifications_202`, `tests/test_client_http.py::HttpWireTest::test_posts_leave_in_write_order` | yes (the pre-fix wire fails the first: recorded in the commit message) |
| C204 | Stage A follow-up (P8-FL-4). Phase 7: `manual --url` reports the server's refusal of a junk line (`POST failed: HTTP 400`) even when the junk line is the last one typed and the refusal comes late; before, the session could close first and the refusal was dropped, which made lesson 07's junk-line block exit 1 | `tests/test_client_http.py::HttpModesTest::test_manual_reports_a_late_refusal_before_closing` | yes (the pre-fix wire fails it: recorded in the commit message) |
| C205 | Stage A follow-up (P8-FL-6). Phase 7: closing an HTTP session waits (up to the session's grace) for the threads reading responses to end, so none is still printing when the program exits (an exit with one still printing aborted the interpreter: exit 134, "could not acquire lock for <stdout> at interpreter shutdown") | `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` | yes (the pre-fix close fails it: recorded in the commit message) |

## E. Not-done conditions

Not done if: a stage's Result cites no passed GitHub CI run, or cites a local gate run instead
(D2); a cited run is not a passed run (another branch, a tag, a pull request, a re-run attempt
or another commit; D2); fewer than three consecutive passed CI runs on `main` are cited for
Stage A; the D4 stress evidence is missing; a C row names a check that does not exist once phase
08 is listed; any mutant of D9 is left without a verdict; a blocker or major of D10 is unfixed;
a learner walk ends with an unresolved stall; the final fault or its answer appears in any
committed file before the owner has answered (D16); `learning-check-final` is pushed; `v1.0.0`
is tagged before the owner approves the disposition and the tag; anything under `vendor/` is
changed; run output is tracked, including `tools/mutate.py` output and the walkers' logs; or a
package, image or GitHub Release is published.

## Result

Status: open

Each stage adds its result here when it closes, with the IDs of the passed GitHub CI runs it
closed on (D2).

### Stage A — make CI trustworthy

Stage A closed on `fe40e63` (merge of `phase-08-stage-a`: D3 `9bda78c`, D5 `bf04eab`, D6
`e211e4f`, D4 `9f88c27`, register row A48 `a540323`). D3-D6 were all merged by that commit.

Three consecutive passed runs of the `ci` workflow on `main` (`gh run view <id> --json
conclusion,headSha,attempt,event,headBranch`: each is a `push` to `main`, attempt 1, conclusion
`success`). `gh run list --branch main` shows no other run between them:

| Run ID | Commit | Merged |
| --- | --- | --- |
| 43504784333 | `fe40e63` Merge phase-08-stage-a | Stage A (the commit that completed D3-D6) |
| 43505293870 | `ab8f24e` Merge phase-08-mutants-56 | Stage B work |
| 43506668076 | `156a1fd` Merge phase-08-chore-agents | Stage B work |

The run before them on `main`, 43503402930 (`7d560f9`, a Stage B merge, before Stage A), failed;
it is outside the count.

- D4 (the SDK tours survive load). Cause, measured by the Stage A builder before the spec merged
  (D4 "Measured"): `sdk-tour` failed 27 of 30 runs under load and `sdk-tour-2026` 8 of 12, at the
  long-running step ("expected two progress notifications"), not at the cancel step. The pinned
  SDK settles a response at once but runs a notification's handler one microtask late, so a
  progress notification read in one chunk with its response was reported for an unknown token.
  Fix, where the measurement pointed: `clients/sdk/src/order.ts` (responses reach the SDK one
  microtask late; both eras and both transports), not the plan's suspect. Test: C3,
  `clients/sdk/test/order.test.ts`, recorded red before the fix in the commit message of
  `9f88c27`. Walkthrough 05 gained a "Dispatch order" note. The wrapper is register row A48 (1).
  Stress evidence, measured 2026-12-11 on `b925d04` (`main`, which holds the fix) with node
  24.22.0, under four busy processes (`python3 -c 'while True: pass'`, four times, on a 4-CPU
  machine; `stress` is not installed), kept running for the whole measurement: 20 consecutive
  `scripts/record.sh --client sdk-tour` recordings, 20 passed and 0 failed; then 20 consecutive
  `sdk-tour-2026` recordings (the other recording the measurement implicated), 20 passed and 0
  failed. The 1-minute load average rose from 1.1 to 3.9 during the first 20 and stayed between
  3.9 and 5.3 after. The `SdkClientTest` setup flake (A45) did not appear: the class
  (`python3 -m unittest tests.test_e2e.SdkClientTest`, whose `setUpClass` records four tours)
  was then run 10 times under the same load, 10 passed. The flake is closed by this result
  (D14); A45 and A46 are corrected to say so.
- D3, D5, D6 failing runs: C1 red before each part (`9bda78c`), C2 and C4 red against the old
  `ci.yml` and `gate.sh` (`bf04eab`), the new leak test red before the fix (`e211e4f`); C5's
  failing run is made by planting the leak, since `record.sh --http` did not leak (A48 (4)).
- D6 (`ResourceWarning`). `gh run view <id> --log` for each of the three runs was searched for
  `ResourceWarning` (case-insensitive): 0 matches in 43504784333, 43505293870 and 43506668076.
  The leaks were in the tests (a tap and its fake upstream outliving the test, and pipes left
  to the garbage collector in `tests/test_tap_http.py`, `tests/test_show.py` and
  `tests/test_e2e_http.py`), fixed where they start in `e211e4f`.
- After Stage A, runs 43755100566 (`04f03e2`) and 43755533169 (`68d1aa7`) on `main` failed; both
  causes are read and fixed, outside this Stage's count. The first was a test-helper race
  (`d798084`); the second was lesson 07 block 11 in G9 (P8-FL-4, `fcb87df`; C204).

### Stage E — records sweep (D14)

Closed records corrected in place, wording only, under register row 2026-11-14 (phase 8 final
pass; learning check superseded) and register row 2026-10-21 (learning check run by an agent):
phase 2 (friction note says applied; learning check marked superseded), phase 3, 4, 5 and 6
(learning check marked superseded), phase 7 (Result's first paragraph says B2, C and D were built
later; learning check marked superseded and no longer names a missing branch). Phase 6's mutation
line already pointed to `audits/mutation-final-pass.md`. Tip commit of `learning-check-02-fault`:
`7f2c697dedd638c9abb39a0747f2fed4b9325f03`, one commit on `main`'s `2eb7a00`, one line changed
(`client/session.py`, `Session.cancel`: `requestId` is `pending.id - 1`), which is the only fault
phase 2's validation file describes. The `SdkClientTest` flake of A45 and A46 is closed by D4's
result (Stage A, above): the A45 and A46 rows in `audits/autonomous-decisions.md` are corrected in
place, wording only, under register row 2026-11-14 (phase 8 final pass). The closing register row
is written at Stage E's close.

### Accepted limits

- A failed CI run's artifact (each run folder's `trace.jsonl` and `stderr.txt`) is downloadable
  by readers of the public repository for 7 days: the one exception to the non-goal on shipping
  run output, approved with the plan, made on the CI machine under the recording allowlist and
  never committed (D3; register row 2026-11-14, phase 8 final pass).
- `tools/mutate.py` mutants are hand-written exact replacements; the tool generates none (D8).
- Phases 3 and 4 are reviewed on their claim code only (D10).
- Learner-walk agents stand in for newcomers; the owner's sitting is the human check (D13, D18).
- The combined learning check gives evidence across the whole path, not per phase (register row
  2026-11-14, learning check superseded).
- Phase 8's own rows are not guarded by G12 until its close (D1).
- A CR that ends a piece of an event stream is held until the next byte, so an event completed by
  a lone CR at a piece end is recorded after that piece is forwarded (phase 7 D1 order; the
  pinned server writes LF only; P8-R7-9).
- Without `POLLRDHUP` (anything but Linux) a client hang-up behind a pipelined request is not
  passed on to the server (P8-R7-13).
