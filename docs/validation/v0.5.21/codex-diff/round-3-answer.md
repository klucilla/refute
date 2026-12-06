VERDICT: FIX_REQUIRED

## Round 2 findings

1. **Holdout captions: partly resolved.** The aggregate PASS and FAIL wording matches the code. The story still implies that making a prediction opens the curtain.
2. **Scene 4: partly resolved.** The odd/even question now describes the tolerance correctly. The new coverage gloss still conflates an explicit zero with undeclared coverage.
3. **Report coordinates: resolved.** The assertions derive the mapping from the SVG axes and recorded ranges. I verified that both language reports reject a moved curve point and a moved folded marker.

## Blocking findings

1. **Distinguish prediction from permission to read.** A round can predict windows and then stop because the timing uncertainty is too large. Both stories say the curtain opens after prediction and that only those places are measured, although a round that proceeds also reads baseline bands and control windows. State that the curtain opens only if the pre-read checks pass, and describe the permitted reads consistently in both languages. [text.py:160](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/demo/text.py:160), [text.py:368](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/demo/text.py:368), [holdout.py:1075](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/packs/tess/holdout.py:1075)

2. **Preserve the distinction between `null` and `0`.** When no candidate is found, `snr` records `FAIL` with no declared coverage. I reproduced a shield that says both “its recorded coverage is zero” and “none declared.” Keep the displayed status `INCONCLUSIVE`, use “no coverage declared” for `null`, and reserve “zero coverage” for `0`. Check both cases in both languages. [pages.py:77](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/demo/pages.py:77), [pages.py:647](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/demo/pages.py:647), [gauntlet.py:39](/C:/Projetos/refute/.cache/v0521dx/codex-co3/src/refute/packs/tess/gauntlet.py:39)

## Non-blocking

1. The patch hash and all five file hashes match. The latest saved Windows JUnit results show **32/32** and **20/20** passing. I found no new resource loads, forbidden words, or sources of byte variation. The browser checks on the logged run and Ubuntu timing remain pending.

