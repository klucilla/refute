# v0.5.24 lock-spec round 3: per-case JUnit outcomes (R2-B1 to R2-B7, R2-B10)

Counts and outcomes are read from the JUnit XML files (`pytest --junitxml`), kept in `.cache/`
(they hold machine paths, so only their SHA-256 and the outcomes are stored here). For each failure:
the test's failing line, then its message cut at 160 characters (machine paths replaced by `<path>`,
module objects by `<module>`, the disclosure text left out).

## Round 3, before the fix

- Tested: `tests/test_v0524_c1.py` of round 3; `launch.py`, `compare/effective.py`, `compare/run_c1.py` and `inputs.py` of `e3f63d7d`.
- XML SHA-256: `b0935ba2183e0fb4c354c1da3c60df253c4f9da2094d20ed929f520d375a24e7`.
- 109 tests, 19 failed, 0 skipped, 90 passed.
- The 19 failures are the 19 new tests of round 3, each failing by assertion.

Failed:

- `test_r2_b7_a_rerun_must_match_the_first_attempts_lock_inputs_and_command`
  - line: `assert _run(launch, tmp_path, "run-2", other, step="run", inputs=[data], limit_s=5,`
  - message: `assert 0 == 3  +  where 0 = _run(<module>, <path>, 'run-2', "import os, time\nwhile not os.path.exists('<path>'):\n    time.sleep(0.1)\npass\n", step='run', inp`
- `test_r2_b7_a_run_needs_the_lock`
  - line: `assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=1) == 3`
  - message: `AssertionError: assert 0 == 3  +  where 0 = _run(<module>, <path>, 'run-1', 'pass', step='run', limit_s=1)`
- `test_r2_b1_a_guard_past_its_ready_window_never_resumes`
  - line: `assert hasattr(launch, "Guard"), "the launcher resumes the job itself, not the guard"`
  - message: `AssertionError: the launcher resumes the job itself, not the guard assert False  +  where False = hasattr(<module>, 'Guard')`
- `test_r2_b1_a_guard_lost_before_the_resume_means_nothing_runs`
  - line: `assert not marker.exists(), "the job ran with no guard"`
  - message: `AssertionError: the job ran with no guard assert not True  +  where True = exists()  +    where exists = <path>.exists`
- `test_r2_b1_an_unanswered_resume_is_a_start_and_a_stop`
  - line: `assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=5) == 4`
  - message: `AssertionError: assert 0 == 4  +  where 0 = _run(<module>, <path>, 'run-1', 'pass', step='run', limit_s=5)`
- `test_r2_b1_the_guard_says_terminated_only_with_no_process_left`
  - line: `assert last.startswith("done "), f"the guard reported {last!r} with a process left"`
  - message: `AssertionError: the guard reported 'terminated 0.503' with a process left assert False  +  where False = <built-in method startswith of str object>('done ')  + `
- `test_r2_b4_recovery_reads_the_intent_and_the_guards_accounting`
  - line: `assert afters["check-2"]["cause"] == "launcher_lost"`
  - message: `AssertionError: assert 'launcher_lost_unstarted' == 'launcher_lost'      - launcher_lost   + launcher_lost_unstarted`
- `test_r2_b4_written_bytes_past_the_reservation_found_at_recovery_are_a_stop`
  - line: `assert "disk_over_reservation" in _log(tmp_path)[-1]["stop"]`
  - message: `AssertionError: assert 'disk_over_reservation' in []`
- `test_r2_b5_a_job_left_running_is_pending_never_closed`
  - line: `assert code == 4 and (phase / "run-1" / "pending.json").is_file()`
  - message: `AssertionError: assert (4 == 4 and False)  +  where False = is_file()  +    where is_file = ((<path> / 'run-1') / 'pending.json').is_file`
- `test_r2_b6_a_unc_path_is_refused_from_its_text_with_no_probe`
  - line: `assert launch.entry_paths(["--repo", unc]) is None`
  - message: `AssertionError: assert ([], [<path>]) is None  +  where ([], [<path>]) = <function entry_paths>(['--repo', '\\\\server\\share\\repo'])  +    where <function ent`
- `test_r2_b6_a_junction_in_the_object_store_is_refused`
  - line: `with pytest.raises(launch.RefusedError, match="object_path_not_local"):`
  - message: `Failed: DID NOT RAISE RefusedError`
- `test_r2_b3_a_before_entry_past_its_allowance_is_never_written`
  - line: `assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 3`
  - message: `AssertionError: assert 0 == 3  +  where 0 = _run(<module>, <path>, 'check-1', 'pass', limit_s=1)`
- `test_r2_b3_an_after_entry_past_its_allowance_keeps_a_digest_and_stops`
  - line: `assert _run(launch, tmp_path, "check-1", code, limit_s=5) == 4`
  - message: `assert 0 == 4  +  where 0 = _run(<module>, <path>, 'check-1', "open('f000.txt', 'w').close()\nopen('f001.txt', 'w').close()\nopen('f002.txt', 'w').close()\nopen`
