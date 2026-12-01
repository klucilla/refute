# The deletion guard (#59, finding 1), 2026-12-01

Block CJ (#218, recorded in comment 7311304770), step 3, under PD3-HOLD
([#218, comment 7311276904](https://github.com/klucilla/refute/issues/218#issuecomment-7311276904)),
item 4 (a): the first important finding of the v0.5.14 gate
([docs/gates/v0.5.14-comment-59.md](../../gates/v0.5.14-comment-59.md)): the guard of
`bz2_delete.py` resolved `.cache` before checking containment and tested only the file and its
parent, so a `.cache` that is a junction pointing outside the project would have been accepted.

## The helper

[`scripts/cache_guard.py`](../../../scripts/cache_guard.py), standard library only. A target is
allowed only if it is a literal path strictly inside `.cache` (and inside the tool's own folders);
every component from the project root down (`.cache` itself, each folder, the target) is checked
with `os.lstat` before anything is resolved, and a symbolic link, a junction or any reparse point
refuses; then the resolved `.cache` must be a direct child of the resolved root and the resolved
target must be the literal one. Its tests: [`tests/test_cache_guard.py`](../../../tests/test_cache_guard.py)
(a junction and a symbolic link inside `.cache` pointing outside, a `.cache` that is a junction or a
symbolic link, a target outside the root, `..`, a stream or drive component, and, for each edited
tool, that it loads the helper and that its refusal comes from it). Junctions are tested on
Windows, symbolic links where the system allows them (the Linux CI jobs).

## The inventory

[`inventory.json`](inventory.json), written by [`build_record.py`](build_record.py) at
`cdb20a89e755ff713fbd0771f40f523bfdb45a91`, the commit before the fix: 38 tools of the repository
delete inside `.cache` under a guard.

- **15 edited** to call the helper (no tracked record cites their bytes): the four of
  `docs/validation/v0.5.14/tools/` (`bz2_delete.py`, `ca_gate.py`, `cc_cleanup.py`, `cc_codex.py`),
  `docs/maintenance/cleanup-2026-11-24-v0511-charter/cleanup.py`,
  `docs/maintenance/cleanup-2026-11-26-v0512-rest/cleanup.py`,
  `docs/maintenance/cache-archive-2026-11-24/c/cleanup_v059.py` and `d/cleanup_d.py`, the three of
  `docs/validation/v0.5.10/cleanup/`, `docs/validation/v0.5.5/archive/archive_cache_2026_11_21.py`,
  `docs/validation/v0.5.2/archive/archive_v04_cache.py`, `docs/validation/v0.5.2/stage2/dispose_t10k.py`
  and `docs/validation/v0.5.1/archive/archive_v051_cache.py`. Only their `.cache` guard changed;
  the Drive side is as it was. A behaviour change: a target that is itself a link is now refused
  (`cleanup-2026-11-26-v0512-rest/cleanup.py` used to unlink links inside its roots).
- **23 not edited:** a tracked record cites their bytes (a unit's identity hash in
  `docs/validation/v0.5.1x/log.jsonl`, a manifest or a citation file; the rows list each), so they
  are hashed records, never edited in place (CLAUDE.md, Process diet 2, item 5). They are one-shot
  tools whose targets are gone; **none is to be reused**, and a new deletion tool uses the helper.
  Their guards were not audited one by one against the finding.
- **Out of scope:** 26 files that delete only their own temporary files, markers, ledgers or work
  folders (listed in `inventory.json` with what each deletes); six `.ps1` scripts of
  `docs/validation/v0.2.1/reopen/` whose `Remove-Item` removes an environment variable; and the
  untracked
  `.cache/tools/remove_cache_paths.ps1` and `remove_cache_worktrees.ps1`, which are not in the
  repository.

**For the maintainer:** whether to edit the 23 hashed tools in place anyway (that would break the
match between each file and the hash its record cites) or to leave them as they are, with this
record.

## Sources

- `os.path.realpath`: "Changed in version 3.8: Symbolic links and junctions are now resolved on
  Windows."; the result "may still contain links or loops" when a component cannot be evaluated.
  https://docs.python.org/3.13/library/os.path.html#os.path.realpath, read on 2026-12-01.
- `os.lstat`: since 3.8, on Windows it "opens reparse points that represent another path (name
  surrogates), including symbolic links and directory junctions".
  https://docs.python.org/3.13/library/os.html#os.lstat, read on 2026-12-01.
