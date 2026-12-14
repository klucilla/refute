# The freeze of v0.5.26: where the proof of each condition is

`V` is the frozen commit that the freeze review verified. The review read `85fc99cba0e96aea79f380957a7db02a76e83b83` and found eight blocking points. They were corrected once, in `V`, and
its one delta round reads `V`. The lock commit has `V` as its one parent (charter, section 7), so **nothing is committed on `main` between `V`
and the lock**. The freeze review, the round's final review, the evidence by case and the draft of the lock's approval are stored by the first commit after the lock, and their SHA-256
values go into the maintainer's approval.

The list is [the 36 conditions](../../../plans/v0.5.25-conditions-r2.md), read as the [charter](../../../plans/v0.5.26-charter.md), section 8, says; the bundle's
[README](../../../../calibration/v0.5.26/README.md) has that reading in a table. *Run* is [`tests/test_v0526_run.py`](../../../../tests/test_v0526_run.py), *Regressions*
[`tests/test_v0526_regressions.py`](../../../../tests/test_v0526_regressions.py), *Findings*
[`tests/test_v0526_freeze_findings.py`](../../../../tests/test_v0526_freeze_findings.py), *C1* [`tests/test_v0525_c1.py`](../../../../tests/test_v0525_c1.py) and *Pages*
[`tests/test_v0525_pages.py`](../../../../tests/test_v0525_pages.py). The carried files are the same bytes, so C1's tests of `inputs.py` and `compare/c1.py` are tests of this bundle too.

## Due at the freeze or before

| ID | Proof |
|---|---|
| C-01, C-02, C-03 | [OPEN-V0526](../open-v0526-body.md); ROADMAP.md, the phase's section; the charter, sections 2, 3 and 10 |
| C-04 | the disposition tables in the bundle's README, F1 to F8 of this phase's freeze review included; no finding is still blocking |
| C-05 | Regressions: the seven cases of G1 to G3, with the same assertions on both bundles. Before: the seven fail on `calibration/v0.5.25/`, whose bytes are those of `703914d340c690ba66461c66833ae37c1828f36b`. After: the seven pass on `V`. The JUnit by case goes to the reviewer and is stored after the lock. Findings: the cases of F1 to F8, the same way, on the bundle of `85fc99cb` and on `V` |
| C-06 to C-09, C-34 | carried by section 4: `check_bundle.py evidence`, 13 records, 12 tools and the private transcription. Run, `test_the_evidence_of_the_real_bundle_holds`, `test_an_evidence_list_that_is_not_the_whole_one`. The evaluator's numeric protections again: C1; Run, `test_a_row_that_gives_no_number_never_passes`, `test_a_truth_value_is_never_part_of_a_number`, `test_every_kind_of_predicate_*` |
| C-10, C-12 | `git diff 703914d340c690ba66461c66833ae37c1828f36b V -- src pyproject.toml uv.lock .github .pre-commit-config.yaml` prints nothing |
| C-13 | OPEN-V0526; the suite runs with sockets disabled; Run, `test_nothing_after_the_freeze_opens_the_network_or_runs_the_author` |
| C-19 | `compare/run_c1.py`, `Source`; Run, `test_each_input_is_read_once_in_the_whole_execution`, `test_one_buffer_feeds_everything`, `test_an_input_that_is_not_the_fixed_one`, `test_the_input_list_is_e2bs_and_names_what_the_manifest_reads` |
| C-20 | Run, `test_a_genuine_mismatch_with_the_authors_own_list`, `test_two_spellings_of_one_file_are_a_repeated_line`, `test_one_line_with_a_leading_dot_is_compared`, `test_a_name_that_is_not_one_path_makes_the_list_malformed`, `test_a_malformed_line_is_never_the_authors_mismatch`, `test_a_corrupt_object_is_refutes_side`, `test_an_input_absent_from_the_commit`; Findings, `test_f4_*` |
| C-21 | `compare/verdict.py`; Run, `test_verdict_table`, `test_no_expected_row_is_never_a_pass`, `test_a_file_the_author_does_not_list_is_reported_and_decides_nothing` |
| C-22, C-35 | `compare/effective.py`; Run, `test_package_*`, `test_a_run_that_started_and_is_not_complete`, `test_outputs_lost_after_a_complete_run`; Findings, `test_f2_*`, `test_f3_*`, `test_f4_*` |
| C-23 | Run, `test_package_that_is_not_exactly_the_four_outputs`, `test_an_interrupted_write_leaves_no_results_folder`, `test_the_comparator_starts_only_on_the_locked_bundle`, `test_an_output_over_its_bound_is_not_written` |
| C-36 | `compare/bundle.py`, one snapshot; Run, `test_a_configuration_file_changed_during_the_run` |
| C-39 | the charter, section 7: E4 and the run; `execute.py`, `EXECUTIONS`; Run, `test_the_commands_after_the_lock_are_the_charters`, `test_nothing_reaches_what_was_left_out` |

## Due at the lock, the run or the close: what is ready at the freeze

| ID | When | Ready now |
|---|---|---|
| C-11 | (b1) | every file of the bundle is an attachment (Run, `test_the_claim_is_generated_and_attaches_every_file`), compared by raw bytes (Run, `test_bundle_*`, CRLF included; Findings, `test_f7_*`: the receipt says `TAMPERED`). The old tools and the transcription through `evidence.json` |
| C-14 | (b1) | `scripts/ci_evidence.py V --level full` on the verified commit |
| C-15 | (b2) | `check_bundle.py lock`; Run, `test_check_*`; Findings, `test_f1_*`, `test_f6_*`. The push run of `K` on GitHub is in the evidence of (b2) |
| C-17 | (b2) | `execute.py` starts the project's interpreter with `-I -B` and records the command and the names in the environment |
| C-18 | (b2) | `inputs.py`; C1, the input check's tests; `execute.py`, E4; Run, `test_the_recorder_refuses_a_repository_that_leads_elsewhere` |
| C-24 | (b2) | Run, `test_states_of_a_run`, `test_starts_of_the_run_that_fail`, `test_records_that_contradict_the_run_are_never_a_non_start`, `test_each_execution_starts_once_and_a_refusal_is_an_attempt`; Findings, `test_f1_*`, `test_f3_*` |
| C-25, C-26 | (b2) | [the run log](../run-log.jsonl), empty at the freeze: no scientific execution of this phase. Run, `test_nothing_starts_over_the_disk_cap_or_when_it_is_not_known`, `test_a_use_that_is_not_known_stops_after_the_seal` |
| C-28 | (b2) | Run, `test_e4_then_the_run_and_nothing_of_the_result_in_public`: two results, the same public lines and prints |
| C-37 | (d) | `dossier.py`; Run, `test_dossier_*`, `test_a_reproduction_*`, `test_a_dossier_of_other_values_is_not_the_same`; Findings, `test_f5_*` |
| C-29, C-38 | (d) | `refute seal`, `refute check-dossier`, `dossier.py recount`; Run, `test_the_recount_*`; Findings, `test_f2_*`, `test_f8_*`; `tests/test_seal*.py` |
| C-31, C-32, C-33 | (d) | the charter, sections 10 to 12; nothing is sent before the maintainer's own approvals |

## What the design does not do
- It **confines nothing** and enforces no cap by code. Limits are declared, checked before the start and measured after it.
- The recorder's tests need Windows. They run in CI's Windows jobs, and are skipped on Linux.
- The whole chain, from a lock to a sealed and recounted dossier, was rehearsed on synthetic data only. **No expression of the real manifest has been evaluated.**
- R11 and R12 are protected against here and stay open in the core, which this phase does not touch.
