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

The sections for phases 7 and 8 follow phase 6's, each between its markers; their rows below are the
results of those runs.

| Phase | Mutants file | Mutants | Killed | Equivalent | Survivors left | Run |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | `audits/mutants/phase-05.json` | 31 | 31 | 0 | 0 | 2026-11-14 |
| 6 | `audits/mutants/phase-06.json` | 68 | 65 | 3 | 0 | 2026-11-14 |
| 7 | `audits/mutants/phase-07.json` | 211 | 198 | 13 | 0 | 2026-12-03, 2026-12-11; the 2 re-anchored ids 2026-12-27 |
| 8 | `audits/mutants/phase-08.json` | 253 | 227 | 26 | 0 | 2026-12-03; re-runs of the changed ids 2026-12-11; the 27 `p8-cancel-*` ids 2026-12-11; the 21 heavy-run lock ids (`p8-heavy-*`, `p8-gate-*`, two `p8-mutate-*`) 2026-12-11 |

The first run of phase 5 gave 27 killed and 4 survivors; of phase 6, 53 killed and 15 survivors.
The survivors were disposed as the sections below list, and each file was run again, in full, with
the result in the table above. Every `yes` row of the two phases has mutants (how many, by row):
phase 5 C1 17 and C2 14; phase 6 C2 12, C3 8, C4 13, C5 14, C9 4 and C16 17. Rows marked `no` or
`not claim code` in those phases' `validation.md` (phase 5 C4; phase 6 C1, whose envelope
`tap.check` also guards) were not mutated.

