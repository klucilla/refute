You are reviewing one commit of the Refute repository, read-only. The working folder is a clean
detached checkout of `881c6ea98d3a6543cacdc9e481fe312ccf6bb3e0`; the commit under review is the
diff `cdb20a89e755ff713fbd0771f40f523bfdb45a91..881c6ea98d3a6543cacdc9e481fe312ccf6bb3e0`
(`git diff cdb20a89 881c6ea9`). One round; no follow-up.

## What the commit is for

The v0.5.14 gate's first important finding (`docs/gates/v0.5.14-comment-59.md`, item 1): the
deletion guard of `docs/validation/v0.5.14/tools/bz2_delete.py` resolved `.cache` before checking
containment and tested only the file and its immediate parent, so a `.cache` that is a junction
pointing outside the project would be accepted. The maintainer's instruction (block CJ, step 3):
"list every deletion tool of the repository (bz2_delete.py and the others with the same pattern);
make one helper that checks every ancestor of the target up to the project root and requires the
resolved .cache to stay inside the root; use it in all of them. Regression tests: a junction
(Windows) and a symlink pointing outside, a target outside the root, a .cache that is a link."

The commit adds `scripts/cache_guard.py` and `tests/test_cache_guard.py`, edits 15 tools to call
the helper, and records the inventory in `docs/maintenance/deletion-guard-2026-12-01/`
(README.md, build_record.py, inventory.json).

**A deliberate split:** 38 tools delete inside `.cache` under a guard. 23 of them were **not**
edited because a tracked record cites their bytes (a unit's identity SHA-256 in
`docs/validation/v0.5.1x/log.jsonl`, a manifest or a citation file); CLAUDE.md, "Process diet 2",
item 5, says approved, published, locked or hashed records are never edited in place. They are
one-shot tools whose targets are gone; the README asks the maintainer whether to edit them anyway.
26 other files delete only their own temporary files, markers or ledgers and are listed as out of
scope. Review the split, do not rediscover it.

The tools run as `.venv/Scripts/python.exe -I -B <tool>` on Windows (Python 3.13); the tests also
run on Linux in CI. The threat the guard covers is the agent's own mistake, not a deliberate
attacker; races between check and deletion are out of scope (the docstring says so).

## Questions

1. **The helper.** Does `check` refuse, without exception, every target that has a symbolic link,
   a junction or another reparse point on any component from the project root down (`.cache`
   itself included), and every target whose resolved `.cache` is not inside the resolved root? Is
   there an input (a path form, a case or short-name variant, a missing component, an `lstat`
   error, a relative or absolute form, a drive-relative path, `..`, a trailing dot or space) for
   which it allows a deletion outside its stated folders?
2. **The 15 edited tools.** Is each edit correct: does every deletion path of the tool (files,
   folders, the base folder) now go through the helper with the right folders, and is the rest of
   the tool's behaviour unchanged (apart from refusing a target that is itself a link)?
3. **The tests.** Do they exercise the cases the instruction names, and would they fail if the
   helper regressed to the old pattern? Is anything created or deleted outside each test's own
   temporary folder?
4. **The split and the inventory.** Is the classification right (hashed / edited / out of scope),
   and is any deletion tool of the repository missing from the inventory?

Classify each finding **fail-open** (allows a deletion the rule forbids) or **fail-closed**
(refuses something harmless), and say whether it is inside the threat model above.

## Answer format

First line exactly one of `APPROVE` or `FIX_REQUIRED` (FIX_REQUIRED only for a fail-open result
inside the threat model, or a broken tool). Then the four answers, each with file:line evidence.
Under 700 words.
