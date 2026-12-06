# Cache cleanup of 2026-12-06: block DV

Labels: `exploratory`, `method_status: not_validated`.

Block DV, step 3 (the maintainer's block message of 2026-12-06): the working folders of blocks DT
and DU, whose results are stored in the repository (`docs/releases/v0.5.20-checks/`,
`docs/releases/v0.5.20-codex/`, `docs/plans/proportionality-codex/`,
`docs/plans/proportionality-review/`), were archived and deleted.

| Folder | What it held |
| --- | --- |
| `.cache/v0520dt` | block DT: the 0.5.20 release preparation and the proportionality rule draft (messages, test logs and JUnit files, Codex rounds with their event logs, wheel checks) |
| `.cache/v0520du` | block DU: the tag, the lock checks, the PyPI check, the Codex round on the records; `codex-co`, Codex's clone; `pypi`, the two published files downloaded for the check |

- **Script:** [`archive_and_clean.py`](archive_and_clean.py), adapted from
  [`cache-archive-2026-12-05-dt`](../cache-archive-2026-12-05-dt/README.md). No scientific data was
  read; files were copied and hashed as bytes.
- **Archive:** 203 files, 1,376,774 bytes, copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dv/`, every source and destination
  SHA-256 equal ([`manifest-dv.json`](manifest-dv.json); the same manifest and the script are on
  the Drive).
- **Deletion:** each archived file hashed again against the manifest and its Drive copy, then
  deleted by literal path inside the two folders, with a guard against links and junctions.
  Deleted without archiving, as regenerable:
  - `.cache/v0520du/codex-co/` (7,429 files, 546,091,293 bytes), after checking that it was clean
    and that its commit (`69aa14eb`) is in this repository;
  - `.cache/v0520du/pypi/` (the wheel and the sdist of refute 0.5.20, 2,179,900 bytes), after
    checking that each file's SHA-256 equals the value in
    [`pypi-check.json`](../../releases/v0.5.20-checks/pypi-check.json); both stay on PyPI.

  The log [`deleted-dv.json`](deleted-dv.json) records 206 entries and 549,647,967 bytes freed,
  plus three empty folders removed (`.cache/v0520dt/`, `.cache/v0520du/pypi/`, `.cache/v0520du/`).
  It lists 205 individual files and one aggregate clone entry covering 7,429 files; the clone's
  individual paths were not recorded.
- **Limits of this script** (Codex's check of these records, round 1, blocking findings 1 and 2;
  the script is kept as it ran):
  - the script checked descendants of `.cache` and rehashed each archived file against its
    manifest and Drive copy before unlinking it; its guard skipped `.cache` itself and did not
    cover every directory removal (the empty-folder removal and the clone's `rmtree`). Checked
    afterwards: `.cache` is a plain folder, neither a link nor a junction;
  - the clone check ran `git -C <clone>` with an ordinary `status`, which does not show ignored
    files; the clone had its own `.git` at its top level;
  - the parsed manifests had to agree; each file was checked and deleted in turn, and the
    deletion log was written after the cleanup completed, so a mid-run refusal would have left
    earlier deletions out of the log (none occurred: the run ended normally).
  A later cleanup should use `scripts/cache_guard.py` (`inside=` the allowed folders), check before
  traversal and just before each `unlink` or `rmdir`, verify a clone's own Git root and its ignored
  files, and record each removed path.
- **Kept:** `.cache/v0520dv` (this block's working folder), and the folders the block DT cleanup
  kept.
