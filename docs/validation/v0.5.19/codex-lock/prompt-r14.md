# Codex review, v0.5.19 block DL, lock round 14 (budget round 19 of 20) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`a128e5ade16b12e06ee6f5750a940a7a1caa3cb3`. Review `git diff 975ed56b a128e5ad`: it applies your
round-13 findings. The three amendment files are unchanged since `975ed56b` (your Q1: YES);
`review_apply.py check --head` and `amendment_package.py check --head` still pass.

What was done with your round-13 answer:

- Blocking 1: `caom_query` takes a keyword-only `cutoff`; one clock reading right before the POST
  is the recorded `requested_utc`, and at or after the cutoff nothing is sent and None is returned.
  `count_query` passes the cutoff on every attempt: a first attempt not sent returns None; a retry
  not sent ends the loop with the last attempted query and its earlier attempts. `step_count`
  drops None queries and refuses a round with none.
- Blocking 2: your exact code in `checked_counts` (an earlier verified positive is seen first,
  with unusable times).
- Blocking 3: `retries_ok` rejects an earlier attempt whose `request` or `url` differs from the
  locked ones, and returns your exact expression (every start before the cutoff and not after its
  end; each next start at least `COUNT_WAIT_S` after the previous end; `zip(..., strict=False)`
  for ruff B905). The draft states the same-request, cutoff and wait checks.
- Blocking 4: `step_eligibility` refuses, before any request, once the eligibility exists or was
  ever committed (`Run` has no `pushed`; `committed` is "ever committed", which a pushed step
  is). Restart: each sector's finished `release_capture` record, every attempt included, is written
  to `<run cache>/release-captures/<sector>.json` (via a temporary file and a rename) before the
  next sector, and reused instead of a new request when an unfinished eligibility step is
  restarted. A capture interrupted in the middle of its attempts keeps nothing, so a restart starts
  that sector's capture again.
- Non-blocking: the draft's §10 item 4 now begins with the literal limits label; the stale §5
  sentence of the amendment is left for the maintainer.
- Tests: `tests/test_v0519_runner.py` 173 passed (JUnit). Three earlier cases had a "first public"
  round requested and completed exactly at the cutoff; under your finding 3 such a query has no
  usable times, so they now request it one second before the cutoff and complete at it.

## Questions

- **Q1.** Are your round-13 findings 1 to 4 applied correctly and completely, with no new defect in
  `runner19.py`, the draft or the tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Is the remaining gap stated in blocking 4 (an interrupted capture restarts that sector's
  capture with a fresh attempt count) acceptable under the N6 sentence, or must each attempt be kept
  before the next one? `Q2: ACCEPTABLE` or `Q2: NOT_ACCEPTABLE`, with the exact change if not.
- **Q3.** Anything else that would make the adoption of pool rule amendment 1 or the approval of
  charter amendment 1, with this runner, unsound.

Blocking criterion as in round 13. This is the second of the three rounds APPLY-V0519 allows.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE`. Then `Q1:` to `Q3:` with
reasons; an exhaustive list of numbered blocking findings with harm, file and lines and the exact
old and new text; then non-blocking findings with exact text.