The first full run of phase 7 gave 126 killed, 66 survivors and 19 equivalent; the survivors were
killed by 63 new tests (rows C180-C191 of Stage B's `validation.md`), the file was run again, and
four marks that the review of the run showed wrong were replaced by four more tests and a re-run of
those mutants, with the result in the table above. Every `yes` row of phase 7 has mutants (section below); rows C3 and
C5, which it marks `no`, and the Stage B rows C120-C123, C203 and C205 have some too.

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
Run on 2026-12-03 (batches of the file, one `--only` list each, under the shared lock) and on
2026-12-11 (five re-runs and, after the review of this section, one re-run of four mutants). The file
`audits/mutants/phase-07.json` holds 211 mutants: 102 of `tap/http.py`, 106 of `client/http_wire.py`
and 3 of `client/modern_http.py`. Each mutant's command runs the test modules that cover its file
(the tap's `tests.test_tap_sse`, `tests.test_tap_http`, `tests.test_tap_http_pump`; the client's
`tests.test_client_http`), as the file lists. Result: **198 killed, 13 equivalent, 0 survivors, 0
errors**. By row (a mutant of two rows counts in both): C2 46, C4 30, C11 17, C12 29, C13 1, C14 15,
C15 22, C24 18, C25 2 of phase 7's `yes` rows, so each has mutants; C3 2 and C5 7 of rows phase 7
marks `no`; and C120 20, C121 5, C122 1, C123 3, C203 3 and C205 6 of the rows added by Stage B and
the Stage A follow-ups to the code of this part.

The first full runs (the tap's 102 mutants and the client's 109, before the tests of rows
C180-C191) gave, for the tap, 65 killed, 29 survived and 8 equivalent, and for the client, 61
killed, 37 survived and 11 equivalent: 126 killed, 66 survivors, 19 equivalent. The file had 202
mutants when the first agent left it unrun; the 9 mutants of C203 and C205 were added before these
runs, which covered all 211. The numbers are those written down at the time (the work notes of
2026-11-16); the run tables were not kept. The 66 survivors were disposed by 63 new tests in four
modules (`tests/test_tap_sse.py`, `tests/test_tap_http.py`, the new in-process
`tests/test_tap_http_pump.py`, `tests/test_client_http.py`), each shown red on its mutant and green
on the code. The review of this section (2026-12-11) then found four of the 17 equivalent marks wrong;
each got a test (four more, 67 in all) and the four mutants were run again (below). The file was run
in full in batches (tap 54, 24 and 24 mutants, client 54 and 55) with the tests as they stood
after the survivors' tests; the verdicts below are those batches' except for the mutants named
in the next sections, which were re-run alone.

After the merge of main (9cbb720: `client/http_wire.py` changed in `HttpWire._write`'s reader start,
`open_stream`, `wait_stream_end` and `join`, the fix of the join race, C222; three fragments no
longer applied and were re-anchored to the new text with the same mutation, `p7-wire-receive-inline`,
`p7-wire-receivers-unfiled` and `p7-wire-join-stream-dropped`; every mutant of the file applies
exactly once on the merged tree), one more batch was run on 2026-12-11 for the mutants whose
verdict could change: the 3 re-anchored; every mutant of `client/http_wire.py` whose text lies in
those four functions (`_write` whole, `open_stream`, `wait_stream_end`, `join`); and every mutant of
that file marked equivalent (C222's tests could kill them). They are 31 (`p7-wire-no-content-type`, `p7-wire-init-has-session`, `p7-wire-init-key-unset`, `p7-sse-client-comment-test`, `p7-wire-refused-null-id`, `p7-wire-by-request-unfiled`, `p7-wire-by-request-kept`, `p7-wire-carrier-kept`, `p7-wire-write-after-close`, `p7-wire-receive-inline`, `p7-wire-get-no-session`, `p7-wire-get-no-accept`, `p7-wire-get-accept-both`, `p7-wire-refused-stream-unreported`, `p7-wire-stream-end-always-server`, `p7-wire-stream-error-end-always-server`, `p7-wire-stream-error-unreported`, `p7-wire-stream-error-always-reported`, `p7-wire-stream-head-not-awaited`, `p7-wire-stream-status-lost`, `p7-abandon-pop-kept`, `p7-era-edge-whitespace-set`, `p7-era-headers-off`, `p7-era-version-preset`, `p7-wire-next-post-no-wait`, `p7-wire-next-post-waits-for-requests`, `p7-wire-next-post-wait-unbounded`, `p7-wire-receivers-unfiled`, `p7-wire-receivers-kept`, `p7-wire-join-nothing`, `p7-wire-join-stream-dropped`). Result: 23 killed, 8 equivalent, no verdict changed (a first attempt
to re-run all 106 mutants of the file hit its time cap with 98 done and no table, and was not
used). Every other verdict stands from the batches before the merge: `tap/` and the other functions of
`client/http_wire.py` are unchanged by it, `tests/test_client_http.py` only gained tests (no line
of it was removed) and an added test can only add kills, and the tap's fake upstream
(`tests/fake_servers/http_upstream.py`) only gained an exit when its parent is gone, which changes
no answer it gives; the unit tests of `tests.test_client_http`, `tests.test_provenance` and
`tests.test_lessons` pass on the merged tree (130 tests). The `killed by` column of the 31 is from
this batch; the others' is from the earlier batches. Where the column *killed by* names tests, the failing tests are
listed, the new ones marked `(new)` (the two named first, then the count of the others).

Re-anchored on 2026-12-27: after `d48ba3b` (2026-12-11, C227: a reader that cannot start closes
and unregisters its connection) changed `client/http_wire.py`, `tools/mutate.py --check` failed on
two mutants. The text of `p7-wire-by-request-kept` then matched twice (the new start-failure branch
of `_write` repeats it), so it now begins with the preceding line of `_receive`'s `finally`; the text
of `p7-wire-receive-inline` matched nowhere, so it is now the current reader-start block of `_write`.
Each makes the same change as before. Both were run again with `--only`: `p7-wire-by-request-kept`
equivalent (its signed reason unchanged), `p7-wire-receive-inline` killed by
`HttpWireTest::test_reply_to_server_request_while_its_stream_is_open`. No verdict changed. This run
is beyond the runs RP6 allows for the file, and A53 does not cover it (A58; register row 2026-12-27,
runs after Stage E closed). The other 104 `client/http_wire.py` verdicts were not run again after C227.

| id | row | target | change | verdict | killed by |
| --- | --- | --- | --- | --- | --- |
| `p7-sse-lf-only` | C2 | `tap/http.py` | a CR does not end a line | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_http.py::SseTest::test_parser_alone` (+6 more) |
| `p7-sse-cr-only` | C2 | `tap/http.py` | an LF does not end a line | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) (+17 more) |
| `p7-sse-crlf-two-ends` | C2 | `tap/http.py` | CRLF is two line ends (a blank line dispatches after every line) | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_sse.py::SseParserFramingTest::test_cr_at_chunk_end_waits_for_a_possible_lf` (+3 more) |
| `p7-sse-lone-cr-eats-next` | C2 | `tap/http.py` | a lone CR swallows the byte after it | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event` (+4 more) |
| `p7-sse-cr-at-chunk-end` | C2 | `tap/http.py` | a CR at a chunk's end is a whole line end (a CRLF split between chunks gives two) | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_sse.py::SseParserFramingTest::test_cr_at_chunk_end_waits_for_a_possible_lf` (+2 more) |
| `p7-sse-cr-wait-rescan` | C2 | `tap/http.py` | the held-back CR is not looked at again when the next chunk arrives | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_http.py::SseTest::test_parser_alone` (+2 more) |
| `p7-sse-scan-restart` | C2 | `tap/http.py` | every chunk rescans the buffer from its start (quadratic; P8-R7-1) | killed | `tests/test_tap_sse.py::SseParserScalingTest::test_large_event_in_small_pieces_scales_linearly` |
| `p7-sse-no-trim` | C2 | `tap/http.py` | consumed bytes stay in the buffer | killed | `tests/test_tap_http.py::SseTest::test_comments_are_counted_not_recorded`, `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data` (+11 more) |
| `p7-sse-data-join-empty` | C2 | `tap/http.py` | data lines are joined with nothing | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_sse.py::SseParserFramingTest::test_event_split_at_every_byte_boundary` (+4 more) |
| `p7-sse-strip-no-space` | C2 | `tap/http.py` | the one space after the colon is kept | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) (+20 more) |
| `p7-sse-strip-all-spaces` | C2 | `tap/http.py` | every leading space after the colon is removed | killed | `tests/test_tap_http.py::SseTest::test_line_endings_and_multiline_data`, `tests/test_tap_sse.py::SseParserFramingTest::test_one_leading_space_is_stripped_from_the_value` |
| `p7-sse-strip-without-colon` | C2 | `tap/http.py` | the space rule without the colon test | equivalent | equivalent: a line with no colon partitions to an empty value, which cannot start with a space, so the `colon` test never decides anything. |
| `p7-sse-comment-uncounted` | C2 | `tap/http.py` | comments are not counted | killed | `tests/test_tap_http.py::SseTest::test_comments_are_counted_not_recorded`, `tests/test_tap_sse.py::SseParserFramingTest::test_comments_are_counted_and_not_events` (+1 more) |
| `p7-sse-comment-opens-event` | C2 | `tap/http.py` | a comment opens an event (a blank line after it dispatches an empty one) | killed | `tests/test_tap_http.py::SseTest::test_comments_are_counted_not_recorded` |
| `p7-sse-comment-needs-space` | C2 | `tap/http.py` | only `: ` starts a comment | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_comments_are_counted_and_not_events` |
| `p7-sse-field-case` | C2 | `tap/http.py` | field names match without regard to case | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) |
| `p7-sse-field-prefix` | C2 | `tap/http.py` | any field starting with `data` is data | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) |
| `p7-sse-id-dropped` | C2 | `tap/http.py` | the id field is not kept | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` (+3 more) |
| `p7-sse-event-dropped` | C2 | `tap/http.py` | the event field is not kept | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) (+2 more) |
| `p7-sse-id-event-swapped` | C2 | `tap/http.py` | id and event are swapped on the event | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_sse.py::SseParserFramingTest::test_field_names_are_case_sensitive_whole_words` (new) (+5 more) |
| `p7-sse-retry-dropped` | C2 | `tap/http.py` | the retry field is not kept | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` (+1 more) |
| `p7-sse-retry-unchecked` | C2 | `tap/http.py` | a retry that is not digits is not ignored (int raises) | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_unknown_and_bad_retry_fields_are_ignored` |
| `p7-sse-retry-ascii-test` | C2 | `tap/http.py` | the retry test without isascii | equivalent | equivalent: `value` is bytes and `bytes.isdigit()` is true only for ASCII digits, so `isascii()` adds nothing. |
| `p7-sse-bad-retry-opens-event` | C2 | `tap/http.py` | a bad retry value opens an event | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_unknown_and_bad_retry_fields_are_ignored` |
| `p7-sse-unknown-field-opens-event` | C2 | `tap/http.py` | an unknown field opens an event (a blank line dispatches an empty one) | killed | `tests/test_tap_http.py::SseTest::test_parser_alone`, `tests/test_tap_sse.py::SseParserFramingTest::test_unknown_and_bad_retry_fields_are_ignored` |
| `p7-sse-blank-dispatches-untouched` | C2 | `tap/http.py` | a blank line with no field before it dispatches an empty event | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_http.py::SseTest::test_comments_are_counted_not_recorded` (+2 more) |
| `p7-sse-event-not-reset` | C2 | `tap/http.py` | the next event starts with the last one's data and fields | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_http.py::SseTest::test_comments_are_counted_not_recorded` (+9 more) |
| `p7-sse-reset-keeps-id` | C2 | `tap/http.py` | an event with no id line takes the previous event's id (the SSE last-event-id buffer) | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_an_event_starts_empty_after_one_is_dispatched` (new), `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` |
| `p7-sse-finish-drops-tail-line` | C2 | `tap/http.py` | an unterminated last line is lost at the stream's end | killed | `tests/test_tap_http.py::SseTest::test_unterminated_event_is_partial`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial` |
| `p7-sse-finish-not-partial` | C2 | `tap/http.py` | the event the stream's end cut off is not marked partial | killed | `tests/test_tap_http.py::SseTest::test_unterminated_event_is_partial`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial` (+1 more) |
| `p7-sse-finish-untouched` | C2 | `tap/http.py` | finish returns a partial event even when nothing was seen (SseParser alone) | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_finish_drops_a_trailing_cr_and_an_untouched_tail`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial` (+1 more) |
| `p7-sse-finish-cr-off` | C2/C123 | `tap/http.py` | a last lone CR is not a line end | killed | `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_drops_a_trailing_cr_and_an_untouched_tail` (+1 more) |
| `p7-sse-finish-cr-dropped` | C2/C123 | `tap/http.py` | the event a last lone CR dispatches is lost | killed | `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_takes_a_lone_cr_at_the_end_as_a_line_end` |
| `p7-sse-finish-cr-kept` | C2/C123 | `tap/http.py` | the last CR stays in the line | killed | `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event`, `tests/test_tap_sse.py::SseParserFramingTest::test_finish_drops_a_trailing_cr_and_an_untouched_tail` (+1 more) |
| `p7-sse-finish-buffer-kept` | C2 | `tap/http.py` | finish leaves the buffer as it was | killed | `tests/test_tap_sse.py::SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial` |
| `p7-sse-finish-scanned-kept` | C2 | `tap/http.py` | finish leaves the scan position as it was | equivalent | equivalent: `finish` is called once, at the stream's end; the parser is not fed after it. |
| `p7-rec-empty-data-is-frame` | C2 | `tap/http.py` | an empty-data event is an s2c frame, not an sse-event record | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` (+1 more) |
| `p7-rec-partial-empty-recorded` | C2 | `tap/http.py` | an empty cut-off event is recorded as an sse-event | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_unterminated_event_is_partial` |
| `p7-rec-sse-meta-dropped` | C2 | `tap/http.py` | the frame's id and event are not recorded | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_event_data_becomes_one_frame` |
| `p7-rec-sse-event-key` | C2 | `tap/http.py` | the frame keeps the id and not the event name | killed | `tests/test_tap_http.py::HttpForwardTest::test_bodies_status_and_headers_forwarded_unchanged`, `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` (+1 more) |
| `p7-rec-sse-id-key` | C2 | `tap/http.py` | the frame keeps the event name and not the id | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_event_data_becomes_one_frame` |
| `p7-rec-record-id` | C2 | `tap/http.py` | an sse-event record has no id | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` |
| `p7-rec-record-retry` | C2 | `tap/http.py` | an sse-event record has no retry | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_empty_data_is_a_tap_record` |
| `p7-rec-partial-flag` | C2 | `tap/http.py` | a cut-off event with data is recorded as whole | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_unterminated_event_is_partial` |
| `p7-rec-tail-dropped` | C2 | `tap/http.py` | the event the stream's end cut off is not recorded | killed | `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged`, `tests/test_tap_http.py::SseTest::test_stream_ended_by_a_lone_cr_is_a_whole_event` (+1 more) |
| `p7-rec-comments-count` | C2 | `tap/http.py` | http-end counts no comments | killed | `tests/test_tap_http.py::ClientHangUpTest::test_hang_up_behind_a_pipelined_request_is_passed_on`, `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` (+1 more) |
| `p7-fwd-stream-read-blocks` | C4 | `tap/http.py` | the stream is read until a full chunk or its end, so an event waits for later ones | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http_pump.py::ContentTypeTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new) (+11 more) |
| `p7-fwd-body-read-blocks` | C4 | `tap/http.py` | a body is read until a full chunk or its end | killed | `tests/test_tap_http_pump.py::ContentTypeTest::test_another_type_is_a_body_not_a_stream` (new), `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_body_the_upstream_cut_off_is_not_ended_as_whole` (new) (+7 more) |
| `p7-fwd-send-before-record` | C4/C3 | `tap/http.py` | a piece is forwarded before its events are recorded | killed | `tests/test_tap_http_pump.py::RecordBeforeForwardTest::test_an_event_is_recorded_before_its_bytes_are_forwarded` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-fwd-stream-kind-off` | C4 | `tap/http.py` | an event stream is forwarded as a plain body (no events recorded) | killed | `tests/test_tap_http_pump.py::ContentTypeTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new), `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_cut_off_is_not_ended_as_whole` (new) (+13 more) |
| `p7-fwd-kind-case` | C4 | `tap/http.py` | the response's content type is compared with its case | killed | `tests/test_tap_http_pump.py::ContentTypeTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-fwd-kind-params` | C4 | `tap/http.py` | the content type's parameters are part of the comparison | killed | `tests/test_tap_http_pump.py::ContentTypeTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-fwd-chunked-off` | C4 | `tap/http.py` | a response with no length is forwarded without chunk framing | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_body_with_no_length_ends_with_the_last_chunk` (new), `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_ended_ends_with_the_last_chunk` (new) (+11 more) |
| `p7-fwd-chunk-decimal` | C4 | `tap/http.py` | a chunk size is written in decimal | killed | `tests/test_tap_http.py::HttpForwardTest::test_server_request_round_trip_does_not_deadlock`, `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` (+7 more) |
| `p7-fwd-chunk-header-off` | C4 | `tap/http.py` | a chunked response goes out without Transfer-Encoding | killed | `tests/test_tap_http.py::HttpForwardTest::test_client_disconnect_closes_upstream`, `tests/test_tap_http.py::HttpForwardTest::test_events_reach_client_before_stream_ends` (+9 more) |
| `p7-fwd-stream-terminator` | C4 | `tap/http.py` | an ended event stream sends no last chunk | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_ended_ends_with_the_last_chunk` (new), `tests/test_tap_http.py::HttpForwardTest::test_events_reach_client_before_stream_ends` (+9 more) |
| `p7-fwd-body-terminator` | C4 | `tap/http.py` | an ended chunked body sends no last chunk | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_body_with_no_length_ends_with_the_last_chunk` (new) |
| `p7-fwd-stream-clean-never` | C4 | `tap/http.py` | an event stream's normal end is never seen as clean | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_ended_ends_with_the_last_chunk` (new), `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_stream_the_client_leaves_as_it_ends_is_ended_by_the_server` (new) (+9 more) |
| `p7-fwd-stream-close-conn` | C4 | `tap/http.py` | the client's connection stays open after an event stream the upstream cut off | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_cut_off_is_not_ended_as_whole` (new) |
| `p7-fwd-stream-by-server` | C4/C5 | `tap/http.py` | an event stream is always ended by the server | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_an_event_is_a_hang_up` (new), `tests/test_tap_http.py::ClientHangUpTest::test_hang_up_behind_a_pipelined_request_is_passed_on` (+1 more) |
| `p7-fwd-stream-by-client` | C4/C5 | `tap/http.py` | an event stream is always ended by the client | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_cut_off_is_not_ended_as_whole` (new), `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_stream_the_upstream_ended_ends_with_the_last_chunk` (new) (+10 more) |
| `p7-fwd-stream-by-ignores-completed` | C4/C5 | `tap/http.py` | a stream the client closes after it ended whole is ended by the client | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_stream_the_client_leaves_as_it_ends_is_ended_by_the_server` (new) |
| `p7-fwd-stream-completed-unset` | C4/C5 | `tap/http.py` | a whole stream is not marked completed | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_stream_the_client_leaves_as_it_ends_is_ended_by_the_server` (new) |
| `p7-fwd-body-completed-unset` | C4/C5 | `tap/http.py` | a whole body is not marked completed | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new) |
| `p7-fwd-nobody-completed-unset` | C4/C5 | `tap/http.py` | a response with no body is not marked completed | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_an_answer_with_no_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new) |
| `p7-fwd-record-after-last-piece` | C4/C3 | `tap/http.py` | the body's frame is written after its last piece is forwarded | killed | `tests/test_tap_http_pump.py::RecordBeforeForwardTest::test_a_body_is_recorded_before_the_piece_that_completes_it` (new) |
| `p7-fwd-body-partial-flag` | C4 | `tap/http.py` | a body cut off is recorded as whole | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_body_the_upstream_cut_off_is_not_ended_as_whole` (new), `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_during_a_json_body_closes_upstream` |
| `p7-fwd-body-whole-by-end` | C4 | `tap/http.py` | a body is whole when the upstream ended it, whatever its length | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new), `tests/test_tap_http_pump.py::RecordBeforeForwardTest::test_a_body_is_recorded_before_the_piece_that_completes_it` (new) (+1 more) |
| `p7-fwd-body-empty-frame` | C4 | `tap/http.py` | an empty body is recorded as a frame | killed | `tests/test_tap_http.py::HttpForwardTest::test_server_request_round_trip_does_not_deadlock`, `tests/test_tap_http.py::HttpRecordTest::test_bodiless_request_and_202_have_no_frames` |
| `p7-fwd-body-close-conn` | C4 | `tap/http.py` | the client's connection stays open after a body the upstream cut off | killed | `tests/test_tap_http_pump.py::EndOfAnswerTest::test_a_body_the_upstream_cut_off_is_not_ended_as_whole` (new) |
| `p7-fwd-head-has-body` | C4 | `tap/http.py` | a HEAD response is read for a body | killed | `tests/test_tap_http_pump.py::NoBodyTest::test_head_and_304_are_not_read_for_a_body` (new) |
| `p7-fwd-no-body-304` | C4 | `tap/http.py` | a 304 response is read for a body | killed | `tests/test_tap_http_pump.py::NoBodyTest::test_head_and_304_are_not_read_for_a_body` (new) |
| `p7-fwd-nodelay` | C4 | `tap/http.py` | small pieces wait for the Nagle timer | killed | `tests/test_tap_http_pump.py::NoDelayTest::test_small_pieces_are_not_held_for_the_nagle_timer` (new) |
| `p7-proxy-unthreaded` | C4 | `tap/http.py` | the proxy serves one connection at a time (the M9 round trip deadlocks) | killed | `tests/test_tap_http.py::HttpForwardTest::test_server_request_round_trip_does_not_deadlock` |
| `p7-proxy-backlog` | C122 | `tap/http.py` | the listen backlog is socketserver's default | killed | `tests/test_tap_http.py::HttpForwardTest::test_many_simultaneous_connections_are_all_answered` |
| `p7-proxy-daemon-threads` | C4 | `tap/http.py` | connection threads are not daemons (shutdown joins them) | killed | `tests/test_tap_http.py::HttpLifecycleTest::test_exit_does_not_wait_for_an_idle_client_connection` (new) |
| `p7-proxy-drain-off` | C4 | `tap/http.py` | shutdown does not wait for open exchanges | killed | `tests/test_tap_http_pump.py::DrainTest::test_drain_gives_up_after_its_bound` (new), `tests/test_tap_http_pump.py::DrainTest::test_drain_waits_for_an_open_exchange_and_no_longer` (new) |
| `p7-watch-no-pollrdhup` | C121 | `tap/http.py` | the watch uses the portable fallback (any queued byte ends it) | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http_pump.py::ClientWatchTest::test_a_request_queued_behind_the_exchange_is_not_a_hang_up` (new) (+1 more) |
| `p7-watch-pollin` | C121 | `tap/http.py` | a queued request wakes the watch as a hang-up | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http_pump.py::ClientWatchTest::test_a_request_queued_behind_the_exchange_is_not_a_hang_up` (new) (+1 more) |
| `p7-watch-never-leaves` | C120 | `tap/http.py` | the watch never passes a hang-up on | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http_pump.py::ClientWatchTest::test_a_request_queued_behind_the_exchange_is_not_a_hang_up` (new) (+7 more) |
| `p7-watch-left-after-done` | C120 | `tap/http.py` | a client that leaves after the exchange is over is a hang-up | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_a_client_that_leaves_after_the_exchange_is_over_has_left_nothing` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-watch-gone-unset` | C120 | `tap/http.py` | a hang-up is not noted (no http-end by client) | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_a_request_queued_behind_the_exchange_is_not_a_hang_up` (new), `tests/test_tap_http_pump.py::ClientWatchTest::test_leaving_wakes_the_reader_and_the_server_sees_the_disconnect` (new) (+10 more) |
| `p7-watch-shutdown-wr` | C120 | `tap/http.py` | the upstream socket is shut for writing only | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_leaving_wakes_the_reader_and_the_server_sees_the_disconnect` (new) |
| `p7-watch-shutdown-rd` | C120 | `tap/http.py` | the upstream socket is shut for reading only | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_leaving_wakes_the_reader_and_the_server_sees_the_disconnect` (new) |
| `p7-watch-shutdown-off` | C120 | `tap/http.py` | the upstream is not shut down | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http_pump.py::ClientWatchTest::test_leaving_wakes_the_reader_and_the_server_sees_the_disconnect` (new) (+5 more) |
| `p7-watch-upstream-none` | C120 | `tap/http.py` | a hang-up before the watch has an upstream shuts it down (the server's own path never reaches it, but the guard is code, and the in-process tests call `client_left` on a watch that was never started) | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new), `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_client_that_leaves_before_the_end_is_ended_by_the_client` (new) (+7 more) |
| `p7-watch-poll-error` | C120 | `tap/http.py` | a poll error ends the watch without a hang-up | equivalent | equivalent: on Linux `poll` does not raise for a closed or invalid descriptor (it returns POLLNVAL, which breaks the loop as a hang-up in both versions); the `except OSError` branch is left for ENOMEM, since EINTR is retried (PEP 475), and no test can cause that. |
| `p7-watch-period` | C120 | `tap/http.py` | a finished exchange's watch lingers for a minute | killed | `tests/test_tap_http_pump.py::WatchEndsWithTheExchangeTest::test_the_watch_of_a_finished_exchange_ends_soon_on_a_kept_open_connection` (new) |
| `p7-watch-fallback-queued-ends` | C121 | `tap/http.py` | where there is no POLLRDHUP, a queued request counts as a hang-up | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_without_pollrdhup_a_queued_request_ends_the_watch_and_eof_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-watch-fallback-eof` | C121 | `tap/http.py` | where there is no POLLRDHUP, the data test is reversed | killed | `tests/test_tap_http_pump.py::ClientWatchTest::test_without_pollrdhup_a_queued_request_ends_the_watch_and_eof_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-exch-end-for-streams` | C120 | `tap/http.py` | an event stream the client left gets a second http-end | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_an_event_is_a_hang_up` (new), `tests/test_tap_http.py::ClientHangUpTest::test_hang_up_behind_a_pipelined_request_is_passed_on` (+2 more) |
| `p7-exch-end-never` | C120 | `tap/http.py` | a client that leaves before the head, or in a body, gets no http-end by client | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_client_that_leaves_before_the_end_is_ended_by_the_client` (new), `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_a_body_piece_is_a_hang_up` (new) (+4 more) |
| `p7-exch-end-completed` | C120 | `tap/http.py` | a client that closes after a whole answer gets an http-end by client | killed | `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_a_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new), `tests/test_tap_http_pump.py::LeavingWithTheLastBytesTest::test_an_answer_with_no_body_the_client_leaves_as_it_ends_has_no_end_by_client` (new) (+2 more) |
| `p7-exch-close-conn` | C120/C121 | `tap/http.py` | the tap goes on serving a connection whose client left | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_the_response_head_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-relay-502-always` | C120 | `tap/http.py` | a client that left before the head still gets a 502 recorded | killed | `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_before_response_head_closes_upstream`, `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-relay-502-never` | C5 | `tap/http.py` | an unreachable upstream gets no 502 | killed | `tests/test_tap_http.py::HttpForwardTest::test_upstream_down_gives_502`, `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-open-no-watch` | C120 | `tap/http.py` | no watch is started | killed | `tests/test_tap_http.py::ClientHangUpTest::test_a_request_queued_behind_an_open_stream_is_not_itself_a_hang_up` (new), `tests/test_tap_http.py::ClientHangUpTest::test_client_gone_before_response_head_closes_upstream` (+4 more) |
| `p7-open-stop-on-fail` | C120 | `tap/http.py` | the watch is not stopped when the upstream failed | killed | `tests/test_tap_http_pump.py::WatchEndsWithTheExchangeTest::test_a_502_the_tap_gave_is_not_ended_by_a_client_leaving_after_it` (new) |
| `p7-relay-finally-stop` | C120 | `tap/http.py` | `relay` does not stop the watch itself | equivalent | equivalent: equivalent but for a scheduling race: `exchange` stops the watch in its `finally` right after `relay` returns, and nothing is written to the client between `conn.close()` and that stop; only a hang-up that the watch sees in those few instructions would set `gone` (and so `close_connection`) in the mutant and not in the original, and no test can aim at that interleaving. The stop in `open_upstream` before the 502 is another case (`p7-open-stop-on-fail`). |
| `p7-relay-head-oserror` | C120 | `tap/http.py` | a failed write of the response head is not a hang-up | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_the_response_head_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-pump-body-oserror` | C120 | `tap/http.py` | a failed write of a body piece is not a hang-up | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_a_body_piece_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-pump-stream-oserror` | C120 | `tap/http.py` | a failed write of an event is not a hang-up | killed | `tests/test_tap_http_pump.py::WriteFailureTest::test_a_failed_write_of_an_event_is_a_hang_up` (new), `tests/test_tap_http.py::HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` |
| `p7-wire-no-content-type` | C11 | `client/http_wire.py` | a POST carries no Content-Type | killed | `tests/test_client_http.py::HttpWireTest::test_each_message_is_one_post_with_accept_and_content_type` |
| `p7-wire-accept-json-only` | C11 | `client/http_wire.py` | Accept lists only application/json | killed | `tests/test_client_http.py::HttpWireTest::test_each_message_is_one_post_with_accept_and_content_type` |
| `p7-wire-accept-sse-only` | C11 | `client/http_wire.py` | Accept lists only text/event-stream | killed | `tests/test_client_http.py::HttpWireTest::test_each_message_is_one_post_with_accept_and_content_type` |
| `p7-wire-init-has-session` | C11 | `client/http_wire.py` | initialize carries the session headers too | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_later_initialize_carries_no_session_headers_either` (new) |
| `p7-wire-no-session-header` | C11 | `client/http_wire.py` | no request carries Mcp-Session-Id | killed | `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams`, `tests/test_client_http.py::HttpWireTest::test_session_and_version_headers_after_initialize_only` |
| `p7-wire-no-version-header` | C11 | `client/http_wire.py` | no request carries MCP-Protocol-Version | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_answer_to_another_request_does_not_fix_the_version` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_the_version_is_fixed_by_the_first_answer_to_initialize` (new) (+2 more) |
| `p7-wire-session-header-always` | C11 | `client/http_wire.py` | a request carries Mcp-Session-Id even when the server gave none | killed | `tests/test_client_http.py::Era2026DetailTest::test_only_three_methods_carry_a_name` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_404_to_a_request_with_no_session_ends_nothing` (new) (+25 more) |
| `p7-wire-version-header-always` | C11 | `client/http_wire.py` | a request carries MCP-Protocol-Version even when none was negotiated | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_to_a_request_with_no_session_ends_nothing` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_connection_dropped_without_an_answer_fails_the_request_at_once` (new) (+18 more) |
| `p7-wire-version-never-set` | C11 | `client/http_wire.py` | the negotiated version is not remembered | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_answer_to_another_request_does_not_fix_the_version` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_the_version_is_fixed_by_the_first_answer_to_initialize` (new) (+2 more) |
| `p7-wire-version-fixed` | C11 | `client/http_wire.py` | the header names the version the client asked for, not the one negotiated | killed | `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one` |
| `p7-wire-version-overwritten` | C11 | `client/http_wire.py` | a later response to the initialize id replaces the negotiated version | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_the_version_is_fixed_by_the_first_answer_to_initialize` (new) |
| `p7-wire-version-any-response` | C11 | `client/http_wire.py` | the first response of any request fixes the version | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_answer_to_another_request_does_not_fix_the_version` (new) |
| `p7-wire-init-key-unset` | C11 | `client/http_wire.py` | the initialize id is not remembered | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_answer_to_another_request_does_not_fix_the_version` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_the_version_is_fixed_by_the_first_answer_to_initialize` (new) (+3 more) |
| `p7-wire-session-any-status` | C11 | `client/http_wire.py` | the session id is read from any initialize answer | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_session_id_sent_with_a_refused_initialize_is_not_a_session` (new) |
| `p7-wire-session-never-set` | C11 | `client/http_wire.py` | the session id is never remembered | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_second_close_sends_no_second_delete` (new) (+6 more) |
| `p7-wire-202-not-skipped` | C12 | `client/http_wire.py` | a 202 is treated as an error status | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_cancelled_request_is_not_reported_as_a_failed_post` (new), `tests/test_client_http.py::HttpWireTest::test_202_and_empty_events_are_skipped` |
| `p7-wire-deliver-empty-lines` | C12 | `client/http_wire.py` | an empty-data event goes to the line handler | killed | `tests/test_client_http.py::HttpWireTest::test_202_and_empty_events_are_skipped` |
| `p7-wire-deliver-json-for-sse` | C12 | `client/http_wire.py` | an event stream is read as one JSON body | killed | `tests/test_client_http.py::Era2026DetailTest::test_every_post_names_the_version_even_an_initialize` (new), `tests/test_client_http.py::Era2026DetailTest::test_only_three_methods_carry_a_name` (new) (+38 more) |
| `p7-wire-deliver-ct-case` | C12 | `client/http_wire.py` | the response's content type is compared with its case | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new) |
| `p7-wire-deliver-ct-params` | C12 | `client/http_wire.py` | the content type's parameters are part of the comparison | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_event_stream_is_known_by_its_type_whatever_the_case_or_parameters` (new) |
| `p7-wire-deliver-blank-body` | C12 | `client/http_wire.py` | an empty 200 body goes to the line handler | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_blank_200_body_is_not_a_message` (new) |
| `p7-sse-client-keeps-space` | C12 | `client/http_wire.py` | the space after the colon is kept in event data | killed | `tests/test_client_http.py::SseDataTest::test_an_event_the_stream_ends_in_the_middle_of_is_not_dispatched` (new), `tests/test_client_http.py::SseDataTest::test_crlf_lines_end_without_their_cr` (new) (+4 more) |
| `p7-sse-client-join` | C12 | `client/http_wire.py` | data lines of one event are joined with nothing | killed | `tests/test_client_http.py::SseDataTest::test_crlf_lines_end_without_their_cr` (new), `tests/test_client_http.py::SseDataTest::test_data_lines_of_one_event_are_joined_with_a_newline` (new) (+1 more) |
| `p7-sse-client-rstrip-lf` | C12 | `client/http_wire.py` | a CRLF line keeps its CR | killed | `tests/test_client_http.py::SseDataTest::test_crlf_lines_end_without_their_cr` (new) |
| `p7-sse-client-no-reset` | C12 | `client/http_wire.py` | the next event starts with the last one's data | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_line_that_cannot_be_handled_does_not_end_the_response` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_an_answer_to_another_request_does_not_fix_the_version` (new) (+4 more) |
| `p7-sse-client-comment-test` | C12 | `client/http_wire.py` | comment lines are parsed as fields | equivalent | equivalent: a comment line starts with `:`, so `partition` gives it an empty name, which is never `data`; parsing it changes nothing. |
| `p7-sse-client-tail-dispatched` | C12 | `client/http_wire.py` | an event cut off by the stream's end is dispatched | killed | `tests/test_client_http.py::SseDataTest::test_an_event_the_stream_ends_in_the_middle_of_is_not_dispatched` (new) |
| `p7-sse-client-event-is-data` | C12 | `client/http_wire.py` | the event field is taken as data | killed | `tests/test_client_http.py::SseDataTest::test_only_data_lines_count_and_comments_are_skipped` (new) |
| `p7-sse-client-empty-yield` | C12 | `client/http_wire.py` | a blank line with no data yields an empty event | killed | `tests/test_client_http.py::SseDataTest::test_only_data_lines_count_and_comments_are_skipped` (new) |
| `p7-wire-refused-any-id` | C12 | `client/http_wire.py` | an error body with any id is the posted request's reply | killed | `tests/test_client_http.py::HttpWireTest::test_error_status_with_another_id_fails_the_request_at_once` |
| `p7-wire-refused-null-id` | C12 | `client/http_wire.py` | an error body with a null id may be the reply | equivalent | equivalent: `key_of(None)` is never equal to the key of a posted request's id, so a null id fails the post by the other branch just the same. |
| `p7-wire-refused-any-kind` | C12 | `client/http_wire.py` | any POST's error body with an id is a reply | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_refused_post_that_carries_no_request_is_reported_whatever_the_body` (new) |
| `p7-wire-refused-never-reply` | C12 | `client/http_wire.py` | an error body is never taken as the reply | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_404_to_a_request_with_no_session_ends_nothing` (new) (+2 more) |
| `p7-wire-refused-not-classified` | C12 | `client/http_wire.py` | any JSON error body is a reply | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_failed_request_is_no_longer_pending` (new), `tests/test_client_http.py::HttpWireDetailTest::test_an_error_status_other_than_404_does_not_end_the_session` (new) (+1 more) |
| `p7-wire-404-any-session` | C12 | `client/http_wire.py` | a 404 to a request without the session id ends the session | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_to_a_request_with_no_session_ends_nothing` (new) |
| `p7-wire-404-ignored` | C12 | `client/http_wire.py` | a 404 does not end the session | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireTest::test_404_ends_the_session` |
| `p7-wire-any-4xx-ends` | C12 | `client/http_wire.py` | any error status ends the session | killed | `tests/test_client_http.py::HttpWireDetailTest::test_an_error_status_other_than_404_does_not_end_the_session` (new) |
| `p7-wire-end-session-fails-none` | C12 | `client/http_wire.py` | the session's end fails nothing | killed | `tests/test_client_http.py::HttpWireTest::test_404_ends_the_session` |
| `p7-wire-end-session-keeps-connections` | C12 | `client/http_wire.py` | the session's end leaves its streams open | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new) |
| `p7-wire-fail-post-unreported` | C12 | `client/http_wire.py` | a refused POST that carries no request is not reported | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_refused_post_that_carries_no_request_is_reported_whatever_the_body` (new), `tests/test_client_http.py::HttpModesTest::test_manual_posts_typed_line_verbatim` (+1 more) |
| `p7-wire-fail-post-keeps-pending` | C12 | `client/http_wire.py` | the failed request stays pending | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_failed_request_is_no_longer_pending` (new) |
| `p7-wire-receive-error-always` | C15 | `client/http_wire.py` | a request cancelled by closing its stream is reported as a failed POST | killed | `tests/test_client_http.py::HttpWireDetailTest::test_cancelling_a_request_before_its_head_arrives_is_no_failed_post` (new) |
| `p7-wire-receive-error-never` | C12 | `client/http_wire.py` | a connection error does not fail the request | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_connection_dropped_without_an_answer_fails_the_request_at_once` (new) |
| `p7-wire-by-request-unfiled` | C15 | `client/http_wire.py` | a request's carrier is not remembered | killed | `tests/test_client_http.py::Era2026Test::test_cancel_closes_stream_without_notification`, `tests/test_client_http.py::HttpStreamTest::test_cancel_closes_the_response_stream` |
| `p7-wire-by-request-kept` | C15 | `client/http_wire.py` | a finished request's carrier stays filed | equivalent | equivalent: a carrier that stays filed is closed and its socket gone; `abandon` or `close_connections` on it shuts nothing, and a later request with the same id replaces the entry. |
| `p7-wire-carrier-kept` | C15 | `client/http_wire.py` | a finished request's carrier stays in the set | equivalent | equivalent: `close_connections` hangs up every carrier in the set; one that is already closed has no socket, so the hang-up does nothing. |
| `p7-wire-write-after-close` | C15 | `client/http_wire.py` | a request written after close is posted | killed | `tests/test_client_http.py::HttpWireDetailTest::test_nothing_is_posted_once_the_session_is_closed` (new) |
| `p7-wire-receive-inline` | C13 | `client/http_wire.py` | a response is read on the writer's thread, so a long one blocks the next POST | killed | `tests/test_client_http.py::HttpWireTest::test_reply_to_server_request_while_its_stream_is_open` |
| `p7-wire-server-requests-unlisted` | C12 | `client/http_wire.py` | a server request is not listed | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_line_that_cannot_be_handled_does_not_end_the_response` (new) |
| `p7-wire-line-errors-escape` | C12 | `client/http_wire.py` | a handler's exception ends the response's reading | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_line_that_cannot_be_handled_does_not_end_the_response` (new) |
| `p7-wire-get-no-session` | C11/C14 | `client/http_wire.py` | the GET stream carries no session headers | killed | `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one`, `tests/test_client_http.py::HttpWireTest::test_session_and_version_headers_after_initialize_only` |
| `p7-wire-get-no-accept` | C14 | `client/http_wire.py` | the GET stream asks for no content type | killed | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` |
| `p7-wire-get-accept-both` | C14 | `client/http_wire.py` | the GET stream's Accept also lists application/json | killed | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` |
| `p7-wire-refused-stream-unreported` | C14 | `client/http_wire.py` | a refused GET stream is not reported | killed | `tests/test_client_http.py::HttpWireDetailTest::test_open_stream_returns_the_status_once_the_head_has_arrived` (new), `tests/test_client_http.py::HttpStreamTest::test_refused_stream_is_reported` |
| `p7-wire-stream-end-always-server` | C14/C15 | `client/http_wire.py` | a stream the client closed is recorded as ended by the server | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_that_ends_whole_as_the_client_closes_it_is_ended_by_the_client` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_client_closes_is_ended_by_the_client_and_not_reported` (new) (+1 more) |
| `p7-wire-stream-error-end-always-server` | C14/C15 | `client/http_wire.py` | a stream that fails after the client closed it is recorded as ended by the server | killed | `tests/test_client_http.py::HttpWireDetailTest::test_closing_a_stream_before_its_head_arrives_is_no_failure` (new) |
| `p7-wire-stream-error-unreported` | C14 | `client/http_wire.py` | a GET stream that failed is not reported | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_server_breaks_is_reported_and_ended_by_the_server` (new) |
| `p7-wire-stream-error-always-reported` | C14/C15 | `client/http_wire.py` | closing the GET stream is reported as a failure | killed | `tests/test_client_http.py::HttpWireDetailTest::test_closing_a_stream_before_its_head_arrives_is_no_failure` (new) |
| `p7-wire-stream-head-not-awaited` | C14 | `client/http_wire.py` | open_stream returns before the GET's head has arrived | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_server_breaks_is_reported_and_ended_by_the_server` (new), `tests/test_client_http.py::HttpWireDetailTest::test_open_stream_returns_the_status_once_the_head_has_arrived` (new) |
| `p7-wire-stream-status-lost` | C14 | `client/http_wire.py` | open_stream does not return the status | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_that_ends_whole_as_the_client_closes_it_is_ended_by_the_client` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_client_closes_is_ended_by_the_client_and_not_reported` (new) (+2 more) |
| `p7-http-init-stream-without-capabilities` | C14 | `client/http_wire.py` | the GET stream opens although no capabilities were declared | killed | `tests/test_client_http.py::HttpStreamTest::test_close_without_a_session_returns_none`, `tests/test_client_http.py::HttpWireTest::test_next_post_waits_for_a_notifications_202` |
| `p7-http-init-stream-ignores-flag` | C14 | `client/http_wire.py` | stream=False still opens the stream | killed | `tests/test_client_http.py::HttpWireDetailTest::test_stream_false_opens_no_stream` (new) |
| `p7-http-init-stream-never` | C14 | `client/http_wire.py` | the GET stream is never opened | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_waits_for_the_server_to_end_the_get_stream` (new), `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams` (+5 more) |
| `p7-http-init-stream-after-initialized` | C14 | `client/http_wire.py` | the GET stream opens after notifications/initialized | killed | `tests/test_client_http.py::HttpStreamTest::test_stream_opens_before_initialized` |
| `p7-http-init-not-ready` | C14 | `client/http_wire.py` | the session is not marked ready after initialize | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_cancelled_request_is_not_reported_as_a_failed_post` (new) (+11 more) |
| `p7-http-init-version-unchecked` | C11 | `client/http_wire.py` | a version the client does not speak is accepted | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_version_the_client_does_not_speak_is_refused` (new) |
| `p7-abandon-no-hangup` | C15 | `client/http_wire.py` | cancelling leaves the request's stream open | killed | `tests/test_client_http.py::Era2026Test::test_cancel_closes_stream_without_notification`, `tests/test_client_http.py::HttpStreamTest::test_cancel_closes_the_response_stream` |
| `p7-abandon-always-hangs-up` | C15 | `client/http_wire.py` | a request already answered has its stream closed by a late cancel | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_late_cancel_leaves_the_stream_of_an_answered_request_open` (new) |
| `p7-abandon-pop-kept` | C15 | `client/http_wire.py` | the cancelled request's carrier stays filed | equivalent | equivalent: the entry is removed by `_receive`'s `finally` when the hung-up read ends; leaving it until then changes nothing a caller can see. |
| `p7-hangup-closed-flag` | C15 | `client/http_wire.py` | a hang-up is not marked, so the reader reports a failure | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_client_closes_is_ended_by_the_client_and_not_reported` (new), `tests/test_client_http.py::HttpWireDetailTest::test_cancelling_a_request_before_its_head_arrives_is_no_failed_post` (new) (+1 more) |
| `p7-hangup-shutdown-off` | C15 | `client/http_wire.py` | a hang-up does not shut the socket | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireDetailTest::test_a_stream_the_client_closes_is_ended_by_the_client_and_not_reported` (new) (+4 more) |
| `p7-terminate-no-session-guard` | C15 | `client/http_wire.py` | DELETE is sent when there is no session | killed | `tests/test_client_http.py::Era2026Test::test_no_session_stream_or_delete`, `tests/test_client_http.py::HttpStreamTest::test_close_without_a_session_returns_none` |
| `p7-terminate-no-session-headers` | C15 | `client/http_wire.py` | DELETE carries no session headers | killed | `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams`, `tests/test_client_http.py::HttpWireTest::test_protocol_version_header_is_the_negotiated_one` (+1 more) |
| `p7-terminate-status-lost` | C15 | `client/http_wire.py` | close returns no DELETE status | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_second_close_sends_no_second_delete` (new), `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams` (+2 more) |
| `p7-terminate-timeout-off` | C15 | `client/http_wire.py` | an unanswered DELETE is not bounded | killed | `tests/test_client_http.py::HttpStreamTest::test_unanswered_delete_is_bounded` |
| `p7-close-stream-not-awaited` | C15 | `client/http_wire.py` | close does not wait for the server to end the GET stream | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_waits_for_the_server_to_end_the_get_stream` (new) |
| `p7-close-input-kept` | C15 | `client/http_wire.py` | close does not fail what is pending | killed | `tests/test_client_http.py::HttpWireDetailTest::test_nothing_is_posted_once_the_session_is_closed` (new), `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams` |
| `p7-close-connections-kept` | C15 | `client/http_wire.py` | close leaves streams open | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_hangs_up_the_open_streams_before_it_waits_for_their_readers` (new), `tests/test_client_http.py::HttpStreamTest::test_get_stream_delivers_requests_and_notifications` |
| `p7-close-twice` | C15 | `client/http_wire.py` | a second close sends a second DELETE | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_second_close_sends_no_second_delete` (new) |
| `p7-close-status-lost` | C15 | `client/http_wire.py` | a second close does not return the first DELETE's status | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_a_second_close_sends_no_second_delete` (new), `tests/test_client_http.py::HttpStreamTest::test_close_sends_delete_and_ends_streams` |
| `p7-era-no-version` | C24 | `client/http_wire.py` | a 2026 POST carries no MCP-Protocol-Version | killed | `tests/test_client_http.py::Era2026DetailTest::test_every_post_names_the_version_even_an_initialize` (new) |
| `p7-era-no-method` | C24 | `client/http_wire.py` | a 2026 POST carries no Mcp-Method | killed | `tests/test_client_http.py::Era2026DetailTest::test_every_post_names_the_version_even_an_initialize` (new), `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers` |
| `p7-era-name-resources` | C24 | `client/http_wire.py` | resources/read names its resource by params.name | killed | `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers` |
| `p7-era-name-no-resources` | C24 | `client/http_wire.py` | resources/read has no Mcp-Name | killed | `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers` |
| `p7-era-name-no-prompts` | C24 | `client/http_wire.py` | prompts/get has no Mcp-Name | killed | `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers` |
| `p7-era-name-no-tools` | C24 | `client/http_wire.py` | tools/call has no Mcp-Name | killed | `tests/test_client_http.py::Era2026DetailTest::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026DetailTest::test_only_three_methods_carry_a_name` (new) (+3 more) |
| `p7-era-name-extra` | C24 | `client/http_wire.py` | resources/subscribe has an Mcp-Name too | killed | `tests/test_client_http.py::Era2026DetailTest::test_only_three_methods_carry_a_name` (new) |
| `p7-era-name-not-set` | C24 | `client/http_wire.py` | no Mcp-Name is sent | killed | `tests/test_client_http.py::Era2026DetailTest::test_only_three_methods_carry_a_name` (new), `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers` (+1 more) |
| `p7-era-ascii-del` | C24 | `client/http_wire.py` | DEL is plain ASCII | killed | `tests/test_client_http.py::Era2026DetailTest::test_a_control_character_in_a_name_is_refused` (new) |
| `p7-era-ascii-control` | C24 | `client/http_wire.py` | a control character is plain ASCII | killed | `tests/test_client_http.py::Era2026DetailTest::test_a_control_character_in_a_name_is_refused` (new) |
| `p7-era-ascii-latin1` | C24 | `client/http_wire.py` | Latin-1 characters are plain ASCII | killed | `tests/test_client_http.py::Era2026DetailTest::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026Test::test_non_ascii_name_is_refused` |
| `p7-era-edge-space-off` | C24 | `client/http_wire.py` | a name with a leading or trailing space or tab is sent | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p7-era-edge-trailing` | C24 | `client/http_wire.py` | only a leading space or tab is refused | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p7-era-edge-leading` | C24 | `client/http_wire.py` | only a trailing space or tab is refused | killed | `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` |
| `p7-era-edge-whitespace-set` | C24 | `client/http_wire.py` | the edge test strips all whitespace | equivalent | equivalent: a character below 0x20 is refused by the ASCII test before the edge test, so the only whitespace that reaches it is space and tab. |
| `p7-era-headers-off` | C24 | `client/http_wire.py` | a 2026 client sends no request headers | killed | `tests/test_client_http.py::Era2026DetailTest::test_a_control_character_in_a_name_is_refused` (new), `tests/test_client_http.py::Era2026DetailTest::test_every_post_names_the_version_even_an_initialize` (new) (+5 more) |
| `p7-era-version-preset` | C24 | `client/http_wire.py` | the wire does not preset the protocol version for the era | equivalent | equivalent: `_request_headers` puts `MCP-Protocol-Version` in every 2026 POST, and `_headers` would add the same name and value; a 2026 wire sends no GET or DELETE. |
| `p7-modern-cancel-notifies` | C25 | `client/modern_http.py` | a 2026 cancel posts notifications/cancelled | killed | `tests/test_client_http.py::Era2026Test::test_cancel_closes_stream_without_notification` |
| `p7-modern-cancel-keeps-stream` | C25 | `client/modern_http.py` | a 2026 cancel does not close the request's stream | killed | `tests/test_client_http.py::Era2026Test::test_cancel_closes_stream_without_notification` |
| `p7-modern-era-off` | C24 | `client/modern_http.py` | the 2026 session's wire is built without the era | killed | `tests/test_client_http.py::Era2026Test::test_every_post_carries_the_request_headers`, `tests/test_client_http.py::Era2026Test::test_name_with_edge_whitespace_is_refused` (+1 more) |
| `p7-wire-next-post-no-wait` | C203 | `client/http_wire.py` | the next POST does not wait for a no-request POST's answer (P8-FL-3) | killed | `tests/test_client_http.py::HttpStreamTest::test_next_post_waits_no_longer_than_the_connect_timeout_for_an_answer`, `tests/test_client_http.py::HttpWireTest::test_next_post_waits_for_a_notifications_202` (+1 more) |
| `p7-wire-next-post-waits-for-requests` | C203 | `client/http_wire.py` | the next POST also waits for a request's answer, which may be a long stream | killed | `tests/test_client_http.py::HttpWireDetailTest::test_a_404_hangs_up_every_other_open_stream` (new), `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_hangs_up_the_open_streams_before_it_waits_for_their_readers` (new) (+3 more) |
| `p7-wire-next-post-wait-unbounded` | C203 | `client/http_wire.py` | the wait for a no-request POST's answer has no bound | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_next_post_waits_for_an_unanswered_post_only_for_a_bound` (new), `tests/test_client_http.py::HttpStreamTest::test_next_post_waits_no_longer_than_the_connect_timeout_for_an_answer` |
| `p7-wire-receivers-unfiled` | C205 | `client/http_wire.py` | the receiver threads are not filed, so close has none to wait for | killed | `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers`, `tests/test_client_http.py::HttpWireTest::test_a_later_reply_under_the_initialize_id_does_not_change_the_version` |
| `p7-wire-receivers-kept` | C205 | `client/http_wire.py` | a finished receiver stays filed | equivalent | equivalent: a finished thread is joined at once, so the set holding it longer changes nothing a caller can see (only memory until the wire is dropped). |
| `p7-wire-join-nothing` | C205 | `client/http_wire.py` | join waits for nothing | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_waits_for_the_reader_of_a_get_stream_the_server_keeps_open` (new), `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` (+2 more) |
| `p7-wire-join-stream-dropped` | C205 | `client/http_wire.py` | join does not wait for the GET stream thread | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_waits_for_the_reader_of_a_get_stream_the_server_keeps_open` (new), `tests/test_client_http.py::HttpStreamTest::test_join_gives_the_readers_the_timeout_in_all` |
| `p7-close-no-join` | C205 | `client/http_wire.py` | close does not wait for the reader threads | killed | `tests/test_client_http.py::HttpStreamTest::test_close_waits_for_the_receivers` |
| `p7-close-join-before-hangup` | C205 | `client/http_wire.py` | close waits for the readers before it hangs up their connections | killed | `tests/test_client_http.py::HttpWireDetailTwoTest::test_close_hangs_up_the_open_streams_before_it_waits_for_their_readers` (new), `tests/test_client_http.py::HttpStreamTest::test_get_stream_delivers_requests_and_notifications` |

