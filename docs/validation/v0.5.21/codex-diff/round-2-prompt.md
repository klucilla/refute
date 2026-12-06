# Codex review, v0.5.21 round 2 of 6: your round-1 findings, applied

Same conversation, a new working directory: a fresh clone of `main` at
`2c837a01fc67603b5cd7211db15ba6e1a8751c0f` with the new patch applied (`git diff`, `git status`;
the same three new files are untracked). The patch is `.cache/v0521dx/src-diff-r2.patch` in the
main checkout, SHA-256 `0cb40efc204f487f1ae7aa7bf37a55bca5b74fe173a7e4b485afc48487f84aa4`,
120184 bytes, built with `git diff --cached --full-index --binary HEAD -- src tests` on a
temporary index (the function `src_patch` of `docs/validation/v0.5.21/tools/run.py` in the main
checkout, not in this clone; the one logged demo run will record this same SHA-256). Review only;
do not write files. Answer in English.

## What changed, finding by finding

1. **Curtain.** `run_scenario` now records each hidden-year round from `analysis.holdout.rounds`
   (`refute.demo.holdout_rounds`): status, `read_hidden` (the access log is not empty), the access
   log's entries counted by kind, `n_predicted_transits`, `n_windows_with_data`; no message. Scene
   5 opens a curtain only over a year whose round read it (`rect.curtain.read`); a round that
   stopped before reading leaves a closed curtain with a dashed edge (`rect.curtain.shut`). The
   texts (`text.py`, `curtain_*`, `round_read`, `round_unread`, both languages) now say the test
   runs its own search on the other years (not the card of scene 3), and that a round that got
   that far detrended the hidden year once and measured the predicted dip windows, their bands and
   control windows. Static state (no script, reduced motion, paused): a read year is shown open.
2. **Scene 4.** Each test row carries `ran` (False for the tests the gauntlet lists as not run when
   there is no candidate; `snr` and `holdout_by_year` always run); a shield says "not run: there
   was no candidate to attack". Glosses: PASS "held: its check found nothing against the guess",
   FAIL "broke: its check found something against the guess", INCONCLUSIVE "could not decide".
   The odd/even caption follows `odd_even`'s shown status only (`fold_text`): PASS agreement
   within the limit; FAIL a difference beyond the limit, with two stars as one possible cause,
   "not something the test establishes"; otherwise no decision. The two-star drawing only on FAIL.
   "The ten tests ran" is gone.
3. **Injected values.** `refute.demo.INJECTED_VALUES` (structured) goes into run.json as
   `injected_values`; both languages format it with `text.INJECTED_TEXT[lang][kind]`; the English
   templates reproduce `INJECTED` exactly (tested), so `report.md` is unchanged. A test also ties
   the planet and blend values to `synthetic.PLANET`, `BLEND_NEIGHBOR`, `BLEND_SCENE`.
4. **Matplotlib settings.** `figure_svg` runs under `matplotlib.style.context("default")` plus
   `FIGURE_RC` (`font.family` DejaVu Sans, bundled; `svg.fonttype` none; `svg.id` None;
   `path.simplify` False) and the per-figure `svg.hashsalt`. `clean_svg` prefixes every element id
   and every local reference (`url(#..)`, `href="#.."`) with the figure's salt, so the ten figures
   of a page share no id (tested). The test fixture's second demo run happens inside a
   `matplotlib.rc_context` with other `svg.id`, salt, font size and family, `path.simplify`, line
   width and face colour, and its pages and run.json are byte-identical to the first run's.
5. **Controls.** `[hidden]{display:none!important}` and `.controls:not([hidden]){display:flex}`;
   the script wires everything in a `try`, then adds the `js` class and unhides the controls; on
   an error it removes `js` and keeps them hidden. Pause sets the class `still`
   (`.still *{animation:none!important}`: motion stops and every element shows its final state;
   pausing an animation mid-way would leave elements whose delay had not started invisible).
   Transitions follow the scene table's `next` map; on the last scene the timer ends the playing
   state (button shows Continue; Continue there restarts from scene 1), Next is disabled. A change
   of `prefers-reduced-motion` to reduce stops playing (`addEventListener('change')`, with
   `addListener` as fallback). Checked by hand in a browser on pages rendered from a fake record:
   Pause/Continue, Next to scene 6 (Next disabled), Continue at the end, Restart, the scenario
   radios.
6. **Tests** (`tests/test_demo_pages.py`, now 31): file writes counted during the first run
   (`run.json` and each page written once); the written pages equal what the record alone renders;
   a record with distinctive values changed on purpose (injected depth and period, found period and
   count, dip positions, curve fluxes, folded fluxes and hours, `odd_even` status, one round
   unread) renders pages where every value and coordinate follows, in both languages; dips in the
   animation at their mapped x; folded polylines at their mapped coordinates; in the report's SVG,
   per sector one path with every binned point on one linear x scale, each dip line on that scale,
   one marker per folded point; the resource check is case-insensitive and catches `srcset`,
   `poster`, `action`, `<source>`, `<base>`, `image-set(`, protocol-relative URLs. Still no test
   executes the script: no JavaScript engine is a project dependency. Node.js happens to exist on
   this machine and on GitHub's runners, but adding a node-driven test is a dependency decision
   left to the maintainer; the stop report will say so.

Non-blocking: sectors are drawn as separate lines in both renderers (no line across a gap); the
pt-BR list adds "comprovad", "planeta novo", "encontramos um planeta"; the final list is
`("descob", "confirm", "comprovad", "novo planeta", "planeta novo", "planeta encontrado",
"encontramos um planeta", "é verdade")`, case-insensitive substrings.

Local results (JUnit, Windows, Python 3.13.16): `tests/test_demo_pages.py` 31/31,
`tests/test_demo.py` 20/20 (unchanged except the allowlist line). The CLI wall time in
`test_the_command_through_the_cli_and_its_wall_time`: 23.0 s (module), 23.3 s (console). CI on
ubuntu has not run this patch yet (the `src/` commit waits for the maintainer's approval).

## What to check

Whether each round-1 blocking finding is resolved, and whether the fixes introduced a new problem
of the same kinds (a scene showing a step that did not happen, a value not from run.json, a source
of non-determinism, a page loading anything, a word on the lists, a gap in what the tests prove).

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then, per round-1 finding, one line:
resolved or not, and why. Then any new blocking findings (file, line, failure, fix) and
non-blocking ones. Keep it short.
