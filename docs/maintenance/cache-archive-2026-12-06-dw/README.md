# Cache cleanup of 2026-12-06: block DW

Labels: `exploratory`, `method_status: not_validated`.

Block DW, step 2 (the maintainer's block message of 2026-12-06): `.cache/v0520dv`, block DV's
working folder (the draft release, the `.zenodo.json` check, one Codex round and Codex's review
clone), whose results are stored in the repository (`docs/releases/v0.5.20-checks/`,
`docs/releases/v0.5.20-codex/dv-r1-*`, `docs/maintenance/cache-archive-2026-12-06-dv/`), was
inventoried file by file, archived and deleted. This cleanup applies the recommendation of Codex's
check of block DV (round 1, findings 1 and 2): `scripts/cache_guard.py` before every deletion, a
per-file inventory and log, and a stricter clone check.

- **Script:** [`archive_and_clean.py`](archive_and_clean.py) (`inventory`, `archive`, `clean`). No
  scientific data was read; files were copied and hashed as bytes.
- **Inventory:** [`inventory-dw.json`](inventory-dw.json): 7,083 files (one row each, with bytes and
  SHA-256) in 769 folders, 545,208,373 bytes; 13 files to archive, 7,070 regenerable (the clone).
- **Archive:** the 13 files outside the clone, 206,537 bytes, copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dw/`; every source, inventory and
  destination SHA-256 equal ([`manifest-dw.json`](manifest-dw.json); the same manifest and the
  script are on the Drive). Several of them are also stored in the repository (the scripts as
  `.py.txt`, the Codex prompt and answer, the JSON outputs).
- **Clone check:** `.cache/v0520dv/codex-co` was the top level of its own Git repository, at
  `accaf2369a3f1a667be5c0096f11339cc9427d74` (a commit of this repository), with an empty
  `git status --porcelain --ignored` (no changed, untracked or ignored file). The clone check
  covered the Git root, working-tree status and HEAD. Before reusing this script, establish that
  the clone's refs, reflogs and objects are recoverable, or archive the clone (Codex's review of
  block DW, round 1, finding 3).
- **Deletion:** every file deleted on its own, with `cache_guard.check(path,
  inside=".cache/v0520dv")` called right before each `unlink` and the file hashed again first
  (against the manifest and its Drive copy if archived, against the inventory if regenerable); then
  770 folders removed bottom-up (the 769 inside and `.cache/v0520dv` itself), each with the guard
  right before its `rmdir`. 7,083 files and 545,208,373 bytes deleted. Every deleted file and
  removed folder is one line of [`deleted-dw.jsonl`](deleted-dw.jsonl), written to a buffered log after each
  successful removal;
  [`deleted-dw.json`](deleted-dw.json) is the summary.
- **Kept:** `.cache/v0520dw` (this block's working folder, with the Zenodo archive downloaded for
  the publication check), and the folders the earlier cleanups kept.

## Outside `.cache` (listed only, not deleted)

Untracked or ignored paths outside `.cache` and `.venv` on 2026-12-06 (`git status --ignored`):
- `.backup/` (`v0.2-repro-record/`, 7 files, 52,465 bytes; `v0.2.0-baseline/`, 3 files, 44,588
  bytes; `plan-draft.bundle`, 2,666,014 bytes; last written 2026-10-11 and 2026-10-12): v0.2-era
  backups, apparently out of use; the maintainer decides.
- `.ruff_cache/` and the `__pycache__/` folders under `calibration/`, `docs/validation/`,
  `scripts/`, `src/` and `tests/`: regenerable caches of tools and tests.
- `.claude/settings.local.json` and `.claude/scheduled_tasks.lock`: local settings of the agent's
  tool; in use.
