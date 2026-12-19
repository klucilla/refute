# Cleanup of `.cache`, 2026-12-19 (no phase open)

Under CLAUDE.md, "Project folder hygiene", after an inventory of every first-level folder of
`.cache` and the maintainer's approval, in the working session of 2026-12-19, of classes (b) and
(c) as proposed. `.cache/lock-compat`, `.cache/hp` and `.cache/hq` are not touched by this record.

## Class (c): deleted without archiving

Regenerable folders with nothing of value, deleted by literal path through
`scripts/cache_guard.py` ([deleted-c.json](deleted-c.json)). Each tree was walked first and the
run would have refused on any link, junction or reparse point, or on a name that looks like key
material; each clone was clean (`git status --porcelain` empty) right before it was deleted.

| Path | What it was | Entries | Bytes |
|---|---|---:|---:|
| `.cache/consult-1219/wd` | clean clone at `5cb4c193` used by the planning consultation of 2026-12-19, whose prompt and answers are in [docs/plans/consult-2026-12-19/](../../plans/consult-2026-12-19/README.md) | 8,827 | 567,315,185 |
| `.cache/consult1215/clone-codex` | clean clone at `55caa92e` of the consultation of 2026-12-15 (answers in `docs/plans/consult-2026-12-15/`) | 8,577 | 565,130,768 |
| `.cache/consult1215/clone-fable` | the same, for the second adviser | 8,577 | 565,130,768 |
| `.cache/hl/clone` | clean clone at `02d0be52` of a closed investigation | 8,714 | 565,687,267 |
| `.cache/v0528/bt-o28g` | pytest's temporary folder of a commit check | 4,338 | 2,000,658 |
| `.cache/gb` | an empty folder | 0 | 0 |
| **Total** | | 39,033 | 2,265,264,646 |

Free space on the system disk went from 462.772 GiB to 464.661 GiB.

## Class (b): not yet archived

The small records of class (b) (the rest of `consult-1219`, `consult1215` and `hl`, and the
folders `bsod-1213`, `consult-2026-12-11`, `ga`, `gd`, `ha`, `hk`, `hm`, `ho`, `hs`, `ht`, `ib`,
`ic`, `id`, `ie`, `if`, `ij`; about 10 MB) are still in `.cache`. The maintainer's rule for this
cleanup asks that the free space of the Google Drive be checked before any archiving, and the
archive be stopped if it could pass 80 % of the free quota. That quota could not be read from this
machine (the Drive volume reports the size of the system disk, and the Drive client's log holds
only the names of its quota fields), so nothing was copied to the Drive and nothing of class (b)
was deleted. A later record will list them when they are archived and deleted.

## The v0.5.28 files deleted after the close

[deleted-v0528-after-close.json](deleted-v0528-after-close.json) is the list, as written by the
deletion on 2026-12-19, of the 45 files of `.cache/v0528` that were deleted after the closing commit of v0.5.28, each first
checked against its Drive copy listed in
[the manifest of 2026-12-18](../cache-archive-2026-12-18-v0528/manifest-v0528.json). It was kept
only in `.cache` until now. The file as written there has CRLF line ends (SHA-256
`d22a54ffb4f194dc26dfd4eac6fe2105c0b22f0cfc6ed5810e73ebc0a4e50262`); git stores it with LF line
ends (`.gitattributes`), so the copy here has SHA-256
`a5316c74985940d2aec60c2b62cc6ac720ba94cdf54d7218b79749dff41ae053`, its content otherwise
unchanged; the dated correction of v0.5.28
(`docs/validation/v0.5.28/correction-2026-12-19-values-location.md`) cites it.

## Script

[delete_c.py](delete_c.py), run once with `-I -B`, CPUs 8 to 31, BelowNormal. The copy here was
reformatted by ruff for the commit check (import order and one long line wrapped); the script as
run, kept in `.cache/cleanup-1219/`, has SHA-256
`1d51d00f31e4ed78f98e9e61b83cca27f88bb5a9e961dd5b2fc9585a51d1024d`.
