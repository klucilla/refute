# The freeze of v0.5.27: where the proof of each condition is

`V` is the frozen commit that the freeze review verifies. If the review finds blocking points, they are corrected once and its one delta round, in the same conversation, reads the
corrected commit; the first frozen commit is then recorded apart. The lock commit `K` has `V` as its one parent (charter, section 7), so **nothing is committed on `main` between
`V` and the lock**. The round's final review of the build is stored in `V` ([build-review](../build-review/README.md), with the JUnit of its fixes before and after). The
freeze review, its evidence by case and the draft of the lock's approval are stored by the first commit after the lock, and their SHA-256 values go into the maintainer's
approval.

The list is [the 36 conditions](../../../plans/v0.5.25-conditions-r2.md), read as the [charter](../../../plans/v0.5.27-charter.md), section 8, disposes them (kept, adapted or
retired). *Run* is [`tests/test_v0527_run.py`](../../../../tests/test_v0527_run.py), *C1* [`tests/test_v0525_c1.py`](../../../../tests/test_v0525_c1.py) and *Seal*
`tests/test_seal*.py`. `inputs.py` and `compare/c1.py` are the same bytes as v0.5.26's (Run, `test_what_is_carried_is_byte_for_byte_that_of_v0526`), so C1's tests of them are tests
of this bundle too.

## Due at the freeze or before

