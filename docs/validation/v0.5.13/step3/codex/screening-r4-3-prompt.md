# Codex review, round 3 of 3 (the last): the rebuilt screening manifest (#218, AT4)

Same rules: you are read-only; do not open any Drive path; read no light curve.

## What changed since your round 2
- **The tool:** commit `19ad0fc78bbfcdacb97b623a0d6bfd99d7bac475` (`git show 19ad0fc7`, read-only).
- **The tests:** with the pools tests, 24 tests, 0 failures, 0 errors (JUnit).
- **The regenerated manifest:** untracked, SHA-256 `ee627c558590bbf159c1148417a7eba1c4b2a8fe8d106719c1ff90d33c7bb949`.

Your findings, and what was done:
1. **(blocking) Truncated read.**
   - `fetch()` catches `http.client.IncompleteRead`, counting its partial bytes, and every `http.client.HTTPException`.
   - It returns `(bytes, reason, inbound)`, and the caller adds the inbound bytes to `transfer.json`.
   - Tested, with a test that the walk goes on after an unusable entry.
2. **(blocking) Evidence.** `pre_read_check()` requires evidence with `revealed is True` and `sha256` equal to the product's. Tested with a different and with a missing SHA-256.
3. **(blocking) The census.** `load_protected(man)` reads the two files from the paths in the manifest's `census`, requires their SHA-256 to equal the manifest's (and `used: true`), and parses the same bytes. Any problem refuses the part before its marker is written. Tested.
4. **`mask_key()`** includes `duration_days`.

## Questions
1. Is each finding resolved?
2. Did the changes introduce any error?
3. Is the manifest ready for the maintainer? (Its order-proof push and the run are NOT done now.)

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then numbered findings, each with file and line, the exact fix, and whether it blocks.
- Short.
