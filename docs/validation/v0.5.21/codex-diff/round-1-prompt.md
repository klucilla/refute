# Codex review, v0.5.21 round 1 of 6: the `src/` and tests diff of `refute demo`'s pages

You are the second agent of the Refute project (read-only, sandbox read-only). Answer in English.
Review only; do not write files.

## Where things are

The working directory is a clean clone of `main` at `2c837a01fc67603b5cd7211db15ba6e1a8751c0f`
(v0.5.21 opened) with one uncommitted patch applied: `.cache/v0521dx/src-diff-r1.patch` in the
main checkout, SHA-256 `14eaf08ecbb7d8f04f58be6d19006b3e04a17c638c853ffb2b60150b8d934108`. See it
with `git diff` and `git status` (three new files are untracked: `src/refute/demo/pages.py`,
`src/refute/demo/text.py`, `tests/test_demo_pages.py`). Changed: `src/refute/demo/__init__.py`,
`tests/test_demo.py` (one line: the output allowlist).

Read first:
- `docs/plans/v0.5.21-charter.md` (approved; sections 2, 4, 5, 7, 8, 9 matter here);
- `docs/validation/v0.5.21/open-v0521-body.md` (the approval, OPEN-V0521: item 2 replaces the
  charter's scene list with six scenes; item 4 adds Brazilian Portuguese pages; both bind);
- `CLAUDE.md` (the non-negotiable rules: no invented facts, zero coverage is INCONCLUSIVE, the
  verdict vocabulary, no "confirmed"/"discovery");
- `ROADMAP.md`, "Current phase".

## What the diff does

`refute demo` (v0.5.15) still runs the five synthetic scenarios with `fast_plan_dict()` and writes
`report.md` and the PNG figures as before. New:
- each worker also returns plot inputs (`plot_inputs` in `__init__.py`): the detrended curve binned
  to one hour with `refute.packs.tess.plots._binned`, sectors laid side by side with 3-day gaps (as
  `plot_full` does), the found candidate's dip centres on that axis, and the attacked candidate's
  even/odd dips folded within three durations and binned (as `plot_odd_even` does); the holdout
  test's per-year `rounds` metric is copied into its test row;
- `run_demo` writes `run.json` once (`run_record`, NaN/inf to null, no time and no path), reads it
  back and renders four pages from it alone (`pages.write_pages`), inside the block that keeps
  matplotlib's folders under `--out`;
- `report.html` / `report.pt-BR.html`: the v0.5.15 report's content (same `<h2>` and four-cell row
  structure the existing tests parse), plus labels per section and one inline figure per scenario,
  matplotlib's SVG output (charter 2 (i)) drawn from run.json, cleaned of XML header, DOCTYPE,
  metadata and namespace declarations, `svg.hashsalt` fixed per figure, `svg.fonttype: none`;
- `animation.html` / `animation.pt-BR.html`: six `<section class="scene">` elements in OPEN-V0521's
  order (star, dims, guess, tests, curtain, seal), each holding one block per scenario, plus an
  event log; hand-written inline SVG whose coordinates are run.json values mapped linearly; a short
  script that only toggles classes following an embedded JSON scene table; without the script every
  scene and scenario shows one below the other; `prefers-reduced-motion` stops all animation and
  the autoplay. Scene 3 says the demo makes no lock and computes no hash. Scene 5 shows
  `holdout_by_year`'s real status (zero coverage shown INCONCLUSIVE), coverage and per-year rounds.
- word lists: `FORBIDDEN_WORDS_PAGES` = the existing list + "new planet";
  `FORBIDDEN_WORDS_PT_BR` = ("descob", "confirm", "novo planeta", "planeta encontrado", "é verdade")
  as case-insensitive substrings, proposed as the final pt-BR list (OPEN-V0521, item 4).

Local results (JUnit, Windows, Python 3.13.16): `tests/test_demo_pages.py` 26/26 passed,
`tests/test_demo.py` 20/20 passed. The CLI wall time reported by
`test_the_command_through_the_cli_and_its_wall_time` was 28.1 s (module) and 23.5 s (console)
locally; v0.5.15 recorded 20.3 s locally and 18.2 s on CI's ubuntu job. Rendering the pages costs
about 1 s for matplotlib's import in the main process plus about 1.1 s for the ten figures.

## What to check

1. **No science changes** (charter 2, "No new science code"): does anything in the diff alter the
   search, the tests, thresholds, coverage, classification, generators, the plan or
   `expected.json`, or the values `report.md` already showed?
2. **run.json**: written once; are the pages rendered from it alone; can anything run-specific
   (a path, the user name, time, worker count) or a test's own message reach it or the pages?
3. **Self-contained** (criteria 1 and 2): can any page load anything (src, href, @import, url(),
   fonts)? Is the SVG cleanup robust for matplotlib 3.11 output?
4. **Byte identity** (criterion 2): any source of non-determinism (dict order, float formatting,
   worker count, matplotlib ids, font fallback at layout time)?
5. **Faithfulness** (OPEN-V0521, item 2): does any scene show a step that did not happen, or any
   text (including `text.py`'s `QUESTIONS` describing each test) say something false about what the
   code does or what this run did? Zero coverage shown INCONCLUSIVE everywhere?
6. **Words**: is the pt-BR list adequate and safe as the final list? Any forbidden word reachable?
7. **Tests**: do the new tests really check criteria 1 and 2 for all four pages (no external
   resource, labels on every scene and section, every value equal to run.json, six scenes in order,
   the transitions through the scene table, the script-free fallback, two runs byte-identical)?
   Is criterion 3 preserved (the existing demo tests unchanged except the allowlist; under 30 s on
   CI)? Gaps that matter?
8. **Accessibility**: focus, reduced motion, the no-script state.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then numbered **blocking** findings,
each with file and line, the failure scenario and a concrete fix; then numbered non-blocking
findings. Keep it short. Polishing of looks is out of scope at this stop (the charter's own stop
(a) is "before any polishing").
