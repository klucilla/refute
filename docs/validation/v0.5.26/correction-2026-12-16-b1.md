# v0.5.26: a correction after the close, 2026-12-16: B1 (`git clean -ffdx` in a test fixture)

The phase closed on 2026-12-15 (CLOSE-V0526, #218 comment 7734216994, commit `55caa92e7d43849b7ed8e71ff233e94e96662bec`), and its [errata log](errata.md) is closed with
it. This is a separate, dated record; the errata log, the report and the backlog are not edited.

- **Source:** `tests/test_v0526_run.py` at `55caa92e`: `World.clone()` ran `git clean -q -ffdx` in the clone of a synthetic repository that the test makes, and `World.fresh()`
  deleted folders with `shutil.rmtree(..., ignore_errors=True)` and no guard. Finding B1 of the round's final review of block 1, tracked in
  [the backlog](../../backlog/v0.5.26-freeze-review-findings.md); described in the errata log's entries of 2026-12-15.
- **Correction (the commit that adds this file):** a helper `remove_inside(root, place)` deletes a path only when it lies inside the test's own temporary folder, never that folder
  itself; a link is removed, never followed. `World.clone()` lists what git does not track, ignored files included (`git ls-files -z --others --directory`), and removes each path
  with it; `World.fresh()` uses it too. Two tests are added: one shows that the helper deletes inside the folder and refuses the folder itself, a path outside it and a path that
  leaves it through `..`; the other reads the test file and fails if the `git clean` call comes back. No other test or script calls `git clean` (`git grep` over `tests/` and `scripts/`).
- **Tests:** `tests/test_v0526_run.py`, 455 passed, 0 failed, 0 errors, 0 skipped, from the JUnit XML of the local run `v27a` (2026-12-16).
- **Impact:** none on any record, criterion or verdict of v0.5.26: the fixture only ever ran on repositories made by the test, and no loss of a project file was established. Nothing
  in `calibration/` or `src/` changes. B1 stays listed in the backlog as found; this record shows it fixed in the tests.

## Addendum, the same day: the folder itself moved into the project
- **Why:** the round's final review of the v0.5.27 charter draft ([its record](../../plans/v0.5.27-charter-review/README.md), finding B1) showed that the first correction kept
  the deletions inside pytest's temporary folder, which in CI lies outside the project; the fix that the backlog names allocates the folder inside the project.
- **Correction (the commit that adds this section):** every `World` of `tests/test_v0526_run.py` now lives in a folder of `conftest.cache_test_dir()`
  (`.cache/test-v0526-world/<uuid>`), which conftest's guarded removal deletes when its test or module ends; `remove_inside()` refuses any root that is not such a folder, so a
  root in pytest's temporary folder is refused too (a new assertion of its test). The test that redirects a repository puts its moved folder beside the world's checkout, inside
  that root. A synthetic folder left by a failed local run (`.cache/test-v0526-world/away`) was removed through `scripts/cache_guard.py`.
- **Tests:** `tests/test_v0526_run.py`, 455 passed, 0 failed, 0 errors, 0 skipped, from the JUnit XML of the local run `v27d` (2026-12-16); no `.cache/test-*` folder was left.
- **Impact:** as above, none on any record, criterion or verdict.

## Addendum, the same day: a regression of the second correction, and its fix
- **Regression:** CI run 49933988499 (`8077cf48`, Linux and Windows) failed in four cases of `tests/test_v0526_regressions.py`: its module fixture `world` still built a v0.5.26
  `World` in pytest's temporary folder (`tmp_path_factory.mktemp("world")`), and `remove_inside()` refused that root, as the second correction made it do. Only
  `tests/test_v0526_run.py` had been run locally; the files that import its worlds had not. The cause and the runs are in
  [the maintenance record of the day](../../maintenance/2026-12-16-ci-red-runs.md).
- **Correction (the commit that adds this section):** that fixture builds the world in `cache_test_dir("v0526-regressions", request)`. No other world of v0.5.26 is built
  outside `cache_test_dir()` (`git grep -n "World(" -- tests`); the refusal of any other root is kept.
- **Tests,** from the JUnit XML of local runs of 2026-12-16 with pytest's temporary folder outside the project (`--basetemp`), as in CI:
  before, `v27f`, `tests/test_v0526_regressions.py`: 14 tests, 3 passed, 4 failed (the four cases of CI), 7 skipped (the strict `xfail` cases of v0.5.25), 0 errors;
  after, `v27g`, `tests/test_v0526_regressions.py` and `tests/test_v0526_freeze_findings.py`: 80 tests, 73 passed, 0 failed, 7 skipped (the same `xfail` cases), 0 errors;
  and `v27h`, `tests/test_v0526_run.py`: 455 passed, 0 failed, 0 errors, 0 skipped. No `.cache/test-*` folder was left.
- **Impact:** as above, none on any record, criterion or verdict.

## Addendum, the same day: the `..` case on Linux
- **Failure and cause:** on Linux, `remove_inside()` did not refuse `root/x/../../<uuid>` when `x` does not exist (the path does not exist there; Windows folds `..` in the
  text), so a case of `test_remove_inside_deletes_only_inside_the_test_folder` failed in the Linux jobs of runs 49933988499 and 49944447713. Nothing was deleted.
  [The maintenance record of the Linux case](../../maintenance/2026-12-16-ci-red-runs-linux.md) gives the details.
- **Correction (the commit that adds this section):** `remove_inside()` also refuses, as written and with `..` folded the same way on every system, `root` itself and any path
  that leaves it, whether it exists or not; the check of the resolved path stays, and the test is unchanged.
- **Tests:** local runs `v27k` (`tests/test_v0526_run.py`, 455 passed, 0 failed, 0 errors, 0 skipped) and `v27l` (`tests/test_v0526_regressions.py` and
  `tests/test_v0526_freeze_findings.py`, 80 tests, 73 passed, 0 failed, 7 skipped, 0 errors), from their JUnit XML; Linux in the full CI run of that commit.
- **Impact:** as above, none on any record, criterion or verdict.
