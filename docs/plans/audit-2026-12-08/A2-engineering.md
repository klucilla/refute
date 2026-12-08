Read /home/claude/audit-2026-12-08/COMMON.md first; it is part of this prompt.

## Your scope: auditor 2 — code, tests, CI, packaging and reproducibility
Audit /home/claude/refute as software: architecture of src/refute (engine, packs, demo,
replicate mode), test quality and coverage of the critical paths (locks, hashing, holdout, verdicts,
zero coverage = INCONCLUSIVE), CI design (.github/workflows, scripts/ci_plan.py, two levels),
security (secrets, command execution, path handling, the demo's output folder, third-party code
runs in `refute replicate`), dependency hygiene (uv.lock, 7-day cooldown), packaging and the PyPI
release 0.5.20, the reproducibility promise ("one command"), Windows/macOS/Linux portability, and
tech debt (dead code, duplicated logic, oversized modules, the paused two-lanes checker).
Also check the open backlog in issue #59 and say which items matter. Be specific about what to
delete, merge, simplify or test. If a `.venv` exists and the suite runs offline in reasonable time,
you may run it; otherwise inspect only. Your final message must be only the required answer.
