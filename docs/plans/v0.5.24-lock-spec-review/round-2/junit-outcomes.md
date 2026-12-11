# v0.5.24 lock-spec round 2: per-case JUnit outcomes (B8, B11)

Counts and outcomes are read from the JUnit XML files (`pytest --junitxml`), kept in `.cache/fa/`
(they hold machine paths, so only their SHA-256 and the outcomes are stored here).

## B8, before the fix

- Tested: tests/test_v0524_c1.py with the B8 tests; check_rows.py of c825498f.
- XML SHA-256: `ba0e29e89e706c3e850d5657956349b1df690ec5fd920815265b2748a546de24`.
- 69 tests, 5 failed, 0 skipped, 64 passed.

Failed:

- `test_b8_a_number_continuing_past_the_excerpts_end_is_unresolved[8 \xd7 10\u207b\u2075\u2070\n]`
- `test_b8_a_number_continuing_past_the_excerpts_end_is_unresolved[8 \xd7 10\u221250 stars\n]`
- `test_b8_a_number_continuing_past_the_excerpts_end_is_unresolved[8 \xd7 10\u207b\u2075.3\n]`
- `test_b8_a_number_continuing_before_the_excerpts_start_is_unresolved[17 stars in the group\n]`
- `test_b8_a_number_continuing_before_the_excerpts_start_is_unresolved[0.7 stars in the group\n]`

## B8, after the fix

- Tested: the same tests; check_rows.py of d7f37577.
- XML SHA-256: `342e0d32f5cc7e6e1f81351cbb1fd1f27946ea159bd8187e36a492a46b7ac488`.
- 69 tests, 0 failed, 0 skipped, 69 passed.

## B1-B7, before the fix

- Tested: tests/test_v0524_c1.py of round 2; launch.py, compare/effective.py and compare/run_c1.py of 966c0155.
- XML SHA-256: `18d1a93bf7272f2927daa8b7b26cc051d791ce41b209d8b77800fea206a74ddc`.
- 87 tests, 20 failed, 0 skipped, 67 passed.

Failed:

- `test_b4_a_local_alternate_is_refused_too`
- `test_b4_inherited_git_object_overrides_never_reach_the_child`
- `test_b4_the_checked_paths_come_from_the_entry_points_own_arguments`
- `test_each_execution_is_ended_a_margin_before_its_reservation`
- `test_b1_the_guard_ends_a_kernel_heavy_job_with_the_launchers_kill_disabled`
- `test_writing_past_the_reservation_is_a_stop`
- `test_b2_a_transient_write_past_the_reservation_is_a_stop`
- `test_a_run_after_entry_is_sealed`
- `test_b3_one_launcher_at_a_time`
- `test_b3_recovery_completes_a_record_sealed_before_its_hash_was_appended`
- `test_b3_a_partial_file_left_by_a_lost_writer_does_not_block_recovery`
- `test_b7_a_failed_start_is_recorded_as_such_and_nothing_ran`
- `test_b7_disk_full_needs_affirmative_evidence`
- `test_b7_r3_3_both_states_through_the_launch_records`
- `test_b7_a_failed_start_of_a_run_is_not_run`
- `test_b7_effective_takes_no_operator_flags`
- `test_bytes_not_fixed_before_the_lock_are_inconclusive_never_a_defect`
- `test_criterion_3_fails_on_any_provenance_gap[<lambda>4]`
- `test_criterion_3_fails_on_any_provenance_gap[<lambda>5]`
- `test_b5_the_outputs_must_be_those_the_launcher_sealed`

## B1-B7, after the fix

- Tested: the same tests; the three files of round 2.
- XML SHA-256: `22f0fd9a022ddd288d5ccaf167c3b1049adf0b8838fea8435294e27be99ea0d7`.
- 87 tests, 0 failed, 0 skipped, 87 passed.
