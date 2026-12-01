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

## The inventory (revision 1; revision 2 below)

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

## Codex's review of 881c6ea9 (one round) and revision 2

One read-only round on the diff `cdb20a89..881c6ea9` (a new thread; prompt and answer stored
unchanged in [`codex/`](codex/)): `FIX_REQUIRED`.

- **Fixed in the helper (with tests):** a case variant of a folder (on a case-sensitive folder,
  `.cache/V1` passed for `.cache/v1`): the bases, `.cache` and the resolved target are now compared
  exactly, case included; and a root reached through a junction: the root must resolve to itself.
- **Inventory, revision 2** ([`inventory-r2.json`](inventory-r2.json); revision 1 stays as
  written): the review found eight more files that delete inside `.cache` under a guard of their
  own or through another's: `scripts/verify_locked_tags.py`, `src/refute/packs/tess/adapter.py`,
  the run scripts of v0.5.6 (`part_a_run.py`, `calibration/v0.5.6/part_b_run.py`), v0.5.7
  (`seeded_run.py`), v0.5.8 (`stability_run.py`) and v0.5.9 (`prototype_run.py`, and `pilot_run.py`,
  which deletes through `prototype_run.py`). The first seven are cited by hash, so they are hashed
  records and are not edited; the four run scripts had been listed as deleting only their own
  files. Totals: 46 tools, 15 edited, 30 hashed records not edited, 1 deleting through another's
  guard.
