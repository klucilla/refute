This resumes your review of the deletion guard (same conversation). Read-only; one round.

The maintainer decided on your five findings (#218, block CL2, comment 7316155111):
- **D1.** One single rule: if the requested path and the real path (resolved, or what git or the
  OS returns) differ only in case, in any component, including the root, the deletion is refused
  (fail closed). It applies to `check()` on main, to `_relative`, to `adapter.py` (the file
  inspected and the file deleted must be the same exact path) and to `verify_locked_tags.py`
  (refuse if `core.ignoreCase` is set and another registered worktree differs only in case).
- **D2.** The guard does **not** move into `src/refute`; in an installation outside the repository
  it refuses the deletion (safe), recorded as a limit. Do not reopen this.
- **D3.** This round checks **only the fixes of D1 and whether the diff introduces a regression**,
  classifying each result as **fail-open** or **fail-closed**. Only a fail-open result inside the
  threat model (the agent's own mistake, not a deliberate attacker; races out of scope) stops the
  work; a fail-closed result or a new rare case becomes a recorded limit.

The working folder is the same checkout. The earlier patch you reviewed is now **staged**
(`git diff --cached`); the D1 fixes are the **unstaged** increment (`git diff`, SHA-256 of the
patch file `ca5840542304777a7adaf43c1308b7a51a4f5c5fd33759aa0a659c0f9e56c77b`); `git diff HEAD`
is the whole change (SHA-256 `98705f3961157a139243368f190081064231dbe4dbab06387624e1594727d946`).

What the increment does:
- `scripts/cache_guard.py`: `case_only(a, b)`; `_relative` matches an absolute target's root
  prefix exactly (no `normcase`) and names a case-only difference; the resolved root must equal the
  given root exactly (`str`), case included; `check_in` refuses a base whose resolved path differs
  from it only in case; `_norm` is removed (no other user).
- `adapter.py`: after `check_in`, the path to delete must resolve exactly (`str`) to the inspected
  path, else `DataError`.
- `verify_locked_tags.py`: `case_variant_worktrees()` reads `git config --bool core.ignoreCase`
  and, when true, `git worktree list --porcelain`; a registered worktree whose path differs from the
  requested one only in case refuses the removal (checked before the guard); a git failure refuses.
- Tests for each finding: a root in another case, an absolute target whose root prefix differs in
  case, a target and a base under a case variant, the adapter's case sibling (an alias where the
  file system ignores case, a distinct folder where it keeps case), the deleted-equals-inspected
  invariant, `core.ignoreCase` with a registered `WT-T1` and a leftover `wt-t1`, `core.ignoreCase`
  false; plus your item 5: git's exit status in the descendant test, a same-`WORK` link, and the
  root-through-a-link and literal-path tests now with symbolic links too (Linux CI).
  Local run (Windows 11): 259 tests, 0 failures, 16 skipped (symbolic links without the privilege,
  one case-sensitive-folder test).

## Answer format

First line exactly one of `NO_FAIL_OPEN` or `FAIL_OPEN`. Then, for each of your findings 1, 3, 4
and 5 (finding 2, D2, is settled) and for any regression: fixed or not, with file:line evidence,
and each remaining or new result classified **fail-open** or **fail-closed**. Under 600 words, in
English.
