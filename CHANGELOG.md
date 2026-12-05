# Changelog

The engineering lane's changelog (CLAUDE.md, "Two lanes"; ROADMAP.md, below the closed-phases
table). Confirmatory work is recorded in ROADMAP.md, by phase.

## 0.5.20 (prepared 2026-12-05; not yet released)

An engineering release outside a phase (STRATEGY-2026-12-05, item 2, #218 comment 7442130282); the
release notes are [docs/releases/v0.5.20.md](docs/releases/v0.5.20.md).

- `refute demo` writes no bytecode outside `--out`: `src/refute/__init__.py` turns bytecode writing
  off for the `demo` command line before the CLI and its dependencies are imported (the v0.5.15
  gate's finding, #59). `tests/test_demo.py` runs the documented call with an empty
  `PYTHONPYCACHEPREFIX`; it failed before the fix and passes after.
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
