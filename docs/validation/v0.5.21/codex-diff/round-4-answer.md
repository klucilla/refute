VERDICT: FIX_REQUIRED

## Round 3 findings

1. **Holdout captions: resolved.** Both languages distinguish prediction from permission to read and describe the transit windows, baseline bands, and control windows.
2. **`null` versus `0`: resolved.** I checked both languages in memory. Both cases display `INCONCLUSIVE` with the correct coverage wording.

## New blocking finding

1. **Keep the inherited test unchanged apart from the allowlist.** Criterion 3 requires the existing demo tests to remain unchanged and pass. The new `None` assertion extends a v0.5.15 test beyond the allowlist exception. Move the assertion to `tests/test_demo_pages.py` and restore the original test body. [test_demo.py:238](/C:/Projetos/refute/.cache/v0521dx/codex-co4/tests/test_demo.py:238), [charter:93](/C:/Projetos/refute/.cache/v0521dx/codex-co4/docs/plans/v0.5.21-charter.md:93)

## Non-blocking

1. **The `report.md` wording change is acceptable.** In the no-candidate case I checked, only the coverage explanation changed. The displayed status, recorded result, and class stayed the same. `expected.json` is byte-identical to the base.
2. The patch hash and all five file hashes match. Saved Windows JUnit shows **32/32** and **20/20** passing. I found no new external loads, forbidden wording, or sources of byte variation. Ubuntu timing remains pending.

