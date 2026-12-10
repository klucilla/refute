VERDICT: NOT APPROVABLE

1. **BLOCKING · Dispatch identity.** The pre-dispatch check verifies a commit, but the spec does not bind the dispatch to that revision. A branch can move before GitHub starts the job, and the post-run check comes after execution. Dispatch through an immutable tag at the verified commit. [Lock-spec](/C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:333)

2. **BLOCKING · Containment.** A timeout kills the Docker client without confirming that the container stopped. The host then snapshots paths the container may still be changing. The C4 tree check also skips `.git` directories that `copytree` subsequently traverses. Confirm container termination before touching scratch, and validate and copy the same set of paths. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:403) · [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:113)

3. **BLOCKING · Embargo.** Real runs publish `scan-refused <code>`. The code distinguishes content-dependent failures such as an oversized file, a long integer, or an unexpected field. Amendment 1 allows public visibility of package failure. Restrict detailed codes to synthetic runs and use one generic failure signal for real runs. [replicate.yml](/C:/Projetos/refute/calibration/v0.5.22/workflow/replicate.yml:150) · [scan.py](/C:/Projetos/refute/calibration/v0.5.22/package/scan.py:286)

4. **BLOCKING · Scan and verdict completeness.** `complete_results` replaces schema violations in expected files before the final scan, so `syn-row` exercises only the later injection path. The schema also accepts an empty `verdicts` map, which can pass unchanged. Preserve schema violations for the final scan, require all three verdict keys, and test a tainted comparator result through the full path. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:738) · [scan.py](/C:/Projetos/refute/calibration/v0.5.22/package/scan.py:166)

5. **BLOCKING · C2 regeneration.** A failed pre-delete is ignored, so a stale regular file can still count as regenerated. The host also installs empty stdout when the command never starts. Mark failed cleanup as a Refute-side failure and require evidence that the command ran before counting its stdout. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:541)

6. **BLOCKING · Target integrity.** A mismatched author `HEAD` is recorded but does not prevent execution. C3 still derives its input list from `SHA256SUMS`, so omitted raw files or scripts never count as `unlisted`. Stop before execution on a mismatched `HEAD` and enumerate C3 inputs independently of the checksum file. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:261) · [run.py](/C:/Projetos/refute/calibration/v0.5.22/compare/run.py:173)

7. **SHOULD · Caps ledger.** `disk_peak` is sampled filesystem growth, with the baseline taken after the image pull. Synthetic runs cannot bound the real author tree or C4 copies. Establish conservative pre-dispatch bounds for downloads and disk, and label the sampled figures as estimates. [Lock-spec](/C:/Projetos/refute/docs/plans/v0.5.22-lock-spec.md:426) · [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:132)

8. **SHOULD · C4 evidence.** The patch checks the one-line diff against the scratch copy, while the spec promises a diff against the pinned script. Use the pinned reference scripts as the patch base and report `not_run` when no seed ran. [host.py](/C:/Projetos/refute/calibration/v0.5.22/package/host.py:602) · [c4.py](/C:/Projetos/refute/calibration/v0.5.22/compare/c4.py:62)

**Verification:** 31 selected offline tests passed. `git diff --check` and `git apply --check` passed. The checkout stayed clean. Hosted cases and tests requiring writable temporary files remain unverified.