- **Recorded, not fixed:** `git worktree remove --force` (in `ca_gate.py` and `cc_codex.py`) and
  `shutil.rmtree` (in the v0.5.1 and v0.5.2 archive tools) check only the tree's root through the
  helper; the descendants are inspected by the tool for links and junctions only, and other reparse
  points are not (the helper's docstring, "Limits"). The two `remove` modes now refuse, instead of
  succeeding with nothing deleted, where `.cache` is absent (fail-closed). The tests do not run a
  recursive deletion.

**For the maintainer** (answered later: OPEN-V0515, item 3, keeps the 28 historical tools as
records and has the two tools in use adopt the guard, below):
1. whether to edit the 30 hashed tools in place anyway (that would break the match between each
   file and the hash its record cites) or to leave them as they are, with this record. Two of them
   are in use: `scripts/verify_locked_tags.py` (it can remove a registered worktree) and
   `src/refute/packs/tess/adapter.py` (it deletes FITS files in `.cache`); both resolve before they
   check;
2. whether a second Codex round on the fixes is wanted (the Process diet sends a fix back only when
   it changes a rule, a threshold or a case list).

## The two tools in use (OPEN-V0515, item 3; blocks CK, CL2 and CM)

The maintainer approved, outside the v0.5.15 charter, that `scripts/verify_locked_tags.py` and
`src/refute/packs/tess/adapter.py` adopt the guard
([OPEN-V0515](https://github.com/klucilla/refute/issues/218#issuecomment-7314622372), item 3).
Both Codex rounds below found fail-open results and stopped the work; amendment 2 of v0.5.15
([AMEND-V0515-2](https://github.com/klucilla/refute/issues/218#issuecomment-7317080184), item 2)
decided the last two (see "Amendment 2" below), and the change landed on `main` with them. The
patches each round reviewed and both rounds, prompts and answers unchanged, are in [`ck/`](ck/).

- **Round 1** (block CK, a new thread, `01a2322b-b4b8-7101-be99-1abead7bb9fc`; covering `e5b895de`
  and the first patch, [`ck/guard.patch`](ck/guard.patch)): `FIX_REQUIRED`, five blocking findings:
  the root compared ignoring case; an absolute target's root prefix matched ignoring case and then
  rebuilt under the root (both also in `check()` on `main` since `881c6ea9`/`e5b895de`; exposed
  only on Windows folders with case sensitivity on, since on Linux `normcase` folds nothing and the
  old comparison was already exact there); in the adapter, the file inspected and the file deleted could differ through a
  case sibling; installed builds lack `scripts/`; with `core.ignoreCase`, `git worktree remove`
  can select another registered worktree. Prompt and answer:
  [`ck/round-1-prompt.md`](ck/round-1-prompt.md), [`ck/round-1-answer.md`](ck/round-1-answer.md).
- **The maintainer's decisions given in chat** (#218, block CL2,
  [comment 7316155111](https://github.com/klucilla/refute/issues/218#issuecomment-7316155111)):
  D1, one rule: a path that differs from the real one only in case, in any component, the root
  included, is refused; D2, the guard does not move into `src/refute`; D3, one round resuming the
  thread, on the D1 fixes and regressions; only fail-open stops.
- **The D1 fixes** ([`ck/guard-d1.patch`](ck/guard-d1.patch), the increment;
  [`ck/guard-full.patch`](ck/guard-full.patch), the whole change against `main`): `case_only()`;
  exact root and prefix comparison in `check()` and `_relative`; `check_in` refuses a base that
  differs from its resolved path only in case; the adapter deletes only the exact path it
  inspected; `verify_locked_tags.py` refuses a removal when `core.ignoreCase` is set and another
  registered worktree differs only in case. Local run: 259 tests, 0 failures, 16 skipped (symbolic
  links without the privilege, one case-sensitive-folder test).
- **Round 2** (D3, the same thread): `FAIL_OPEN`. Fixed: findings 1 and 2 (root and prefix), and
  the adapter's wrong-file deletion. Still fail-open: (a) `check_in` compares the whole base for a
  case-only difference, so an 8.3 short name in one component can mask a case difference in
  another (containment kept: nothing outside the base); (b) `verify_locked_tags.py` decodes
  `git worktree list` with the locale's code page (CP1252 here) while Git for Windows writes UTF-8,
  so a case variant of a path with a non-ASCII character is not seen; the fix Codex names is
  `--porcelain -z` read as bytes, refusing unreadable output. Fail-closed, recorded as limits: the
  `core.ignoreCase=false` test cannot catch a regression in handling variants; on a case-sensitive
  NTFS folder the adapter's distinct-sibling test expects `False` where Windows path equality
  admits the sibling to the scope and the guard then raises `DataError` (both files kept). Prompt
  and answer: [`ck/round-2-prompt.md`](ck/round-2-prompt.md),
  [`ck/round-2-answer.md`](ck/round-2-answer.md).

**Amendment 2** (block CM): the two fail-open results of round 2 fixed as the amendment decided:
- **8.3 short names:** any component of the root, of a base or of the target that looks like an
  8.3 short name (a stem, `~` and a number: `PROGRA~1`) refuses (`no_short_names`). A test makes a
  real short name with `GetShortPathNameW` (it ran on this machine) and one checks the pattern on
  every platform.
- **UTF-8 from git:** `verify_locked_tags.py` reads `git worktree list --porcelain -z` as bytes and
  decodes each path as UTF-8 (`worktree_paths`); a path that is not UTF-8 refuses the removal.
  Tests: the parser, and a registered `WT-TÉ` against a requested `wt-té`.
- Local run: 265 tests, 0 failures, 16 skipped (15 symbolic-link variants without the privilege,
  which run on CI's Linux jobs, and one case-sensitive-folder test).

**Limits** (decisions D2 and D3, amendment 2):
- **Installed builds.** The guard stays in `scripts/` and is not in the wheel (`pyproject.toml`
  packages only `src/refute`). In an installation outside the repository the adapter's deletion of
  an incomplete download fails closed with `DataError`: nothing is deleted, and the download is not
  recovered automatically.
- **A long name shaped like a short one** (`report~2.txt`) is refused too (fail-closed).
- **Round 2's fail-closed results:** the `core.ignoreCase=false` test registers only the exact
  spelling, so it cannot catch a regression in handling variants; on an NTFS folder with case
  sensitivity on, the adapter's distinct-sibling test expects `False` where Windows path equality
  admits the sibling to the scope and the guard then raises `DataError` (both files kept).
- **Folders with case sensitivity on, and other reparse points** than links and junctions, are not
  tested here (no such folder on this machine; the helper's docstring, "Limits").
- **The 28 historical tools** whose bytes are cited by hash stay as records and are not run again
  without review (OPEN-V0515, item 3).

## Sources

- `os.path.realpath`: "Changed in version 3.8: Symbolic links and junctions are now resolved on
  Windows."; the result "may still contain links or loops" when a component cannot be evaluated.
  https://docs.python.org/3.13/library/os.path.html#os.path.realpath, read on 2026-12-01.
- `os.lstat`: since 3.8, on Windows it "opens reparse points that represent another path (name
  surrogates), including symbolic links and directory junctions".
  https://docs.python.org/3.13/library/os.html#os.lstat, read on 2026-12-01.
