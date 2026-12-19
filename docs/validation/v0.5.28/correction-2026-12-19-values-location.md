# v0.5.28: a correction after the close, 2026-12-19: where the private row values are

The phase closed on 2026-12-19 (CLOSE-V0528, #218 comment 7858778373, commit
`5cb4c19326bcd42bf4be5571e7e59a109c4796dd`). This is a separate, dated record; ROADMAP.md, the
[exploratory summary](../../reports/v0.5.28-exploratory-summary.md), the [errata log](errata.md)
and the close record are not edited.

- **What the records say:** ROADMAP.md (v0.5.28, "The single execution") says that the row values
  "stay private in `.cache/v0528/`", and the exploratory summary says that they stay private in
  `.cache/v0528/x1/results/` and that the private outputs are in `.cache/v0528/`.
- **What is true since the close:** after the closing commit, with the maintainer's approval (their
  instruction for the closing commit asked for the final cleanup of `.cache/v0528`, deleting only
  what was archived and checked), the 45 files of `.cache/v0528` archived to the Drive on
  2026-12-18 were deleted, each first checked against its Drive copy by SHA-256. Among them are
  `.cache/v0528/rr1/inputs.json` and the four files of `.cache/v0528/x1/results/` (`c1.json`,
  `integrity.json`, `provenance.json`, `verdicts.json`). The row values are now only in the Drive
  archive `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-18-v0528/`, under the same
  relative paths (`rr1/inputs.json`, `x1/results/...`).
- **Where to check it:** the archive's manifest,
  [manifest-v0528.json](../../maintenance/cache-archive-2026-12-18-v0528/manifest-v0528.json)
  (each file's SHA-256 at the source and on the Drive, all equal), and the list of the deleted
  files as the deletion wrote it,
  [deleted-v0528-after-close.json](../../maintenance/cache-cleanup-2026-12-19/deleted-v0528-after-close.json).
  On 2026-12-19, a read-only check found each of the five files bound in entry 5 of the
  [run log](run-log.jsonl) absent from `.cache/v0528`, listed in the manifest with the SHA-256 the
  run log binds, and present on the Drive with that same SHA-256.
- **Impact:** none on any record, criterion or verdict of v0.5.28. The values stay private: not in
  git, not public, not sent to the author. A later reader takes them from the Drive archive and
  checks them against the SHA-256 in the run log.
