# 2026-12-16: a third CI failure, on Linux only (after [the record of the two red runs](2026-12-16-ci-red-runs.md))

No phase is open. Nothing in `src/`, `calibration/`, `ROADMAP.md`, `tests/conftest.py`, `.github/` or the dependencies changes.

## A fifth failure of run 49933988499

- **Failure:** `tests/test_v0526_run.py::test_remove_inside_deletes_only_inside_the_test_folder` (`DID NOT RAISE AssertionError`), job `ubuntu-24.04 / Python 3.12.15 / rest`
  of run 49933988499 (`8077cf48`), and again in the push run 49944447713 of `ca38a844`. It was missed in the first reading of that record's section 1, which looked at the Windows lines.
- **Cause:** the case `root/x/../../<uuid>`, with no folder `x`, names `root` itself. Windows folds `..` in the text of a path, so `remove_inside()` found it, resolved it to
  `root` and refused it; on Linux the kernel walks `x` first, the path does not exist, and `remove_inside()` returned without deleting anything and without refusing.
  Nothing was deleted on either system; the test asks for a refusal, and on Linux there was none.
- **Fix:** `remove_inside()` also compares the path as written, with `..` folded the same way on every system (`os.path.normpath`), to the root, and refuses `root` itself and
  any path that leaves it, whether it exists or not; the check of the resolved path stays. The test is unchanged.
- **Evidence:** local runs of 2026-12-16 on Windows (`--basetemp` outside the project): `v27k`, `tests/test_v0526_run.py`, 455 passed, 0 failed, 0 errors, 0 skipped; `v27l`,
  `tests/test_v0526_regressions.py` and `tests/test_v0526_freeze_findings.py`, 80 tests, 73 passed, 0 failed, 7 skipped (the strict `xfail` cases of v0.5.25), 0 errors. The
  Linux case is shown by the Linux jobs of the full CI run on the commit that adds this section.
