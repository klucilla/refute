# Cache archive of 2026-12-04 (v0.5.19, block DQ, step 6)

After END-V0519 (#218 comment 7425888757), the v0.5.19 cache folders fell out of use. Under
CLAUDE.md, "Project folder hygiene", everything of value was copied to the Drive, its SHA-256
checked against the source, and only then deleted, by literal path with a prefix guard inside
`.cache/`. Drive destination: `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-04/`,
below it the path under `.cache/`. Each script is also copied there.

| Set | Folders | Archived | Deleted | Record |
| --- | --- | --- | --- | --- |
| `v0519dp` | `.cache/v0519dp` | 34 files, 35,629,662 bytes, all match | 34 files, 35,629,662 bytes; 3 folders removed | [`manifest-v0519dp.json`](manifest-v0519dp.json), [`deleted-v0519dp.json`](deleted-v0519dp.json) |
| `v0519-blocks` | `.cache/v0519dc` to `.cache/v0519dn` (12 folders) | 17,489 files, 819,396,762 bytes, all match | 17,490 entries, 1,353,454,347 bytes; 29 folders removed | [`summary-v0519-blocks.json`](summary-v0519-blocks.json), [`deleted-v0519-blocks.json`](deleted-v0519-blocks.json) |

The one regenerable entry was deleted without archiving: `.cache/v0519dd/codex-co/`, a detached
clone of this repository used for the Codex rounds (6,971 files, 534,057,585 bytes). It was
excluded from the archive and deleted as one entry.

The full manifest of `v0519-blocks` (6,891,817 bytes) is larger than 5 MB, so under the rule on raw
outputs it stays out of git, on the Drive. Its deletion log (3,397,196 bytes) is under the limit and
is kept here, with a copy on the Drive. Both sizes and SHA-256 are in `summary-v0519-blocks.json`,
under `full_files`. That summary also gives the files and bytes archived and deleted per folder.
*(Corrected after e4166dc4, which said both files passed 5 MB and left the deletion log out.)*

Before the copy, the probe's secret guard was run over the folders, on names only, with nothing
opened. It matched 7 paths. All were block DN's own scratch reports of secret names (names only),
not secrets, so they were archived like the rest.

Scripts:

- [`archive_and_clean.py`](archive_and_clean.py): copies and checks (`archive`), then re-hashes
  each file and deletes it (`clean`).
- [`summarize.py`](summarize.py): writes the summary and moves the full files out of the working
  tree.

Still under `.cache/`:

- `.cache/v0519dq`, this block's working folder, kept until the gate.
- Folders of earlier phases, which this step did not touch.

`.cache/v0519dp/bench-state/` and `.cache/consult2/` were deleted in block DP and were listed in
that block's report.
