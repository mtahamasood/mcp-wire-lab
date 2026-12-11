# Mutation of the claim code, final pass (phase 8, D9)

The mutation run that phases 5, 6 and 7 deferred (register row 2026-10-22, lean build of phases
5-7; `specs/phases/05-sdk-client/validation.md` and `06-era-2026/validation.md`, *Claim code*), run
with `tools/mutate.py` (D8). Each mutant is one exact text replacement in a temporary copy of the
tree; the real tree is never written. A mutant is **killed** when its test command fails,
**equivalent** when it cannot change behaviour and its row says why (RP3), and a **survivor** is
neither: it is killed by a new test that pins behaviour the spec specifies, or signed equivalent
with its reason. A survivor that showed a spec gap would get a register row first; none did.

The mutants files are `audits/mutants/phase-05.json`, `phase-06.json`, `phase-07.json` and
`phase-08.json`. Rerun one with `python3 tools/mutate.py audits/mutants/phase-05.json` (with
`vendor/` and `clients/sdk/node_modules` present; the files list them under `links`). The tool's
output is run output and is not committed (A5); this file is the authored report.

## Summary

The section for phase 7 is filled by a later run, between its markers; its row is updated with it.

| Phase | Mutants file | Mutants | Killed | Equivalent | Survivors left | Run |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | `audits/mutants/phase-05.json` | 31 | 31 | 0 | 0 | 2026-11-14 |
| 6 | `audits/mutants/phase-06.json` | 68 | 65 | 3 | 0 | 2026-11-14 |
| 7 | `audits/mutants/phase-07.json` | (not yet run) | | | | |
| 8 | `audits/mutants/phase-08.json` | 227 | 198 | 29 | 0 | 2026-12-03; re-runs of the changed ids 2026-12-11; the 22 `p8-cancel-*` ids 2026-12-11 |

The first run of phase 5 gave 27 killed and 4 survivors; of phase 6, 53 killed and 15 survivors.
The survivors were disposed as the sections below list, and each file was run again, in full, with
the result in the table above. Every `yes` row of the two phases has mutants (how many, by row):
phase 5 C1 17 and C2 14; phase 6 C2 12, C3 8, C4 13, C5 14, C9 4 and C16 17. Rows marked `no` or
`not claim code` in those phases' `validation.md` (phase 5 C4; phase 6 C1, whose envelope
`tap.check` also guards) were not mutated.

The mutants began as the reviewers' 30 hand mutants (`audits/final-pass-review.md`, *Mutation
candidates*), kept with their ids, and were widened to the rest of each row's claim code. Two
differences from that list: `p5-diff-explain-exit` is not carried (it is `--explain`'s exit code,
phase 5 C4, which the phase marks `no`), and `p6-check-task-other-method`, which the review wrote as
`method == "tasks/get"`, is kept as `p6-check-task-other-method-narrow`; the id
`p6-check-task-other-method` is the whole rule switched off.

## Phase 5: `tap/diff.py` (message keys and comparison)

Command for every mutant: `python3 -m unittest tests.test_diff` (about 0.3 s). A test marked
(new) was written in this run to kill a survivor; its row is in `specs/phases/08-final-pass/
validation.md` (C100 onward).

