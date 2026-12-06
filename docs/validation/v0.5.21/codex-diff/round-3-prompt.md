# Codex review, v0.5.21 round 3 of 6: your round-2 findings, applied

Same conversation, a new working directory: a fresh clone of `main` at
`2c837a01fc67603b5cd7211db15ba6e1a8751c0f` with the new patch applied (`git diff`, `git status`;
the same three new files are untracked). The patch is `.cache/v0521dx/src-diff-r3.patch` in the
main checkout, SHA-256 `958c0ebde41e19ac41ad98218602ab95eac02cf050bf8098dc68efde788f91cf`,
123959 bytes, built the same way as round 2's. Review only; do not write files. Answer in English.

## What changed, finding by finding (round 2's three blocking findings)

1. **Holdout captions conditional** (`src/refute/demo/text.py`, both languages). `curtain_story`:
   the test "tries to find the dips again by itself; if it can, it predicts where they should fall
   in the hidden year. Only then does the curtain open". `curtain_real`: "...and, if that search
   allowed it, predicted where the dips should fall... a round may stop earlier, without reading
   it." `curtain_pass`: "PASS: in at least one hidden year a strong enough dip appeared where the
   other years predicted, and no hidden year failed (other years may have given no answer)."
   `curtain_fail`: "FAIL: in at least one hidden year that was read, no strong enough dip appeared
   where the other years predicted." Portuguese equivalents.
2. **Scene 4 claims.** The odd/even shield question: "Two stars eclipsing in turn? The odd and even
   dips must not differ in depth by more than the test's limit." The zero-coverage gloss: "could
   not decide: its recorded coverage is zero" ("não deu para decidir: a cobertura registrada é
   zero").
3. **Report plot coordinates** (`tests/test_demo_pages.py`). `_check_figure` now derives each
   axis' map independently of the plotted marks: the axes' rectangle from the SVG (`_axes_box`, the
   axes' background path) and the data range of run.json with matplotlib's built-in default margins
   0.05 (`_transform`; the figure is drawn under `style.context("default")`, so the caller's
   margins cannot change it). Both coordinates of every binned curve point (per sector), the x of
   each dip line, both coordinates of every folded marker (y range including the box level) and
   the y of the box line are checked to 0.01 SVG units. A new test,
   `test_the_figure_check_sees_one_moved_sample`, moves one curve flux sample, then one folded
   (even) flux sample, by a fifth of the range towards the middle (so the limits do not change),
   and requires `_check_figure` to fail on the real page for each. `_changed` (the record changed
   on purpose, rendered in both languages) also moves one curve sample and one folded sample this
   way besides its global changes.

Round 2's non-blocking finding 1 (browser transitions, keyboard, script disabled on the real
pages) will be done on the pages of the one logged run and recorded in the stop report.

Local results (JUnit, Windows, Python 3.13.16): `tests/test_demo_pages.py` 32/32,
`tests/test_demo.py` 20/20.

## What to check

Whether each round-2 blocking finding is resolved, and whether the fixes introduced a new problem
of the same kinds (a scene showing a step that did not happen, a value not from run.json, a source
of non-determinism, a page loading anything, a word on the lists, a gap in what the tests prove).

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then, per round-2 blocking finding,
one line: resolved or not, and why. Then any new blocking findings (file, line, failure, fix) and
non-blocking ones. Keep it short.
