## 1. Verdict

`NOT_APPROVABLE`

Rules 1 and 2 are sound as written, and every numerical claim I recomputed holds. The four blocking items are text-only: none changes κ, K, the floor, a cell or a threshold.

## 2. Blocking items

**B1. Decision B cannot be carried out as written, and what it yields can be made vacuous.**

- **Location:** `correction-3-r3.md`, line 421 (section 6), with lines 424, 427 and 546.
- **Problem:**
  - `code/m227_expect.py` (lines 626 to 661) derives `sigma_r`, `sigma_odd`, `sigma_even` and `oe_box` from one noncentral chi-square law of grid 0's `Q₀`. It has no law for `max(R_0, shift mean)`.
  - "The same independent generator" therefore needs a new derivation, and the correction fixes no rule for it.
  - The frozen `sigma_r` intervals are `[0, upper]`, and rule 2 only raises `σ_r²`. Any upper bound, however loose, passes. So does an implementation that ignores the shifts.
  - The generator is the tool of #227's met record, and the tests' freeze (line 416) does not name the re-derived manifest.
  - #227's fixtures have one σ on every cadence (`m227_expect.py`, lines 7 to 9), so the set of changed assertions can be fixed now, by rule: 16 of the 86 F1 assertions.
- **Exact replacement text** for line 421:

  > - **Derived again:** every F1 assertion of #227's manifest (`docs/validation/v0.5.13/manifests/m227-manifest.json`) whose value this correction changes is derived again, by the corrected specification, by the method of the same independent generator (`docs/validation/v0.5.13/tools/m227_expect.py`), reading neither `src/` nor any oracle (`av1_rules.py` and the tests' correction-3 oracle included), as part of the tests that come before the code (section 8). The corrected code must pass them.
  >   - **Which ones, fixed here by the rules and by no computed value:** #227's fixtures have one σ on every cadence, so rule 1 caps nothing, and `s2`, `delta_odd` and `delta_even` keep their frozen intervals. Rule 2 changes the law of `sigma_r`, `sigma_odd` and `sigma_even` in C01, C02, C06, C07 and C08, and of `oe_box` in C02. These 16 assertions are derived again; the other 167 stay as they are.
  >   - **How:** `m227_expect.py` and #227's manifest are not edited. A new generator file, a copy of `m227_expect.py` changed only in its F1 noise law, writes a new manifest file holding the 16 under their #227 IDs. It keeps #227's frozen tolerance rule (the plan's item 4): the tail α = 2Φ(−5) per assertion, split equally over the assertion's components, exact quantiles, monotone propagation, and both readings of every tie, on each grid's edges. Each grid's `Q₀,j` is one component, with its own bins, count `M_j` and noncentral chi-square law. The upper bound of `σ_r²` is the largest of the four grids' bounds, because `max(R_0, mean) ≤ max_j R_j`. The lower bound of `sigma_r` stays 0. No other widening is allowed. If a grid of a #227 fixture has fewer than 3 bins, the generator stops and the maintainer decides.
  >   - **Frozen with the tests:** the new generator, the new manifest and its SHA-256 are in the tests' push and under its freeze. Nothing of them changes after it.
  >   - **A declared limit:** these intervals bound `sigma_r` from above only, so they do not distinguish rule 2 from the current grid alone. Rule 2 is tested by tests 5 and 6 of section 8, not by #227's assertions.

**B2. AV1's seeds and inputs are missing from S2's disjointness design.**

- **Location:** lines 433 to 436, 443 and 448 (section 7).
- **Problem:**
  - Revision 3 adds AV1 to the known results but not to S2's freeze.
  - AV1 built and scored 13,200 cases with Part S's generators (seeds 227,000,000 to 227,035,299).
  - The identity catalogue authorized at line 448 names only S's and AU3's hashes, so adding AV1's would be an unauthorized infrastructure change, and omitting them leaves a gap.
  - The ranges are numerically disjoint (I checked), so this is a defect of the text, not of the seeds.
- **Exact replacement text:**
  - Insert after line 435:

    > - AV1's 227,000,000 to 227,035,299 (four U cells; nulls at +0 and red controls at +5,000 per cell);

  - Line 443 becomes:

    > - Manifest S2's freeze checks the ranges for disjointness against every prior range and record before any F1 call: AU3's range and its 6,000 input hashes, AV1's range and its 13,200 input hashes, and the seeds of every test fixture and timing run of this correction included.

  - Line 448 becomes:

    > - S's 36,000 input hashes, AU3's 6,000 and AV1's 13,200 are added to the identity catalogue that S2's freeze checks for collisions;

**B3. The floor is not listed among the post hoc, unsourced choices, and S2's record is not required to carry the declared limits.**

