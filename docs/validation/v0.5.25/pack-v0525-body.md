PACK-V0525 (v0.5.25, #218): the `replicate` pack, the first commit in `src/` and `pyproject.toml`

**The reads.** I filled in READ-V0525-PDF (comment 7674444411) and READ-V0525-SCRIPT (comment 7674450880) by editing them after they were posted, only to add the date and the answers. The final version of each is my read: 112 "yes", no "no". They are stored in `docs/validation/v0.5.25/` with SHA-256 `eadd97ef184bdb42b5aa4d1bcd4d1e9a88e35b6b96c628dcab9c658479aa8369` and `9269049c43c7a40e090279402f6ec6fb78e70bf038c1a7cffd0157565ff3e77b`.

**The diff.** `docs/validation/v0.5.25/pack/replicate-pack-v4.diff` at commit `d26292e2ebe452aa9a0d8dac0dd10276a23d71f3`, 1,202 lines, SHA-256 `c7f9ef77f43a316c83880ede7bc38d6d4c01e86a556c8365e654becfd7383b33`. Eight files:
- `src/refute/packs/replicate/__init__.py`: new, +148. It only resolves and validates a claim. The test plan is `runner: local`, `inputs`, `comparator`, `pins` and `author_commit`, all required; v0.5.24's `launcher` and `lock_spec` are dropped.
- `src/refute/core/claim.py` (+58 -12), `src/refute/core/codehash.py` (+93 -17) and `src/refute/core/lock.py` (+27 -8), for every pack: what cannot be read, listed or loaded is a managed failure in `refute lock` and `refute verify`, as condition C-10 asks, and never hides a change (`TAMPERED`, not `FAIL`); a key written twice in a claim is refused.
- `pyproject.toml`: +1, the entry point. No dependency changes.
- `docs/lock-format.md`: +8 -1, these rules.
- `tests/test_replicate_pack.py`: new, +409. `tests/test_claim_lock_faults.py`: new, +267.

**Codex's reviews** (`gpt-6.3-astra`, read-only, one pass each). Each refused the version it read:
- Version 1: three blocking findings, fixed.
- Version 2: two blocking findings, fixed.
- Version 3: `NOT READY`, five blocking findings, all in the core as it is on `main`. Fixed in this version, with 26 test cases that failed before:
  - B1: a key written twice in the claim was dropped without a word, and the claim still passed.
  - B2: some invalid claims raised an exception and hid a changed attachment.
  - B3: a TESS targets file that could not be read or parsed raised an exception.
  - B4: a source directory that could not be listed was left out of the code hash.
  - B5: one unreadable code file hid a change in another.
- Its three non-blocking findings that ask for a change are in the backlog, not fixed.

**No review has read this fourth version,** by my decision: the freeze review, which covers the whole frozen commit, checks these fixes.

Answers, fixes and evidence:
https://github.com/klucilla/refute/blob/d26292e2ebe452aa9a0d8dac0dd10276a23d71f3/docs/validation/v0.5.25/pack/codex-answer-v3.md
https://github.com/klucilla/refute/blob/d26292e2ebe452aa9a0d8dac0dd10276a23d71f3/docs/validation/v0.5.25/pack/codex-answer.md
https://github.com/klucilla/refute/blob/d26292e2ebe452aa9a0d8dac0dd10276a23d71f3/docs/validation/v0.5.25/round-review-hp-2/README.md
https://github.com/klucilla/refute/blob/d26292e2ebe452aa9a0d8dac0dd10276a23d71f3/docs/validation/v0.5.25/pack/README.md

**Evidence** (JUnit XML, a disposable clone with the diff applied): the pack's tests, the new ones and those of locks and claims: 993 tests, 0 failed, 3 skipped. The 10 locks of the repository give the same result in `refute verify` with and without the diff. The whole suite was not completed with this version: 106 of its 237 files ran, with 4,851 tests, 0 failed and 65 skipped after a repeat of one file. They include every test file that names the claim, lock or code-hash code; those that reach it only indirectly may be among the rest, which passed with version 3. The full matrix of the CI runs after the commit.

**`uv.lock` does not change:** SHA-256 `2904ed3fe90dce932fc9b40e0db780bd1b0e9251a1a8590c410501112da78d24` before and after, and `uv lock --locked --offline` passes with the diff applied.

**What lands:** one commit that applies the diff verbatim and changes only these eight files, checked against the diff; then `scripts/ci_evidence.py <that commit> --level full`.

**Approval:**
1. I confirm that the final, edited versions of the two comments above are my reads. **Approved.**
2. I approve the first commit in `src/` and `pyproject.toml` of v0.5.25: `docs/validation/v0.5.25/pack/replicate-pack-v4.diff`, SHA-256 `c7f9ef77f43a316c83880ede7bc38d6d4c01e86a556c8365e654becfd7383b33`, applied verbatim, its changes to `src/refute/core/` and `docs/lock-format.md` included. **Approved.**

Not approved by this comment: the lock, E4, the run, any dependency change, any publication.