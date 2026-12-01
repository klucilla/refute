# Changelog

The engineering lane's changelog (CLAUDE.md, "Two lanes"; ROADMAP.md, below the closed-phases
table). Confirmatory work is recorded in ROADMAP.md, by phase.

## Unreleased

- The two lanes are implemented (Process diet 3, adopted in #218, comment 7293536206):
  `scripts/lane.py`, its tests, the lane check of `scripts/commit_checked.py` and the separate
  `lane` job of `.github/workflows/ci.yml`, `calibration/OPEN-LOCKS.json` and
  `docs/engineering/log.jsonl`; fixed under PD3-FIX-1 and PD3-FIX-2 (#218, comments 7296319123
  and 7297113134), with its limits in `docs/plans/process-diet-3-impl/limits.md`. They are in
  force from the commit that ROADMAP.md records.
