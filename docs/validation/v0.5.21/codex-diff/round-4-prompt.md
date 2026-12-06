# Codex review, v0.5.21 round 4 of 6: your round-3 findings, applied

Same conversation, a new working directory: a fresh clone of `main` at
`2c837a01fc67603b5cd7211db15ba6e1a8751c0f` with the new patch applied (`git diff`, `git status`).
The patch is `.cache/v0521dx/src-diff-r4.patch` in the main checkout, SHA-256
`d22b046eab543843f896df4bebcbe468afa8263cd47bbd4f652e7a9a20221165`, 127403 bytes, built the same
way as before. Review only; do not write files. Answer in English.

## What changed, finding by finding (round 3's two blocking findings)

1. **Prediction is not permission to read** (`src/refute/demo/text.py`, both languages).
   `curtain_story`: "...if it can, it predicts where they should fall in the hidden year. The
   curtain opens only if the checks made before reading pass; then the predicted places, the bands
   around them and some control places are measured." `curtain_real`: "...if that search allowed
   it, predicted where the dips should fall in the hidden year. Before reading, the round checks
   the prediction (for example, that the timing is precise enough); only a round whose checks
   passed read the hidden year: it removed the slow trend of that year once, then measured the
   predicted dip windows, the bands around them and control windows. A round may stop at any
   earlier step, without reading it." Portuguese equivalents.
2. **`null` is not `0`.** `refute.demo.shown_status` (also used by `report.md`) now says
   `INCONCLUSIVE (no coverage declared; recorded <status>)` for `coverage is None` and keeps
   `INCONCLUSIVE (zero coverage; recorded <status>)` for `0`; the shown status stays
   `INCONCLUSIVE` in both. **This changes `report.md`'s wording** (a v0.5.15 string) wherever a
   test recorded a non-INCONCLUSIVE status with no declared coverage (for example `snr` FAIL when
   no candidate is found); classes, `expected.json` and every value are unchanged. The pages:
   `pages.shown` uses the new key `no_cov` / `zero_cov` in Portuguese; the shield gloss is
   `undecided_none` ("could not decide: it declared no coverage" / "não deu para decidir: o teste
   não declarou cobertura") for `None` and `undecided_zero` for `0`. Tests:
   `tests/test_demo.py::test_zero_coverage_is_shown_inconclusive_whatever_was_recorded` adds the
   `None` case; in `tests/test_demo_pages.py` the canned run's `snr` (coverage `0`, recorded PASS)
   and `holdout_by_year` (coverage `None`, recorded PASS) shields are each checked, in both
   languages, for their own status text and gloss and for the absence of the other's (and of
   "none declared" on the zero one, of "zero" on the null one); the report check helper `_status`
   follows the same distinction for every test of the real run.

Local results (JUnit, Windows, Python 3.13.16): `tests/test_demo_pages.py` 32/32,
`tests/test_demo.py` 20/20.

## What to check

Whether each round-3 blocking finding is resolved, and whether the fixes introduced a new problem
of the same kinds (a scene showing a step that did not happen, a value not from run.json, a source
of non-determinism, a page loading anything, a word on the lists, a gap in what the tests prove),
and whether the `report.md` wording change is acceptable under the charter (criterion 3: the
v0.5.15 demo keeps passing, `expected.json` equal).

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then, per round-3 blocking finding,
one line: resolved or not, and why. Then any new blocking findings (file, line, failure, fix) and
non-blocking ones. Keep it short.