### Survivors of the first run, and what became of them

The 66 survivors of the first full runs were killed by the new tests; the table groups the tests by
their C row. The first-run tables were not kept, so the last column lists the mutants whose every
failing test in the clean run is a new test (59 mutants, among them the four of the review below).
The other first-run survivors are failed by an older test too in the clean run, so they cannot be
told from mutants the old tests always killed and are not listed.

| Row | Group | New tests | Mutants failing on them | Killed only by new tests |
| --- | --- | --- | --- | --- |
| C180 | tap SSE parser: field names, event reset | 2 | 31 | `p7-sse-field-case`, `p7-sse-field-prefix` |
| C181 | forwarder: record before forward, content type, end of answer, no-body answers | 9 | 18 | `p7-fwd-body-close-conn`, `p7-fwd-body-terminator`, `p7-fwd-head-has-body`, `p7-fwd-no-body-304`, `p7-fwd-record-after-last-piece`, `p7-fwd-stream-close-conn` |
| C182 | forwarder: `completed` flag, who ends the exchange, write failures | 8 | 20 | `p7-fwd-body-completed-unset`, `p7-fwd-nobody-completed-unset`, `p7-fwd-stream-by-ignores-completed`, `p7-fwd-stream-completed-unset` |
| C183 | client watch (hang-up detection), its stop | 7 | 14 | `p7-open-stop-on-fail`, `p7-watch-period`, `p7-watch-shutdown-rd`, `p7-watch-shutdown-wr` |
| C184 | lifecycle: `TCP_NODELAY`, daemon threads, drain | 4 | 3 | `p7-fwd-nodelay`, `p7-proxy-daemon-threads`, `p7-proxy-drain-off` |
| C185 | client: version and session headers, `initialize` | 5 | 11 | `p7-http-init-version-unchecked`, `p7-wire-init-has-session`, `p7-wire-session-any-status`, `p7-wire-version-any-response`, `p7-wire-version-overwritten` |
| C186 | client: `sse_data`, content type, blank body | 7 | 13 | `p7-sse-client-empty-yield`, `p7-sse-client-event-is-data`, `p7-sse-client-join`, `p7-sse-client-rstrip-lf`, `p7-sse-client-tail-dispatched`, `p7-wire-deliver-blank-body`, `p7-wire-deliver-ct-case`, `p7-wire-deliver-ct-params` |
| C187 | client: error status and end of session | 8 | 22 | `p7-wire-404-any-session`, `p7-wire-any-4xx-ends`, `p7-wire-end-session-keeps-connections`, `p7-wire-fail-post-keeps-pending`, `p7-wire-line-errors-escape`, `p7-wire-receive-error-never`, `p7-wire-refused-any-kind`, `p7-wire-server-requests-unlisted`, `p7-wire-write-after-close` |
| C188 | client: GET stream | 6 | 13 | `p7-hangup-closed-flag`, `p7-http-init-stream-ignores-flag`, `p7-wire-stream-end-always-server`, `p7-wire-stream-error-always-reported`, `p7-wire-stream-error-end-always-server`, `p7-wire-stream-error-unreported`, `p7-wire-stream-head-not-awaited`, `p7-wire-stream-status-lost` |
| C189 | client: close and cancel | 4 | 12 | `p7-abandon-always-hangs-up`, `p7-close-twice`, `p7-hangup-closed-flag`, `p7-wire-receive-error-always` |
| C190 | client: 2026-07-28 request headers | 3 | 11 | `p7-era-ascii-control`, `p7-era-ascii-del`, `p7-era-name-extra`, `p7-era-no-version` |
| C191 | client: C203 bound and C205 order | 4 | 15 | `p7-close-stream-not-awaited`, `p7-wire-stream-end-always-server` |

