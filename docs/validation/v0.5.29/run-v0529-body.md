**RUN-V0529: v0.5.29, stop (b2), the run of C1 and, after the seal, V1, under the lock K = `1973ad01d9b269bc25a76b19a7746ecf0e943843`, D = `e35abba2bae923aa1a1f9e062105fdb14afe3c0b40c51fd0dad6b36a91020998`.**

1. **Where it stands.** The lock was made as LOCK-V0529 approved: K adds only the two lock files to V' = `ad9e3e7fd5f84c9215f81b457a437f6c11df6de4`, and has been pushed. Its records are in [lock-record](https://github.com/klucilla/refute/blob/00d6ba52cf5e18618b87fa300e7667e79a62e8f2/docs/validation/v0.5.29/lock-record/README.md).
   - `refute verify` returned `PASS`.
   - The lock check returned `pass`: 16 files equal to the lock and the raw bundle `SAME`. It gives D.
   - E4 ran once (`--approval 7870234194`). It was complete: exit 0 in 0.8 s, and its `inputs.json` equals the locked one byte for byte. Its clone has been deleted.
   - The log holds the note and E4's before and after entries.
   - No other execution has run.

2. **C1, the locked run, a named rerun of X1's comparison, once.** **Approved.**
   - *Reason:* the verdict comes only from a locked execution (charter, section 7).
   - *Trigger:* E4 passed under the same K and D, and this approval.
   - *Procedure:*
     - Before the start, record `logger.py note` with the CPU-s used so far.
     - Make a fresh clean clone of K at `.cache/v0529/c1`, checked out at K.
     - From it, run `.venv\Scripts\python.exe -I -B calibration/v0.5.29/logger.py C1 --approval <this comment> --commit K --lock-sha256 D`, on CPUs 8 to 31, BelowNormal, with one wall bound of 120 s. The logger runs `compare/run_c1.py --commit K --lock-sha256 D --repo R --out run` with `R` = `.cache/v0522/inputs/repo`.
     - There is no retry, resume or other mode.
   - **If C1 is complete:** build the core at once with `dossier.py build --commit K --lock-sha256 D` in that clone, then `refute seal .cache/v0529/dossier`. Push the core's SHA-256 `X` alone, at once, as an empty commit S.
   - **If C1 is not complete** (section 5.3 of the v0.5.27 charter, for any reason): C1 is `INCONCLUSIVE` in the private record and criterion 4 is unmet. There is no dossier, no seal, no copy and no V1, and the work stops. The private evidence is kept in `.cache/v0529/`, and only the limits report may follow (charter, section 11).
   - **If the seal or its push fails:** criterion 4 is unverifiable, nothing is sent, and the maintainer decides.

3. **V1, the one named verification rerun of C1, after the seal, once.** **Approved.**
   - *Reason:* the verdict is accepted only if a second execution of the locked comparison gives the same four outputs byte for byte.
   - *Trigger:* C1 complete and its seal commit S pushed.
   - *Procedure:*
     - Record the CPU-s note.
     - Make another fresh clean clone of K at `.cache/v0529/v1`, checked out at K.
     - Run `logger.py V1 --approval <this comment> --commit K --lock-sha256 D --seal-commit S --core-sha256 X`: the same command, interpreter, environment and inputs, into its own `run`. Its before-entry cites S and X.
     - The operator compares C1's and V1's before-entries for interpreter and environment; a difference is a stop.
     - Then build the annex at once with `dossier.py annex --commit K --lock-sha256 D` in V1's clone, and push `ANNEX.json`'s SHA-256 at once.
     - Then run the read-only recount: `dossier.py recount --commit K --lock-sha256 D --core X --annex A --out FILE`, with FILE private under `.cache/v0529/`.
   - **If V1 diverges** (it fails before its before-entry, is not complete, any of its four files differs from the sealed core, the equality evidence is missing, or the annex or its push fails): criterion 4 is unverifiable and there is no verdict and no replacement. V1 never replaces C1. Nothing is sent, no third execution runs without its own approval, and the maintainer decides.
   - **If V1 is equal but the recount or the operator's read of the log fails:** criterion 4 is unverifiable, nothing is sent or published, and the maintainer decides.

4. **Throughout.**
   - The embargo holds (C-28): raw outputs stay in `.cache/v0529/`, and the log holds neutral fields only.
   - Every verdict and report carries the declared limit of the charter's section 3 and X-01, literally.
   - The verdict is the locked table's, with its coverage; zero examined evidence is `INCONCLUSIVE`.
   - The X1 private outputs are never opened.
   - Disk peak: at most two clones of K at once (`e4` is already deleted).
   - The work stops before (c), the notice in the target's issue #1 and the e-mail to the author, each on its own approval.