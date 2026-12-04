# Codex review, v0.5.19 block DL, lock round 13 (budget round 18 of 20; APPLY-V0519 allows rounds 18 to 20) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`975ed56b78afc568e5c507e8c8f4aba41ce995fb`. Review `git diff 9a5979c5 975ed56b`.

Since your round 12, the adviser's blind review ran on the package exported from `9a5979c5`. Its
answer is stored unchanged in `docs/plans/v0.5.19-amendment-review/answer.md` (record:
`RECORD.md` in the same folder). The maintainer decided APPLY-V0519 (#218 comment 7410725904,
stored in `docs/validation/v0.5.19/lock/sources/apply-v0519.json`; read its body, items 1 to 6).
In short: item 2, apply B1, N1, N2, N4, N5, N7, N8 and N9 verbatim to pool rule amendment 1 and
its reviewer copy and recompute charter amendment 1's two SHA-256 citations; item 3, N3 accepted as
written; item 4, add the N6 sentence to the change block (checked by you, no second blind review);
item 5, fix your round-12 runner findings 1 (`read_body` / `read1` truncation) and 2 (the TAP error
body read).

What was done:

- `docs/validation/v0.5.19/lock/tools/review_apply.py` (new) derives every old and new text from
  the stored answer (its SHA-256 checked against APPLY item 1) and the N6 sentence from the stored
  approval record, applies them to the three files at `9a5979c5`, and `check` compares the result
  with the working tree (`--head`: HEAD's blobs). It passes on `975ed56b`. N7's "AB line 6" change
  (the header phrase) is applied to both the authoritative amendment (its line 9 has the same
  phrase) and the reviewer copy, as APPLY item 2 names both files. The N6 sentence is inserted,
  first letter capitalized, after the supporting condition's last sentence, in both change blocks.
  `amendment_package.py sync` (a no-op), `manifest` (regenerated) and `check` pass.
- Known stale text, left unchanged so the diff stays exactly APPLY item 2 plus item 4:
  the authoritative amendment's §5 still says "the runner's revision 10 (schema
  `refute-v0519-runner-8`) implements §3"; the runner is now revision 11 (schema
  `refute-v0519-runner-9`).
- `runner19.py` revision 11: `read_body` records `resp.length` before the first read and raises
  `BodyReadError` (with the bytes received) when the bytes differ from it (finding 1);
  `tap_get` reads both the answer and an HTTP error's body through one bounded, deadline-checked
  chunk loop (`read_into`), so chunks received before a failure are kept (finding 2). N6 for counts:
  `count_query` repeats `caom_query` only while `count_of_query` is None, at most `COUNT_ATTEMPTS`
  (= `CAPTURE_ATTEMPTS` = 6) attempts, `COUNT_WAIT_S` = 60 s apart, none started at or after the
  release cutoff; the last attempt is returned with `earlier_attempts`; `retries_ok` checks that
  record (fewer than 6 earlier, none verified, ordered), and `checked_counts` gives a verified count
  whose retry record does not check no usable times (still seen, times nothing). `step_count` uses
  `count_query`. The supporting condition's `capture` already repeated only attempts without a whole
  answer and returned at the first one; unchanged.
- Lock draft revision 11 (`build_protocol.py`, `protocol-draft.md`): section 1f quotes APPLY-V0519,
  the count-query row and section 4 state the retry, section 10 item 2 records the fixes.
- Tests: `tests/test_v0519_runner.py` 169 passed (JUnit), with new cases for both findings (a real
  `http.client.HTTPResponse` whose declared length exceeds a valid count body; an HTTP error body
  that yields one chunk, then times out without `.partial`) and for the retry.

## Questions

- **Q1.** Did only APPLY items 2 and 4 enter the texts: are the three files exactly the base at
  `9a5979c5` plus B1, N1, N2, N4, N5, N7, N8, N9 (the review's exact old and new texts), the N6
  sentence and the two recomputed SHA-256 citations, and is the N6 placement right? Does
  `review_apply.py` really prove that (it derives, not types, every text)? `Q1: YES` or `Q1: NO`.
- **Q2.** Are your round-12 findings 1 and 2 fixed correctly and completely, and does the N6 retry
  in `count_query` / `retries_ok` / `checked_counts` implement the sentence ("may be repeated within
  the capture window and retry limit fixed in the lock; any complete, verified answer is final and
  never repeated") with no new defect in `runner19.py`, the draft or the tests? Is "before the
  release cutoff" the right window for count retries? `Q2: YES` or `Q2: NO`.
- **Q3.** Anything else that would make the adoption of pool rule amendment 1 or the approval of
  charter amendment 1 at `975ed56b` unsound (including the stale §5 sentence above).

Blocking criterion as in rounds 10 to 12: blocking only what would make the adopted texts wrong
or the runner record or decide something the texts do not say.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the texts ready for the
maintainer's adoption and approval, the runner fixes right). Then `Q1:` to `Q3:` with reasons; an
exhaustive list of numbered blocking findings with harm, file and lines and the exact old and new
text; then non-blocking findings with exact text.
