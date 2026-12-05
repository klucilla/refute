# Cache cleanup of 2026-12-05: block DT

Labels: `exploratory`, `method_status: not_validated`.

Block DT, step 5 (STRATEGY-2026-12-05,
[#218, comment 7442130282](https://github.com/klucilla/refute/issues/218#issuecomment-7442130282)):
the working folders that fell out of use were archived and deleted.

| Folder | What it held |
| --- | --- |
| `.cache/v0519dr` | block DR's working files (closing of v0.5.19), and `codex-co`, Codex's clean clone |
| `.cache/v0511`, `.cache/v0511-close` | v0.5.11's launcher runs and closing messages (phase closed 2026-11-25) |
| `.cache/v0513prep` | the v0.5.12 release preparation (released 2026-11-27) |
| `.cache/v0514` | v0.5.14's block messages and Codex rounds (phase closed 2026-11-30) |

- **Script:** [`archive_and_clean.py`](archive_and_clean.py), adapted from
  [`cache-archive-2026-12-05`](../cache-archive-2026-12-05/README.md). No scientific data was read;
  files were copied and hashed as bytes.
- **Archive:** 610 files, 9,500,914 bytes, copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-05-dt/`, every source and destination
  SHA-256 equal ([`manifest-dt.json`](manifest-dt.json); the same manifest and the script are on
  the Drive).
- **Deletion:** each archived file hashed again against the manifest and its Drive copy, then
  deleted by literal path inside the five folders, with a guard against links and junctions. The
  regenerable clone `.cache/v0519dr/codex-co/` was deleted without archiving after checking that it
  was clean and that its commit (`92421fe5`) is in this repository. 611 entries, 554,689,427 bytes
  freed, 195 empty folders removed; every path is in [`deleted-dt.json`](deleted-dt.json).
- **Kept,** as still in use or planned: `.cache/v04` (the Codex affinity wrapper), `.cache/tools`,
  `.cache/lock-compat`, `.cache/vm` (keys: never deleted automatically), `.cache/wt-v021`,
  `.cache/v0513` (v0.5.13's Part B stays blocked, not abandoned), `.cache/pd3impl` (the lanes are on
  hold), `.cache/demo-reference` (a figure layout reference for the planned visual side of the
  demo), `.cache/maint1120`, `.cache/v055`, and `.cache/v0520dt` (this block).
