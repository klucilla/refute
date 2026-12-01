FAIL_OPEN

### 1. Root and absolute prefix

**Fixed.** `check()` now compares the literal and resolved roots exactly, so `Project → project` fails closed. `_relative()` also requires an exact prefix before rebuilding the target, closing the case-sibling substitution. [scripts/cache_guard.py:107](C:/Projetos/refute/.cache/ck/guard-checkout/scripts/cache_guard.py:107), [scripts/cache_guard.py:174](C:/Projetos/refute/.cache/ck/guard-checkout/scripts/cache_guard.py:174)

### 3. Adapter

**Fixed for the wrong-file deletion.** The adapter compares the resolved deletion target with the inspected path as exact strings before `unlink()`. A mismatch fails closed. [adapter.py:203](C:/Projetos/refute/.cache/ck/guard-checkout/src/refute/packs/tess/adapter.py:203)

**Fail-open against D1, with containment preserved.** `check_in()` compares the entire base for a case-only difference. A short-name alias in one component can mask a case mismatch in another. A read-only probe accepted `C:\PROGRA~1\GIT` as the base even though it resolves to `C:\Program Files\Git`. The adapter’s final identity check also permits this because both paths resolve to the same file. [scripts/cache_guard.py:243](C:/Projetos/refute/.cache/ck/guard-checkout/scripts/cache_guard.py:243), [adapter.py:207](C:/Projetos/refute/.cache/ck/guard-checkout/src/refute/packs/tess/adapter.py:207)

### 4. Worktree removal

**Partially fixed. The encoding regression is fail-open and inside the threat model.** The preflight detects ordinary ASCII case variants and fails closed on command errors. But Git for Windows emits UTF-8 paths, and `run()` decodes them using Python’s locale. On this machine that is CP1252. A read-only subprocess probe with `é` in the checkout path returned no variants for registered `WT-T1` versus requested `wt-t1`. On case-sensitive NTFS with `core.ignoreCase=true`, the leftover directory can then pass the guard and Git can remove the other registered worktree. Parse `--porcelain -z` without locale decoding and refuse unreadable output. [verify_locked_tags.py:235](C:/Projetos/refute/.cache/ck/guard-checkout/scripts/verify_locked_tags.py:235), [verify_locked_tags.py:257](C:/Projetos/refute/.cache/ck/guard-checkout/scripts/verify_locked_tags.py:257), [Git for Windows UTF-8 conversion](https://github.com/git-for-windows/git/blob/v2.55.0.windows.3/compat/mingw.c#L3479-L3489), [Git worktree selection](https://github.com/git-for-windows/git/blob/v2.55.0.windows.3/worktree.c#L222-L276)

### 5. Tests

**Partially fixed.** The descendant test now checks exit status, the same-`WORK` link catches premature resolution, and the root and adapter literal-path tests cover symlinks. The `core.ignoreCase=false` test registers only the exact spelling, so it cannot catch a regression in handling variants. [test_cache_guard_in_use.py:298](C:/Projetos/refute/.cache/ck/guard-checkout/tests/test_cache_guard_in_use.py:298), [test_cache_guard_in_use.py:358](C:/Projetos/refute/.cache/ck/guard-checkout/tests/test_cache_guard_in_use.py:358), [test_cache_guard_in_use.py:405](C:/Projetos/refute/.cache/ck/guard-checkout/tests/test_cache_guard_in_use.py:405), [test_cache_guard_in_use.py:434](C:/Projetos/refute/.cache/ck/guard-checkout/tests/test_cache_guard_in_use.py:434)

**Fail-closed test regression on case-sensitive NTFS.** The distinct-sibling branch expects `False`. Windows `Path` equality still admits that sibling to the scope check, so the exact-prefix guard raises `DataError` and preserves both files. The test should assert that Windows outcome. [test_cache_guard_in_use.py:249](C:/Projetos/refute/.cache/ck/guard-checkout/tests/test_cache_guard_in_use.py:249), [adapter.py:196](C:/Projetos/refute/.cache/ck/guard-checkout/src/refute/packs/tess/adapter.py:196)

Both hashes matched. Ruff, `git diff --check`, and collection of 203 tests passed. This read-only review did not execute the filesystem fixtures.