- **Location:** line 210 (section 3), line 277 (section 4), and section 7 after line 474.
- **Problem:**
  - Lines 210 and 277 list κ and K as post hoc with no source. The floor is omitted.
  - The floor was chosen knowing, by section 5's arithmetic and the r1 reviewer's check, that the plain shift average is expected to fail the aligned null (about 39 of 3,000). I found no published precedent for it.
  - It is the one choice that decides a cell. AV1's cases confirm it: in the aligned cell the shift mean averaged 0.69 of `R_0` and exceeded it in 0 of 3,300 cases.
  - Line 251 discloses the coincidence of origin, but nothing makes S2's result carry it. The project's rule is "carry applicable limits" (`excerpts/CLAUDE.md-process-diet-2-item-4-L89-112.md`).
- **Exact replacement text:**
  - Line 210 becomes:

    > - **The values κ = 100 and K = 4, and the floor `max(R_0, shift mean)`, are the project's choices, made post hoc** (section 4). No source gives them.

  - Insert after line 278:

    > - **The floor is post hoc too.** It was chosen knowing AU3's result, the reviewer's check and the arithmetic of section 5, by which the plain shift average is expected to fail the aligned-block null. It rests on the property above (no added rejection on unchanged weights), not on a source or on real data.

  - Insert after line 474:

    > - **The limits S2's result carries,** in its record and in every later result that cites it: (1) the aligned-block cell is assessed with an estimator grid that shares the generator's block origin (`t_min`), and by section 5 the shift average alone would see 0.6875 of the needed variance there; (2) the white-only regression of the seven families is unmeasured under the corrected F1 (A1, A′); (3) the cap's declared limits of section 5; (4) F1's calibration is unestablished for block-like noise whose phase against the grid and against the transit windows differs from the two cells'.

**B4. The described tests miss three implementation errors.**

- **Location:** section 8, test 6 (lines 529 to 535).
- **Problem:**
  - **The origin.** An implementation that takes `t_min` over the baseline times, not over the valid times, passes every listed test if the earliest cadence of the fixtures is a baseline cadence.
  - **The clipping.** One that clips each `R_j` before averaging passes line 533 on the block fixtures, where every `R_j` is positive.
  - **The final values.** No test compares the final `sigma_r`, `sigma_odd`, `sigma_even` and `oe_box` with the oracle: test 5 lists intermediates only.
- **Exact replacement text:** append to test 6:

  > - **The origin:** on a fixture whose earliest valid cadences are not baseline cadences (`d(t, 0) ≤ T` at `t_min`), every grid's origin is `t_min + j·T/4` with `t_min` the minimum of the valid times, not of the baseline times. The fixture is built so that the two readings put at least one cadence in different bins of grid 0 and give different `red_r0`.
  > - **The clipping:** on three fixtures fixed by seed, where (i) `R_0 < 0 <` the shift mean, (ii) at least one `R_j < 0` while the shift mean is positive and above `R_0`, and (iii) every `R_j < 0`: `red_r0` and `red_shift_mean` are the unclipped values, and `σ_r²` equals `max(0, max(red_r0, red_shift_mean))` and the oracle's, to the stated tolerance. A mean of clipped `R_j` must fail (ii).
  > - **The final values:** on every fixture of tests 5 and 6, `sigma_r`, `sigma_odd`, `sigma_even` and `oe_box` equal the independent oracle's, to stated tolerances.

## 3. Non-blocking items

1. **Lines 387, 389 and 394 are stale after AV1.**
   - "How often a change happens is not measured" contradicts line 156.
   - "Stated before any run" was true of revision 2 only.
   - The floor's bias is measurable from AV1's cases. Mean `σ_r²` rose 0.73 % (AR(1) 1 h), 0.14 % (6 h), 0 % (aligned) and 37 % (anchored), at about 487 bins.
   - The bias is not bounded for short baselines: it should grow roughly as one over the square root of the bin count.
2. **Line 229, the invalid index.** The reason is not the only field that changes. Today that record has coverage 0 and empty metrics (`screen_d5.py`, line 256); the new path would carry the coverage and `dropped`/`valid`. State the record's form.
3. **Lines 504 and 512, tolerances.**
   - AV1's oracle differs from `src/` by up to 1.7e-13 in `σ_r²`, so "equal the oracle's" needs a tolerance.
   - Bit-identity of `max(0, red_r0)` forces grid 0 to keep the current summation order. That conflicts with the "vectorized bins" scenario of line 487 unless grid 0 keeps its loop.
4. **Lines 208 and 249, Pont et al.**
   - The quotation and section 2.6 are right, and the `V(n)` model is stated in section 2.9 (arXiv text, fetched 2026-11-28).
   - Pont et al. take the variance of sliding means at every position. They do not average four moment estimates. "Is Pont et al.'s sliding window taken at four positions" should read "approximates".
5. **Line 202, `trimWeights`.** The quotation is right, but that function also redistributes the trimmed weight to the untrimmed observations, which rule 1 does not.
6. **Missing sources.** I verified both leads below from `external/literature-review.md`; its other leads I did not.
   - NAEP 2015 trims weights above a multiple of the group's median weight (3.5 and 4.5). It is the direct precedent for rule 1's form, and it shows κ = 100 is far looser than survey practice.
   - Hartman and Bakos (2016) describe the single binning at the transit duration and say nothing on where the bins start.
