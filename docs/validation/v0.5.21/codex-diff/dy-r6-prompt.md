# Codex review, v0.5.21 round 6 of 6: the public text draft (not committed)

Same conversation, a new working directory: a fresh clone of `main` at
`64cee073c881099ea458c89581a8ede56a80c5d7`, which holds the committed pages code
(`3eb997a3c047841bb1271a897fe63237edae173f`, your round-5 finding fixed there). Two untracked items
were copied into it for you to read: `public-text-draft.md` (the draft, identical to
`.cache/v0521/public-text-draft.md` in the main checkout) and `prototype-b/` (the four pages
rendered from run 2's `run.json` with the committed code; `prototype-b/run-2-pages/` are the pages
run 2 itself wrote). Review only; do not write files. Answer in English.

## What it is

A draft section for the root `README.md` (block DY, step 5; public text, so it is committed only
after the maintainer's approval): how to run the demo and where the four new pages are, in
English and in Portuguese, with the labels (synthetic, `exploratory`, `method_status:
not_validated`, not a verdict on any real star, `fast_plan_dict()` not a v0.5-line battery). Its
reader is the charter's criterion 4 "outside person": someone who knows neither astronomy nor
Python and must follow it alone. Proposed place: a new section after "Quick start", which keeps its
text.

## What to check

1. Every statement against the code and the pages: commands, the folder and file names, the
   controls' and scenes' names, what each scene says happens (scene 3's proposer and vault, scene
   4's shields and INCONCLUSIVE, scene 5's curtain: prediction is not permission to read, scene
   6's classes and words), "nothing is sent anywhere", "about 20 seconds", "about 100 packages",
   what the technical details hold, and that PyPI 0.5.20 lacks the pages.
2. The labels: all present, none softened; no forbidden word (`confirmed`, `discovery`, `planet
   found`, `new planet` and the like), no claim that a result is a verdict on a real star.
3. Whether a lay reader can follow it alone (install, download, terminal, folder, opening a page),
   on Windows and on macOS/Linux; anything missing or wrong for them.
4. External facts: the uv install lines and their page are the README's as it stands (read
   2026-11-03); the ZIP link was checked on 2026-12-06 (GitHub answers 302 to codeload). Flag any
   new external fact without a source.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (line, what is
wrong, the fix), then non-blocking ones. Keep it short.
