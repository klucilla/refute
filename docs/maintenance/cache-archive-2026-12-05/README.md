# Cache cleanup of 2026-12-05: v0.5.19 block DR

Labels: `exploratory`, `method_status: not_validated`.

Block DR, step 6 (CLOSE-V0519,
[#218, comment 7429470983](https://github.com/klucilla/refute/issues/218#issuecomment-7429470983)):
after the closing commit `ffd4fd56`, the folders `.cache/v0519gate` (the gate's answer, stored byte
for byte as [`docs/gates/v0.5.19-review.md`](../../gates/v0.5.19-review.md)) and `.cache/v0519dq`
(block DQ's working files) were archived and deleted.

- **Script:** [`archive_and_clean.py`](archive_and_clean.py), adapted from block DQ's
  [`cache-archive-2026-12-04`](../cache-archive-2026-12-04/README.md) script. No scientific data was
  read; files were copied and hashed as bytes.
- **Archive:** 37 files, 10,835,880 bytes, copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-05/`, every source and destination
  SHA-256 equal ([`manifest-v0519-dr.json`](manifest-v0519-dr.json); the same manifest and the script
  are on the Drive).
- **Deletion:** each file hashed again against the manifest and its Drive copy, then deleted by
  literal path inside the two folders, with a guard against links and junctions; then the empty
  folders `.cache/v0519gate/`, `.cache/v0519dq/archive-full/` and `.cache/v0519dq/` were removed.
  Every path is in [`deleted-v0519-dr.json`](deleted-v0519-dr.json).
- **Kept:** `.cache/v0519dr` (block DR's own working folder), for a later cleanup.
