A check of your final review's fixes, read-only, the same rules as before. The checkout `C:/Projetos/refute/.cache/v0518cx/codex-co` is now at `42e0a7c34401dad4e58c1fc8fdf427743f567832` (detached, clean). Do not create, edit or delete files, run nothing that writes, fetch nothing. Answer in English.

**The diff:** `git diff e1c7bbf1..42e0a7c3` (one commit): your findings applied to the report, the errata log, the D1 record (§4 and §10), the blind review's `RECORD.md` and `ROADMAP.md`'s current-phase entry; your round stored in `docs/validation/v0.5.18/codex-final/`. Also, found after your review: CI on `main` was red on most of the phase's pushes. Two test-only fixes: `tests/test_v0518_f1c5.py` line 61 now checks each pseudo-inverse with the oracle's `PINV_ATOL` (1e-12, the blind review's B1) instead of an absolute 1e-15, which failed intermittently on CI's Windows runner; `tests/test_v0518_d1_tools.py` and `tests/test_v0518_recount.py` skip at module level off Windows, since `tools/runlog18.py` imports the Windows-only `docs/validation/v0.5.12/tools/jobrun.py` (`ctypes.WinDLL` at import).

**Check:**
1. Is each of your findings applied faithfully, and does any new text misstate a record?
2. The test fixes: is loosening that tolerance consistent with B1 and the specification's §7 and §10, and does it weaken what the test proves? Is the module-level skip off Windows acceptable (the tools run only on Windows under the job-object meter), or should the platform-independent tests of `test_v0518_d1_tools.py` stay on Linux?
3. The report's next-steps item 2 now says the residual's covariance is (I − A)Σ(I − A)ᵀ for the full smoother A: is that consistent with the specification's §9, item 2?

**Your answer:** a verdict line `SOUND` or `FIX_REQUIRED`, then each finding with file and lines and the exact fix, briefly.
