## 1. Verdict

`NOT_APPROVABLE`

The cap itself is sound, minimal and correctly described: on my in-memory model it makes B6 behave like U. But the correction as written will very probably fail its own new measurement in one of the ten cells (`B6-blocks-anchored-0.001`), for a second mechanism that the cap does not touch and the text does not mention.

## 2. Blocking items

**B1. The anchored-block cell has a second failure mechanism, outside the hypothesis and the cap.**

- **Location:** `correction-3.md`, section 2 (lines 97 to 109), section 1 (after line 86), section 5 (line 177) and section 7 (line 224).
- **Problem:**
  - Part S has no U cell with block noise. The U-against-B6 contrast therefore isolates the heavy cadence only for the four AR(1) settings.
  - In my exploratory check (in memory, my own re-implementation and seeds, approximate M1 geometry), U itself fails the null rule under anchored blocks with the current estimator: 35, 40 and 34 rejections of 3,000 in three independent sets, against a limit of 19.
  - Capped B6 gives the same: 36, 38 and 34 of 3,000. The cap removes only the B6 excess (75 uncapped).
  - The likely cause: the blocks are offset by half a bin from the estimator's bins, so each bin mean averages two half blocks. The median σ̂_r is about 7.0e-4 against a true 1e-3, in U as in B6.
  - S2 as specified (same ten cells, same thresholds) is therefore expected to fail in that cell. Line 177 ("only the measurement of section 7 can say") and the hypothesis understate this.
  - My model reproduces the recorded Part S pattern for uncapped B6, and its six `Var_red` values equal manifest S's to five digits. Its block counts (502 and 514) differ slightly from the manifest's (503 and 516), so the numbers are indicative, not exact.

| Cell type | U, current: null / red | B6, current: null / red | B6, capped: null / red |
| --- | --- | --- | --- |
| AR(1), 3e-4, 1 h | 11 / 293 | 37 / 259 | 11 / 293 |
| AR(1), 3e-4, 6 h | 10 / 295 | 37 / 274 | 10 / 295 |
| AR(1), 1e-3, 1 h | 9 / 295 | 21 / 260 | 9 / 295 |
| AR(1), 1e-3, 6 h | 5 / 295 | 39 / 282 | 5 / 295 |
| Blocks aligned, 1e-3 | 8 / 296 | 43 / 277 | 8 / 296 |
| Blocks anchored, 1e-3 | 35 / 294 | 75 / 276 | 36 / 294 |

Null rejections are of 3,000 and red-control rejections of 300. U and B6 share each case's background, which is why the capped counts match U's.

