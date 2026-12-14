# The freeze of v0.5.25: where the proof of each condition is (block HQ, 2026-12-13)

The frozen commit `V` is the one that the freeze review reads and verifies. The lock commit has `V` as its one parent (charter, section 10, (b)), so
**nothing is committed on `main` between `V` and the lock**. The freeze review, the round's final review and the draft of the lock's approval are therefore
stored by the first commit after the lock, and their SHA-256 values go into the maintainer's approval.

The list is [the 36 conditions](../../../plans/v0.5.25-conditions-r2.md). *Run* is [`tests/test_v0525_run.py`](../../../../tests/test_v0525_run.py), *C1*
[`tests/test_v0525_c1.py`](../../../../tests/test_v0525_c1.py), *Pages* [`tests/test_v0525_pages.py`](../../../../tests/test_v0525_pages.py) and *Pack*
[`tests/test_replicate_pack.py`](../../../../tests/test_replicate_pack.py). The bundle is [`calibration/v0.5.25/`](../../../../calibration/v0.5.25/README.md).

## Due at the freeze or before

| ID | Proof |
|---|---|
| C-01, C-02, C-03 | [OPEN-V0525](../open-v0525-body.md), items 0 to 2; ROADMAP.md, the phase's section. The time box, the blocks and the second attempt: [RERUN-V0525](../rerun-v0525-body.md) |
| C-04 | the disposition table in the bundle's README, one line for each earlier finding; no finding is still blocking |
| C-05 | E1b to E3b's tools: [tools-hm](../tools-hm/README.md) and [tools-hn](../tools-hn/README.md). The pack: [pack](../pack/README.md). The freeze review's fixes: the bundle's README, F1 to F14; their outcomes before and after are stored after the lock |
| C-06 | [the run log](../run-log.jsonl), before-entries of E1b, E2b and E3b; [`e3b/events.jsonl`](../e3b/events.jsonl) gives the transcription's SHA-256 before the matching |
| C-07 | Pages, all; [`e3b/rows.csv`](../e3b/rows.csv) |
| C-08 | [E3b](../e3b/README.md); [the maintainer's reads](../reads/README.md), 54 of 54. The private transcription is `.cache/v0525/e3b-out/transcription.jsonl` in the maintainer's checkout, SHA-256 `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5`; the reviewer may read it there |
| C-09, C-34 | C1, the audit's and the evaluator's tests; [`e1b/table.csv`](../e1b/table.csv); [the maintainer's reads](../reads/README.md), 58 of 58 |
| C-10 | [PACK-V0525](../pack-v0525-README.md); commit `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0` is the approved diff, verbatim; Pack, all |
| C-12 | since the charter's commit `3c5cc1c71c90dcdacd266a1348968f2a44180013`, `uv.lock`, `.github/`, `.pre-commit-config.yaml` and `.python-version` have not changed, and `pyproject.toml` has one line more, the pack's entry point |
| C-13 | OPEN-V0525, item 7; the suite runs with sockets disabled; Run, `test_nothing_after_the_freeze_opens_the_network_or_runs_the_author` |
| C-19 | `compare/run_c1.py`, `Source`; Run, `test_each_input_is_read_once_in_the_whole_execution`, `test_one_buffer_feeds_everything`, `test_an_input_that_is_not_the_fixed_one`, `test_the_input_list_is_e2bs_and_names_what_the_manifest_reads` |
| C-20 | Run, `test_a_genuine_mismatch_with_the_authors_own_list`, `test_a_list_that_cannot_be_read_without_doubt_is_no_defect`, `test_a_malformed_line_is_never_the_authors_mismatch`, `test_a_corrupt_object_is_refutes_side`, `test_an_input_absent_from_the_commit`, `test_a_repository_that_is_not_there_or_not_local` |
| C-21 | `compare/verdict.py`; Run, `test_verdict_table`, `test_a_row_that_gives_no_number_never_passes`, `test_a_truth_value_is_never_part_of_a_number`, `test_a_file_the_author_does_not_list_is_reported_and_decides_nothing` |
| C-22, C-35 | `compare/effective.py`; Run, `test_package_with_records_that_do_not_agree` (34 changes, each with its digests brought up to date), `test_package_whose_counters_and_failures_do_not_agree`, `test_package_whose_record_lists_another_file`, `test_only_a_run_that_started_has_an_outcome` |
| C-23 | Run, `test_package_that_is_not_exactly_the_four_outputs`, `test_an_interrupted_write_leaves_no_results_folder`, `test_the_comparator_starts_only_on_the_locked_bundle`, `test_an_output_over_its_bound_is_not_written` |
| C-36 | `compare/bundle.py`, one snapshot; Run, `test_a_configuration_file_changed_during_the_run` |
| C-39 | the conditions' "Named executions"; `execute.py` for E4 and the run; `compare/effective.py` evaluates no input |

## Due at the lock, the run or the close: what is ready at the freeze

| ID | When | Ready now |
|---|---|---|
| C-11 | (b1) | every file of the bundle is an attachment (Run, `test_the_claim_is_generated_and_attaches_every_file`). Raw bytes compared: Run, `test_bundle_*`, CRLF included. The private transcription, the evidence's fields and the records of criteria 1 and 2 are bound by their SHA-256 in `evidence.json` |
| C-14 | (b1) | `scripts/ci_evidence.py V --level full` on the verified commit |
| C-15 | (b2) | `check_bundle.py`; Run, `test_check_*` |
| C-17 | (b2) | `execute.py` starts the project's interpreter with `-I -B` and records the command and the names in the environment; Run, the two tests on commands and modules |
| C-18 | (b2) | `inputs.py`; C1, the input check's tests; `execute.py`, E4; `bundle.local_repository`; Run, `test_the_recorder_refuses_a_repository_that_leads_elsewhere` |
| C-24 | (b2) | Run, `test_states_of_a_run`, `test_starts_of_the_run_that_fail` |
| C-25, C-26 | (b2) | the run log: six executions, 15.061 CPU-s of 1,800, all `known`. That is the sum of what the job objects measured. Outside it are the recorder's start, 0.062 to 0.078 s in each of E1b, E2b and E3b, and what the first attempt's recorder did not measure (its own start and its disk use). `execute.py` records the disk bound, the admission and the measurements. It refuses to start over the disk cap or when a use is unknown; `effective.py` exits with 4, a stop, when the run's own use is unknown |
| C-28 | (b2) | Run, `test_e4_then_the_run_and_nothing_of_the_result_in_public`: two results, the same public lines and prints, and no verdict word, value, output digest or random number in them |
| C-37 | (c) | `dossier.py`; Run, `test_dossier_*`, `test_a_dossier_of_other_values_is_not_the_same`, `test_incomplete_reproductions_are_never_the_same` |
| C-29, C-38 | (c) | `refute seal`, `refute check-dossier`; the append-only log; `tests/test_seal*.py` |
| C-31, C-32, C-33 | (c) | the charter, sections 9 to 11; nothing is sent before the maintainer's own approvals |

## What the design does not do
- It **confines nothing** and enforces no cap by code (charter, section 5). Limits are declared, checked before the start and measured after it.
- The recorder's tests need Windows. They run in CI's Windows jobs, and are skipped on Linux.
- The whole chain, from a lock to a sealed dossier, was rehearsed on synthetic data only. **No expression of the real manifest has been evaluated.**
