# Codex review, v0.5.21 round 7 of 8: re-read of the public text draft (not committed)

Same conversation as round 6. A new working directory: a fresh clone of `main` at
`149c44c127f56b8bbd27f08138b983f6af436a79`, which holds the committed pages code
(`3eb997a3c047841bb1271a897fe63237edae173f`) and, under `docs/validation/v0.5.21/`, your round 6
(`codex-diff/dy-r6-prompt.md`, `dy-r6-answer.md`), the maintainer's STOPPT-V0521
(`stoppt-v0521-body.md`) and the CI demo times (`ci-demo-time-64cee073.txt`). One untracked file
was copied into it: `public-text-draft.md`, SHA-256
`946d7d2b87c65cd187ad42d944113cc4879ec77f6002b555631353f02c75efb5`. Review only; do not write
files. Answer in English.

## What it is

The draft section for the root `README.md` (STOPPT-V0521, item 3: it is committed exactly as it is
only if this round returns no blocking finding; with a blocking finding it is fixed and goes back
to the maintainer). Its reader is the charter's criterion 4 "outside person": someone who knows
neither astronomy nor Python and must follow it alone, on Windows or macOS/Linux. Proposed place:
a new section right after "Quick start", which keeps its text. The HTML comment at the top is not
part of the section (it is dropped when the section is inserted).

## Your 4 round-6 blocking findings and what was changed

1. ZIP path: step 2 now says the right folder is the one holding `uv.lock` (and that Windows'
   "Extract All" may nest it as `Downloads\refute-main\refute-main`); a new step 3 gives `cd` with
   the full path on Windows and on macOS/Linux and a check (`ls` lists `uv.lock`). The ZIP pinned
   to the tested commit for the outsider trial is named in the header comment (STOPPT-V0521,
   item 5 lets the maintainer use the README once committed, or that ZIP).
2. Online setup separated from offline execution: step 4 is `uv sync --frozen` (the only step
   that uses the internet); step 5 is `uv run --offline --no-sync refute demo`; "about 21 seconds
   on our Windows test computer (installation not included)" is run 2's 21.151 s wall (run-log
   seq 2).
3. The exact plan label ("the test suite's fast plan, not a v0.5-line battery"), and known
   injected signals distinguished from the classes written in advance in `expected.json`.
4. The report's description (every scenario's summary, each test's result and the plots); results
   read from `run.json`, drawings and scene numbers only presentation; PyPI 0.5.20 has
   `refute demo` with the older `report.html` that links PNG plots and lacks the self-contained
   report, the animations and the Portuguese pages (`git show v0.5.20:src/refute/demo/__init__.py`
   and `v0.5.20:src/refute/packs/tess/plots.py`).
   Your non-blocking points were also applied: the Portuguese control labels, the shields' "not
   run" state, and `--out refute-demo-2` for a repeat run.

## What to check

1. Whether each round-6 finding is fixed, and whether the changes introduced any new error.
2. Every statement against the code and the pages (commands, flags, folder and file names,
   controls, scenes, what Technical details hold, the timing, the PyPI difference).
3. The labels (synthetic, `exploratory`, `method_status: not_validated`, not a verdict on any real
   star, `fast_plan_dict()` not a v0.5-line battery); no forbidden word; no claim that a result is
   a verdict on a real star.
4. Whether a lay reader can follow it alone on Windows and on macOS/Linux.
5. External facts: each one sourced (the header comment lists them).

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (line, what is
wrong, the fix), then non-blocking ones. Mark as blocking only what would mislead or stop the
reader, or break a rule. Keep it short.