- **Exact replacement text:**

  (a) Insert in section 1, after line 86:

  > **The blind reviewer's exploratory check** (2026-11-28; `exploratory`, `post hoc`, `method_status: not_validated`). It ran in memory and wrote nothing. It used the reviewer's own re-implementation of correction 2, revision 1, section 4, with and without the cap of section 4, on an approximation of the M1 geometry (37,440 cadences, 35,335 baseline cadences, 502 anchored and 514 aligned blocks; its six `Var_red` values equal manifest S's to five digits). Its seeds were the reviewer's (`default_rng([777002, cell, i])`, `[777003, i]`), never the project's streams, and no case of S or S2 was built or scored. Null rejections of 3,000 and red-control rejections of 300:
  >
  > | Cell type | U, current | B6, current | B6, capped |
  > | --- | --- | --- | --- |
  > | AR(1), 3e-4, 1 h | 11 / 293 | 37 / 259 | 11 / 293 |
  > | AR(1), 3e-4, 6 h | 10 / 295 | 37 / 274 | 10 / 295 |
  > | AR(1), 1e-3, 1 h | 9 / 295 | 21 / 260 | 9 / 295 |
  > | AR(1), 1e-3, 6 h | 5 / 295 | 39 / 282 | 5 / 295 |
  > | Blocks aligned, 1e-3 | 8 / 296 | 43 / 277 | 8 / 296 |
  > | Blocks anchored, 1e-3 | 35 / 294 | 75 / 276 | 36 / 294 |
  >
  > Two further sets of 3,000 anchored-block nulls gave U 40 and 34, and capped B6 38 and 34. The median estimated σ_r in the anchored cell was about 7.0e-4 against a generating 1e-3, in U and in capped B6 alike. These are hypotheses only; they are not the project's code or geometry.

  (b) Insert in section 2, after line 109:

  > **What this hypothesis does not cover.** Part S has no U cell with block noise, so the comparison of U with B6 isolates the heavy cadence only in the four AR(1) settings. In `B6-blocks-anchored-0.001` a second mechanism is likely, and it does not depend on the heavy cadence. The red blocks are offset by half a bin from the estimator's bins, so each bin mean averages two half blocks, and `σ_r²` is estimated near half the generating variance. The reviewer's exploratory check (section 1) shows it in U as in B6. The cap of section 4 does not address it.

  (c) Replace the last sentence of line 177 ("What this does to the rejection rates is open: only the measurement of section 7 can say.") with:

  > What this does to the rejection rates is measured only by section 7. The reviewer's exploratory check (section 1) suggests that capped B6 behaves as U does in every cell type, and that U itself exceeds 19 of 3,000 under anchored blocks.

  (d) Replace line 224 with:

  > - **If any required cell fails,** #224 stays unmet. The work returns to the charter's stop before anything advances to the panel.
  > - **Stated before the run:** by the reviewer's exploratory check (section 1), the cap alone is not expected to bring `B6-blocks-anchored-0.001` to 19 of 3,000 or fewer. No cell, threshold or rule changes for that reason. At adoption the maintainer chooses explicitly between:
  >   - (i) adopting this correction and running S2 as specified, knowing this;
  >   - (ii) returning this correction, before any S2 manifest exists, for a rule that also addresses the second mechanism, with its own known-results list and a fresh blind review.
  >
  >   Before that choice, one logged exploratory diagnostic may be authorized: U and B6 nulls under anchored blocks with the current `src/` and the real M1 geometry, on seeds disjoint from every recorded range and from S2's, reported as exploratory and post hoc.

**B2. The cap's bias when many cadences are capped, and its weakness on short baselines, are not declared.**

- **Location:** `correction-3.md`, section 5, line 178.
- **Problem:**
  - A capped cadence contributes `w̃_i σ_i² < 1` to `s²` in expectation, while the in-transit weights stay uncapped. With many capped cadences `s²` is biased low and F1 over-rejects.
  - My check, white noise only, with 40 % of cadences at σ0 and 60 % at 20 σ0: median `s²` fell from 1.000 to 0.701 (14,075 of 35,335 baseline cadences capped), and null rejections rose from 8 to 24 of 3,000.
  - None of the ten cells or seven families can show this: κ = 100 sits just above their largest ratio (90.25), and B6 has one capped cadence.
  - The single-cadence bound 100/(n_b + 99) is weak for short baselines: 92 % at n_b = 10.
- **Exact replacement text:** append to line 178:

  > **Declared limits of the cap.**
  > - (1) Each capped cadence contributes `w̃_i σ_i² < 1` to `s²` in expectation, so `s²` is biased low by about the capped fraction times `(1 − w̃/w)`, and the white term `s²/W_par` with it, since the in-transit weights are not capped. With many capped cadences F1 is anti-conservative. The reviewer's exploratory check (white noise only, 40 % of the cadences at σ0 and 60 % at 20 σ0) gave a median `s²` of 0.70 and 24 null rejections of 3,000, against 8 uncapped.
  > - (2) The measurement of section 7 has one capped cadence per B6 curve and none elsewhere, so it does not test this.
  > - (3) One capped cadence keeps a share of 100/(n_b + 99) of the baseline weight, which is not small for short baselines (17 % at n_b = 500).
  >
  > `baseline_points_capped` and both Kish values are recorded so that such inputs can be seen. F1's calibration on inputs with more than one capped cadence is unestablished.

**B3. The described tests do not catch a median taken over the wrong set of cadences.**

- **Location:** `correction-3.md`, section 8, item 4 (line 245).
- **Problem:**
  - `_noise_f1` receives the weights of all valid cadences and masks the baseline itself.
  - An implementation that takes the median over all weights passed in, not over the baseline, gives the same result on every M1 family and on B6. It passes tests 1 to 10 and S2, and differs only on other inputs.
- **Exact replacement text:** replace item 4 with:

  > 4. **The median.**
  >    - With an even baseline count whose two central weights differ, `median_b(w)` is their mean (as `numpy.median`), and the cap uses it.
  >    - **Its domain:** on a fixture where the non-baseline cadences (`d(t, 0) ≤ T`) are numerous and carry weights that move the median of all valid cadences away from the baseline's, `baseline_weight_cap` equals 100 times the baseline's median, not the all-cadence one, and `baseline_points_capped` differs between the two readings. A baseline cadence in a bin of fewer than 2 points is in the median.

## 3. Non-blocking items

1. **Line 140** is hard to parse ("`sigma_r`, for one, may stay at zero. So may the report-only `delta_odd`…"). Suggested: "Where a weight is capped, the recorded `s2`, `sigma_r`, `sigma_odd`, `sigma_even`, `delta_odd` and `delta_even` may change (`sigma_r` may also stay at zero)."
2. **Lines 188 to 192, open choice A.** A default by silence (A1) sits uneasily with the rule that each decision has its own explicit approval, and with the charter's "Retain the historical white-only regression", which for B6 would then be a record of the old estimator. I recommend an explicit choice at adoption. My check suggests low risk: white-only, capped B6 gave 15 null rejections of 3,000 against U's 15, with a largest OE difference of 0.009.
3. **Lines 213 to 216, S2's records.** Part S kept only `state`, `oe_box` and `reason` per case, which is why no attribution was possible. Add an authorized infrastructure change: each S2 row also records `sigma_r`, `s2` and `baseline_points_capped`, and the decision refuses unless the capped count is 1 in every B6 case and 0 in every U case. These stay report-only.
4. **Line 232, test 1.** It does not say how the "current code's" values are obtained. State that they are captured from `src/` at the named pre-change commit and stored exactly (for example `float.hex`). Add a U fixture with red noise, since the bit-identity claim of line 183 covers Part S's U cells. Require fixture seeds disjoint from every recorded range and from S2's.
5. **Lines 193 to 197.** With tests pushed before source and no `xfail`, the suite is red between the two pushes. State that the failing IDs on that commit, read from JUnit, must be exactly the listed set.
6. **Lines 135 to 138.** It is not stated whether the four new metrics appear in `not_assessed` records, which currently carry only `dropped` and `valid`.
7. **Line 162, alternative 2.** Its dismissal could cite the known result that supports it: correction 2, revision 1, section 1, where the unweighted red term gave S9.5 a sensitivity of 212 of 300. The appendix gives only provenance for that record.
8. **Lines 173 to 175.** The figures 57.1 % and 0.494 % imply a first bin of 76 cadences. My approximate geometry has 75, giving 57.5 % and 0.491 %. Test 2 should record the bin count as well as n_b.
9. **Line 197.** The count "183 frozen assertions" has no source in the package.
10. **Line 124.** The σ form of the rule is equal to the weight form only up to float rounding; the text rightly makes the weight form normative.
11. **Section 7** gives no CPU projection for the tests and S2 against the phase cap (AT3, the move from 8 to 12 CPU-h, is still pending).

## 4. What I checked and did not check

**Checked:**
- All 33 SHA-256 values of `MANIFEST.md` match the files.
- Section 1's Part S table against `s3-result-s.json`: all ten cells match.
- The U and B6 rows and flags against the appendix, and the fail counts against `v0.5.12-explore-candidate3.json`, `m2-summary.json` and `control-summary.json`: they match. The "15 % low" medians follow from the hypothesis (σ̂_r² ≈ σ_r²(1 + χ²₁)/2 has a median of 0.727 σ_r², so 0.853 σ_r).
- Code claims in `screen_d5.py`: `_noise_f1` is called only at line 278 by `_f1_box`; `_noise` is at line 151 and serves F2 and U1 (line 734); the OE numerator does not use `m_b`; `delta_odd` and `delta_even` do; the manifest S hash of `screen_d5.py` equals the packaged file's.
- Weight ratios from `m1_common.sigmas`: U 1, P2.4 5.76, S9.5 and P9.5 90.25, T2 and T6 in transit only. In my model no baseline weight exceeds 100 times the median outside B6, and the capped and uncapped results are identical value for value for U, S9.5 and P9.5.
- B6 arithmetic: share before the cap 1 − 3.53e-8, after it 0.282 %.
- Seeds: S2's 225,000,000 to 225,095,299 are disjoint from Part S's range and from every prior range manifest S lists (1 to 3,000; 100,001 to 103,000; 200,001 to 200,300; 500,001 to 800,300; 20,263,001 to 20,288,300; 9,900,001 to 9,900,020).
- Charter step 3's correction path, exit criterion 3, decisions AS1, AS5, AT1 and AT2, and Process diet 2 items 2, 4 and 7. Beyond B1 to B3 I found no weakened safeguard: thresholds, cells, rule, first results and stops are kept.
- The simulations described in B1, B2 and item 2, all in memory with nothing written.

**Not checked:**
- The exact M1 geometry (`synthetic.py` is not in the package), so the 57.1 % and 0.494 % figures and my simulation counts are approximate.
- The URLs and quotations of section 3 (no network).
- Codex's three rounds, the #227 assertions and their count, `s3_gate.py`, `tests/v0512_oracles.py`, and the earlier exploratory records (`explore-candidate.json`, `explore-candidate2.json`).
- Commit SHAs and issue comment numbers.
- Any real light curve.