- `test_r2_b3_the_close_is_planned_first_and_a_retry_keeps_its_drive`
  - line: `assert (phase / "sealed" / "run-1" / "close-plan.json").is_file()`
  - message: `AssertionError: assert False  +  where False = is_file()  +    where is_file = (((<path> / 'sealed') / 'run-1') / 'close-plan.json').is_file`
- `test_r2_b3_a_close_past_the_reservation_copies_nothing`
  - line: `assert not drive.exists()`
  - message: `AssertionError: assert not True  +  where True = exists()  +    where exists = <path>.exists`
- `test_decision_1a_the_entry_points_write_only_named_files`
  - line: `assert {k: sorted(v) for k, v in seen.items()} == {`
  - message: `assert {'inputs.py':...gv[3]')], ...} == {'inputs.py':...gv[3]')], ...}      Omitting 3 identical items, use -vv to show   Differing items:   {'inputs.py': [('w`
- `test_r2_b2_the_bounds_of_the_steps_still_to_run_fit_the_reservation`
  - line: `assert None not in caps.values(), f"no bound: {[k for k, v in caps.items() if v is None]}"`
  - message: `AssertionError: no bound: ["the job's streams", 'inputs.json', 'each output of the run'] assert None not in dict_values([None, None, None])  +  where dict_value`
- `test_r2_b2_a_stream_is_kept_to_its_cap`
  - line: `assert (tmp_path / "phase" / "check-1" / "stdout.txt").stat().st_size == 1000`
  - message: `AssertionError: assert 5000 == 1000  +  where 5000 = os.stat_result(st_mode=33206, st_ino=2533274792204704, st_dev=13020629540518583332, st_nlink=1, st_uid=0, s`
- `test_r2_b2_an_output_past_its_bound_is_never_written`
  - line: `with pytest.raises(Exception) as info:  # noqa: PT011`
  - message: `Failed: DID NOT RAISE Exception`

## Round 3, after the fix

- Tested: the same tests; the four files of round 3.
- XML SHA-256: `cb50515651bbbd8ad16b5fab080d6eac2cb8cc15b3ba99b2027bed941a8b5965`.
- 109 tests, 0 failed, 0 skipped, 109 passed.

## R2-B10, the round-2 baselines re-driven

- Tested: the same tests; the four files of `966c0155`, the revision of round 2's baseline.
- XML SHA-256: `327aa8b13ef1f6b42654f3d856b3b6f7645ba57f43bf65aed670e6a9bc9ed673`.
- 109 tests, 42 failed, 0 skipped, 67 passed.
- Listed: the three cases that replace round 2's baselines for R3-3, B4 (path derivation) and B5 (sealed outputs); the other 39 failures are tests of later fixes, on interfaces `966c0155` did not have.

Failed, the re-driven cases:

- `test_r2_b10_r3_3_a_launched_run_is_never_not_run_whatever_is_stated`
  - line: `assert {r["outcome"] for r in records} == {"INCONCLUSIVE"}, records`
  - message: `AssertionError: [{'cause': 'wall_limit', 'launched': True, 'outcome': 'not_run', ...}] assert {'INCONCLUSIVE', 'not_run'} == {'INCONCLUSIVE'}      Extra items i`
- `test_r2_b10_b4_main_checks_the_repository_the_entry_point_is_given`
  - line: `assert not marker.exists() and not log.exists() and code != 0, code`
  - message: `AssertionError: 0 assert (not True)  +  where True = exists()  +    where exists = <path>.exists`
- `test_r2_b10_b5_outputs_rewritten_after_the_job_leave_criterion_3_unmet`
  - line: `assert not any(r["criterion_3_met"] for r in records), records`
  - message: `AssertionError: [{'cause': 'exited', 'launched': True, 'outcome': 'REPRODUCED', ...}] assert not True  +  where True = any(<generator object test_r2_b10_b5_outp`

## R2-B10, the R3-5 pair against v0.5.23

- Tested: `round-3/test_before_r3_5.py`; `calibration/v0.5.23/budget.py`, unchanged since `0c3dadea`. Its v0.5.24 side, `test_r2_b10_r3_5_a_start_whose_reservation_passes_the_disk_cap_is_refused`, passes after (above).
- XML SHA-256: `358cb73a2b2258075fbaf50b383d3546650d6b855bb842bd0689b851308c9dd5`.
- 2 tests, 1 failed, 0 skipped, 1 passed.
- The control (`test_r3_5_control_a_start_over_the_stop_point_is_refused`) passed: the refusal path is reachable with this fixture.

Failed:

- `test_r3_5_a_start_whose_disk_need_passes_the_stop_point_is_refused`
  - line: `assert not _launched_after(budget, tmp_path, used), "admitted: the step's disk is not reserved"`
  - message: `AssertionError: admitted: the step's disk is not reserved assert not True  +  where True = _launched_after(<module>, <path>, 790000000)`
