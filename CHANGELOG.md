# Changelog

The engineering lane's changelog (CLAUDE.md, "Two lanes"; ROADMAP.md, below the closed-phases
table). Confirmatory work is recorded in ROADMAP.md, by phase.

## 0.5.20 (released on PyPI 2026-12-06; tag `v0.5.20` on `5b3eddf4`)

An engineering release outside a phase (STRATEGY-2026-12-05, item 2, #218 comment 7442130282); the
release notes are [docs/releases/v0.5.20.md](docs/releases/v0.5.20.md).

- Bytecode outside `--out` (the v0.5.15 gate's finding, #59): for the documented demo invocations
  (`refute demo`, `python -m refute.cli demo`), bytecode writing is turned off before the CLI and
  its dependencies are imported, and spawned workers inherit the setting. The console command is
  now `refute = "refute:main"` (`src/refute/__init__.py`), so importing `refute` as a library
  never changes the setting. Python may still cache its startup modules and `refute/__init__.py`
  before Refute runs; `python -B -m refute.cli demo` suppresses those writes too.
  `tests/test_demo.py` runs both entry points with an empty `PYTHONPYCACHEPREFIX` against their
  interpreter's start; the `-m` call failed before the fix and passes after.
- Version 0.5.20 in `pyproject.toml`, `src/refute/__init__.py`, `uv.lock` (the project's own
  entry only), `CITATION.cff` (with the version DOI of 0.5.12) and `.zenodo.json`.
- The README's status box brought up to date (v0.5.19 closed, no phase open, #224 paused), and
  `refute demo` in the PyPI quick start; `README-pypi.md` regenerated.

## Unreleased

- The two lanes are implemented (Process diet 3, adopted in #218, comment 7293536206):
  `scripts/lane.py`, its tests, the lane check of `scripts/commit_checked.py` and the separate
  `lane` job of `.github/workflows/ci.yml`, `calibration/OPEN-LOCKS.json` and
  `docs/engineering/log.jsonl`; fixed under PD3-FIX-1 and PD3-FIX-2 (#218, comments 7296319123
  and 7297113134), with its limits in `docs/plans/process-diet-3-impl/limits.md`. They are in
  force from the commit that ROADMAP.md records.
