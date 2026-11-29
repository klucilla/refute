SURVIVED

1. **Non-blocking. Test 9 now isolates the guards.** The minimum-baseline fixture has 9 baseline cadences out of 21 valid points. The zero-variance and overflow fixtures each have 12 out of 24. I verified that all four grids retain exactly three bins in each case, so the bin-count guard can no longer mask these checks. [Fixtures](C:/Projetos/refute/tests/test_v0513_sc3.py:165) · [Assertions](C:/Projetos/refute/tests/test_v0513_sc3.py:586)

2. **Non-blocking. The B1 freeze is complete.** All 14 recorded sizes and SHA-256 values match the committed files, including the new #227 manifest (`60cf99b3…ba84`). The corrected tail split and all 16 original assertion IDs are intact. [Freeze record](C:/Projetos/refute/tests/v0513_sc3_freeze.json:9) · [Tail calculation](C:/Projetos/refute/docs/validation/v0.5.13/tools/m227_sc3_expect.py:688)

3. **Non-blocking. Round 3 stayed in scope.** The commit diff contains only the Test 9 changes, the freeze tool and record, and review documents. The independent oracle, seeds, golden captures, eight replacements, historical #227 artifacts, and `src/` are unchanged. [Guard changes](C:/Projetos/refute/tests/test_v0513_sc3.py:573) · [Freeze tool](C:/Projetos/refute/docs/validation/v0.5.13/tools/sc3_freeze.py:20)

4. **Non-blocking. The saved JUnit evidence matches §6.** I recounted exactly **34 expected failures** (26 new and eight replacements), **154 passes**, and zero errors or skips. The round 3 oracle swap passed all **42** tests in the changed module. The eight unchanged replacements passed in the round 2 swap. I verified the saved reports without rerunning the suite. [Before-code JUnit](C:/Projetos/refute/.cache/v0513/junit-ax4-before-code-r3.xml:1) · [Round 3 swap](C:/Projetos/refute/.cache/v0513/junit-ax4-t9swap.xml:1) · [Round 2 swap](C:/Projetos/refute/.cache/v0513/junit-ax4-swap-r2.xml:1)

