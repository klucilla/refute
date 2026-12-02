FIX_REQUIRED

- **Operative order.** `ROADMAP.md:106–112,122–127` still gives the superseded order alongside Amendment 1. Label the earlier bullets as opening terms superseded by Amendment 1, link the local amendment, and say that the maintainer issued D2 after reviewing the artifact recount. §4 remained unrun.

- **Archive and review status.** `docs/reports/v0.5.18-report.md:149–153` calls the per-star records archived, while `:231–235` says the archive is pending. `docs/validation/v0.5.18/codex-final/README.md:37–39` also claims the manifest is linked. Use “archive pending at this commit” throughout. At `report.md:221–224`, mark this follow-up as pending until its answer is stored. Record the verified pushed SHA at gate handoff.

- **Linux test coverage.** The skips at `tests/test_v0518_d1_tools.py:15–18` and `tests/test_v0518_recount.py:14–17` fix collection, but also drop 37 tests that never call the Windows meter. Move `import jobrun` from `tools/runlog18.py:58` into `main()` at `:422`, before any side effects, then remove both module-level skips and the now-unused `pytest` import in the recount tests. This keeps sizing, simulation, receipt, and recount checks on Linux while the launcher remains Windows-only.

- **Residual covariance.** At `docs/reports/v0.5.18-report.md:262–265`, write “For the **frozen full linear smoother** \(A\), with fit selections and clips held fixed, the residual covariance is \((I-A)\Sigma(I-A)^\top\).” The equation agrees with specification §9 item 2. In particular, \(A^\top h=0\) makes the propagated raw and residual variances equal.

**Verified.** The remaining prior findings were applied faithfully, including the loss intervals, forecast alternative, deviations, D1 chronology, disk-write total, and case (c) requirement. The tolerance change at `tests/test_v0518_f1c5.py:58–65` is consistent with B1 and specification §§4, 7 and 10. It relaxes the coefficient check near zero to the approved absolute bound, preserves the tighter relative tolerance and all-knot coverage, and leaves both trend assertions intact. The saved B1 proof remains valid for its historical revision. I did not run tests or fetch CI results.

