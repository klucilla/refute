# Codex review, round 3 (the last): the screening manifest of step 3 (#224)

This is the same conversation. You are a read-only reviewer, with the same limits.

**What changed, at `HEAD`:** see the commit "Codex's screening round 2 (WEAKENED) and its fixes" and the next two commits.

- **Finding 1, AO4:** `tools\s3_pools.py`, in `stage1()` and in the part-B loop, separates the proof of reading from the proof of release, per (TIC, sector).
  - **Stage 1:** release holds when the file's recorded `year` was never a `hidden_year`, or when every round of that hidden year has a non-empty `access_log`.
  - **Part B:** "no protection applied" holds when all of these do:
    - the record enumerates its tests, and none is a holdout or hidden-window test;
    - there is no hidden or holdout field;
    - `src\refute\packs\tess\battery.py` (lines 5 to 7) states that none of its functions is ever given to the blind holdout.
- **Finding 2, census:** `census_links()`.
  - The 2 route (d1) rows without a TIC are linked by count to the transiting planets without a TIC that are not TOI-named in the 2026-11-04 PSCompPars snapshot: SWEEPS-4 b and SWEEPS-11 b. They are vetoed by position. A count mismatch fails every candidate closed.
  - The 9 Kepler rows exclude every candidate inside the Kepler-field region: the box of the snapshot's 2,755 `Kepler-<n>` hosts, widened by 1 degree.
- **Finding 4, the Drive products:** a canonical member path, and the same archive SHA-256 in the inventory and in the evidence.
- **Finding 5, authorization:** `tools\s3_gate.py` and `tools\s3_approval.py`.
  - A run needs a committed approval record that equals HEAD. `s3_approval.py` writes it from the maintainer's unedited #218 comment, which holds `APPROVE-S3-SCREEN <manifest SHA-256>` alone on a line; only the maintainer writes that line.
  - It also needs the manifest's passed order-proof receipt, whose evidence commit is an ancestor of HEAD.
  - The same gate applies to the synthetic run.
- **Finding 6, resumption:**
  - parts run in their frozen order;
  - exclusive, fsynced start markers are written for parts and for stars;
  - a reused record is checked against the manifest SHA-256, the pool, the TIC and the product SHA-256;
  - the unit's timeout is 1,800 s, and a part starts no star after 1,500 s.
- **The new records:** `step3\pools-r3.json` and `manifests\s3-screening-manifest.json`.
- **The counts after the stricter release rule:**
  - DEV-H: 8 eligible and 92 excluded. 5 of the 8 have a mask that covers every phase.
  - DEV-T: 287 eligible and 34 excluded.

  The rule was not loosened after these counts. The consequence goes to the maintainer.

## Questions
1. Are findings 1, 2, 4, 5 and 6 resolved?
2. Is any new deviation from the approved plan or from AO1 to AO5 introduced?
3. Is the manifest ready for its order-proof push and the pre-registration stop?

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, and the exact fix. Say for each whether it blocks. Short.