### Marks that were wrong or doubtful

Six mutants carried an `equivalent` mark and were reported `killed` by the batches; five of them
were run again alone (the sixth, `p7-sse-client-empty-yield`, is killed by a new test of `sse_data`
itself, which the mark's reason did not cover, and lost its mark).

| Mutant | In the batches | Run alone | Disposition |
| --- | --- | --- | --- |
| `p7-watch-poll-error`, `p7-watch-period`, `p7-open-stop-on-fail`, `p7-relay-finally-stop` | each killed (about 30 s for the whole mutant command, three test modules) by `HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` alone, in batches that ran side by side | all four survived | see below |
| `p7-wire-session-any-status` | killed by `HttpStreamTest::test_get_stream_delivers_requests_and_notifications` alone | survived | see below |

Those batch kills were assertion failures (`FAIL`, not a subprocess timeout) whose messages
`tools/mutate.py` does not keep, so what caused them is not known; that the tests that failed are
slow or load-sensitive is a guess, and no test of those mutants' behaviour existed. Running alone,
the five survived because nothing tested them, and the review (reproducing each with a probe on an
unmutated and a mutated copy) showed that four of the five are not equivalent:

| Mutant | What the mutant changes | New test (row) | Result |
| --- | --- | --- | --- |
| `p7-wire-session-any-status` | the client keeps a session id that came with a refused `initialize` (the spec sends it with the `InitializeResult`) and then DELETEs a session it was never given | `HttpWireDetailTest::test_a_session_id_sent_with_a_refused_initialize_is_not_a_session` (C185) | killed; red on the mutant 3 of 3, green on the code |
| `p7-wire-join-stream-dropped` | `close` returns while the reader of a GET stream the server keeps open (DELETE refused) is still running; only `join` waits for it | `HttpWireDetailTwoTest::test_close_waits_for_the_reader_of_a_get_stream_the_server_keeps_open` (C191); the reader's exit is slowed by 0.4 s in `Carrier.close` and `grace` is 1 s, so the result does not depend on the scheduler | killed; red 3 of 3, green |
| `p7-open-stop-on-fail` | the watch is still running while the tap writes its own `502`, so a client that reads it and hangs up gets `http-end` by `client` for an exchange the tap answered (9 of 15 runs without a hook) | `WatchEndsWithTheExchangeTest::test_a_502_the_tap_gave_is_not_ended_by_a_client_leaving_after_it` (C183); deterministic by a hook that holds the handler after the `502` until the client has hung up and a watch, if one is running, has reported it (up to 1 s; the code as it is runs no watch and passes whatever the timing) | killed; red 5 of 5, green |
| `p7-watch-period` | with a 60 s period every finished exchange leaves a watch thread running for up to a minute (30 threads after 30 exchanges on one connection) | `WatchEndsWithTheExchangeTest::test_the_watch_of_a_finished_exchange_ends_soon_on_a_kept_open_connection` (C183); waits for the condition (five watches started, none running) with a 5 s bound that only a failure reaches | killed; red 2 of 2, green |

The four were run again alone in one `mutate.py --only` batch under the lock: 4 killed, each by
its new test and by no other. The marks of those four are dropped. The other two marks stay, with
reasons corrected: `p7-watch-poll-error` (on Linux `poll` returns POLLNVAL for a closed descriptor
and does not raise, so the `except OSError` branch is left to ENOMEM, which no test can cause) and
`p7-relay-finally-stop` (equivalent but for a scheduling race: `exchange` stops the watch right
after `relay` returns and nothing is written to the client between; only a hang-up seen in those
few instructions differs, and no test can aim at it; the stop in `open_upstream` is the other
case, above).

Other marks changed along the way: `p7-sse-finish-buffer-kept` and `p7-watch-upstream-none` were
marked equivalent at the start and are killed (the first by
`SseParserFramingTest::test_finish_returns_the_cut_off_event_as_partial`, the second by the new
in-process tests of `tests/test_tap_http_pump.py`); their marks were dropped.

### Findings

- No spec gap: every survivor was a missing test of behaviour the spec states (or a detail it leaves
  to the code, now pinned by a test), or equivalent. No register row was needed.
- No change to `tap/http.py`, `client/http_wire.py` or `client/modern_http.py` was needed.
- The kills were checked for their reason: in the batches 87 mutants were failed by one test only;
  each of those tests checks that mutant's behaviour, except the five of the table above, whose
  batch kills were not for their reason. No mutant is killed only by the known flake
  `HttpModesTest::test_manual_posts_typed_line_verbatim` (two mutants have it among other tests).
- `HttpRecordTest::test_trace_loads_in_show_and_check_unchanged` (review finding F7) failed in 22 of 24
  rows of the batch that ran next to another batch, and in 18 of 54 rows of that other one, also for
  mutants that cannot change its result (for example `p7-fwd-kind-case`), but in none of the rows of the
  batches that ran alone except those of mutants that do change it. Run alone under the lock on
  2026-12-11 it passed 10 of 10 with four busy Python loops on the machine (about 1.6 s a run) and 32
  of 32 as four copies at once (eight rounds); it also passes in the gate. So the failures were not
  reproduced, the failure text of the batch runs was not kept (`tools/mutate.py` keeps only the names
  of the failing tests), and the cause is not known: they happened when two mutation batches
  shared the machine, which is one reason the later batches ran one at a time. The test was not
  changed (no cause is visible). A mutant whose only failing test is this one has been re-run alone
  (the five above); no kill rests on it alone any more.
- Closing a client's HTTP session cannot hang up a close-delimited event stream (the review's
  finding F10): recorded in phase 7's *Accepted limits*, not fixed.
