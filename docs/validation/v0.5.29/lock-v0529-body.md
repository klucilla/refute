**LOCK-V0529: v0.5.29, stop (b1), the lock of C1 at V' = `ad9e3e7fd5f84c9215f81b457a437f6c11df6de4`.**

1. **The frozen commit V'.** `ad9e3e7fd5f84c9215f81b457a437f6c11df6de4` (V2), the tip of `main`. It holds the build of `calibration/v0.5.29/` with the fixes of F1 and F3 (step 2, (b)), of A1 (under AMEND-V0529-1, comment 7873080770) and of A2. Nothing has been committed on `main` since V'.

2. **The freeze review.** One pass, Codex, new conversation, read-only, on a clean clone of V'. Thread `01a28fd1-3104-7c10-bdda-21cb05698812`. Prompt 17 lines, SHA-256 `d4bb7a08ccef66e5f5a5cbc94c549d262ba93258011deff636f6173ff718063e`; answer SHA-256 `96e28b079293f21e44f6b48753a3265f36c526c62d9aed0b5ee3b7a291ae32fe`.
   - **Verdict: APPROVABLE, 0 blocking findings.** Checklist (i), (iii) to (viii) yes; (ii) not applicable before the lock.
   - It confirmed the following: only section 5's changes, as amended, are present; the protected bytes equal V's; A1, A2, F1 and F3 are fixed with their evidence; no condition of withdrawal of the determination holds at V2.
   - There was no correction and no delta round. The verified commit is V'.
   - Two non-blocking findings go to the backlog after the lock: N1, an erratum on a hash boundary in `a1-fix/README.md`; N2, `S` and `X` in `dossier.py`'s docstring. These records stay in `.cache/v0529/` until after K, because K adds only the two lock files.

3. **Evidence before the lock.**
   - `scripts/ci_evidence.py ad9e3e7fd5f84c9215f81b457a437f6c11df6de4 --level full`: **evidence holds**, 32 jobs, all success, run [50530899672](https://github.com/klucilla/refute/actions/runs/50530899672), workflow_dispatch with V' at the tip, `head_sha` checked.
   - The hash check of the reused records, `check_bundle.py evidence` in the working checkout at V': `pass: true`, no problem. It checked 13 records, 12 tools and the private transcription, with `evidence.json` `1b0797d3…` and its anchor `calibration/v0.5.25/evidence.json` at `703914d3` (`2baa3dbf…`). Its receipt is byte-identical to the build's (`d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068`).
   - No file of the author's was opened, and there was no scientific execution.

4. **Order after this approval** (charter, sections 7, 12 and 13; bundle README, "Order after the freeze"). Each program runs with `.venv\Scripts\python.exe -I -B`, on CPUs 8 to 31, at BelowNormal.
   - **(i)** The evidence check is repeated in the checkout of V'; a difference stops the lock.
   - **(ii)** Where `git status --porcelain --untracked-files=all` prints nothing, run `refute lock calibration/v0.5.29/claim.yaml`. Commit the result as K, with V' as its one parent and only the two lock files added, and push it.
   - **(iii)** Run `refute verify`. Run the lock check in a fresh clean clone of K at `.cache/v0529/e4`: `check_bundle.py lock --commit K --frozen V' --out FILE`, with FILE outside the clone. Its receipt gives D.
   - **(iv)** Run E4, the named rerun of E2b's input check approved in OPEN-V0529, item (c): `logger.py E4 --approval 7870234194 --commit K --lock-sha256 D` from that clone. Its `inputs.json` must equal the locked one byte for byte. Then delete the clone through `scripts/cache_guard.py`.
   - **(v)** Stop at **(b2)**, before C1, with E4's result. C1 and V1 run only after their own approval.
   - If any step of (i) to (iii) fails, nothing after it runs, and the lock is not reached.

**Approved.**