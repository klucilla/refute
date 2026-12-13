# The `replicate` pack as a patch, for its own decision (block HP, 2026-12-13)

Charter, section 10; condition C-10. **Nothing here is applied:** `src/` and `pyproject.toml` are as they were. The first commit in `src/` needs
the maintainer's approval of [`replicate-pack-v3.diff`](replicate-pack-v3.diff), with Codex's review (Process diet 2, item 2).

| Patch | SHA-256 | Lines | State |
|---|---|---|---|
| [`replicate-pack.diff`](replicate-pack.diff) | `25d1a0321a71e65ebeb275ed9f63e3e7042edae5efa6fc350d480a9bc9d4d95c` | 437 | reviewed on its own: `NOT APPROVABLE`, five findings |
| [`replicate-pack-v2.diff`](replicate-pack-v2.diff) | `1a7856bdf045d8a7390f9a4f3c9f3c1b5051a8e07437f06f7b50267955cc3e4f` | 545 | read by the [round review](../round-review-hp-2/README.md): the five closed, two new blocking ones |
| [`replicate-pack-v3.diff`](replicate-pack-v3.diff) | `79087d6236041f99f4b95ab92b9ed0baf74afc15e71c7528b5e7c3682117cab1` | 659 | those two fixed; **the one to approve** |

**No review has read version 3.** The block has one pass of each review. What changed from version 2 is in `src/refute/core/lock.py` and in seven
new test cases; the freeze review covers the whole frozen commit.

## What version 3 changes

| File | Change |
|---|---|
| `src/refute/packs/replicate/__init__.py` | new, +148. It only resolves and validates a claim; no run-time component runs |
| `src/refute/core/lock.py` | +18 -7. In `refute lock` and `refute verify`, a file that cannot be read is a managed failure with the reason; and a claim that cannot be loaded no longer stops the comparison of the attachments and the code, so `TAMPERED` keeps its precedence |
| `src/refute/core/claim.py` | +2 -2. A claim file that cannot be examined is a claim error, where it raised |
| `pyproject.toml` | +1, the entry point |
| `tests/test_replicate_pack.py` | new, +409, synthetic and offline |

**The change in the core is for every pack.** A locked claim that no longer loads was always `FAIL`; with a changed attachment or changed code it
is now `TAMPERED`, as `docs/lock-format.md` says. Nothing that was not `PASS` becomes `PASS`.

**Against v0.5.24's pack** (`calibration/v0.5.24/replicate-pack.diff`): the fields `launcher` and `lock_spec` are dropped, because this phase has
neither, and nothing is added. The test plan is `runner: local`, `inputs`, `comparator`, `pins` and `author_commit`, all required. The pack no
longer looks at the attached files; the lock and verify scans do. v0.5.24's claim, never locked, no longer loads, for exactly the two dropped fields.

## Codex's review of version 1 (one pass)
`gpt-6.3-astra`, effort high, sandbox read-only, at `0654d8cc2e9e52a3c72f3075a913d48f3f21f1f8`, thread `01a2700e-3e87-7b31-b862-4f136ddcdcae`:
[prompt](prompt.md), [answer](codex-answer.md), as given except for the end of the file. A first start (thread `01a2700d-aeb2-7ac1-9e3d-0f1ebda9f0cc`) was stopped
by the agent within a minute and gave no finding: its checkout was an older commit, without the patch.

| # | Finding | Fix | Test that failed before |
|---|---|---|---|
| B1 | after a lock, an attachment renamed to another Unicode spelling, with no such file, still gave `PASS`. Opened by dropping the file check | a path not in NFC is refused by the pack | `test_another_spelling_of_an_attachment_never_passes` |
| B2 | a permission error on an attachment escaped `refute lock` | `core/lock.py` | `test_an_unreadable_attachment_is_never_locked`, two cases |
| B3 | a permission error on a claim that attaches itself escaped `refute verify` | `core/claim.py` | `test_a_claim_that_attaches_itself_and_cannot_be_examined_is_fail` |
| N1 | the missing-role test could pass for another reason | rewritten from a valid claim | - |
| N2 | the mixed-fault test did not look for the missing file | asserted | - |

B2 and B3, and the two findings of the round review, were in the core before this phase. They are in the patch because C-10 asks that an unreadable
attachment fail managed and never pass.

## Evidence (JUnit XML, a disposable clone with its own environment, Windows, Python 3.13)
Every case of the pack's tests is in [`junit-outcomes.csv`](junit-outcomes.csv), and every file of the suite in [`junit-suite.csv`](junit-suite.csv), each with the SHA-256 of
its XML. The XML files stay in `.cache/hp/`, not in git.

| Run | Tests | Failed | Skipped |
|---|---|---|---|
| version 1 with the tests of its review | 63 | 4 (B1, B2 twice, B3) | 0 |
| version 2 with the tests of the round review | 70 | 7 | 0 |
| version 3, the pack's tests | 70 | 0 | 0 |
| version 3, the whole suite, 236 files | 7,105 | 0, **after a repeat of four files** | 111 |

**The repeat.** In the run of the whole suite of version 3, five tests of `test_v052_driver`, `test_docker_backend` and `test_wp4_papers` failed and `test_v0511_identity` was stopped by the
run's time limit; the machine was loaded by another process. The four files were run again, four at a time, with the same patch: 159 tests, 0 failed. They had also
passed in the whole suite of version 2 (7,098 tests, 0 failed). Both runs are in the CSV.

**With each old defect put back into version 3,** the pack's 70 tests fail for it: fields not required (v0.5.24's B1) 6; trailing newline (its B2) 2; a `stat`
error that escapes (its B3) 5; no NFC check 1; v0.5.24's file check 2.

**No dependency change.** `uv lock --locked --offline` exits 0 without and with the patch, and `uv.lock` keeps the SHA-256
`2904ed3fe90dce932fc9b40e0db780bd1b0e9251a1a8590c410501112da78d24`, the one of `main`. `uv sync --locked --offline` reinstalled only `refute`, for the entry point.

**Where the clone was.** Version 3 and its suite: `5f8f36e2103fff2e2c7e24d1050490cee935c762`. Version 2: `3c180bec9aa6b99d19fb261af816ab23833a3cbd`. The first runs were at
`7a154ff3f5f04d6863a0726a03930c166db2abe3`, before the fix of `test_b3_one_launcher_at_a_time`, a test of v0.5.24 that did not wait for a file lock to be let go. Run alone there, it
failed 1 of 15 times with the patch and 2 of 75 without it; with the fix of `3c180bec`, 0 of 100.

## Limits
- `calibration/v0.5.25/` has no `claim.yaml` and no run script yet, so the pack was tested on synthetic claims only. The real one comes before the
  freeze review.
- The full matrix runs after the commit in `src/` (`scripts/ci_evidence.py <sha> --level full`).
- The NFC check is the pack's. The same gap in the core, for the other packs, is in [the backlog](../../../backlog/v0.5.25-pack-review-findings.md).
