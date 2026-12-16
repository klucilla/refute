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
