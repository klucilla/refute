# Codex review, v0.5.19 corrected blind package, lock round 12 (budget round 17 of 20, the last AMENDPREP-V0519 item 4 allows) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`9a5979c5d0cb9409231e19c3f60a2abf322c3f5f`. Review `git diff 0a7eae50 9a5979c5`: it applies your
round-11 findings. This is the last round the maintainer allows before the adviser's blind review;
a finding you report here is not fixed and re-checked by you; it goes to the maintainer at the stop.

What was done with your round-11 answer:

- Blocking 1: `sector_eligibility` keeps every qualifying zero in order and takes the latest one
  pushed before the public request (your exact code).
- Blocking 2: after the first public count, a later round with a zero observation leaves the sector
  unresolved (your exact code).
- Blocking 3: a missing or unchecked pre-lock zero returns `unresolved`; the draft says "Listed in
  the locked index: **not eligible**. No checked pre-lock zero: **unresolved**."
- Blocking 4: `read_body` (new) reads a CAOM body in `CHUNK`-sized `read1` calls and, on a failed
  read, raises `BodyReadError` carrying every byte received (the failure's own partial bytes
  included); `caom_post` and the HTTP-error path of `caom_query` use it. `tap_get` keeps
  `response_bytes` (at most `bound` + 1 bytes), an HTTP error's body and a failed read's partial
  bytes included (the former `error_body` is replaced); `capture` hashes `response_bytes` when the
  getter supplies it and stores them as `response_base64` on every attempt.
- Blocking 5: the `int` conversion in `tap_release_of` is inside a `try`; the Content-Length check
  is your exact text.
- Blocking 6: the draft is regenerated after the package sync and cites the charter amendment's
  current SHA-256 (`amendment_package.py check --head` passes on `9a5979c5`).
- Non-blocking: all four applied with your exact text (limits 3 and 4 synced into the reviewer copy;
  the charter amendment's item 1 and §3; the reviewer copy's DRN 145 sentence; the draft's §10).
- Tests: `tests/test_v0519_runner.py` 164 passed (JUnit), with new cases for each finding.

## Questions

- **Q1.** Are your round-11 findings 1 to 6 applied correctly and completely, with no new defect in
  `runner19.py`, the draft or the tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Is the package still blind and complete, and are both amendments coherent with the
  charter, pool rule revision 3 and AMENDPREP-V0519 after these edits? `Q2: YES` or `Q2: NO`.
- **Q3.** Anything else that could make the blind review or a later adoption unsound.

Blocking criterion as in rounds 10 and 11.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (both texts, the package and
the code as ready to hand to the adviser for the blind review). Then `Q1:` to `Q3:` with reasons; an
exhaustive list of numbered blocking findings with harm, file and lines and the exact old and new
text; then non-blocking findings with exact text.
