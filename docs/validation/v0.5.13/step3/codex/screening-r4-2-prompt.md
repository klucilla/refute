# Codex review, round 2 of up to 3: the rebuilt screening manifest (#218, AT4)

Same rules: you are read-only; do not open any Drive path; read no light curve.

## What changed since your round 1
- **The tool:** commit `2aa7f3cbcf9a6b7e637a727053b2dc553fa09cf4` (`git show 2aa7f3cb`, read-only); `docs\validation\v0.5.13\tools\s3_screen.py`.
- **The tests:** `tests\test_v0513_s3_screen.py`. With the pools tests: 22 tests, 0 failures, 0 errors (JUnit).
- **The regenerated manifest:** `docs\validation\v0.5.13\manifests\s3-screening-manifest.json`, untracked, SHA-256 `12b26294c96928a5afeb707811a08c61dde07be2c04d8e17aa20cb9bf1179759`.

Your findings, and what was done:
1. **(blocking) Transfer failure.** `fetch()` catches HTTP, URL, timeout and OS errors. The star is recorded `unusable`, with its product and the reason; it consumes its position, and the walk goes on. Tested with an HTTPError and a timeout.
2. **(blocking) The pre-read check.** `pre_read_check()` runs before each read, from the pushed manifest (`s_max` is now in it) and the AO1 census files, loaded by `s3_pools.load_census()` with their recorded SHA-256 (fail closed if either is not usable). It checks:
   - that the TIC is not a protected identifier;
   - that the product's file name names this TIC (aliases) and its sector;
   - the sector against `s_max`;
   - the product's SHA-256 and its membership in the eligible products;
   - the frozen evidence that the product was read and released (`revealed`).

   A failure is logged and recorded as `refused` with `access: false`; it consumes the position. A reused record is checked against the recomputed check: `record_matches(..., refusal)`.
3. **The KOI/KIC pairs** are checked against `census-rows.json`'s certified FPs (fail closed).
4. **`mask_key()`** compares the TOI and the exact values.

## Questions
1. Is each finding resolved?
2. Did the changes introduce any error?
3. Is anything still blocking a manifest ready for the maintainer (before its order-proof push, which is not done now)?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
