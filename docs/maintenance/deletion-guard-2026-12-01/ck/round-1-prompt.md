You are reviewing a change to the Refute repository, read-only. One round; no follow-up. This is
a fresh conversation: you have no earlier context.

## The working folder

A clean detached checkout of `a18cbf80` (the tip of `main`), with one uncommitted patch applied:
`git diff HEAD` shows it, plus the new untracked file `tests/test_cache_guard_in_use.py`
(`git status` lists it). Review both:

- **A.** The commit `e5b895de` (already on `main`, never reviewed after its fix):
  `git show e5b895de -- scripts/cache_guard.py tests/test_cache_guard.py`. It fixed two findings of
  an earlier review of the deletion guard: a case-variant base passed (now compared exactly, case
  included), and a project root reached through a junction passed (now the root must resolve to
  itself).
- **B.** The uncommitted patch: `git diff HEAD` and `tests/test_cache_guard_in_use.py`.

## What B is for

The maintainer's instruction (#218, comment 7314622372, item 3): "The two tools in use,
scripts/verify_locked_tags.py and src/refute/packs/tess/adapter.py, adopt scripts/cache_guard.py
for their deletions; their verification and data logic do not change." Regression tests asked
for: a junction or symlink pointing outside, a root reached through a junction, case.

- `scripts/cache_guard.py` gains `check_in(target, base)` / `problem_in`: the same lstat walk and
  resolved comparison as `check`, for a folder of the caller's choosing (the adapter's download
  cache is any folder: `tmp_path` in tests, `--cache-dir`, the default `<project>/.cache`).
  `check` is unchanged. The folders above `base` are not walked (documented).
- `adapter.py`, `discard_if_incomplete`: the scope (resolved path under the resolved cache root)
  and the completeness check are as before; the deletion goes through `check_in` on the literal,
  unnormalized absolute path; a refusal raises `DataError` (so `download_checked` never returns an
  incomplete file as complete). `download_checked` now hands the literal path to it and still
  returns the resolved path. The guard is loaded by path from `scripts/` (not in the wheel:
  `pyproject.toml` packages only `src/refute`); absent, a deletion fails closed with `DataError`.
- `verify_locked_tags.py`: the `--remove-worktrees` loop moves into `remove_worktrees(tags)`, which
  calls `cache_guard.problem(worktree, inside=<WORK relative to ROOT>, root=ROOT)` before
  `git worktree remove --force`, and reports a refusal. The worktree creation check (`inside_work`
  in `make_prepare`) and all verification logic are unchanged. `ROOT` and `WORK` are read at call
  time (tests monkeypatch them).
- An experiment on this machine (Windows 11, git 2.55.0.windows.3): `git worktree remove --force`
  of a worktree holding a junction to an outside folder exits 0, leaves the junction (and so the
  worktree folder) in place, and does not touch the outside folder. The guard therefore checks the
  worktree's own path, not its descendants; a test records the behaviour on both platforms.

The threat the guard covers is the agent's own mistake, not a deliberate attacker; races between
check and deletion are out of scope (the docstring says so). The tools run on Windows (Python
3.13); the tests also run on Linux in CI (symbolic links there; junction tests skip off Windows).

## Questions

1. **e5b895de.** Are the two fixes correct and complete: can a case or short-name variant, or a
   root reached through a link, still pass `check`?
2. **`check_in`.** For any input (relative, absolute, `..`, `.`, `:`, empty, a trailing dot or
   space, a case or 8.3 variant, a missing component, an lstat error, a base that is or is not a
   link), can it allow a deletion outside `base`, or of a path crossing a link below `base`?
3. **The adapter.** Is its data logic unchanged (which files are in scope, which are judged
   complete, what `download_checked` returns or raises apart from a refusal)? Is a refusal ever
   read as "complete"? Is loading `scripts/cache_guard.py` by path from `src/` acceptable, and is
   failing closed when it is absent the right default? Say plainly if this should move into `src/`.
4. **verify_locked_tags.py.** Is only the removal changed, and is the removal now guarded for
   every worktree it can remove? Is relying on git not following links inside the worktree sound?
5. **The tests.** Do they exercise the named cases and fail if either tool regressed to resolving
   before checking? Is anything created or deleted outside each test's temporary folder?

Classify each finding **fail-open** (allows a deletion the rule forbids), **data-logic change**,
or **fail-closed** (refuses something harmless), and say whether it is inside the threat model.

## Answer format

First line exactly one of `APPROVE` or `FIX_REQUIRED`. `FIX_REQUIRED` only for a fail-open result
inside the threat model, a data-logic or verification-logic change, or a broken tool or test;
mark each such finding **blocking**. Then the five answers, each with file:line evidence. Under
800 words, in English.
