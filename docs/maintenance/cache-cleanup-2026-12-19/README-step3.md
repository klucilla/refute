# Cleanup of `.cache`, 2026-12-19, third step: the 42 held trees of `hp` and `hq` deleted

The maintainer approved, in the working session of 2026-12-19, deleting the 42 trees that the
second step held ([README-step2.md](README-step2.md)), with the test and package files named like
keys inside them, under two locks:

1. In each tree, before it is deleted, every link (junction or symbolic link) is removed as an
   entry, never followed, and its target, if it existed, must still exist afterwards.
2. By name and size only (no such file opened): a file outside `site-packages` named `id_rsa`,
   `id_ed25519`, `id_ecdsa`, `id_dsa`, `*.key` or `*private*.pem`, or any file inside a `.ssh` or
   `gnupg` folder, larger than 64 bytes, holds its tree.

## Result

[deleted-3.json](deleted-3.json): 42 trees deleted by literal path through
`scripts/cache_guard.py`, 1,180,826 entries, 24,004,286,702 bytes; none exists afterwards.

| Trees | Count | Bytes | Links removed, not followed |
|---|---:|---:|---:|
| `.cache/hp/full1`, `full3`, `full4`, `packclone` | 4 | 14,732,546,557 | 75 |
| `.cache/hq/tmp*` (among them `tmp-before2`) | 38 | 9,271,740,145 | 272 |
| **Total** | 42 | 24,004,286,702 | 347 |

- **Lock 1:** 347 links removed as entries; every target that existed before still existed after
  each removal. Four links pointed to nothing already before (made so by the tests).
- **Lock 2:** held nothing; no file met it.

Free space on the system disk went from 466.624 GiB to 489.406 GiB. What remains: `.cache/hp`,
12,920,966 bytes (its 339 loose records); `.cache/hq`, 9,896,525 bytes (its loose records,
`guard.py`, `guard.jsonl` and `evidence/`).

## Script

[delete_3.py](delete_3.py), run once with `-I -B`, CPUs 8 to 31, BelowNormal; the copy here is
the script as run (SHA-256 `9be6f67dc9dc499ad79254c9bf2c120f9a09f08871a6715670d26657654a6492`).