7. **Lines 291 to 298, the K criterion.** It holds for the plain shift average (I reproduced 12.5 %, 5.56 % and 3.125 %). With the floor, rule 2's output still depends on phase, from 0.656 to 1.0 of the block variance.
8. **Line 424** lists `s2`, `delta_odd` and `delta_even` as at risk. With one σ per fixture, no rule changes them.
9. **Section 7** does not say that S2's manifest cites Part S's failure, AU3 and AV1 as earlier attempts on the same question (Process diet 2, item 4).
10. **Line 164.** `charter/amendment-7.md` is headed "proposed", and no AU decision is in the package, so AU2 to AU5 could not be checked.

## 4. Choices for the maintainer

1. **The floor.**
   - **My reading:** it is disclosed, and partly justified. Its real property is one-directionality: no new rejection on unchanged weights, so old null counts stay upper bounds. Its effect on the gate is one synthetic cell type, which passes because the generator and the estimator share `t_min`. It has no real-data rationale.
   - **Keep it (as written).**
     - The aligned cells are expected to pass (AV1: 10 nulls, 292 red controls in U).
     - The bias on stationary noise is small on this geometry (0.7 % or less).
     - Risk: a pass that does not generalize; B3's limit label answers it.
   - **The plain K = 4 mean.** Better grounded (Pont et al.), but under the frozen rule the aligned B6 null is expected to fail (about 39 of 3,000), so #224 stays unmet for certain.
   - **A mean over all offsets.** The best-grounded form, with no K. It sees 2/3 of the block variance, so the aligned cell fails the same way and the anchored cell sits at about 0.93. It costs more bin work.
   - **The maximum over shifts.** The anchored red control is expected to fail (about 278 of 300).
   - No option calibrates block noise in general. Rule 2 gives about 0.69 of the needed variance when the windows match the blocks and the grid does not, and up to twice the needed variance in the opposite case.
2. **Running S2 knowing the chance of a second failure.** From the U rates of Part S and AV1, a correctly behaving F1 still has roughly a 10 to 20 % chance of failing at least one of the 20 criteria by chance. This is my estimate, not a derivation.
   - Null rate about 0.37 %: about 1 % per cell of exceeding 19.
   - Red controls at AR(1) 1 h scored 286 to 291 of 300: 1 to 7 % per cell of falling below 281.
   - Line 472 handles a failure correctly. The risk is the pull towards a third attempt.
3. **A′ (already decided).**
   - After adoption no white-only result describes the code in any family.
   - Rule 2 can only lower white-control power, and M2's margins were wide (285 to 297 of 300).
   - A white-only run would remove the limit, at its own authorization and cost.
4. **B (already decided).** Even with B1's text, the re-derived #227 assertions cannot detect a missing rule 2. Accept that as a declared limit, or ask for a two-sided assertion on a red-noise fixture.

## 5. What I checked and did not check

**Checked:**
- All 49 SHA-256 values and byte counts of `MANIFEST.md`; no unlisted file.
- Section 1's Part S table against `s3-result-s.json`, and the M2, control and AU3 figures against their records.
- AV1, recounted from the 13,200 rows of `av1-check-cases.json`:
  - every count, median and `not_assessed`;
  - the 1,529, 1,513, 0 and 3,000 cases where the shift mean exceeded `R_0`;
  - no case accepted by the current code and rejected by rule 2;
  - the 1.7e-13 agreement and equal `s2`;
  - seeds, distinct inputs and zero capped cadences.
- The arithmetic:
  - the K criterion;
  - 0.715, 0.6875, 0.96 and 1.40;
  - the g bounds 0.83 and 1.34 and the expected counts;
  - the white part (2.5 % and 1.8 %);
  - the cap's shares (0.282 %, 57.1 %, 0.494 %, 17 %).
- Code claims: `_noise_f1` called only at line 278; `_noise` at line 151; `_as_index`'s two refusals; the weight ratios of `m1_common.sigmas`; `av1_rules.py` against the text of section 4.
- Decisions A′ and B against `maintainer-decisions-AV.md`: recorded faithfully. AV1 is described as exploratory, post hoc and deciding nothing.
- The charter's step 3, exit criterion 3 and stops 3 to 5, and Process diet 2 items 2, 4 and 7. Beyond B2 and B3 I found no weakened safeguard.
- Sources fetched on 2026-11-28: Pont et al. (arXiv), `svyweight::eff_n`, `survey::trimWeights`, Astier et al. section 6.1, Carter and Winn (abstract), NAEP 2015, Hartman and Bakos.

**Not checked:**
- The exact M1 geometry (`synthetic.py` is not in the package); no simulation was run.
- B6 under both rules: no project record exists.
- Elliott (2009) at the PubMed URL and the ADS page: both fetches failed.
- Kish (1965) itself, and the other leads of the literature review.
- Commit SHAs, issue comments, Codex's rounds, decisions AU2 to AU5, `probe_m227.py`, `s3_gate.py`, the count of 183 at its source.
- Any real light curve.
