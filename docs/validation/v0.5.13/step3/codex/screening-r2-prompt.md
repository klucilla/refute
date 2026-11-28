# Codex review, round 2: the screening manifest of step 3 (#224)

This is the same conversation as round 1. You are a read-only reviewer, with the same limits: no edits, no network, no Drive.

**What changed, at commit `HEAD`** (the round-1 manifest is kept as `step3/codex/screening-r1-manifest.json`):
- **`tools\s3_pools.py`, now run as unit `s3-pools-r2`** (its output is `step3\pools-r2.json`; the first record `pools.json` is kept).
  - Both AO1 census files are required and both veto.
  - TIC fields are parsed strictly. Unresolved rows are resolved by position (60 arcsec) or fail closed. There are 614 such rows, all with a position.
  - AO4 applies per (TIC, sector): a product is eligible only if a completed run read it, with no window left hidden.
    - stage 1: `n_cadences_used > 0`, the verdict status OK, and every holdout round with a status;
    - part B: the sector is in `light_curve_sectors`, the status is OK, the outcome is recorded, and the record has no hidden or holdout field;
    - Drive-only products: unresolved, so they fail closed.
  - Drive products count only from data manifests that are listed in the inventory.
  - Every eligible product is frozen with its provenance and the tie-breaker.
  - The record also carries the dated ExoFOP source, the stage-1 manifest and verdict hashes, and a flag for masks that cover every phase.
- **`tools\s3_screen.py`:**
  - The run needs a committed approval record that names the exact manifest SHA-256.
  - The hashes of the tool, the adapter and `uv.lock` are checked before any access.
  - The part IDs are frozen, and a started part never runs again without an approval.
  - A durable per-star start marker is written before the logged access.
  - The records are atomic and hash-checked.
  - The FITS file is parsed from the same bytes that were hashed.
  - A star whose mask covers every phase is classified unusable, with no access.
- **The new manifest:** `manifests\s3-screening-manifest.json` (regenerated).
- **The counts:**
  - DEV-H: 100 eligible.
  - DEV-T: 292 eligible and 29 excluded.
  - Of the 40 DEV-H stars screened first, 29 have masks that cover every phase.
- **Finding 4, the Drive extractor's JSON path:** the consumer now enforces it, so the committed extraction is not run again.
- **Finding 7, the 29/40 masks:** this is declared, and the masks and caps are kept.

## Questions
1. Is each round-1 finding resolved? Check findings 1, 2, 3, 5 and 6, and the handling of 4 and 7.
2. Does the new code or the manifest introduce a deviation from the approved plan or from AO1 to AO5?
3. Anything that still blocks the pre-registration.

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, and the exact fix. Say for each whether it blocks. Short.
