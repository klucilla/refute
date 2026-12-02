Round 5, a check only (same read-only rules). The checkout under review now sits at commit `706a7e76444dea56311f3af8cdc6eb6d201720f4` (detached; check with `git rev-parse HEAD` and stop if it differs). Read `git diff d35787d5 706a7e76 -- docs/validation/v0.5.18 tests/test_v0518_d1_tools.py`: your round 4's fixes, applied with your texts where you gave them, plus one change that is not your text: `geometry-1`'s pin in `runlog18.py` now covers, in `sim18.py`, only the functions `geometry-1` called and every module-level import and assignment, compared by source with the file at the head where it ran (`source_parts`), because your fixes change `sim18.py` after `geometry-1` ran (D1 record §8, errata entry of 2026-12-02).

Check, by number:

1. Are your round 4 items 1 to 5 applied as you required (file and line), with nothing that changes a rule, threshold or case list beyond them?
2. Is the `geometry-1` pin sound: would any change to code `geometry-1` executed (directly or through the module's top level) pass it unnoticed? Name the gap and the exact fix if so.
3. Do `nrr5.py`'s `_collect`, `stage_b` (arrays from Stage A) and `summarize` (baseline from Stage A, correction 5 from Stage B, missing rows lost) preserve the three Stage A stops and NR-R5's "once" rule?
4. Do `sim18.arm_variances` and the R1/identity changes in `occurrence` and `tally` match your item 3 and item 4 texts?

Do not reopen the design. Answer in English, short. First line exactly one of `CHECKED` or `FIX_REQUIRED`. Then the four numbered answers, each at most three lines, with file and line, and for each needed fix the exact replacement text.
