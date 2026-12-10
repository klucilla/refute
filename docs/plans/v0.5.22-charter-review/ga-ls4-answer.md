VERDICT: NOT APPROVABLE

1. **BLOCKING · Dispatch identity.** Both rulesets pass validation with `current_user_can_bypass` absent because the checker defaults it to `never`. Require the explicit value and add a missing-field test. [run_identity.py](/C:/Projetos/refute/calibration/v0.5.22/package/run_identity.py:114)

2. **BLOCKING · Snapshot attribution.** An open failure after `lstat` identifies a regular file still returns `not_regular`. After exit 0, C2 and C3 can count that host failure as a completed negative result. Return `copy_failed` and test the open-failure path alongside the partial-write test. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:242)

3. **BLOCKING · Command attribution.** A failed pre-delete still allows the command to run against stale state. A resulting traceback can be attributed to the author. Skip that command when cleanup fails. Also record Docker’s `OOMKilled` state and classify it as Refute-side before reading logs. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:688) · [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:425) · [attribution.py](/C:/Projetos/refute/calibration/v0.5.22/compare/attribution.py:80)

4. **BLOCKING · C3 coverage.** A missing `by_bodies` key after a nonzero search exit is counted as a completed `fail`. Set `missing_key` explicitly so it follows the same `absent_after_error` rule as a missing `systems` or `members` key. [c3.py](/C:/Projetos/refute/calibration/v0.5.22/compare/c3.py:63)

5. **BLOCKING · Disk stop.** C4 can still copy the selection tree and launch author containers after `disk_stop` has been recorded. Carry the stop into C4, check the budget before each seed copy and launch, and include the stop reason in sealed provenance. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:672) · [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:768)

6. **BLOCKING · Synthetic result containment.** `syn-row` still reads and rewrites `c2.json` through ordinary path opens before the scan. A FIFO can block the test and a symlink can redirect the write. Use `scan.read_regular`, then create an exclusive temporary file and replace the result atomically. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:1129)

**Verification:** 35 selected offline tests passed. Read-only checks reproduced findings 1, 2 and 4. `git diff --check` and `git apply --check` passed. The checkout stayed clean. Hosted cases remain unverified.