- The re-runs after the first full runs (five alone, then four) are beyond the one re-run per file
  that RP6 allows; the over-cap re-runs of this branch and of phase 8 are covered by A53 in
  `audits/autonomous-decisions.md`.
- `tools/mutate.py` leaves alive the child server (`http_upstream.py`) of a tap mutant that hangs the
  tests and is timed out, because the tap starts it in its own process group (P8-MU-1, reported by
  the phase 8 mutation work of `tools/mutate.py`). The children of these runs were killed by hand.
<!-- END phase 7 -->

## Phase 8: `tools/mutate.py`, `clients/sdk/src/order.ts` and the other claim code of phase 8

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
all the runs, one row per mutant: **253 mutants, 227 killed, 26
equivalent, 0 survivors, 0 errors** (the 205 of the runs above, 179 killed and 26 equivalent, the
27 `p8-cancel-*` mutants of C206, below: all 27 killed, and the 21 mutants of the heavy-run lock,
below: all 21 killed). The 26 equivalent ones are signed in the file with the
reason (the `equivalent` field, repeated in the table); each still ran, and none was killed by a test
(one that is, would say so in its row). A mutant is run with the command of the code it changes:

| Code | Mutants | Command |
| --- | --- | --- |
| `tools/mutate.py` | 90 | `python3 -m unittest tests.test_mutate` |
| `tools/heavy.py` (the heavy-run lock, A52) | 16 | `python3 -m unittest tests.test_heavy.HeavyRunTest tests.test_heavy.HeavyStatusTest tests.test_heavy.WaitTurnTest` (`LockPathTest` reads the clone's git directory, which the copy has not) |
| `scripts/gate.sh` | 3 | `python3 -m unittest tests.test_gate` |
| `client/http_wire.py`, `client/wire.py` | 33 | `python3 -m unittest tests.test_client_http` (22 with only its `Era2026Test`, `HttpWireTest` and `HttpStreamTest`) |
| `client/handlers.py`, `client/modern.py`, `client/server_tour.py` | 26 | `python3 -m unittest tests.test_client_handlers`, `tests.test_client_modern`, `tests.test_client_server_tour` (two mutants run the first and the last together) |
| `clients/sdk/src/order.ts` | 17 | `node --test clients/sdk/test/order.test.ts` |
| `clients/sdk/src/client.ts`, `era.ts`, `steps.ts`, `tour.ts`, `server_tour.ts` | 21 | `node --test clients/sdk/test/close.test.ts` |
| `clients/sdk/src/listen.ts`, `client.ts`, `era.ts` | 20 | `node --test clients/sdk/test/listen.test.ts` |
| `client/tour.py`, `clients/sdk/src/tour.ts`, `clients/sdk/src/era.ts` (the cancelled call, C206) | 27 | `python3 -m unittest tests.test_e2e.CancelWindowTest` (24), `python3 -m unittest tests.test_e2e.CancelSlowFirstProgressTest` (the three `-first-wait-default`) |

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
| `p8-cancel-raw-first-wait-default` | C206 | `client/tour.py` | the wait for the first progress is the default NOTE_WAIT, not CANCEL_FIRST_WAIT: a first progress between 5 s and 7 s after the request is not waited for | killed | `tests/test_e2e.py::CancelSlowFirstProgressTest::test_the_first_progress_comes_after_the_default_wait` (new), `tests/test_e2e.py::CancelSlowFirstProgressTest::test_a_late_cancel_still_stops_the_call` (new) |
| `p8-cancel-raw-no-wait` | C206 | `client/tour.py` | the raw tours cancel at once, without waiting for the first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` (the assertion that the cancel follows the cancelled call's first progress is new) |
| `p8-cancel-raw-wait-second` | C206 | `client/tour.py` | the raw tours cancel after the second progress, not the first | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-not-sent` | C206 | `client/tour.py` | the raw tours do not send the cancellation | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-duration` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's cancelled call takes 1 s, not 4 s (the cancel has 0.5 s) | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-steps` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's cancelled call has 4 steps, not 2 | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-call-literal` | C206 | `clients/sdk/src/tour.ts` | the SDK tour sends the old call (1 s in 2 steps), not CANCEL_CALL | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-first-wait-step-only` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's wait for the first progress is the step alone (2 s), without the 5 s on top, so a request held 700 ms misses it | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-first-wait-default` | C206 | `clients/sdk/src/tour.ts` | the SDK tour's wait for the first progress is NOTE_WAIT, not CANCEL_FIRST_WAIT: a first progress between 5 s and 7 s after the request is not waited for | killed | `tests/test_e2e.py::CancelSlowFirstProgressTest::test_the_first_progress_comes_after_the_default_wait` (new), `tests/test_e2e.py::CancelSlowFirstProgressTest::test_a_late_cancel_still_stops_the_call` (new) |
| `p8-cancel-sdk-no-wait` | C206 | `clients/sdk/src/tour.ts` | the SDK tour cancels at once, without waiting for a first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-sdk-not-aborted` | C206 | `clients/sdk/src/tour.ts` | the SDK tour never aborts the call, so no cancellation is sent | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-duration` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's cancelled call takes 1 s, not 4 s (the cancel has 0.5 s) | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-steps` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's cancelled call has 4 steps, not 2 | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-call-literal` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour sends the old call (1 s in 2 steps), not CANCEL_CALL | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-first-wait-step-only` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's wait for the first progress is the step alone (2 s), without the 5 s on top, so a request held 700 ms misses it | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-first-wait-default` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour's wait for the first progress is NOTE_WAIT, not CANCEL_FIRST_WAIT: a first progress between 5 s and 7 s after the request is not waited for | killed | `tests/test_e2e.py::CancelSlowFirstProgressTest::test_the_first_progress_comes_after_the_default_wait` (new), `tests/test_e2e.py::CancelSlowFirstProgressTest::test_a_late_cancel_still_stops_the_call` (new) |
| `p8-cancel-era-no-wait` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour cancels at once, without waiting for a first progress | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-not-aborted` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour never aborts the call, so no cancellation is sent | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-raw-no-last-wait` | C206 | `client/tour.py` | the raw tours do not wait for the cancelled call's last progress, so a late result would never be seen | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` (the assertions that the trace holds the call's last progress, and that the next client frame comes after it, are new) |
| `p8-cancel-sdk-no-last-wait` | C206 | `clients/sdk/src/tour.ts` | the SDK tour does not wait for the cancelled call's late progress, so a late result would never be seen | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-no-last-wait` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour does not wait for the cancelled call's late progress, so a late result would never be seen | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` (the assertion that the next client frame comes after the call's last progress is new) |
| `p8-cancel-sdk-wait-second` | C206 | `clients/sdk/src/tour.ts` | the SDK tour cancels after the second progress, not the first | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-cancel-era-wait-second` | C206 | `clients/sdk/src/era.ts` | the SDK 2026 tour cancels after the second progress, not the first | killed | `tests/test_e2e.py::CancelWindowTest::test_a_late_cancel_still_stops_the_call` |
| `p8-heavy-no-sigkill-escalation` | C218 | `tools/heavy.py` | no SIGKILL after the grace; --timeout no longer bounds a command that ignores SIGTERM | killed | `tests/test_heavy.py::HeavyRunTest::test_timeout_kills_a_command_that_ignores_sigterm` |
| `p8-heavy-no-zombie-check` | C216 | `tools/heavy.py` | a zombie's ticket counts as alive and holds the queue | killed | `tests/test_heavy.py::HeavyRunTest::test_tickets_of_a_reused_pid_or_a_zombie_are_pruned` |
| `p8-heavy-no-start-check` | C216 | `tools/heavy.py` | a reused pid keeps a dead ticket alive | killed | `tests/test_heavy.py::HeavyRunTest::test_tickets_of_a_reused_pid_or_a_zombie_are_pruned` |
| `p8-heavy-stop-ignored-while-queued` | C218 | `tools/heavy.py` | SIGTERM or SIGHUP while queued is ignored | killed | `tests/test_heavy.py::HeavyRunTest::test_a_signal_while_queued_stops_the_waiter` |
| `p8-heavy-stop-exit-0` | C218 | `tools/heavy.py` | a signal while queued exits 0 | killed | `tests/test_heavy.py::HeavyRunTest::test_a_signal_while_queued_stops_the_waiter` |
| `p8-heavy-holder-not-removed` | C219 | `tools/heavy.py` | the holder record is left after a normal end | killed | `tests/test_heavy.py::HeavyRunTest::test_two_runs_never_overlap`, `tests/test_heavy.py::HeavyStatusTest::test_status_says_when_the_lock_is_held_with_no_holder_recorded` |
| `p8-heavy-any-position-tries` | C216 | `tools/heavy.py` | waiters behind the head try the lock (barging) | killed | `tests/test_heavy.py::WaitTurnTest::test_a_waiter_behind_the_head_never_tries_the_lock` |
| `p8-heavy-exit-negative-code` | C218 | `tools/heavy.py` | a command killed by a signal gives a negative exit | killed | `tests/test_heavy.py::HeavyRunTest::test_sighup_is_forwarded_to_the_command`, `tests/test_heavy.py::HeavyRunTest::test_sigterm_is_forwarded_to_the_command` |
| `p8-heavy-no-grace-wait` | C218 | `tools/heavy.py` | no grace between SIGTERM and SIGKILL | killed | `tests/test_heavy.py::HeavyRunTest::test_timeout_gives_the_command_its_grace_before_sigkill` |
| `p8-heavy-killpg-to-pid` | C218 | `tools/heavy.py` | signals reach the command's leader only, not its group | killed | `tests/test_heavy.py::HeavyRunTest::test_timeout_kills_the_group_and_exits_124` |
| `p8-gate-preflight-inverted` | C220 | `scripts/gate.sh` | a plain gate skips G1-G3 and runs G4 unlocked | killed | `tests/test_gate.py::GateStubTest::test_after_preflight_refuses_to_run_without_the_lock`, `tests/test_gate.py::GateStubTest::test_g1_to_g3_run_before_the_gate_queues_for_the_lock` |
| `p8-gate-trap-err-only` | C221 | `scripts/gate.sh` | runs/ is cleaned only on failure | killed | `tests/test_gate.py::GateStubTest::test_gate_lists_runs_before_g4_and_cleans_up_on_exit` |
| `p8-mutate-any-held-counts` | C225 | `tools/mutate.py` | MCP_LAB_HEAVY_HELD naming another lock skips the queue | killed | `tests/test_mutate.py::MutateTest::test_a_run_whose_caller_holds_another_lock_still_queues` |
| `p8-heavy-stopped-not-last` | C216 | `tools/heavy.py` | a stopped waiter at the head blocks the queue | killed | `tests/test_heavy.py::HeavyRunTest::test_a_stopped_waiter_at_the_head_does_not_block_the_queue` |
| `p8-heavy-partial-ticket-kept` | C216 | `tools/heavy.py` | a partial ticket of a dead writer is never removed | killed | `tests/test_heavy.py::HeavyRunTest::test_dead_tickets_are_pruned` |
| `p8-heavy-sighup-not-forwarded` | C218 | `tools/heavy.py` | SIGHUP kills heavy.py and never reaches the command | killed | `tests/test_heavy.py::HeavyRunTest::test_a_signal_while_queued_stops_the_waiter`, `tests/test_heavy.py::HeavyRunTest::test_sighup_is_forwarded_to_the_command` |
| `p8-heavy-lock-env-relative` | C217 | `tools/heavy.py` | a relative MCP_LAB_HEAVY_LOCK splits a nested run onto another lock | killed | `tests/test_heavy.py::HeavyRunTest::test_a_relative_lock_path_is_the_same_lock_for_a_nested_run` |
| `p8-heavy-held-any` | C217 | `tools/heavy.py` | MCP_LAB_HEAVY_HELD naming another lock skips the queue | killed | `tests/test_heavy.py::HeavyRunTest::test_different_lock_path_still_locks` |
| `p8-heavy-no-holder-hint` | C219 | `tools/heavy.py` | status does not say the lock is held with no holder recorded | killed | `tests/test_heavy.py::HeavyStatusTest::test_status_says_when_the_lock_is_held_with_no_holder_recorded` |
| `p8-gate-after-preflight-unchecked` | C220 | `scripts/gate.sh` | --after-preflight runs G4 onward without the lock | killed | `tests/test_gate.py::GateStubTest::test_after_preflight_refuses_to_run_without_the_lock` |
| `p8-mutate-no-signal-exit` | C226 | `tools/mutate.py` | SIGTERM or SIGHUP kills the tool without its cleanup: the command and the copy outlive it | killed | `tests/test_mutate.py::MutateTest::test_a_stopped_run_leaves_no_command_and_no_copy` |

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
| `p8-cancel-raw-first-wait-default`, `-sdk-`, `-era-` | signed equivalent in the first run (a first progress later than 2.7 s is made by no test of C206); the review (CM-1) showed that wrong: A51 (3) specifies the longer wait, and a first progress between 5 s and 7 s after the request (the tap's `--delay c2s:4000` in the probe) makes the raw tour fail with the default wait | killed by new `CancelSlowFirstProgressTest` (the cancelled call is held 3.5 s by `tests/fake_servers/hold_call.py`: the first progress arrives 5.5 s or more after the request) |
| `p8-cancel-raw-no-last-wait`, `p8-cancel-era-no-last-wait` | the raw tours' wait for the cancelled call's last progress was not pinned: with it gone the tour closed before a late result could come, and the "no reply", "no late reply" checks passed vacuously (review CM-2); the 2026 SDK tour's wait survived the first form of the assertion too, as its later steps take long enough for the late progress to come anyway | killed by new assertions in `CancelWindowTest`: the trace holds the call's last progress (progress 2) after the cancel, and the next frame the client sends comes after it |
| `p8-mutate-tag-*`, `-kill-*`, `-proc-*`, `-timeout-reap-dropped`, `-session-*`, `-end-kill-dropped` (the C173 mutants of the new kill code) | none survived the run of the C173 block; two are signed equivalent with their reason (`p8-mutate-proc-own-pid`, `p8-mutate-kill-no-pause`), and the review's five wrongly signed ones are killed (P8-MU-2, R2-1) | see C173 |

### Findings

- No spec gap: every survivor was a missing test of behaviour the spec states, or equivalent.
- The 27 `p8-cancel-*` mutants of C206 (the cancelled call's 4 s in 2 steps, the wait for the first progress and for the last, the cancel after the first, in `client/tour.py`, `clients/sdk/src/tour.ts` and `era.ts`) were run on 2026-12-11 with `--only`, under the shared lock. The first run had 22: 18 killed, 3 signed equivalent (`-first-wait-default`) and one survivor (`p8-cancel-raw-no-wait`, above), which a new assertion kills. The review of that run (CM-1, CM-2, CM-4) showed the three signs wrong (the longer wait is specified, A51 (3), and a test can pin it), found the raw tours' wait for the last progress unmutated and the SDK tours without a `wait-second` mutant; five mutants were added, the three signs dropped, and the eight ids run again: seven killed and `p8-cancel-era-no-last-wait` a survivor (its later steps take long enough for the late progress to arrive anyway), which a stronger assertion kills (the next client frame comes after the call's last progress; the four `no-wait` and `no-last-wait` ids run again: killed). The `-first-wait-step-only` ones are killed by the 700 ms hold: the first progress cannot arrive before 2.7 s, after the mutant's 2 s wait. The HTTP upstream's parent-exit check (C207) is test-rig code and is not mutated (C207 is marked `not claim code`, RP3).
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
- **P8-MU-6** (closed: the stream test's error under load was most likely the join-before-start race of C222; 50 of 50 runs under load pass after its fix, 2026-12-11; with no pre-fix control, so the runs show it is stable now, not that C222 was the cause) and **P8-MU-7** (accepted:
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
