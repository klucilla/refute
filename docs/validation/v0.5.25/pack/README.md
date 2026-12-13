# The `replicate` pack as a patch, for its own decision (block HP, 2026-12-13)

Charter, section 10; condition C-10. **Nothing here is applied:** `src/` and `pyproject.toml` are as they were. The first commit in `src/` needs
the maintainer's approval of [`replicate-pack-v2.diff`](replicate-pack-v2.diff), with Codex's review (Process diet 2, item 2).

| Patch | SHA-256 | Lines | State |
|---|---|---|---|
| [`replicate-pack.diff`](replicate-pack.diff) | `25d1a0321a71e65ebeb275ed9f63e3e7042edae5efa6fc350d480a9bc9d4d95c` | 437 | reviewed by Codex: `NOT APPROVABLE` |
| [`replicate-pack-v2.diff`](replicate-pack-v2.diff) | `1a7856bdf045d8a7390f9a4f3c9f3c1b5051a8e07437f06f7b50267955cc3e4f` | 545 | with the five findings fixed; the one to approve |

## What v2 changes

| File | Change |
|---|---|
| `src/refute/packs/replicate/__init__.py` | new, +148. It only resolves and validates a claim; no run-time component runs |
| `src/refute/core/lock.py` | +6 -3. An attachment that cannot be read refuses the lock with the reason, where it raised |
| `src/refute/core/claim.py` | +2 -2. A claim file that cannot be examined is a claim error, where it raised |
| `pyproject.toml` | +1, the entry point |
| `tests/test_replicate_pack.py` | new, +337, synthetic and offline |

**Against v0.5.24's pack** (`calibration/v0.5.24/replicate-pack.diff`): the fields `launcher` and `lock_spec` are dropped, because this phase has
neither, and nothing is added. The test plan is `runner: local`, `inputs`, `comparator`, `pins` and `author_commit`, all required. The pack no
longer looks at the attached files: a missing file made `refute verify` answer `FAIL` before it could report another, changed file as `TAMPERED`.
v0.5.24's claim, never locked, no longer loads, for exactly the two dropped fields.

## Codex's review (one pass)
`gpt-6.3-astra`, effort high, sandbox read-only, at `0654d8cc2e9e52a3c72f3075a913d48f3f21f1f8`, thread `01a2700e-3e87-7b31-b862-4f136ddcdcae`:
[prompt](prompt.md), [answer](codex-answer.md), as given except for the end of the file. A first start (thread `01a2700d-aeb2-7ac1-9e3d-0f1ebda9f0cc`) was stopped
by the agent within a minute and gave no finding: its checkout was an older commit, without the patch.

| # | Finding | Fix in v2 | Test that failed before |
|---|---|---|---|
| B1 | after a lock, an attachment renamed to another Unicode spelling, with no such file, still gave `PASS`. Opened by dropping the file check | a path not in NFC is refused | `test_another_spelling_of_an_attachment_never_passes` |
| B2 | a permission error on an attachment escaped `refute lock` | `core/lock.py` | `test_an_unreadable_attachment_is_never_locked`, two cases |
| B3 | a permission error on a claim that attaches itself escaped `refute verify` | `core/claim.py` | `test_a_claim_that_attaches_itself_and_cannot_be_examined_is_fail` |
| N1 | the missing-role test could pass for another reason | rewritten from a valid claim | - |
| N2 | the mixed-fault test did not look for the missing file | asserted | - |

B2 and B3 were in the core before this phase. They are in the patch because C-10 asks that an unreadable attachment fail managed. **v2 was not
reviewed again in a round of its own**; the end-of-round review of this block read it.

## Evidence (JUnit XML, a disposable clone with its own environment)

| Run | Tests | Failed | Skipped | SHA-256 of the XML |
|---|---|---|---|---|
| the new tests on the first patch | 63 | 4 (B1, B2 twice, B3) | 0 | `8117cdd3274d83978ed19dc28211f2dc2beae1ae012438a998e9046c913a179b` |
| v2: the pack's tests and its neighbours (11 files) | 751 | 0 | 3 | `32a0494cd260a0671b67554b858bd92eb28794541cd0c70416dcabf9c94acbd3` |
| v2: the whole suite (236 files, one process each) | 7,098 | 0 | 111 | a list of 236 hashes: `2939484064851baa3928f812c9eb9bd5bd89e567d5de20aae1c175eb34ade627` |

**With each old defect put back into v2,** the pack's 63 tests fail for it: fields not required (v0.5.24's B1) 6; trailing newline (its B2) 2; a `stat`
error that escapes (its B3) 6; no NFC check 1; v0.5.24's file check 4.

**No dependency change.** `uv lock --locked --offline` exits 0 without and with the patch, and `uv.lock` keeps the SHA-256
`2904ed3fe90dce932fc9b40e0db780bd1b0e9251a1a8590c410501112da78d24`, the one of `main`. `uv sync --locked --offline` reinstalled only `refute`, for the entry point.

The clone was at `3c180bec9aa6b99d19fb261af816ab23833a3cbd`. The first runs there also failed `test_b3_one_launcher_at_a_time`, a test of v0.5.24. It failed without the patch
too (2 of 60 runs): the test did not wait for a file lock to be let go. That commit fixed the test (0 of 100 runs failed).

## Limits
- `calibration/v0.5.25/` has no `claim.yaml` and no run script yet, so the pack was tested on synthetic claims only. The real one comes before the
  freeze review.
- The suite ran on Windows with Python 3.13. The full matrix runs after the commit in `src/` (`scripts/ci_evidence.py <sha> --level full`).
- The NFC check is the pack's. The same gap in the core, for the other packs, is in [the backlog](../../../backlog/v0.5.25-pack-review-findings.md).
