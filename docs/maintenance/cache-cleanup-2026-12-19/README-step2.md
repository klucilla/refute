# Cleanup of `.cache`, 2026-12-19, second step: class (b) archived, `hp` and `hq` deleted in part

The maintainer approved, in the working session of 2026-12-19: archiving class (b) to the Drive
without reading its quota (about 10 MB); the whole proposal for `.cache/hp` and `.cache/hq`,
including `hq/tmp-before2`, `hq/tmp-v26ac` and `hq/tmp-v26before2`; and deleting
`.cache/v0528/bt-c1219`. Their rule: before each tree is deleted, check that it holds no links and
no keys. The first step is in [README.md](README.md).

## Archived

[manifest-b.json](manifest-b.json): 327 files, 10,365,102 bytes, copied to
`K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-19/` and each copy checked by SHA-256,
all equal, no copy error. They are the files of the class (b) folders (`consult-1219`,
`consult1215`, `hl`, `bsod-1213`, `consult-2026-12-11`, `ga`, `gd`, `ha`, `hk`, `hm`, `ho`, `hs`,
`ht`, `ib`, `ic`, `id`, `ie`, `if`, `ij`), the eight JUnit outputs at the top of `.cache/hp/some1`,
and the patch of the clone `.cache/hq/before` (`git diff HEAD --binary` against its HEAD
`1bec8b497b264e9915a65c5420b7ca86769277cc`), stored on the Drive as `hq/before/diff-HEAD.patch`.
The check reads the Drive client's local copies; the client uploads them afterwards.

## Deleted

[deleted-2.json](deleted-2.json): 65 paths, 4,150,767,299 bytes, by literal path through
`scripts/cache_guard.py`; none exists afterwards. Each archived folder was deleted only after every
file in it was found in the manifest with the same SHA-256 (hashed again); `.cache/hq/before` only
after its patch, made again, equalled the archived one.

| What | Paths | Bytes |
|---|---:|---:|
| the 19 class (b) folders | 19 | 10,302,702 |
| `.cache/hp/light4` | 1 | 2,731,946,631 |
| `.cache/hp/some1`: its four `t-*` folders, its eight archived outputs, then the empty folder | 13 | 171,610,919 |
| 30 pytest folders `.cache/hq/tmp*` (among them `tmp-v26ac` and `tmp-v26before2`) | 30 | 671,474,616 |
| the clone `.cache/hq/before` | 1 | 563,431,749 |
| `.cache/v0528/bt-c1219` | 1 | 2,000,682 |

Free space on the system disk went from 462.849 GiB to 466.633 GiB.

## Held, not deleted

42 trees, 24,004,286,702 bytes, listed in [deleted-2.json](deleted-2.json) under `held`:
`.cache/hp/full1`, `full3`, `full4` and `packclone`, and 38 folders `.cache/hq/tmp*` (among them
`tmp-before2`). Each holds links (347 in all, junctions and symbolic links made by the tests; every
target lies inside the same tree), or names that look like key material, or both. By name and size
only (no file was opened): files of 3 to 26 bytes called `id_ed25519`, `id_rsa`, `ABC.key`, `a.pem`
or `k.pem`, and folders `.ssh` and `gnupg`, inside the tests' own folders; and in the virtual
environments, `certifi/cacert.pem`, `botocore/cacert.pem`, `tornado/test/test.key` and the
`keyring` package. They stay until the maintainer decides.

## Scripts

[archive_b.py](archive_b.py) and [delete_2.py](delete_2.py), each run once with `-I -B`, CPUs 8 to
31, BelowNormal. The copies here were reformatted by ruff for the commit check (layout only: the
lists and long calls split one item per line); the scripts as run, kept
in `.cache/cleanup-1219/`, have SHA-256
`a73124d2bb034fc6800f02b4083514991a8de4b6b26f12994b5d53e6d9fb5844` and
`f1c08377d9fc0ab8e901135f7ef37c99f7d5963e7d1739cd4997b7ad472c75a0`.