| id | row | target | change | verdict | killed by |
| --- | --- | --- | --- | --- | --- |
| `p5-diff-pop-to-get` | C1 | `tap/diff.py` | a second response with the same id pairs with the request again (P8-R5-2) | killed | `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` |
| `p5-diff-response-direction` | C1 | `tap/diff.py` | a response pairs with a request of its own direction | killed | `tests/test_diff.py::KeysTest::test_renumbered_ids_are_not_a_difference`, `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` (+2 more) |
| `p5-diff-response-id-type` | C1 | `tap/diff.py` | a response pairs by id text only: 1 and "1" are one id | killed | `tests/test_diff.py::KeysTest::test_renumbered_ids_are_not_a_difference`, `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` (+2 more) |
| `p5-diff-request-id-type` | C1 | `tap/diff.py` | a request is filed by id text only (pending side) | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) (+4 more) |
| `p5-diff-error-not-a-response` | C1 | `tap/diff.py` | an error reply is a non-message frame, not paired with its request | killed | `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` |
| `p5-diff-response-key-prefix` | C1 | `tap/diff.py` | a response key keeps the request's direction prefix | killed | `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers`, `tests/test_diff.py::KeysTest::test_response_pairing_keeps_the_id_type` (+1 more) |
| `p5-diff-occurrence-not-counted` | C1 | `tap/diff.py` | a request or notification is keyed without counting its occurrence | killed | `tests/test_diff.py::ExplainTest::test_every_entry_needs_a_note`, `tests/test_diff.py::ExplainTest::test_section_shared_and_ranges` (+2 more) |
| `p5-diff-nonmessage-occurrence` | C1 | `tap/diff.py` | non-message frames of one direction share a key | killed | `tests/test_diff.py::KeysTest::test_non_message_frames_keyed_apart`, `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` |
| `p5-diff-nonmessage-slot` | C1 | `tap/diff.py` | non-message frames are keyed without their direction | killed | `tests/test_diff.py::KeysTest::test_non_message_frames_keyed_apart`, `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` (+1 more) |
| `p5-diff-request-slot-direction` | C1 | `tap/diff.py` | requests and notifications are keyed without their direction | killed | `tests/test_diff.py::KeysTest::test_renumbered_ids_are_not_a_difference`, `tests/test_diff.py::KeysTest::test_response_keyed_by_the_request_it_answers` (+7 more) |
| `p5-diff-cancel-direction` | C1 | `tap/diff.py` | a cancelled requestId is looked up in the other direction | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) |
| `p5-diff-cancel-id-type` | C1 | `tap/diff.py` | a cancelled requestId is looked up by id text only | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) |
| `p5-diff-asked-dropped` | C1 | `tap/diff.py` | a request is never recorded for requestId mapping | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) |
| `p5-diff-id-not-normalised` | C1 | `tap/diff.py` | ids are compared as written | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) (+1 more) |
| `p5-diff-cancel-not-normalised` | C1 | `tap/diff.py` | the requestId of a cancellation is compared as written | killed | `tests/test_diff.py::KeysTest::test_cancelled_request_id_is_mapped`, `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) |
| `p5-diff-cancel-method-gate` | C1 | `tap/diff.py` | the requestId of any notification is mapped to a request key (the review's near-equivalent survivor) | killed | `tests/test_diff.py::KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (new) |
| `p5-diff-nonmessage-text` | C1 | `tap/diff.py` | non-message frames always compare equal | killed | `tests/test_diff.py::EqualityTest::test_timings_and_non_messages_ignored` |
| `p5-diff-same-type` | C2 | `tap/diff.py` | 1, 1.0 and true compare equal | killed | `tests/test_diff.py::EqualityTest::test_number_and_boolean_types_differ` |
| `p5-diff-same-keys` | C2 | `tap/diff.py` | a member only in b is not a difference | killed | `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (new) |
| `p5-diff-same-list-length` | C2 | `tap/diff.py` | a longer array equals its prefix | killed | `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (new) |
| `p5-diff-same-list-order` | C2 | `tap/diff.py` | array order is ignored | killed | `tests/test_diff.py::EqualityTest::test_array_order_matters` |
| `p5-diff-order-ignored` | C2 | `tap/diff.py` | member order is no longer a bytes-only difference | killed | `tests/test_diff.py::EqualityTest::test_member_order_is_a_bytes_only_difference`, `tests/test_diff.py::OutputTest::test_summary_and_exit_codes` |
| `p5-diff-plain-ignored` | C2 | `tap/diff.py` | spacing and escapes are no longer a bytes-only difference | killed | `tests/test_diff.py::EqualityTest::test_member_order_is_a_bytes_only_difference` |
| `p5-diff-plain-always` | C2 | `tap/diff.py` | the compact-form flag is always true | killed | `tests/test_diff.py::EqualityTest::test_member_order_is_a_bytes_only_difference` |
| `p5-diff-bytes-only-counted-as-equal` | C2 | `tap/diff.py` | a bytes-only pair is counted as equal | killed | `tests/test_diff.py::EqualityTest::test_member_order_is_a_bytes_only_difference`, `tests/test_diff.py::OutputTest::test_summary_and_exit_codes` |
| `p5-diff-absent-member` | C2 | `tap/diff.py` | a missing member is shown as null, not (absent) | killed | `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (new), `tests/test_diff.py::OutputTest::test_paths_and_values_listed` |
| `p5-diff-member-only-in-b` | C2 | `tap/diff.py` | a member only in b is not listed | killed | `tests/test_diff.py::OutputTest::test_paths_and_values_listed`, `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (new) |
| `p5-diff-list-extra-item` | C2 | `tap/diff.py` | an extra array item is not listed | killed | `tests/test_diff.py::EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (new) |
| `p5-diff-only-a-dropped` | C2 | `tap/diff.py` | keys only in a are not reported | killed | `tests/test_diff.py::OutputTest::test_only_in_one_trace_listed`, `tests/test_diff.py::OutputTest::test_summary_and_exit_codes` |
| `p5-diff-only-b-dropped` | C2 | `tap/diff.py` | keys only in b are not reported | killed | `tests/test_diff.py::OutputTest::test_only_in_one_trace_listed`, `tests/test_diff.py::OutputTest::test_summary_and_exit_codes` |
| `p5-diff-seq-compared` | C2 | `tap/diff.py` | the frame's seq is compared (timings and seq must not be) | killed | `tests/test_diff.py::EqualityTest::test_timings_and_non_messages_ignored` |

### Survivors of the first run, and what became of them

| Mutant | Why it survived | Disposition |
| --- | --- | --- |
| `p5-diff-pop-to-get` | (the review's P8-R5-2; already killed on the merged tree, so not a survivor of this run) | killed by `KeysTest::test_response_keyed_by_the_request_it_answers` (C22) |
| `p5-diff-cancel-method-gate` | the near-equivalent one: in real traffic only `notifications/cancelled` carries `params.requestId`. The spec text (phase 5 D4) names only that notification, so another notification's `requestId` is compared as written | killed by new `KeysTest::test_only_a_cancellation_has_its_request_id_mapped` (C101); not signed equivalent, since a test can pin what D4 says |
| `p5-diff-same-keys` | no test had a member that only the second trace holds | killed by new `EqualityTest::test_an_extra_member_or_array_item_is_a_difference` (C100) |
| `p5-diff-same-list-length` | no test had an array that is a prefix of the other | killed by the same test (C100) |
| `p5-diff-list-extra-item` | the differing path of an extra array item was never listed in a test | killed by the same test (C100) |

## Phase 6: `client/modern.py` and `tap/check.py`

Commands: `python3 -m unittest tests.test_client_modern` for `client/modern.py` (about 4 s) and
`python3 -m unittest tests.test_check` for `tap/check.py` (about 0.3 s).

| id | row | target | change | verdict | killed by |
| --- | --- | --- | --- | --- | --- |
| `p6-modern-gate-off` | C2 | `client/modern.py` | requests are allowed before discover | killed | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (new), `tests/test_client_modern.py::DiscoverTest::test_no_request_before_discover_reply` (+1 more) |
| `p6-modern-gate-not-called` | C2 | `client/modern.py` | start_request no longer checks that discover has been answered | killed | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (new), `tests/test_client_modern.py::DiscoverTest::test_no_request_before_discover_reply` (+1 more) |
| `p6-modern-ready-early` | C2 | `client/modern.py` | the session is ready before the discover reply | killed | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (new), `tests/test_client_modern.py::DiscoverTest::test_other_error_suggests_2025_era` (+3 more) |
| `p6-modern-ready-never` | C2 | `client/modern.py` | the session is never ready after a good discover | killed | `tests/test_client_modern.py::DiscoverTest::test_no_request_before_discover_reply`, `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope` (+20 more) |
| `p6-modern-version-check` | C2 | `client/modern.py` | any list of supported versions is accepted | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_stops` |
| `p6-modern-version-not-list` | C2 | `client/modern.py` | a supportedVersions that is a string holding the era is accepted | killed | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (new) |
| `p6-modern-32022` | C2 | `client/modern.py` | another error is reported as an unsupported version | killed | `tests/test_client_modern.py::DiscoverTest::test_other_error_suggests_2025_era` |
| `p6-modern-32022-ignored` | C2 | `client/modern.py` | -32022 is reported like any other error (no offered versions, 2025 hint) | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_stops`, `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_with_malformed_data_still_says_what_was_sent` |
| `p6-modern-other-error-hint` | C2 | `client/modern.py` | another error no longer names --era 2025-11-25 | killed | `tests/test_client_modern.py::DiscoverTest::test_other_error_suggests_2025_era` |
| `p6-modern-offered-shown` | C2 | `client/modern.py` | the -32022 stop does not name the offered versions | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_stops`, `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_with_malformed_data_still_says_what_was_sent` |
| `p6-modern-offered-shown-list` | C2 | `client/modern.py` | the version-list stop does not name the offered versions | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_stops` |
| `p6-modern-discover-input-required` | C2 | `client/modern.py` | an input_required reply to discover is not refused | killed | `tests/test_client_modern.py::DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (new) |
| `p6-modern-task-gate` | C3 | `client/modern.py` | a task result is accepted without the extension | killed | `tests/test_client_modern.py::ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` (new), `tests/test_client_modern.py::ResultTypeTest::test_task_only_with_tasks_extension` |
| `p6-modern-task-gate-open` | C3 | `client/modern.py` | task accepted only without the extension | killed | `tests/test_client_modern.py::ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` (new), `tests/test_client_modern.py::ResultTypeTest::test_task_only_with_tasks_extension` |
| `p6-modern-task-caps-from-request` | C3 | `client/modern.py` | request() always treats the tasks extension as declared | killed | `tests/test_client_modern.py::ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` (new), `tests/test_client_modern.py::ResultTypeTest::test_task_only_with_tasks_extension` |
| `p6-modern-declares-tasks` | C3 | `client/modern.py` | any extension counts as declaring tasks | killed | `tests/test_client_modern.py::ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` (new) |
| `p6-modern-absent-is-complete` | C3 | `client/modern.py` | an absent resultType is not a result | killed | `tests/test_client_modern.py::ResultTypeTest::test_complete_and_absent_are_results` |
| `p6-modern-unrecognized-accepted` | C3 | `client/modern.py` | an unrecognized resultType is returned as a result | killed | `tests/test_client_modern.py::ResultTypeTest::test_unrecognized_result_type_is_invalid` |
| `p6-modern-input-required-branch` | C3 | `client/modern.py` | an input_required result is invalid (falls to the unrecognized rule) | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::InputRequiredTest::test_input_requests_without_an_answer_function_cannot_be_answered` (new) (+6 more) |
| `p6-modern-non-object-result` | C3 | `client/modern.py` | a result that is not an object is not refused | killed | `tests/test_client_modern.py::ResultTypeTest::test_unrecognized_result_type_is_invalid` |
| `p6-modern-state-dropped` | C4 | `client/modern.py` | requestState is not echoed | killed | `tests/test_client_modern.py::InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds` (new), `tests/test_client_modern.py::InputRequiredTest::test_retry_carries_responses_and_state_verbatim` (+1 more) |
| `p6-modern-state-truthy` | C4 | `client/modern.py` | an empty requestState is not echoed | killed | `tests/test_client_modern.py::InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds` (new) |
| `p6-modern-state-reencoded` | C4 | `client/modern.py` | requestState is trimmed (not byte for byte) | killed | `tests/test_client_modern.py::InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds` (new) |
| `p6-modern-stale-retry` | C4 | `client/modern.py` | a retry inherits the previous round's fields (P8-R6-3a) | killed | `tests/test_client_modern.py::InputRequiredTest::test_retry_does_not_inherit_a_previous_rounds_state` |
| `p6-modern-responses-dropped` | C4 | `client/modern.py` | the retry carries no inputResponses | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::InputRequiredTest::test_retry_carries_responses_and_state_verbatim` (+2 more) |
| `p6-modern-response-per-key` | C4 | `client/modern.py` | an inputResponses entry is the request, not the answer | killed | `tests/test_client_modern.py::InputRequiredTest::test_unanswerable_request_raises`, `tests/test_client_modern.py::InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent` (new) (+1 more) |
| `p6-modern-responses-all-keys` | C4 | `client/modern.py` | only the first input request is answered | killed | `tests/test_client_modern.py::InputRequiredTest::test_retry_carries_responses_and_state_verbatim` |
| `p6-modern-rounds` | C4 | `client/modern.py` | one request fewer than max_rounds | killed | `tests/test_client_modern.py::InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent` (new), `tests/test_client_modern.py::InputRequiredTest::test_round_limit` |
| `p6-modern-round-limit-break` | C4 | `client/modern.py` | an input request is answered after the last allowed request | killed | `tests/test_client_modern.py::InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent` (new) |
| `p6-modern-round-limit-error` | C4 | `client/modern.py` | the round limit returns an empty result | killed | `tests/test_client_modern.py::InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent` (new), `tests/test_client_modern.py::InputRequiredTest::test_round_limit` |
| `p6-modern-unanswerable` | C4 | `client/modern.py` | no answer function is not refused | killed | `tests/test_client_modern.py::InputRequiredTest::test_input_requests_without_an_answer_function_cannot_be_answered` (new) |
| `p6-modern-params-not-copied` | C4 | `client/modern.py` | the caller's params are the retry's base (aliased) | equivalent | equivalent: `base` is only read: each round copies it with dict(base) and `request` deep-copies the params into the envelope, so nothing the function does writes through the alias. It differs only for a caller that mutates its own params from inside `answer`, which no caller does and no row specifies. |
| `p6-modern-first-request-bare` | C4 | `client/modern.py` | every round sends the bare params (no responses, no state) | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds` (new) (+3 more) |
| `p6-modern-sub-key-type` | C5 | `client/modern.py` | a notification is filed under the stringified subscription id | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::EnvelopeTest::test_notifications_carry_no_envelope` (+6 more) |
| `p6-modern-sub-wait-key-type` | C5 | `client/modern.py` | a wait looks up the stringified id (3 and "3" are one stream) | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::EnvelopeTest::test_notifications_carry_no_envelope` (+7 more) |
| `p6-modern-sub-messages-key-type` | C5 | `client/modern.py` | seen() looks up the stringified id | killed | `tests/test_client_modern.py::ListenTest::test_notifications_routed_by_subscription_id`, `tests/test_client_modern.py::ListenTest::test_wait_for_takes_only_the_method_asked_for` (+1 more) |
| `p6-modern-sub-ack-id` | C5 | `client/modern.py` | the acknowledgment is matched on the stringified listen id | killed | `tests/test_client_modern.py::EnvelopeTest::test_every_request_carries_the_envelope`, `tests/test_client_modern.py::EnvelopeTest::test_notifications_carry_no_envelope` (+5 more) |
| `p6-modern-sub-ack-any` | C5 | `client/modern.py` | the acknowledgment of any subscription satisfies listen | killed | `tests/test_client_modern.py::ListenTest::test_notifications_routed_by_subscription_id`, `tests/test_client_modern.py::ListenTest::test_ack_matched_by_subscription_id_type_included` |
| `p6-modern-wait-method` | C5 | `client/modern.py` | wait_for takes a notification of any method (P8-R6-3b) | killed | `tests/test_client_modern.py::ListenTest::test_wait_for_takes_only_the_method_asked_for` |
| `p6-modern-wait-match` | C5 | `client/modern.py` | wait_for ignores its match predicate | killed | `tests/test_client_modern.py::ListenTest::test_wait_for_takes_the_notification_its_match_accepts` (new) |
| `p6-modern-wait-consume` | C5 | `client/modern.py` | a matched notification is not consumed (read twice) | killed | `tests/test_client_modern.py::ListenTest::test_notifications_routed_by_subscription_id`, `tests/test_client_modern.py::ListenTest::test_wait_for_takes_only_the_method_asked_for` (+1 more) |
| `p6-modern-feed-no-notify` | C5 | `client/modern.py` | a filed notification does not wake a waiter | killed | `tests/test_client_modern.py::ListenTest::test_a_waiter_is_woken_when_its_notification_arrives` (new) |
| `p6-modern-close-no-cancel` | C5 | `client/modern.py` | close() sends no notifications/cancelled | killed | `tests/test_client_modern.py::EnvelopeTest::test_notifications_carry_no_envelope`, `tests/test_client_modern.py::ListenTest::test_close_sends_cancelled_with_listen_id` |
| `p6-modern-close-twice` | C5 | `client/modern.py` | close() cancels again when called twice | equivalent | equivalent: Session.cancel is itself idempotent: wire.abandon returns False for a request already abandoned, and cancel then sends nothing and returns False, so a second close() sends no second notifications/cancelled and returns False with or without the `closed` flag (test_close_sends_cancelled_with_listen_id already asserts both). |
| `p6-modern-sub-id` | C5 | `client/modern.py` | the subscription's id is the stringified listen id | killed | `tests/test_client_modern.py::ListenTest::test_ack_matched_by_subscription_id_type_included`, `tests/test_client_modern.py::ListenTest::test_close_sends_cancelled_with_listen_id` (+1 more) |
| `p6-modern-listen-error-ignored` | C5 | `client/modern.py` | an error answering listen is reported as a plain RuntimeError | killed | `tests/test_client_modern.py::ListenTest::test_listen_error_is_raised_not_timed_out` |
| `p6-modern-listen-timeout-cancel` | C5 | `client/modern.py` | a listen that times out is not cancelled | killed | `tests/test_client_modern.py::ListenTest::test_a_listen_with_no_acknowledgment_times_out_and_is_cancelled` (new) |
| `p6-check-input-required` | C9 | `tap/check.py` | an input_required result is checked against the method's own result | killed | `tests/test_check.py::CheckTest::test_input_required_result_checked_against_its_definition` |
| `p6-check-input-required-def` | C9 | `tap/check.py` | the input_required rule picks no definition | killed | `tests/test_check.py::CheckTest::test_input_required_result_checked_against_its_definition` |
| `p6-check-input-required-any-type` | C9 | `tap/check.py` | any resultType is checked as InputRequiredResult | killed | `tests/test_check.py::CheckTest::test_input_required_result_checked_against_its_definition`, `tests/test_check.py::ExtensionCheckTest::test_findings_labelled_sep_2663` (+3 more) |
| `p6-check-input-required-2025` | C9 | `tap/check.py` | the rule fires on a revision whose schema has no InputRequiredResult (KeyError) | killed | `tests/test_check.py::CheckTest::test_input_required_rule_does_not_apply_where_the_schema_has_no_such_definition` (new) |
| `p6-check-name-collision` | C16 | `tap/check.py` | an extension definition may shadow a pinned one | killed | `tests/test_check.py::ExtensionCheckTest::test_collision_with_pinned_schema_stops` |
| `p6-check-method-collision` | C16 | `tap/check.py` | an extension may redefine a pinned method | killed | `tests/test_check.py::ExtensionCheckTest::test_collision_with_pinned_schema_stops` |
| `p6-check-pinned-methods-alias` | C16 | `tap/check.py` | the pinned method index is aliased, not copied | equivalent | equivalent: `pinned_methods` is only read, by the collision loop, before `schema.by_method` is reassigned; the loop never writes to it, so the copy is defensive and an alias behaves the same. |
| `p6-check-ref-resolve` | C16 | `tap/check.py` | an unresolved extension $ref is not caught at load | killed | `tests/test_check.py::ExtensionCheckTest::test_an_unresolved_ref_in_the_extension_stops_at_load_whatever_the_trace` (new), `tests/test_check.py::ExtensionCheckTest::test_collision_with_pinned_schema_stops` |
| `p6-check-ref-prefix` | C16 | `tap/check.py` | a $ref with another prefix is accepted at load | killed | `tests/test_check.py::ExtensionCheckTest::test_an_unresolved_ref_in_the_extension_stops_at_load_whatever_the_trace` (new) |
| `p6-check-label` | C16 | `tap/check.py` | extension frames are not labelled SEP-2663 or counted | killed | `tests/test_check.py::ExtensionCheckTest::test_findings_labelled_sep_2663`, `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result` (+2 more) |
| `p6-check-by-method` | C16 | `tap/check.py` | the merged method index is not rebuilt | killed | `tests/test_check.py::ExtensionCheckTest::test_findings_labelled_sep_2663`, `tests/test_check.py::ExtensionCheckTest::test_tasks_frames_checked_against_sep_2663` |
| `p6-check-defs-merge` | C16 | `tap/check.py` | the merged definitions are not installed | killed | `tests/test_check.py::ExtensionCheckTest::test_findings_labelled_sep_2663`, `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result` (+1 more) |
| `p6-check-extension-defs` | C16 | `tap/check.py` | the extension's definition names are not recorded | killed | `tests/test_check.py::ExtensionCheckTest::test_findings_labelled_sep_2663`, `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result` (+2 more) |
| `p6-check-no-extensions` | C16 | `tap/check.py` | --no-extensions still loads the extension | killed | `tests/test_check.py::ExtensionCheckTest::test_collision_with_pinned_schema_stops`, `tests/test_check.py::ExtensionCheckTest::test_no_extensions_and_2025_ignore_the_file` |
| `p6-check-extension-2025` | C16 | `tap/check.py` | 2025-11-25 loads the 2026 extension file | killed | `tests/test_check.py::CheckTest::test_error_frames_are_validated`, `tests/test_check.py::CheckTest::test_input_required_rule_does_not_apply_where_the_schema_has_no_such_definition` (new) (+6 more) |
| `p6-check-task-other-method` | C16 | `tap/check.py` | a task result on another method than tools/call is accepted | killed | `tests/test_check.py::ExtensionCheckTest::test_task_result_on_other_method_fails` |
| `p6-check-task-other-method-narrow` | C16 | `tap/check.py` | a task result is refused only on tasks/get | killed | `tests/test_check.py::ExtensionCheckTest::test_task_result_on_other_method_fails` |
| `p6-check-task-rule-off` | C16 | `tap/check.py` | a resultType "task" is not checked as CreateTaskResult | killed | `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result`, `tests/test_check.py::ExtensionCheckTest::test_task_result_on_other_method_fails` (+1 more) |
| `p6-check-task-without-extension` | C16 | `tap/check.py` | the task rule fires without the extension loaded (KeyError) | killed | `tests/test_check.py::ExtensionCheckTest::test_no_extensions_and_2025_ignore_the_file` |
| `p6-check-task-def` | C16 | `tap/check.py` | a task result is checked against the method's result, not CreateTaskResult | killed | `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result`, `tests/test_check.py::ExtensionCheckTest::test_tasks_frames_checked_against_sep_2663` |
| `p6-check-extension-count` | C16 | `tap/check.py` | extension frames are not counted for the SEP-2663 line | killed | `tests/test_check.py::ExtensionCheckTest::test_task_result_checked_against_create_task_result`, `tests/test_check.py::ExtensionCheckTest::test_tasks_frames_checked_against_sep_2663` |

### Survivors of the first run, and what became of them

| Mutant | Why it survived | Disposition |
| --- | --- | --- |
| `p6-modern-version-not-list` | no test had a `supportedVersions` that is a string holding the era | killed by new `DiscoverTest::test_a_malformed_discover_reply_stops_the_session` (C102) |
| `p6-modern-discover-input-required` | no test had an `input_required` reply to `server/discover` | killed by the same test (C102) |
| `p6-modern-declares-tasks` | no test declared another extension | killed by new `ResultTypeTest::test_task_needs_the_tasks_extension_not_just_any_extension` (C103) |
| `p6-modern-state-truthy` | no test had an empty `requestState` | killed by new `InputRequiredTest::test_request_state_is_echoed_byte_for_byte_whatever_it_holds` (C104) |
| `p6-modern-state-reencoded` | the fake server's state had no padding to lose | killed by the same test (C104) |
| `p6-modern-round-limit-break` | the extra answer at the last round is discarded and the loop ends in `TooManyRounds` either way | killed by new `InputRequiredTest::test_no_answer_is_computed_for_a_round_that_is_not_sent` (C104) |
| `p6-modern-unanswerable` | the test used an answer function that fails, never `answer=None` | killed by new `InputRequiredTest::test_input_requests_without_an_answer_function_cannot_be_answered` (C104) |
| `p6-modern-wait-match` | no caller and no test passes `match` | killed by new `ListenTest::test_wait_for_takes_the_notification_its_match_accepts` (C105) |
| `p6-modern-feed-no-notify` | `listen` polls every 0.05 s, which hides a lost wake-up, and `wait_for` still returns at its timeout | killed by new `ListenTest::test_a_waiter_is_woken_when_its_notification_arrives` (C105) |
| `p6-modern-listen-timeout-cancel` | no test let a `listen` run out of time | killed by new `ListenTest::test_a_listen_with_no_acknowledgment_times_out_and_is_cancelled` (C105) |
| `p6-check-input-required-2025` | no test put `resultType: "input_required"` in a 2025-11-25 result | killed by new `CheckTest::test_input_required_rule_does_not_apply_where_the_schema_has_no_such_definition` (C106) |
| `p6-check-ref-prefix` | the loader's `$ref` test used only a missing definition, never another prefix | killed by new `ExtensionCheckTest::test_an_unresolved_ref_in_the_extension_stops_at_load_whatever_the_trace` (C107) |
| `p6-modern-params-not-copied` | `base` is only read | signed equivalent (reason in the table above) |
| `p6-modern-close-twice` | `Session.cancel` is already idempotent through `wire.abandon` | signed equivalent (reason in the table above) |
| `p6-check-pinned-methods-alias` | `pinned_methods` is only read | signed equivalent (reason in the table above) |

### Findings

- No spec gap: every survivor was a missing test of behaviour the spec states, or equivalent.
- No change to `tap/diff.py`, `client/modern.py` or `tap/check.py` was needed.
- `Subscription.wait_for(..., match=)` and `Registry.wait(..., match=)` have no caller in the
  repository (the tours wait by method alone). The parameter is now tested; it could also be
  removed. Not changed (claim code, outside this task).

## Phase 7: `tap/http.py` and `client/http_wire.py`

<!-- BEGIN phase 7 -->
Not yet run. Another run fills this section from `audits/mutants/phase-07.json`: the table of
every mutant with its verdict and the test that killed it, and the survivors' dispositions, in the
form of the sections above.
<!-- END phase 7 -->

## Phase 8: `tools/mutate.py` and `clients/sdk/src/order.ts`

<!-- BEGIN phase 8 -->
Run on 2026-12-03 from branch `phase-08-mutants-08` (tip before this report: the commit that holds
the mutants file); 193 mutants then (161 killed, 32 equivalent, 0 survivors). The review of that run
(`audits/final-pass-review.md`, P8-MU-2 to P8-MU-7) found five mutants of the new kill code signed
equivalent wrongly and other gaps, and changed `tools/mutate.py`; the spec then had 205 mutants (the
`p8-mutate-timeout-kill-late` line no longer exists; thirteen were added). The 84 mutants that the
change can reach (the 83 `p8-mutate-*` and `p8-httpwire-version-reset`) were run again on 2026-12-11
under the shared lock (`--only`), and a second review round (R2-1: the group must be killed by one
signal, on a timeout and after a normal end) changed `run_command` once more: 27 mutants (the 23 of the C164 and C173
kill code, `p8-mutate-no-new-session` and the three new `p8-mutate-group-*` ones) were run again after
that. A third round (R3-1) made the timeout independent of the group kill (`proc.kill()` of the
leader) and ignored a refused group kill; those 27 and two new mutants (29 in all) were run again. Main then changed `client/http_wire.py` (the reader threads are started under the wire's lock, 9e93b0a and 7722722); this branch merged it, `p8-httpwire-join-no-stream` was re-anchored to the locked `join`, and the 33 mutants of `client/http_wire.py` and `client/wire.py` were run again: the verdicts are the same (30 killed, 3 equivalent). Their rows replace the
earlier ones; the other rows are the verdicts of 2026-12-03. `a6c6156` was committed as a work in
progress; the red, green and mutation runs recorded here were made on that code (unchanged up to
`8212c25`), the round 2 fix is `ba7dbe5` and the round 3 fix `28750f1`.

The first run was `python3 tools/mutate.py --root . audits/mutants/phase-08.json` with
`vendor/` and `clients/sdk/node_modules` linked, Node 24.22.0, 193 mutants. The merged result of
all the runs, one row per mutant: **227 mutants, 198 killed, 29
equivalent, 0 survivors, 0 errors** (the 205 of the runs above, 179 killed and 26 equivalent, and the
22 `p8-cancel-*` mutants of C206, below: 19 killed and 3 equivalent). The 29 equivalent ones are signed in the file with the
reason (the `equivalent` field, repeated in the table); each still ran, and none was killed by a test
(one that is, would say so in its row). A mutant is run with the command of the code it changes:

| Code | Mutants | Command |
| --- | --- | --- |
| `tools/mutate.py` | 88 | `python3 -m unittest tests.test_mutate` |
| `client/http_wire.py`, `client/wire.py` | 33 | `python3 -m unittest tests.test_client_http` (22 with only its `Era2026Test`, `HttpWireTest` and `HttpStreamTest`) |
| `client/handlers.py`, `client/modern.py`, `client/server_tour.py` | 26 | `python3 -m unittest tests.test_client_handlers`, `tests.test_client_modern`, `tests.test_client_server_tour` (two mutants run the first and the last together) |
| `clients/sdk/src/order.ts` | 17 | `node --test clients/sdk/test/order.test.ts` |
| `clients/sdk/src/client.ts`, `era.ts`, `steps.ts`, `tour.ts`, `server_tour.ts` | 21 | `node --test clients/sdk/test/close.test.ts` |
| `clients/sdk/src/listen.ts`, `client.ts`, `era.ts` | 20 | `node --test clients/sdk/test/listen.test.ts` |
| `client/tour.py`, `clients/sdk/src/tour.ts`, `clients/sdk/src/era.ts` (the cancelled call, C206) | 22 | `python3 -m unittest tests.test_e2e.CancelWindowTest` |

The Node tests do
not name the failing test in the tool's output, so a Node row names the test file. A test marked (new)
was written in this run to kill a survivor; its row is in `specs/phases/08-final-pass/validation.md`
(C160 onward). The run's logs are run output and are not committed (A5).

The full run overlapped other work on this machine for most of its length (the load of other
builders' tests and tap batches), so the 59 verdicts that rest on a timeout or a timing test, or that
took 15 s or more, were run again alone under the shared lock (`--only`, 59 mutants): 58 gave the same
verdict. One changed: `p8-httpwire-receivers-not-discarded` was killed in the full run by
`HttpStreamTest::test_get_stream_delivers_requests_and_notifications` (an error under load) and is
equivalent when run alone, as its signed reason says; the table has the verdict of the quiet run.
That test errored on a mutant that cannot change behaviour, so it is itself load-sensitive (see
Findings). Logs: the full run and the re-run, `full.md` and `recheck.md`, in the run's scratch folder.

| id | row | target | change | verdict | killed by |
| --- | --- | --- | --- | --- | --- |
| `p8-mutate-count-zero-ok` | C6 | `tools/mutate.py` | a text that occurs several times is applied, not an error | killed | `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error` |
| `p8-mutate-count-many-ok` | C6 | `tools/mutate.py` | a text that occurs zero times is run unchanged, not an error | killed | `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error` |
| `p8-mutate-replace-first` | C6 | `tools/mutate.py` | only the first occurrence is replaced | equivalent | equivalent: the replacement runs only when the text occurs exactly once, so replacing the first occurrence and replacing all of them are the same edit |
| `p8-mutate-real-tree` | C6 | `tools/mutate.py` | the mutant is written to the real tree, not the copy | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) (+13 more) |
| `p8-mutate-run-cwd` | C6 | `tools/mutate.py` | the command runs in the caller's directory, not in the copy | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_a_group_member_that_cleared_its_environment_dies_with_a_timeout` (new) (+23 more) |
| `p8-mutate-no-restore` | C6 | `tools/mutate.py` | the file is not restored after the command | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) (+22 more) |
| `p8-mutate-cmp-skipped` | C6 | `tools/mutate.py` | the byte comparison is never made | killed | `tests/test_mutate.py::MutateTest::test_a_restore_that_does_not_match_the_original_stops_the_run` (new) |
| `p8-mutate-cmp-inverted` | C6 | `tools/mutate.py` | a restored file is reported as not restored | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) (+23 more) |
| `p8-mutate-cmp-shallow` | C6 | `tools/mutate.py` | the comparison trusts size and mtime | equivalent | equivalent: shallow=True compares os.stat signatures first and falls back to the bytes when they differ; the restore has just rewritten the target, so its mtime differs from the original's and the bytes are compared anyway; only a rewrite with the same size in the same clock tick of the filesystem would be trusted, and that cannot happen after write_bytes |
| `p8-mutate-mismatch-continues` | C6 | `tools/mutate.py` | a mismatch is printed and the run goes on | killed | `tests/test_mutate.py::MutateTest::test_a_restore_that_does_not_match_the_original_stops_the_run` (new) |
| `p8-mutate-restore-silent` | C6 | `tools/mutate.py` | the restore is not reported | killed | `tests/test_mutate.py::MutateTest::test_restores_original_and_checks_with_cmp` |
| `p8-mutate-root-runs-unchecked` | C6 | `tools/mutate.py` | an entry in the real runs/ does not stop the run | killed | `tests/test_mutate.py::MutateTest::test_refuses_when_runs_dir_has_leftovers` |
| `p8-mutate-root-runs-wrong-dir` | C6 | `tools/mutate.py` | the leftover check looks at another folder | killed | `tests/test_mutate.py::MutateTest::test_refuses_when_runs_dir_has_leftovers` |
| `p8-mutate-runs-not-emptied` | C6 | `tools/mutate.py` | the copy's runs/ is not emptied before a command | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) (+23 more) |
| `p8-mutate-runs-not-recreated` | C6 | `tools/mutate.py` | the copy has no runs/ folder for a command to write in | killed | `tests/test_mutate.py::MutateTest::test_runs_is_empty_and_present_before_every_command` (new) |
| `p8-mutate-runs-copy-guard` | C6 | `tools/mutate.py` | the check after emptying the copy's runs/ is off | equivalent | equivalent: the check follows rmtree and mkdir of the same folder, so it can find an entry only if another process writes there in between; the copy is private and no command runs then |
| `p8-mutate-runs-copy-guard-setup` | C6 | `tools/mutate.py` | the check of runs/ right after the copy is made is off | equivalent | equivalent: the copy holds the root's tracked and untracked files; an entry in the root's runs/ stops the run before the copy is made (the check above it), and the copy does not get an entry the root lacks |
| `p8-mutate-baseline-runs-not-emptied` | C6 | `tools/mutate.py` | a baseline command starts with the previous baseline's recordings | killed | `tests/test_mutate.py::MutateTest::test_runs_is_empty_and_present_before_every_command` (new) |
| `p8-mutate-baseline-every-mutant` | C6 | `tools/mutate.py` | the baseline runs once per mutant, not once per distinct command | killed | `tests/test_mutate.py::MutateTest::test_baseline_runs_once_per_distinct_command` (new) |
| `p8-mutate-baseline-red-ignored` | C6 | `tools/mutate.py` | a red baseline stops the run only on a timeout | killed | `tests/test_mutate.py::MutateTest::test_baseline_red_stops_with_2` |
| `p8-mutate-signal-not-killed` | C6 | `tools/mutate.py` | a command killed by a signal (negative exit) is not a kill | killed | `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) |
| `p8-mutate-timeout-not-reported` | C6 | `tools/mutate.py` | a timeout is reported as a plain kill | killed | `tests/test_mutate.py::MutateTest::test_a_timeout_kills_a_child_in_a_session_of_its_own` (new), `tests/test_mutate.py::MutateTest::test_timeout_flag_applies_when_a_mutant_has_none_and_kills_what_the_command_started` (new) (+1 more) |
| `p8-mutate-equivalent-ignored` | C6 | `tools/mutate.py` | a signed mutant that survives is a survivor | killed | `tests/test_mutate.py::MutateTest::test_a_folder_inside_a_repository_is_copied_whole_not_by_the_repositorys_list` (new), `tests/test_mutate.py::MutateTest::test_a_plain_copy_leaves_out_git_and_bytecode_folders` (new) (+7 more) |
| `p8-mutate-equivalent-killed-unsaid` | C6 | `tools/mutate.py` | a signed mutant that is killed does not say so | killed | `tests/test_mutate.py::MutateTest::test_a_signed_mutant_that_is_killed_is_reported_killed_and_says_so` (new) |
| `p8-mutate-exit-always-zero` | C6 | `tools/mutate.py` | the exit is 0 whatever the verdicts | killed | `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error`, `tests/test_mutate.py::MutateTest::test_reports_killed_and_survived` |
| `p8-mutate-exit-survivors-only` | C6 | `tools/mutate.py` | an error does not fail the run | killed | `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error` |
| `p8-mutate-exit-errors-only` | C6 | `tools/mutate.py` | a survivor does not fail the run | killed | `tests/test_mutate.py::MutateTest::test_reports_killed_and_survived` |
| `p8-mutate-count-killed` | C6 | `tools/mutate.py` | a timeout kill is not counted as killed | killed | `tests/test_mutate.py::MutateTest::test_timeout_is_reported_separately` |
| `p8-mutate-count-equivalent` | C6 | `tools/mutate.py` | equivalent mutants are not counted | killed | `tests/test_mutate.py::MutateTest::test_command_gets_no_stdin_and_odd_output_does_not_stop_the_tool` (new), `tests/test_mutate.py::MutateTest::test_runs_is_empty_and_present_before_every_command` (new) (+1 more) |
| `p8-mutate-error-row-runs` | C6 | `tools/mutate.py` | an ambiguous text is reported as a survivor | killed | `tests/test_mutate.py::MutateTest::test_missing_or_ambiguous_text_is_an_error` |
| `p8-mutate-failing-tests-lost` | C6 | `tools/mutate.py` | the command's stderr, where unittest prints its failures, is dropped | killed | `tests/test_mutate.py::MutateTest::test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output` (new), `tests/test_mutate.py::MutateTest::test_killed_row_names_failing_tests` |
| `p8-mutate-copy-no-untracked` | D8 | `tools/mutate.py` | a new file that git does not track yet is not copied | killed | `tests/test_mutate.py::MutateTest::test_copy_of_a_repository_holds_tracked_and_untracked_files_but_not_ignored_ones` (new) |
| `p8-mutate-copy-no-tracked` | D8 | `tools/mutate.py` | a tracked file is not copied | killed | `tests/test_mutate.py::MutateTest::test_copy_of_a_repository_holds_tracked_and_untracked_files_but_not_ignored_ones` (new) |
| `p8-mutate-copy-ignored` | D8 | `tools/mutate.py` | ignored files (run output, caches) are copied | killed | `tests/test_mutate.py::MutateTest::test_copy_of_a_repository_holds_tracked_and_untracked_files_but_not_ignored_ones` (new) |
| `p8-mutate-copy-walk-always` | D8 | `tools/mutate.py` | a git repository is copied by a plain walk | killed | `tests/test_mutate.py::MutateTest::test_copy_of_a_repository_holds_tracked_and_untracked_files_but_not_ignored_ones` (new) |
| `p8-mutate-copy-git-subdir` | D8 | `tools/mutate.py` | a folder inside a repository, not its root, is copied by the repository's file list | killed | `tests/test_mutate.py::MutateTest::test_a_folder_inside_a_repository_is_copied_whole_not_by_the_repositorys_list` (new) |
| `p8-mutate-copy-walk-git` | D8 | `tools/mutate.py` | a plain walk copies .git | killed | `tests/test_mutate.py::MutateTest::test_a_plain_copy_leaves_out_git_and_bytecode_folders` (new) |
| `p8-mutate-copy-walk-pycache` | D8 | `tools/mutate.py` | a plain walk copies __pycache__ | killed | `tests/test_mutate.py::MutateTest::test_a_plain_copy_leaves_out_git_and_bytecode_folders` (new) |
| `p8-mutate-copy-walk-runs` | D8 | `tools/mutate.py` | a plain walk copies runs/ | equivalent | equivalent: a runs/ with entries stops the run before the copy is made, and an empty one has nothing to copy; fresh_runs recreates it either way |
| `p8-mutate-copy-empty-name` | D8 | `tools/mutate.py` | the empty name after git's last NUL is kept | equivalent | equivalent: the empty name joins to the root itself, which is not a file, so make_copy skips it |
| `p8-mutate-copy-unsorted` | D8 | `tools/mutate.py` | the file list is not sorted or de-duplicated | equivalent | equivalent: the list only drives copying; a file named twice is copied twice to the same place, and the order does not matter |
| `p8-mutate-copy-broken-symlink` | D8 | `tools/mutate.py` | a broken symlink is no longer skipped explicitly | equivalent | equivalent: a broken symlink is not a file (is_file follows it), so the first clause already skips what the second names |
| `p8-mutate-copy-copy2` | D8 | `tools/mutate.py` | modification times are not kept | equivalent | equivalent: nothing reads the copy's mtimes: the restore comparison is byte for byte (shallow=False) and bytecode is not written (PYTHONDONTWRITEBYTECODE) |
| `p8-mutate-link-copied` | D8 | `tools/mutate.py` | a linked path is copied and then linked over it | killed | `tests/test_mutate.py::MutateTest::test_linked_paths_are_linked_not_copied_and_a_missing_one_is_refused` (new) |
| `p8-mutate-link-prefix` | D8 | `tools/mutate.py` | a sibling whose name starts with a linked path's is skipped too | killed | `tests/test_mutate.py::MutateTest::test_linked_paths_are_linked_not_copied_and_a_missing_one_is_refused` (new) |
| `p8-mutate-link-exact` | D8 | `tools/mutate.py` | a file named exactly as a linked path is copied | equivalent | equivalent: a linked path is a directory or a gitlink, for which make_copy's is_file test already skips the exact name |
| `p8-mutate-link-missing-ok` | D8 | `tools/mutate.py` | a link to a path that does not exist is made without a word | killed | `tests/test_mutate.py::MutateTest::test_linked_paths_are_linked_not_copied_and_a_missing_one_is_refused` (new) |
| `p8-mutate-link-relative` | D8 | `tools/mutate.py` | the link target is not resolved | equivalent | equivalent: main resolves --root before anything is copied, so root / x is already absolute and src.resolve() differs only if x is itself a symlink, which the link still follows |
| `p8-mutate-env-bytecode` | D8 | `tools/mutate.py` | the command may write bytecode into the copy | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new) (+11 more) |
| `p8-mutate-env-dropped` | D8 | `tools/mutate.py` | the command runs with the caller's environment unchanged | killed | `tests/test_mutate.py::MutateTest::test_command_is_split_like_a_shell_and_runs_with_bytecode_off` (new) |
| `p8-mutate-shlex` | D8 | `tools/mutate.py` | the command is split at every space, quotes and all | killed | `tests/test_mutate.py::MutateTest::test_a_command_killed_by_a_signal_is_a_kill` (new), `tests/test_mutate.py::MutateTest::test_a_folder_inside_a_repository_is_copied_whole_not_by_the_repositorys_list` (new) (+9 more) |
| `p8-mutate-stdin` | D8 | `tools/mutate.py` | the command inherits the tool's stdin | killed | `tests/test_mutate.py::MutateTest::test_command_gets_no_stdin_and_odd_output_does_not_stop_the_tool` (new) |
| `p8-mutate-decode-strict` | D8 | `tools/mutate.py` | output that is not UTF-8 stops the tool | killed | `tests/test_mutate.py::MutateTest::test_command_gets_no_stdin_and_odd_output_does_not_stop_the_tool` (new) |
| `p8-mutate-no-new-session` | D8 | `tools/mutate.py` | the command is not the leader of a group of its own, so the group kill finds no group and the timeout does not end the command | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_a_group_member_that_cleared_its_environment_dies_with_a_timeout` (new) (+2 more) |
| `p8-mutate-kill-leader-only` | C164 | `tools/mutate.py` | the group is not killed by a signal, only the command is; a member that cleared its environment of the tag (env -i) is left to the scan of /proc, which a member that keeps forking its successor can outrun | killed | `tests/test_mutate.py::KillTest::test_a_timeout_kills_the_group_with_one_signal` (new), `tests/test_mutate.py::KillTest::test_the_group_of_a_command_that_ended_is_killed_with_one_signal` (new) |
| `p8-mutate-group-kill-dropped` | C164 | `tools/mutate.py` | the group is never sent a signal; only the scan of /proc kills what the command started | killed | `tests/test_mutate.py::KillTest::test_a_timeout_kills_the_group_with_one_signal` (new), `tests/test_mutate.py::KillTest::test_the_group_of_a_command_that_ended_is_killed_with_one_signal` (new) |
| `p8-mutate-group-kill-timeout-only` | C164 | `tools/mutate.py` | the group is killed by signal only on a timeout, not after a command that ended by itself | killed | `tests/test_mutate.py::KillTest::test_the_group_of_a_command_that_ended_is_killed_with_one_signal` (new) |
| `p8-mutate-group-gone-raises` | C164 | `tools/mutate.py` | an empty group (a command that ended and left nothing) raises out of run_command | killed | `tests/test_mutate.py::KillTest::test_a_group_kill_that_fails_does_not_stop_the_tool` (new), `tests/test_mutate.py::KillTest::test_a_timeout_ends_the_command_even_when_the_group_kill_fails` (new) (+27 more) |
| `p8-mutate-group-denied-raises` | C164 | `tools/mutate.py` | a group kill that is refused (the group id taken by another user's group) raises out of run_command | killed | `tests/test_mutate.py::KillTest::test_a_group_kill_that_fails_does_not_stop_the_tool` (new), `tests/test_mutate.py::KillTest::test_a_timeout_ends_the_command_even_when_the_group_kill_fails` (new) |
| `p8-mutate-leader-kill-dropped` | D8 | `tools/mutate.py` | R3-1: the timeout rests on the group kill alone: when it finds no group, the tool waits for the command to end by itself | killed | `tests/test_mutate.py::KillTest::test_a_timeout_ends_the_command_even_when_the_group_kill_fails` (new) |
| `p8-mutate-timeout-default` | D8 | `tools/mutate.py` | a mutant's own timeout is ignored | killed | `tests/test_mutate.py::KillTest::test_a_timeout_in_a_spec_must_be_a_positive_number` (new), `tests/test_mutate.py::MutateTest::test_timeout_is_reported_separately` |
| `p8-mutate-timeout-flag` | D8 | `tools/mutate.py` | --timeout is ignored | killed | `tests/test_mutate.py::MutateTest::test_a_timeout_kills_a_child_in_a_session_of_its_own` (new), `tests/test_mutate.py::MutateTest::test_timeout_flag_applies_when_a_mutant_has_none_and_kills_what_the_command_started` (new) |
| `p8-mutate-timeout-bool` | D8 | `tools/mutate.py` | a timeout of true is accepted (and means 1 second) | killed | `tests/test_mutate.py::KillTest::test_a_timeout_in_a_spec_must_be_a_positive_number` (new) |
| `p8-mutate-timeout-text` | D8 | `tools/mutate.py` | a timeout given as text is accepted and silently becomes the default | killed | `tests/test_mutate.py::KillTest::test_a_timeout_in_a_spec_must_be_a_positive_number` (new) |
| `p8-mutate-timeout-zero` | D8 | `tools/mutate.py` | a timeout of 0 is accepted | killed | `tests/test_mutate.py::KillTest::test_a_timeout_in_a_spec_must_be_a_positive_number` (new) |
| `p8-mutate-timeout-inf` | D8 | `tools/mutate.py` | an infinite (or NaN) timeout is accepted | killed | `tests/test_mutate.py::KillTest::test_a_timeout_in_a_spec_must_be_a_positive_number` (new) |
| `p8-mutate-session-dropped` | C173 | `tools/mutate.py` | the command's session is not searched (a child that cleared the tag and left the group survives) | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new) |
| `p8-mutate-session-skipped` | C173 | `tools/mutate.py` | a process is found by its tag only | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_a_process_is_found_by_its_session_without_the_tag` (new) |
| `p8-mutate-session-field` | C173 | `tools/mutate.py` | the process group id is read as the session id | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new) |
| `p8-mutate-session-gone-raises` | C173 | `tools/mutate.py` | a process that has gone since the listing stops the tool | killed | `tests/test_mutate.py::KillTest::test_the_session_of_a_process_is_read_from_proc_and_a_gone_one_has_none` (new) |
| `p8-order-response-at-once` | C3 | `clients/sdk/src/order.ts` | a response is handed over at once (the pre-fix order) | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-inverted` | C3 | `clients/sdk/src/order.ts` | notifications are late and responses at once | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-all-late` | C3 | `clients/sdk/src/order.ts` | every message is one microtask late, notifications included (the SDK then adds its own) | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-no-result` | C3 | `clients/sdk/src/order.ts` | a result is not a response | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-no-error` | C3 | `clients/sdk/src/order.ts` | an error reply is not a response | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-method-test` | C3 | `clients/sdk/src/order.ts` | a message with a method is a response if it also has a result or error | equivalent | equivalent: a JSON-RPC request or notification has no result or error member, and a response has no method, so the method test never decides for a well-formed message; the SDK parses every message against its schema before it reaches onmessage |
| `p8-order-never-a-response` | C3 | `clients/sdk/src/order.ts` | no message is a response | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-setimmediate` | C3 | `clients/sdk/src/order.ts` | a response is handed over a macrotask late, not a microtask | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-extra-dropped` | C3 | `clients/sdk/src/order.ts` | a late response loses the transport's second argument | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-extra-dropped-now` | C3 | `clients/sdk/src/order.ts` | a notification or request loses the transport's second argument | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-slot-unwrapped` | C3 | `clients/sdk/src/order.ts` | the handler the SDK sets is stored as it is | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-slot-cleared-wrapped` | C3 | `clients/sdk/src/order.ts` | a cleared handler is wrapped, so the slot is never empty | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-slot-reads-nothing` | C3 | `clients/sdk/src/order.ts` | the slot reads as empty, so a caller that chains the old handler finds none | killed | `clients/sdk/test/order.test.ts` |
| `p8-order-wrapper-recursion` | C3 | `clients/sdk/src/order.ts` | the wrapper calls whatever the slot holds, not the handler it was made for | killed | `clients/sdk/test/order.test.ts` (timeout) |
| `p8-order-not-configurable` | C3 | `clients/sdk/src/order.ts` | the slot cannot be redefined | equivalent | equivalent: inWireOrder runs once per transport (clients/sdk/src/client.ts, era.ts) and nothing redefines the slot afterwards; configurable only matters to a second defineProperty |
| `p8-order-not-enumerable` | C3 | `clients/sdk/src/order.ts` | the slot is hidden from enumeration | equivalent | equivalent: nothing in the SDK or the lab enumerates a transport's own properties; enumerable only changes Object.keys and spread of the transport |
| `p8-order-returns-copy` | C3 | `clients/sdk/src/order.ts` | the function returns a copy, not the transport it patched | killed | `clients/sdk/test/order.test.ts` |
| `p8-modern-discover-data-or` | C24 | `client/modern.py` | the old reading of the -32022 data: a list or a string raises AttributeError | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_with_malformed_data_still_says_what_was_sent` |
| `p8-modern-discover-data-hidden` | C24 | `client/modern.py` | data that is not an object is not shown | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_with_malformed_data_still_says_what_was_sent` |
| `p8-modern-discover-data-whole` | C24 | `client/modern.py` | an object's data is shown whole, not its supported member | killed | `tests/test_client_modern.py::DiscoverTest::test_unsupported_version_error_names_the_versions_the_server_supports` (new) |
| `p8-handlers-params-guard` | C80 | `client/handlers.py` | params that are not an object reach params.get | equivalent | equivalent: the AttributeError of params.get is caught in _respond and answered with the same -32602 under the same id; only the message text differs, and no row specifies it |
| `p8-handlers-params-guard-code` | C80 | `client/handlers.py` | params that are not an object get -32601 | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` |
| `p8-handlers-params-or` | C80 | `client/handlers.py` | a null params is not an empty object | killed | `tests/test_client_handlers.py::HandlersTest::test_a_null_params_is_read_as_no_params` (new) |
| `p8-handlers-respond-attribute` | C80 | `client/handlers.py` | an AttributeError from malformed params is not caught (the test's ask gets no reply and waits) | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` |
| `p8-handlers-respond-type` | C80 | `client/handlers.py` | a TypeError from malformed params is not caught | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_schema_property_values_get_a_reply_too` (new) |
| `p8-handlers-respond-value` | C80 | `client/handlers.py` | a ValueError from malformed params is not caught | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_schema_property_values_get_a_reply_too` (new) |
| `p8-handlers-respond-no-catch` | C80 | `client/handlers.py` | no malformed params are caught at all (the test's ask gets no reply and waits) | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_schema_property_values_get_a_reply_too` (new), `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` |
| `p8-handlers-respond-id` | C80 | `client/handlers.py` | the -32602 for malformed params is sent under no id | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_schema_property_values_get_a_reply_too` (new), `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` |
| `p8-handlers-respond-code` | C80 | `client/handlers.py` | malformed params get -32601, not -32602 | killed | `tests/test_client_handlers.py::HandlersTest::test_malformed_schema_property_values_get_a_reply_too` (new), `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` |
| `p8-handlers-ping` | C80 | `client/handlers.py` | a ping is refused | killed | `tests/test_client_handlers.py::HandlersTest::test_a_null_params_is_read_as_no_params` (new), `tests/test_client_handlers.py::HandlersTest::test_malformed_params_still_get_a_reply_under_the_id` (+2 more) |
| `p8-modern-listen-answered-unread` | C23 | `client/modern.py` | the listen request's answer is never looked at, so its error reply is a five-second timeout | killed | `tests/test_client_modern.py::ListenTest::test_listen_answered_with_a_result_and_no_acknowledgment_is_an_error_at_once` (new), `tests/test_client_modern.py::ListenTest::test_listen_error_is_raised_not_timed_out` |
| `p8-modern-listen-cancel-any` | C23 | `client/modern.py` | a listen answered with an error is cancelled as if it had timed out | equivalent | equivalent: Session.cancel sends nothing for a request that already has its reply: wire.abandon returns False for it (client/session.py), so cancelling after the error reply is a call that does nothing |
| `p8-modern-listen-answered-no-raise` | C23 | `client/modern.py` | a listen answered with a result and no acknowledgment waits out the timeout, not an error | killed | `tests/test_client_modern.py::ListenTest::test_listen_answered_with_a_result_and_no_acknowledgment_is_an_error_at_once` (new) |
| `p8-modern-listen-always-poll` | C23 | `client/modern.py` | an answered listen request still waits one poll interval before its error is raised | equivalent | equivalent: when the request was answered the wait only lasts at most LISTEN_POLL (50 ms) longer before the same TimeoutError is turned into the same RpcError; no result or message differs |
| `p8-modern-listen-left-strict` | C23 | `client/modern.py` | the deadline is passed only when strictly over | equivalent | equivalent: left is a float from time.monotonic(); at exactly 0 the loop turns once more with a wait of 0 and then raises the same error; no outcome differs |
| `p8-httpwire-delete-unbounded` | C60 | `client/http_wire.py` | the DELETE's answer is waited for with no bound | killed | `tests/test_client_http.py::HttpStreamTest::test_unanswered_delete_is_bounded` |
| `p8-httpwire-delete-grace-dropped` | C60 | `client/http_wire.py` | close gives the DELETE the default connect timeout, not the session's grace | killed | `tests/test_client_http.py::HttpStreamTest::test_unanswered_delete_is_bounded` |
| `p8-httpwire-delete-no-report` | C60 | `client/http_wire.py` | an unanswered DELETE is not reported | killed | `tests/test_client_http.py::HttpStreamTest::test_unanswered_delete_is_bounded` |
| `p8-httpwire-pending-oserror-only` | C61 | `client/wire.py` | a refused request (ValueError) stays in the pending table | killed | `tests/test_client_http.py::Era2026Test::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` (+1 more) |
| `p8-httpwire-pending-kept` | C61 | `client/wire.py` | no failed write removes its request from the pending table | killed | `tests/test_client_http.py::Era2026Test::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` (+1 more) |
| `p8-httpwire-name-edge-off` | C62 | `client/http_wire.py` | a name with a leading or trailing space or tab is sent | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p8-httpwire-name-edge-space-only` | C62 | `client/http_wire.py` | a leading or trailing tab is sent | equivalent | equivalent: a tab is below 0x20, so the first test of the same condition already refuses a name that holds one anywhere; the tab in the strip set only repeats it |
| `p8-httpwire-name-edge-tab-only` | C62 | `client/http_wire.py` | a leading or trailing space is sent | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p8-httpwire-name-edge-lstrip` | C62 | `client/http_wire.py` | a leading space or tab is sent | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p8-httpwire-name-edge-rstrip` | C62 | `client/http_wire.py` | a trailing space or tab is sent | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p8-httpwire-name-inner-space` | C62 | `client/http_wire.py` | a space inside a name is refused | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p8-httpwire-name-del` | C62 | `client/http_wire.py` | the DEL character is allowed in a name | killed | `tests/test_client_http.py::Era2026Test::test_a_control_character_in_a_name_is_refused` (new) |
| `p8-httpwire-name-refusal-silent` | C62 | `client/http_wire.py` | no name is refused | killed | `tests/test_client_http.py::Era2026Test::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` (+1 more) |
| `p8-httpwire-status-any-id` | C63 | `client/http_wire.py` | a JSON-RPC body with another id is taken as the request's reply | killed | `tests/test_client_http.py::HttpWireTest::test_error_status_with_another_id_fails_the_request_at_once` |
| `p8-httpwire-status-null-id` | C63 | `client/http_wire.py` | a reply with a null id may be the request's | equivalent | equivalent: key_of(None) never equals the key of the posted request's id (a request id is a string or a number), so the next condition refuses a null id anyway |
| `p8-httpwire-status-not-request-kind` | C63 | `client/http_wire.py` | a refused notification with a JSON-RPC body reads the posted message's id | killed | `tests/test_client_http.py::HttpWireTest::test_error_status_to_a_notification_is_reported_whatever_the_body_says` (new) |
| `p8-httpwire-status-never-reply` | C63 | `client/http_wire.py` | a reply body under an error status is never taken as the reply | killed | `tests/test_client_http.py::HttpWireTest::test_404_ends_the_session`, `tests/test_client_http.py::HttpWireTest::test_error_status_fails_the_request_at_once` |
| `p8-httpwire-version-not-kept` | C64 | `client/http_wire.py` | the negotiated version is not remembered | killed | `tests/test_client_http.py::HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version` (new), `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one` (+1 more) |
| `p8-httpwire-version-not-sent` | C64 | `client/http_wire.py` | no request after initialize carries the version header | killed | `tests/test_client_http.py::HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version` (new), `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one` (+1 more) |
| `p8-httpwire-version-reset` | C64 | `client/http_wire.py` | a later reply to the init id sets the version again (manual mode can reuse the id) | killed | `tests/test_client_http.py::HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version` (new) |
| `p8-httpwire-get-accept-json` | C65 | `client/http_wire.py` | the GET stream asks for JSON | killed | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` |
| `p8-httpwire-get-accept-none` | C65 | `client/http_wire.py` | the GET stream sends no Accept header | killed | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` |
| `p8-close-delete-unbounded` | C140 | `clients/sdk/src/client.ts` | the wait for the DELETE has no bound | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-problem-lost` | C140 | `clients/sdk/src/client.ts` | a failed DELETE is not reported | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-client-skipped` | C140 | `clients/sdk/src/client.ts` | a failed DELETE leaves the SDK client unclosed | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-client-error-wins` | C140 | `clients/sdk/src/client.ts` | an error from client.close replaces the DELETE's | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-client-error-lost` | C140 | `clients/sdk/src/client.ts` | an error from client.close is not reported | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-problem-not-thrown` | C140 | `clients/sdk/src/client.ts` | Lab.close never throws | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-session-always` | C140 | `clients/sdk/src/client.ts` | the DELETE is sent without a session id | equivalent | equivalent: the SDK's terminateSession returns at once when it has no session id (sdk:client/dist/index.mjs:5837), so a DELETE call for a transport without a session sends nothing, and for stdio there is no transport to call |
| `p8-close-timer-kept` | C140 | `clients/sdk/src/client.ts` | the wait's timer outlives the call | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-late-failure-unhandled` | C140 | `clients/sdk/src/client.ts` | a DELETE that fails after the wait ended is an unhandled rejection | equivalent | equivalent: Promise.race, in the next try block, subscribes to `work` itself, so a rejection of `work` after the race settled is already handled; the extra catch changes nothing |
| `p8-close-wait-seconds` | C140 | `clients/sdk/src/client.ts` | the wait is reported in ms under an s | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-wait-default` | C140 | `clients/sdk/src/client.ts` | the default wait is fifty seconds | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-step-status` | C140 | `clients/sdk/src/tour.ts` | tour: a failed close step does not make the run fail | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-step-wait-dropped` | C140 | `clients/sdk/src/tour.ts` | tour: the wait given to it is not passed to Lab.close | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-server-step-status` | C140 | `clients/sdk/src/server_tour.ts` | server-tour: a failed close step does not make the run fail | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-server-step-wait-dropped` | C140 | `clients/sdk/src/server_tour.ts` | server-tour: the wait given to it is not passed to Lab.close | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-era-step-status` | C140 | `clients/sdk/src/era.ts` | the 2026 tour: a failed close step does not make the run fail | killed | `clients/sdk/test/close.test.ts` |
| `p8-close-era-step-bare` | C140 | `clients/sdk/src/era.ts` | the 2026 tour: close is the old bare close, a failure is a crash | killed | `clients/sdk/test/close.test.ts` |
| `p8-closestep-returns-false` | C140 | `clients/sdk/src/steps.ts` | closeStep reports a failure and says it passed | killed | `clients/sdk/test/close.test.ts` |
| `p8-closestep-silent` | C140 | `clients/sdk/src/steps.ts` | a failed close prints no FAILED line | killed | `clients/sdk/test/close.test.ts` |
| `p8-closestep-no-report` | C140 | `clients/sdk/src/steps.ts` | a failed close is not reported on stderr | killed | `clients/sdk/test/close.test.ts` |
| `p8-closestep-prints-closed` | C140 | `clients/sdk/src/steps.ts` | a failed close step is also printed as closed | killed | `clients/sdk/test/close.test.ts` |
| `p8-listen-last-wins` | C141 | `clients/sdk/src/listen.ts` | the last listen request, not the first, is the tour's | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-any-request` | C141 | `clients/sdk/src/listen.ts` | the id of any string-id request is the listen id | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-number-id` | C141 | `clients/sdk/src/listen.ts` | a listen request with a number id is taken | equivalent | equivalent: the SDK puts a string id, `listen:<n>`, on every listen request (sdk:client/dist/index.mjs:3987), so a number id never reaches the check; and the mutant does not type-check (an unknown id assigned to a string), which G3 refuses |
| `p8-listen-this-lost` | C141 | `clients/sdk/src/listen.ts` | send loses its transport | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-options-dropped` | C141 | `clients/sdk/src/listen.ts` | send loses the transport's second argument | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-nothing-sent` | C141 | `clients/sdk/src/listen.ts` | the wrapped send sends nothing | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-returns-copy` | C141 | `clients/sdk/src/listen.ts` | watch returns a copy of the transport | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-mismatch-unseen` | C141 | `clients/sdk/src/listen.ts` | a notification is tagged right when no listen request was seen and it has no tag | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-mismatch-loose` | C141 | `clients/sdk/src/listen.ts` | a tag is compared loosely, so a list that prints as the id is the id | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-mismatch-always-ok` | C141 | `clients/sdk/src/listen.ts` | any tag is the listen id | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-mismatch-never-ok` | C141 | `clients/sdk/src/listen.ts` | no tag is ever the listen id | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-tagof-key` | C141 | `clients/sdk/src/listen.ts` | a tag is read under another _meta key | killed | `clients/sdk/test/listen.test.ts` |
| `p8-listen-tagof-params` | C141 | `clients/sdk/src/listen.ts` | a tag is read from the params, not params._meta | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-watch-dropped` | C141 | `clients/sdk/src/era.ts` | the transport is not watched, so no listen id is ever seen | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-list-change-unchecked` | C141 | `clients/sdk/src/era.ts` | a list change's tag is not checked | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-resource-update-unchecked` | C141 | `clients/sdk/src/era.ts` | a resource update's tag is not checked | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-expect-inverted` | C141 | `clients/sdk/src/era.ts` | the check passes only a wrong tag | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-list-tag-unread` | C141 | `clients/sdk/src/era.ts` | a list change's tag is not read, so the tag checked is the one before it | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-update-tag-unread` | C141 | `clients/sdk/src/era.ts` | a resource update's tag is not read, so the tag checked is the last list change's | killed | `clients/sdk/test/listen.test.ts` |
| `p8-era-step-prints-no-id` | C141 | `clients/sdk/src/era.ts` | the step line does not print the id | killed | `clients/sdk/test/listen.test.ts` |
| `p8-handlers-mark-after-count` | C201 | `client/handlers.py` | the re-request is queued after the count moved and the lock was let go (the pre-fix order) | killed | `tests/test_client_handlers.py::NotificationsTest::test_counted_notification_is_already_queued` |
| `p8-handlers-mark-list-only` | C201 | `client/handlers.py` | a resource update queues no re-read | killed | `tests/test_client_handlers.py::NotificationsTest::test_resource_updated_rereads`, `tests/test_client_server_tour.py::LateNotificationTest::test_resource_update_seen_after_the_tool_result` |
| `p8-handlers-mark-lists-never` | C201 | `client/handlers.py` | a list change queues no re-list | killed | `tests/test_client_handlers.py::NotificationsTest::test_counted_notification_is_already_queued`, `tests/test_client_handlers.py::NotificationsTest::test_every_notification_is_printed` (+2 more) |
| `p8-servertour-wait-list-dropped` | C201 | `client/server_tour.py` | the list-change step does not wait for the notification | killed | `tests/test_client_server_tour.py::LateNotificationTest::test_list_change_seen_after_the_tool_result` |
| `p8-servertour-wait-update-dropped` | C201 | `client/server_tour.py` | the resource-update step does not wait for the notification | killed | `tests/test_client_server_tour.py::LateNotificationTest::test_resource_update_seen_after_the_tool_result` |
| `p8-servertour-wait-list-count` | C201 | `client/server_tour.py` | the list-change step waits for a count it already has | killed | `tests/test_client_server_tour.py::LateNotificationTest::test_list_change_seen_after_the_tool_result` |
| `p8-servertour-wait-update-count` | C201 | `client/server_tour.py` | the resource-update step waits for a count it already has | killed | `tests/test_client_server_tour.py::LateNotificationTest::test_resource_update_seen_after_the_tool_result` |
| `p8-servertour-wait-no-time` | C201 | `client/server_tour.py` | the wait for the notification has no time | killed | `tests/test_client_server_tour.py::LateNotificationTest::test_list_change_seen_after_the_tool_result`, `tests/test_client_server_tour.py::LateNotificationTest::test_resource_update_seen_after_the_tool_result` |
| `p8-httpwire-post-no-wait` | C203 | `client/http_wire.py` | the next POST does not wait for a notification's answer | killed | `tests/test_client_http.py::HttpStreamTest::test_next_post_waits_no_longer_than_the_connect_timeout_for_an_answer` (new), `tests/test_client_http.py::HttpWireTest::test_next_post_waits_for_a_reply_and_a_junk_line_too` (new) (+2 more) |
| `p8-httpwire-post-wait-notifications-only` | C203 | `client/http_wire.py` | only a notification's answer is waited for, not a reply to the server's or a junk line's | killed | `tests/test_client_http.py::HttpWireTest::test_next_post_waits_for_a_reply_and_a_junk_line_too` (new), `tests/test_client_http.py::HttpModesTest::test_manual_reports_a_late_refusal_before_closing` |
| `p8-httpwire-post-wait-requests` | C203 | `client/http_wire.py` | a request's answer is waited for too | killed | `tests/test_client_http.py::Era2026Test::test_cancel_closes_stream_without_notification`, `tests/test_client_http.py::HttpStreamTest::test_cancel_closes_the_response_stream` (+1 more) |
| `p8-httpwire-post-wait-unbounded` | C203 | `client/http_wire.py` | the wait for a notification's answer has no bound | killed | `tests/test_client_http.py::HttpStreamTest::test_next_post_waits_no_longer_than_the_connect_timeout_for_an_answer` (new) |
| `p8-httpwire-close-no-join` | C205 | `client/http_wire.py` | close does not wait for the threads reading responses | killed | `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` |
| `p8-httpwire-join-no-receivers` | C205 | `client/http_wire.py` | join waits for the GET stream only | killed | `tests/test_client_http.py::HttpStreamTest::test_join_gives_the_readers_the_timeout_in_all` (new), `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` |
| `p8-httpwire-join-no-stream` | C205 | `client/http_wire.py` | join waits for the POST readers only | killed | `tests/test_client_http.py::HttpStreamTest::test_join_gives_the_readers_the_timeout_in_all` (new) |
| `p8-httpwire-join-timeout-each` | C205 | `client/http_wire.py` | each thread gets the whole timeout, not what is left of it | killed | `tests/test_client_http.py::HttpStreamTest::test_join_gives_the_readers_the_timeout_in_all` (new) |
| `p8-httpwire-join-no-timeout` | C205 | `client/http_wire.py` | join waits for ever | killed | `tests/test_client_http.py::HttpStreamTest::test_join_gives_the_readers_the_timeout_in_all` (new) |
| `p8-httpwire-receivers-not-added` | C205 | `client/http_wire.py` | a reader thread is not remembered | killed | `tests/test_client_http.py::HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version` (new), `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` |
| `p8-httpwire-receivers-not-discarded` | C205 | `client/http_wire.py` | a finished reader thread is still remembered | equivalent | equivalent: a thread that has ended joins at once, so keeping it in the set only holds a reference until the wire is dropped; no outcome differs |
| `p8-mutate-tag-not-in-env` | C173 | `tools/mutate.py` | the command is not given the tag, so nothing is found by it | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output` (new) (+3 more) |
| `p8-mutate-timeout-reap-dropped` | C164 | `tools/mutate.py` | a command killed on a timeout is not waited for (left a zombie) | killed | `tests/test_mutate.py::KillTest::test_a_timeout_reaps_the_command` (new) |
| `p8-mutate-end-kill-dropped` | C173 | `tools/mutate.py` | a child left behind by a command that ended is not killed by the scan | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new) (+2 more) |
| `p8-mutate-kill-sigterm` | C173 | `tools/mutate.py` | a tagged process is asked to stop (SIGTERM), not killed; one that ignores it lives on | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output` (new) (+1 more) |
| `p8-mutate-tag-any-run` | C173 | `tools/mutate.py` | every process under any run's tag is killed, not this command's only | killed | (see note) |
| `p8-mutate-tag-name` | C173 | `tools/mutate.py` | the tag is in another variable than the documented one | killed | `tests/test_mutate.py::MutateTest::test_a_run_inside_another_run_adds_its_tag_to_the_outer_ones` (new), `tests/test_mutate.py::MutateTest::test_the_command_runs_under_a_tag_of_its_own` (new) |
| `p8-mutate-tag-fixed` | C173 | `tools/mutate.py` | every command has the same tag | killed | `tests/test_mutate.py::MutateTest::test_a_run_inside_another_run_adds_its_tag_to_the_outer_ones` (new), `tests/test_mutate.py::MutateTest::test_the_command_runs_under_a_tag_of_its_own` (new) |
| `p8-mutate-proc-unreadable-raises` | C173 | `tools/mutate.py` | a process whose environment cannot be read (another user's, or gone) stops the tool | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_a_group_kill_that_fails_does_not_stop_the_tool` (new) (+31 more) |
| `p8-mutate-proc-non-pid-name` | C173 | `tools/mutate.py` | the entries of /proc that are not pids (self, meminfo) are not skipped | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_a_group_kill_that_fails_does_not_stop_the_tool` (new) (+31 more) |
| `p8-mutate-kill-nothing` | C173 | `tools/mutate.py` | the kill loop returns before it kills | killed | `tests/test_mutate.py::KillTest::test_a_child_that_cleared_its_environment_in_a_group_of_its_own_is_killed` (new), `tests/test_mutate.py::KillTest::test_the_kill_goes_on_until_a_scan_finds_none` (new) (+3 more) |
| `p8-mutate-proc-own-pid` | C173 | `tools/mutate.py` | the tool's own pid is not skipped | equivalent | equivalent: the tool's own environment does not hold the tag (only the command is given it), and the tool is not in the command's session (the command leads a new one), so its own pid is never in the list |
| `p8-mutate-kill-one-round` | C173 | `tools/mutate.py` | one round of kills, not until none is left | killed | `tests/test_mutate.py::KillTest::test_the_kill_goes_on_until_a_scan_finds_none` (new) |
| `p8-mutate-kill-no-pause` | C173 | `tools/mutate.py` | no pause between rounds | equivalent | equivalent: the pause only spaces the rounds of a loop that ends at the first empty scan; no outcome differs |
| `p8-mutate-kill-gone-raises` | C173 | `tools/mutate.py` | a process that has ended since the scan stops the tool | killed | `tests/test_mutate.py::KillTest::test_a_process_that_has_gone_since_the_scan_does_not_stop_the_tool` (new), `tests/test_mutate.py::KillTest::test_the_kill_goes_on_until_a_scan_finds_none` (new) |
| `p8-mutate-proc-listdir-raises` | C173 | `tools/mutate.py` | a system without /proc stops the tool | killed | `tests/test_mutate.py::KillTest::test_a_system_without_proc_has_no_tagged_pids` (new) |
| `p8-mutate-tag-nested-dropped` | C173 | `tools/mutate.py` | a run inside another run drops the outer run's tag, so the outer cannot find what the inner started | killed | `tests/test_mutate.py::MutateTest::test_a_run_inside_another_run_adds_its_tag_to_the_outer_ones` (new) |
| `p8-mutate-tag-exact-only` | C173 | `tools/mutate.py` | a tag is found only when it is the whole value, not one of a nest of tags | killed | `tests/test_mutate.py::MutateTest::test_a_child_left_behind_by_a_command_that_ended_is_killed` (new), `tests/test_mutate.py::MutateTest::test_a_command_that_ended_is_not_waited_for_while_a_child_holds_its_output` (new) (+1 more) |
| `p8-mutate-tag-outer-ignored` | C173 | `tools/mutate.py` | the outer run's tag is not read | killed | `tests/test_mutate.py::MutateTest::test_a_run_inside_another_run_adds_its_tag_to_the_outer_ones` (new) |
| `p8-cancel-raw-duration` | C206 | `client/tour.py` | the raw tours' cancelled call takes 1 s, not 4 s (the cancel has 0.5 s) | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-steps` | C206 | `client/tour.py` | the raw tours' cancelled call has 4 steps, not 2 | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-call-literal` | C206 | `client/tour.py` | the raw tours send the old call (1 s in 2 steps), not CANCEL_CALL | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-first-wait-step-only` | C206 | `client/tour.py` | the wait for the first progress is the step alone (2 s), without the 5 s on top, so a request held 700 ms misses it | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-first-wait-default` | C206 | `client/tour.py` | the wait for the first progress is the default NOTE_WAIT, not CANCEL_FIRST_WAIT | equivalent | equivalent: the wait is only an upper bound on when the first progress arrives, and the default wait (NOTE_WAIT, 5 s) is still longer than the step (2 s) plus the 700 ms the test's tap holds the request; the two differ only for a progress later than that, which no test of C206 makes |
| `p8-cancel-raw-no-wait` | C206 | `client/tour.py` | the raw tours cancel at once, without waiting for the first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` (the assertion that the cancel follows the cancelled call's first progress is new) |
| `p8-cancel-raw-wait-second` | C206 | `client/tour.py` | the raw tours cancel after the second progress, not the first | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-not-sent` | C206 | `client/tour.py` | the raw tours do not send the cancellation | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-duration` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's cancelled call takes 1 s, not 4 s (the cancel has 0.5 s) | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-steps` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's cancelled call has 4 steps, not 2 | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-call-literal` | C206 | `clients/sdk/src/tour.ts` | the SDK tour sends the old call (1 s in 2 steps), not CANCEL_CALL | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-first-wait-step-only` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's wait for the first progress is the step alone (2 s), without the 5 s on top, so a request held 700 ms misses it | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-first-wait-default` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's wait for the first progress is NOTE_WAIT, not CANCEL_FIRST_WAIT | equivalent | equivalent: the wait is only an upper bound on when the first progress arrives, and the default wait (NOTE_WAIT, 5 s) is still longer than the step (2 s) plus the 700 ms the test's tap holds the request; the two differ only for a progress later than that, which no test of C206 makes |
| `p8-cancel-sdk-no-wait` | C206 | `clients/sdk/src/tour.ts` | the SDK tour cancels at once, without waiting for a first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-not-aborted` | C206 | `clients/sdk/src/tour.ts` | the SDK tour never aborts the call, so no cancellation is sent | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-duration` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's cancelled call takes 1 s, not 4 s (the cancel has 0.5 s) | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-steps` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's cancelled call has 4 steps, not 2 | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-call-literal` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour sends the old call (1 s in 2 steps), not CANCEL_CALL | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-first-wait-step-only` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's wait for the first progress is the step alone (2 s), without the 5 s on top, so a request held 700 ms misses it | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-first-wait-default` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's wait for the first progress is NOTE_WAIT, not CANCEL_FIRST_WAIT | equivalent | equivalent: the wait is only an upper bound on when the first progress arrives, and the default wait (NOTE_WAIT, 5 s) is still longer than the step (2 s) plus the 700 ms the test's tap holds the request; the two differ only for a progress later than that, which no test of C206 makes |
| `p8-cancel-era-no-wait` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour cancels at once, without waiting for a first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-not-aborted` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour never aborts the call, so no cancellation is sent | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |

### Survivors of the runs before this one, and what became of them

The mutants were widened in several partial runs (the file grew from the reviewers' candidates to
205); each survivor of those got a test or a signed reason before the final run, which has none.

| Mutants | Why they survived | Disposition |
| --- | --- | --- |
| `p8-mutate-cmp-skipped`, `p8-mutate-mismatch-continues` | no test made the restore differ from the original | killed by new tests of C160 |
| `p8-mutate-runs-not-recreated`, `p8-mutate-baseline-runs-not-emptied`, `p8-mutate-baseline-every-mutant` | no test left a recording in `runs/` or counted baselines | killed by new tests of C161 |
| `p8-mutate-signal-not-killed`, `p8-mutate-equivalent-killed-unsaid` | no test had a command that dies of a signal, or a signed mutant that is killed | killed by new tests of C162 |
| the ten `p8-mutate-copy-*` and `p8-mutate-link-*` mutants | the copy of a repository, a plain folder and a linked path had no test of their own | killed by new tests of C163 |
| `p8-mutate-env-dropped`, `p8-mutate-shlex`, `p8-mutate-stdin`, `p8-mutate-decode-strict`, `p8-mutate-timeout-flag` | the command line, the environment, stdin, bad output and `--timeout` were exercised only by the happy path | killed by new tests of C164 (`p8-mutate-kill-leader-only` was signed equivalent and is killed since review round 2, P8-MU-2) |
| the `p8-order-*` mutants named in C165 | `order.ts` had only a Node test through the tours | killed by `clients/sdk/test/order.test.ts` (new, C165) |
| `p8-handlers-respond-type`, `p8-handlers-respond-value`, `p8-handlers-params-or` | a malformed elicitation property killed the worker thread; a JSON `null` for `params` was not read as none | killed by new tests of C166 (P8-R3-1) |
| `p8-modern-discover-data-whole` | no test had an object `data` in the `-32022` reply | killed by new test of C167 |
| `p8-modern-listen-answered-no-raise` | no test answered a `subscriptions/listen` with a result before its acknowledgment | killed by new test of C168 |
| `p8-httpwire-name-del`, `p8-httpwire-status-not-request-kind` | a DEL or a line feed in a name; a refused notification with a reply-shaped body | killed by new tests of C169 |
| `p8-close-*`, `p8-closestep-returns-false` | `Lab.close` and the close steps had no test with the tours stubbed | killed by new tests in `clients/sdk/test/close.test.ts` (C170); needed `export` of `Tour` and `ServerTour` |
| `p8-listen-options-dropped`, `p8-listen-mismatch-loose` | the transport's second argument and a list tag were not tested | killed by `clients/sdk/test/listen.test.ts` (C171) |
| `p8-httpwire-post-wait-unbounded`, `p8-httpwire-join-no-stream`, `p8-httpwire-join-timeout-each`, `p8-httpwire-join-no-timeout` | the bounds of the wait and of `join` (P8-FL-3, P8-FL-6) were not timed by a test | killed by new tests of C172 (`test_next_post_waits_no_longer_*`, `test_join_*`) |
| `p8-handlers-*` hang mutants (4) | the suite hung instead of failing, so the run timed out | the test rig's `Rig.read` now gives up after 5 s (see Findings); killed by assertion |
| `p8-httpwire-post-wait-notifications-only` | the one survivor of the first full run: no test sent a reply or a junk line and then a POST | killed by new `HttpWireTest::test_next_post_waits_for_a_reply_and_a_junk_line_too` (C174); also killed by `HttpModesTest::test_manual_reports_a_late_refusal_before_closing` |
| `p8-cancel-raw-no-wait` | the raw tours' cancel could be sent before the first progress: the test checked the server's silence and the call's arguments, and the server stops the call whenever the cancel reaches it (the SDK tours fail without the wait, by their late-progress check) | killed by a new assertion in `CancelWindowTest` (C206): the trace holds the cancelled call's first progress between its request and the cancel |
| `p8-mutate-tag-*`, `-kill-*`, `-proc-*`, `-timeout-reap-dropped`, `-session-*`, `-end-kill-dropped` (the C173 mutants of the new kill code) | none survived the run of the C173 block; two are signed equivalent with their reason (`p8-mutate-proc-own-pid`, `p8-mutate-kill-no-pause`), and the review's five wrongly signed ones are killed (P8-MU-2, R2-1) | see C173 |

### Findings

- No spec gap: every survivor was a missing test of behaviour the spec states, or equivalent.
- The 22 `p8-cancel-*` mutants of C206 (the cancelled call's 4 s in 2 steps, the wait for the first progress, the cancel after it, in `client/tour.py`, `clients/sdk/src/tour.ts` and `era.ts`) were run on 2026-12-11 with `--only`, under the shared lock: 18 killed, 3 equivalent and one survivor (`p8-cancel-raw-no-wait`, above), which a new assertion kills (run again: killed). The three `-first-wait-default` ones are signed equivalent (the default wait of 5 s still covers a first progress at 2.7 s); the `-first-wait-step-only` ones are killed by the 700 ms hold, a timing margin of 0.7 s on a 2 s wait. The HTTP upstream's parent-exit check (C207) is test-rig code and is not mutated (C207 is marked `not claim code`, RP3).
- **P8-MU-1** (`tools/mutate.py`, fixed): a child in a session of its own outlived a timeout and
  held the pipe; a mutated suite left children behind. Found by the first red run of the
  `p8-mutate-*` block (stray `sleep` processes). Fixed by an environment tag found through
  `/proc`; see `audits/final-pass-review.md`, section 4. The new kill code has 21 mutants of its own
  (C173), and the review of that run (P8-MU-2 to P8-MU-7) added tests, the session kill and the
  output file (below).
- **P8-MU-2** (review F1, fixed): five mutants were signed equivalent with reasons that did not hold.
  `p8-mutate-kill-one-round`, `-kill-gone-raises`, `-proc-listdir-raises` and `-timeout-bool` are
  killed by the new `KillTest` tests (the first three by patching `tagged_pids` and `os.listdir`; the
  last by `load_spec` refusing a bad `timeout`, C175). `p8-mutate-kill-leader-only` was signed
  equivalent again after the session kill, and round 2 (R2-1) showed that wrong too: the group kill
  is one signal that a member forking its successor cannot outrun, while the scan can be outrun, and
  a command that ended had no group kill at all. `run_command` now kills the group in `finally`
  (timeout and normal end), then reaps the command, then scans; new tests that patch the scan out
  (`test_a_timeout_kills_the_group_with_one_signal`,
  `test_the_group_of_a_command_that_ended_is_killed_with_one_signal`) kill the mutant and
  `p8-mutate-group-kill-timeout-only`; `p8-mutate-group-gone-raises` errors out most of the suite.
  Round 3 (R3-1): the first version of that fix left `p8-mutate-group-kill-dropped` and
  `p8-mutate-no-new-session` killed only by the harness timeout (the suite hung, as the timeout rested
  on the group kill alone). `run_command` now also kills the leader itself (`proc.kill()`, after the
  group kill, a no-op once it is reaped) and ignores a refused group kill (`PermissionError`); new
  tests (`test_a_timeout_ends_the_command_even_when_the_group_kill_fails`,
  `test_a_group_kill_that_fails_does_not_stop_the_tool`) pin both, and the two mutants are killed by
  named tests. The relay itself was not run (the permission system refused the probe). Two more were signed with care and stay equivalent: `-kill-no-pause` and `-proc-own-pid`.
- **P8-MU-3 and P8-MU-4** (review F2, F3, fixed): a command that cleared its environment of the tag
  (`env -i`) but stayed in the command's session is now killed through its session; a command that
  ended no longer waits for a timeout while a child holds its output. The limit (a descendant that
  clears the tag and calls `setsid`) is in C173.
- **P8-MU-5** (review F4, fixed): `p8-httpwire-version-reset` was signed equivalent; a later reply
  under the `initialize` id could change the version, and a test now pins that (killed).
- **P8-MU-6** (closed: the stream test's error under load was most likely the join-before-start race of C222; 50 of 50 runs under load pass after its fix, 2026-12-11) and **P8-MU-7** (accepted:
  a pid reused between the scan and the kill; a daemon a command starts on demand is killed after
  it): see `audits/final-pass-review.md`.
- The nested-run tag: the first version of the fix replaced the outer run's tag with the inner
  one, so a mutated `tests.test_mutate` (which runs the tool) leaked its `sleep` children past the
  outer run's timeout. The variable now holds `outer:inner`; `p8-mutate-tag-nested-dropped`,
  `-tag-exact-only` and `-tag-outer-ignored` pin it.
- `Rig.read` in `tests/test_client_handlers.py` had no timeout: four handler mutants made the
  suite wait on a queue for ever, and the run timed out (a hang is a kill, but ends only at the
  mutant's timeout). It now gives up after 5 s, so a broken handler is a plain failure.
- `export` of `Tour` and `ServerTour` in `clients/sdk/src/` is a test seam: the close tests stub
  their `run` so that only the close step can fail a run. No behaviour changes; the modules are
  entry points, and the export is the only change to their source.
- The run found a flake in the tests, not in the code: `test_manual_posts_typed_line_verbatim` took
  the POSTs in thread order, not the client's order. Fixed on `main` as P8-FL-2 (C202).
- `HttpStreamTest::test_get_stream_delivers_requests_and_notifications` errored once on the unmutated
  logic of `p8-httpwire-receivers-not-discarded` while other builders' tests ran on the machine (the
  full run's verdict, not reproduced alone). It is a flake that appears under load; not investigated
  here (it is not a mutation finding), noted for the owner.
- Kills by timing (`test_join_*`, `test_next_post_waits_no_longer_*`, `test_a_timeout_kills_*`) depend
  on a quiet machine: they were re-run alone under the shared lock after the full run (see the line
  above the table).
<!-- END phase 8 -->
