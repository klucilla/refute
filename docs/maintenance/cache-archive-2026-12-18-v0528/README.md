# Cleanup of `.cache/v0528` (v0.5.28, block 2, 2026-12-18)

Under CLAUDE.md, "Project folder hygiene", after the gate:

- **Archived:** 45 files of `.cache/v0528` (the private outputs of RR1 and X1, their console output,
  the raw Codex events and answers of the driver review and the gate, the runner and the helper
  scripts, the before- and after-entries as written, the commit messages) copied to
  `K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-18-v0528/`; every copy checked by
  SHA-256, all equal ([manifest-v0528.json](manifest-v0528.json)). They stay in `.cache/v0528` too
  until the phase closes, since the close may still use them.
- **Deleted** (regenerable, nothing of value): the four temporary folders of the commit tests
  (`bt-o28a` to `bt-o28d`), the extracted copies of three files of `V` (`src`), the empty working
  folder of X1 (`x1cwd`) and the gate's clean clone (`gate-wd`), by literal path through
  `scripts/cache_guard.py`, each tree inspected for links first
  ([deleted-v0528.json](deleted-v0528.json)). Earlier in the phase, the clone of the driver review
  (`codex-drv`, 8,706 entries) and the clone of `V` (`clone`, 8,660 entries) were deleted the same
  way.
- **Script:** [archive_v0528.py](archive_v0528.py), run once with `-I -B`, CPUs 8 to 31,
  BelowNormal. The copy here was reformatted by ruff for the commit check (layout, a docstring
  wrapped and one unused loop name renamed); the script as run, kept in `.cache/v0528/`, has SHA-256
  `24cfb5ed97c85801b19ae3c36979b277847300aa6656a46665cf75d08e7229b0`.