| ID | Proof |
|---|---|
| C-01, C-02, C-03 | [OPEN-V0527](../open-v0527-body.md), items 1, 2 and 4; ROADMAP.md, the phase's section; the charter, sections 2 and 3. The labels and the disclosure: Run, `test_the_labels_and_the_disclosure_are_the_roadmaps_and_the_charters` |
| C-04 | the disposition tables in the bundle's [README](../../../../calibration/v0.5.27/README.md) (v0.5.25 F1-F14, G1-G3; v0.5.26 F1-F8, D1, B1-B4, G-01), each removed mechanism with a test that nothing reaches it (Run, `test_nothing_reaches_what_was_removed`); the build review's nine blocking findings in their own table (B6 kept as approved, for the maintainer); the freeze review's added when they are known |
| C-05 | each blocking finding of the build review and of the freeze review: a test that fails on the commit before its fix and passes on the commit after, JUnit by case, both SHAs. The build review's: [build-review](../build-review/README.md), in `V`; the freeze review's: stored after the lock |
| C-06 to C-09, C-34 | carried by section 4: `check_bundle.py evidence` (13 records, 12 tools, the private transcription); Run, `test_the_evidence_of_the_real_bundle_holds`, `test_an_evidence_list_that_is_not_the_whole_one`, `test_a_carried_file_that_is_another_one`, `test_a_record_lost_or_changed_in_the_checkout`. The evaluator's numeric protections: C1; Run, `test_a_row_that_gives_no_number_never_passes`, `test_a_truth_value_is_never_part_of_a_number`, `test_every_kind_of_predicate_*` |
| C-10, C-12 | `git diff 55caa92e7d43849b7ed8e71ff233e94e96662bec V -- src pyproject.toml uv.lock .github .pre-commit-config.yaml` prints nothing |
| C-13 | OPEN-V0525, item 7 (CI's network use); Run, `test_nothing_after_the_freeze_opens_the_network_or_runs_the_author` |
| C-19 | `compare/run_c1.py`, one buffer per input; the logger reads no input (its before-entry takes the identities from the locked `expected_inputs.json`). Run, `test_one_buffer_feeds_everything`, `test_an_input_that_is_not_the_fixed_one`, `test_the_input_list_is_e2bs_and_names_what_the_manifest_reads` |
| C-20 | Run, `test_a_genuine_mismatch_with_the_authors_own_list`, `test_two_spellings_of_one_file_are_a_repeated_line`, `test_one_line_with_a_leading_dot_is_compared`, `test_a_name_that_is_not_one_path_makes_the_list_malformed`, `test_a_malformed_line_is_never_the_authors_mismatch`, `test_a_list_that_cannot_be_read_without_doubt_is_no_defect`, `test_a_corrupt_object_is_refutes_side`, `test_an_input_absent_from_the_commit` |
| C-21 | `compare/verdict.py`; Run, `test_verdict_table`, `test_no_expected_row_is_never_a_pass`, `test_a_file_the_author_does_not_list_is_reported_and_decides_nothing` |
| C-22, C-35 | `compare/package.py`, `problems_of`; `logger.py`, the definition of 5.3; Run, `test_package_*`, `test_b5_*`, `test_an_execution_that_is_not_complete_is_inconclusive_and_has_no_core`, `test_no_core_from_what_is_not_the_end_of_a_complete_c1`, `test_the_recount_refuses_a_core_that_contradicts_itself` |
| C-23 | Run, `test_package_that_is_not_exactly_the_four_outputs`, `test_an_interrupted_write_leaves_no_results_folder`, `test_the_comparator_starts_only_on_the_locked_bundle`, `test_an_output_over_its_bound_is_not_written` |
| C-36 | `compare/bundle.py`, one snapshot; Run, `test_a_configuration_file_changed_during_the_run` |
| C-39 | the charter, section 7: E4, C1 and V1; `logger.py`, `EXECUTIONS`; Run, `test_the_commands_and_the_bound_are_the_charters`, `test_nothing_reaches_what_was_removed`, `test_prerequisites_that_fail_begin_nothing` |

## Due at the lock, the run or the close: what is ready at the freeze

| ID | When | Ready now |
|---|---|---|
| C-11 | (b1) | every file of the bundle, the logger included, is an attachment (Run, `test_the_claim_is_generated_and_attaches_every_file`), compared by raw bytes (Run, `test_bundle_*`, CRLF included; `test_the_raw_bundle_never_opens_a_link_or_an_unknown_name` and `test_b1_the_whole_lock_check_opens_nothing_behind_a_link`, D1) |
| C-14 | (b1) | `scripts/ci_evidence.py V --level full` on the verified commit |
| C-15 | (b2) | `check_bundle.py lock`; Run, `test_check_*`, `test_the_lock_check_refuses_evidence_that_does_not_hold`. The push run of `K` on GitHub goes into the evidence of (b2) |
| C-17 | (b2) | `logger.py` starts the project's interpreter with `-I -B` and writes the interpreter's SHA-256, the affinity and the child's environment into the before-entry; Run, `test_from_the_lock_check_to_the_recount_and_a_reproduction`, `test_b7_v1_in_another_effective_environment_did_not_run_as_c1` |
| C-18 | (b2) | `inputs.py`; C1, the input check's tests; `logger.py`, E4 and the locality checks before each execution; Run, `test_a_repository_that_leads_elsewhere_is_refused_before_git`, `test_a_network_drive_is_refused_before_anything_there_is_examined`, `test_prerequisites_that_fail_begin_nothing` |
| C-24 | (b2) | 5.2 and 5.3: Run, `test_the_logger_never_reads_the_log`, `test_an_execution_that_is_not_complete_is_inconclusive_and_has_no_core`, `test_prerequisites_that_fail_begin_nothing`, `test_a_call_that_is_not_understood_writes_nothing`; the recount reads the log as verification: `test_b3_the_recount_checks_the_order_and_the_completion_evidence` |
| C-25, C-26 | (b2) | [the run log](../run-log.jsonl), empty at the freeze: no scientific execution of this phase. The bounds of section 10 in the bundle's README; the logger's 120-second bound, from its first line: Run, `test_the_commands_and_the_bound_are_the_charters`, `test_b9_a_start_with_too_little_of_its_bound_left_begins_nothing` |
| C-28 | (b2) | `logger.PUBLIC`; Run, `test_opposite_outcomes_leave_the_same_public_entries` |
| C-29, C-38 | (d) | `refute seal`, `dossier.py build`, `annex` and `recount`; Run, `test_the_core_holds_the_bytes_that_were_verified`, `test_v1_that_is_not_the_sealed_core_byte_for_byte_has_no_annex`, `test_the_recount_*`, `test_b3_*`, `test_b4_*`, `test_b8_*`; Seal |
| C-37 | (d) | `dossier.py reproduce`; Run, `test_from_the_lock_check_to_the_recount_and_a_reproduction` |
| C-31, C-32, C-33 | (d) | the charter, sections 11 to 13; nothing is sent before the maintainer's own approvals |

## What the design does not do
- It **confines nothing** and enforces no cap by code. Limits are declared, checked before each start and measured after it.
- No code reads the log to decide (5.2). The build and the annex read it only to check that they end with their own execution's complete entries; the recount reads it as
  verification that E4, C1 and V1 each began once, in order, under the lock, and ended complete with their private records.
- The whole chain, from a lock to a sealed, annexed and recounted dossier, was rehearsed on synthetic data only. **No expression of the real manifest has been evaluated.**
- R11 and R12 are protected against here and stay open in the core, which this phase does not touch.
