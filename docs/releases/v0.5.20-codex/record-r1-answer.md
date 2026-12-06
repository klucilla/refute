FIX_REQUIRED

1. **Blocking.** The pre-tag checker exits successfully when no locks are found or when the v0.4 results directory contains only a README. The archived JSON reproduces with the recorded branch tips, and I verified committed results for all ten locks at `5b3eddf4`. The checker needs to require those specific artifacts. Keep the original script and JSON as the pre-tag record. In the corrected checker, replace lines 19–24 with the first block and line 55 with the second. I tested both replacements offline against the tagged tree and both failure cases. [lock_check.py.txt](<C:/Projetos/refute/.cache/v0520du/codex-co/docs/releases/v0.5.20-checks/lock_check.py.txt:19>)

   ```python
   files = git("ls-tree", "-r", "--full-tree", "--name-only", SHA).splitlines()
   locks = sorted(p for p in files if p.endswith(".lock.json"))
   ```

   ```python
   evidence = {
       **RESULTS,
       "calibration/self_claim.lock.json":
           "calibration/results/20261007T221214Z-5701c54c/summary.json",
       "calibration/v0.2/self_claim.lock.json":
           "calibration/v0.2/results/20261009T155044Z-c9f341d2/summary.json",
       "calibration/v0.4/claim.lock.json": "calibration/v0.4/results/report-4.md",
       "calibration/v0.5/claim.lock.json": "calibration/v0.5/runs/c3/report.json",
   }
   ok_locks = set(locks) == set(evidence) and open_locks == [] and all(
       path in files
       and git("cat-file", "-t", f"{SHA}:{path}").strip() == "blob"
       and int(git("cat-file", "-s", f"{SHA}:{path}")) > 0
       for path in evidence.values()
   )
   ```

2. **Blocking.** Attribute the historical check and the later verification separately. Replace lines 18–25 with the following. [v0.5.20-publication.md](<C:/Projetos/refute/.cache/v0520du/codex-co/docs/releases/v0.5.20-publication.md:18>)

   > The archived pre-tag check recorded ten lock files with entries at the mapped result paths, an empty `calibration/OPEN-LOCKS.json`, and both `main` tips at `5b3eddf4`. A subsequent read-only review of the tagged tree verified committed results for all ten locks, including the v0.5 C3 report at `calibration/v0.5/runs/c3/report.json`.

3. **Non-blocking.** The checker docstring omits its remote query. Replace the last two sentences of line 3 with `Reads Git objects and local refs, and queries origin/main with git ls-remote. Prints a JSON record and exits 1 if either condition fails.` [lock_check.py.txt](<C:/Projetos/refute/.cache/v0520du/codex-co/docs/releases/v0.5.20-checks/lock_check.py.txt:3>)

4. **Non-blocking.** The stored outputs do not establish why the publish job queued. Replace lines 29–36 with the following. [v0.5.20-publication.md](<C:/Projetos/refute/.cache/v0520du/codex-co/docs/releases/v0.5.20-publication.md:29>)

   > Annotated tag `v0.5.20` (object `c8f2d8d5c4e981cb5146e1abc801ee6a5ec2f156`) points to `5b3eddf43aae78345060688aa13cc56973c106ce` and is dated `2026-12-06T00:31:54Z`. The block DU record reports that only this tag ref was pushed and that its creation triggered full CI run [47588254052](https://github.com/klucilla/refute/actions/runs/47588254052).

`RECORD.md` matches items 1 and 2. The 38,842-byte answer, prompt, and manifest hashes match. The four release-note substitutions and the single changelog heading agree with the publication record. I checked GitHub run and PyPI claims for consistency with the archived evidence, offline. I found no non-English prose, pronouns attributed to a person, or exposed secrets in the changes.

