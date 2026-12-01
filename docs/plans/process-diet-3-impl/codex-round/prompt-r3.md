# Round 3 (resumed; the last of this round): the fixes for your round 2 findings

You are still read-only: do not write, edit or delete any file, and run nothing that changes
state. Your working folder (the same path) is now a clean checkout of
`5245bd037a6028272bba8448a50545f1bf30d207`.

The fix is commit `5245bd03` (`git show 5245bd03`; your round 2 answer is stored in
`1b02cacf`). It touches only `scripts/lane.py`, `scripts/commit_checked.py`,
`.github/workflows/ci.yml`, `tests/test_lane.py` and `tests/test_lane_experimental_imports.py`.
The commit message lists what changed for each of your findings 2 to 7. The lanes are still not
in force.

This is the last round PD3-FIX-1 allows for this review. Judge blocking strictly by PD3-FIX-1
(D1, D2, D3) and the adopted text: a finding is blocking only if a safeguard is weakened, the
adopted text or a PD3-FIX-1 decision is not implemented, or the scope is exceeded. Name anything
that needs a repository setting or a decision of the maintainer (not a file change) as such.

## Questions

1. For each of your round 2 findings (2 to 7): fixed, or not, and why; is each reproduced case
   covered by a regression test that fails on the round 2 code?
2. Does `5245bd03` introduce a new way for a change to pass that should fail, or an error path
   that passes? In particular: Git's trailer parsing and the message assembly in
   `commit_checked.py`; the dedicated activation line and its parent rule; the opening-comment
   check; the timestamp rule at the opening instant; the wrapper's range rules and the
   `needs: [plan, lane]` of the test jobs; the stale-fork rule.
3. Scope: any file outside ADOPT-PD3 item 3's list (records aside), any dependency change, or
   `src/refute/experimental/`?

## Your answer

In English, at most about 800 words: a verdict on the first line (`APPROVE`,
`APPROVE_WITH_FIXES` or `BLOCK`), then each finding with file and line, a concrete failing case,
the fix, and whether it is **blocking**; then what you checked and did not check.
