# Codex, AX4 round 3 (the last): the fixes after round 2

Same task and rules (read only, no network). Your round 2 answer:
`docs/plans/v0.5.13-spec-correction-3-r4/codex-ax4-r2-answer.md` (WEAKENED, 2 blocking). The fixes
are in the last commits on main (`git log -3`):

1. **Finding 1 (test 9).** `clustered_input` puts the baseline in three clusters (offsets 0.45 to
   0.6 in bins 0, 1 and 2), so every grid holds 3 bins of 3 or 4 points: the minimum-baseline case
   has 9 baseline cadences and 21 valid points; the s2 = 0 and non-finite cases have 12 baseline
   cadences. The test now also asserts, for those three cases, at least 20 valid points and 3
   retained bins on every grid (`grids_hold_three_bins`), so no grid guard can give their reason.
2. **Finding 2 (the freeze).** `tests/v0513_sc3_freeze.json` (unit `sc3-freeze`, tool
   `docs/validation/v0.5.13/tools/sc3_freeze.py`) records the SHA-256 and size of the 14 frozen
   files, the new #227 manifest included (SHA-256 60cf99b3...ba84), before the push.

After the fixes, the local JUnit of the F1 test files gives exactly the 34 expected failing IDs
(`.cache/v0513/junit-ax4-before-code-r3.xml`, equal), and under the oracle swap the 42 tests of
`tests/test_v0513_sc3.py` pass (`.cache/v0513/junit-ax4-t9swap.xml`).

Check that the fixes are correct and complete and that nothing else changed. Then give your final
verdict on the whole of AX4's tests, oracle, generator and records: `SURVIVED`, `WEAKENED` or
`REFUTED`, with numbered findings, blocking or not, with file and line.
