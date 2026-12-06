VERDICT: FIX_REQUIRED

## Round 1 findings

1. **Curtain: partly resolved.** The drawing follows recorded reads and the copy explains the separate search. The captions still overstate what some rounds did.
2. **Scene 4: partly resolved.** Skipped tests and the odd/even outcome caption are fixed. The shield question and zero-coverage gloss still make inaccurate claims.
3. **Injected values: resolved.** Both languages format the structured values from `run.json`.
4. **Matplotlib: resolved.** The scoped defaults isolate the tested caller settings, and the SVG IDs and fragment references are prefixed.
5. **Controls: resolved.** The exact script passed in-memory checks with both locale tables. The fallback CSS keeps inactive controls hidden.
6. **Tests: partly resolved.** Write counts, resource checks, and animation geometry improved. Report geometry assertions still accept incorrect plots, and the repository suite checks the transition table without executing the controller.

## Blocking findings

1. **Make the holdout captions conditional.** A round can stop before predicting any windows, yet the story says the test finds the dips, predicts them, and opens the curtain. The aggregate PASS caption also implies success in every read year, although a PASS can coexist with a read but INCONCLUSIVE round. Describe prediction and measurement as conditional, and say PASS means at least one year met the threshold and no round failed. Apply both fixes in both languages. [text.py:160](/C:/Projetos/refute/.cache/v0521dx/codex-co2/src/refute/demo/text.py:160), [holdout.py:1933](/C:/Projetos/refute/.cache/v0521dx/codex-co2/src/refute/packs/tess/holdout.py:1933)

2. **Correct two Scene 4 claims.** The odd/even shield still says the depths must be equal, contradicting the corrected caption about agreement within tolerance. The zero-coverage gloss says there was no data to examine, although holdout coverage counts only conclusive rounds and can be zero after reads. Ask whether the depths differ beyond the test’s limit, and describe zero coverage as zero *recorded* coverage. [text.py:481](/C:/Projetos/refute/.cache/v0521dx/codex-co2/src/refute/demo/text.py:481), [pages.py:645](/C:/Projetos/refute/.cache/v0521dx/codex-co2/src/refute/demo/pages.py:645), [holdout.py:1946](/C:/Projetos/refute/.cache/v0521dx/codex-co2/src/refute/packs/tess/holdout.py:1946)

3. **Verify the report’s plotted coordinates.** A regression could flatten the top curve or move every folded marker while preserving the counts and passing `_check_figure`. Check both coordinates against independently derived axis transforms, and mutate individual flux samples so autoscaling cannot absorb the change. [tests/test_demo_pages.py:359](/C:/Projetos/refute/.cache/v0521dx/codex-co2/tests/test_demo_pages.py:359), [tests/test_demo_pages.py:528](/C:/Projetos/refute/.cache/v0521dx/codex-co2/tests/test_demo_pages.py:528)

## Non-blocking findings

1. The controller checks used a DOM stub and the saved fixture tables. Record browser transition, keyboard, and script-disabled checks on the real generated pages at the stop. This requires no new project dependency.
2. The patch hash and all five blobs match. The saved Windows JUnit results show **31/31** and **20/20** passing, with the reported **23.0 s** and **23.3 s** CLI timings. Science behavior and Markdown values are preserved. I found no external load or forbidden wording in the reviewed output paths. Ubuntu timing remains unverified.

