> **English translation** of `gates-review-answer.md` (Brazilian Portuguese, stored unchanged in
> this folder; SHA-256 `cc4d941e0ce9ad6f4d6f60a412cf2686247b8c542ac025ed984f2bd1827b64f8`).
> Translated by the agent on 2026-11-30 under block BY (#218). The original is the record; where
> the two differ, the original prevails. Quoted English passages in the original (the paragraph for
> a charter in section 5) are kept as written. Its redesign is a proposal only
> (DIRECTION-2026-11-30, item 2).

# Statistical opinion: the gates of #224 (F1, the real-curve panel)

Read-only work on the checkout `451e93a9`. Nothing was written in the repository or on GitHub; the
scripts stayed in `/tmp/oc/`. **Every number computed below is `exploratory`**, under the
assumptions stated in each table.

## 1. Summary

- The null gate "≤ 3 of 1,000" fails a perfectly calibrated test 28.6 % of the time per class; with
  D3 (a), a perfect F1 passes the whole panel about 7 % of the time.
- The red control sized in reference sigma is attainable by an honest test only if the real
  variance in the window exceeds the reference by at most 22 %. Between 1.22 and 1.71 it fails the
  honest test and passes the one that underestimates the noise.
- The synthetic gates (≤ 19 of 3,000; ≥ 281 of 300) are well designed and can stay.
- I recommend keeping the same Wilson rule ("upper bound < 1 %") with n = 2,000 per class (≤ 11), the
  red control at 7.5 reference sigma and a 5 % budget for `not_assessed`.
- The change is post-result: it needs a new charter, a blind review and a measurement on new stars
  only (DEV-T positions 121 on).

## 2. Diagnosis of the gates

**The code's formulas** (`src/refute/packs/tess/screen_d5.py`, `_f1_box`):

- `var_par = s2 / W_par + sigma_r² / N_eff,par`
- `OE = |m_odd − m_even| / sqrt(V_odd + V_even)`; fails if `OE > 3`.
- `sigma_r² = max(0, max(R_0, mean_j R_j))`, estimated only on the baseline's bins, which enter the
  trend fit. The windows, masked from the fit, do not.

**The model used in the tables:** a Gaussian contrast; k = real variance / the variance F1 uses;
independent rows. The null rate: `p(k) = 2Φ(−3/√k)`, that is, 0.27 %, 0.62 %, 1.43 %, 3.39 % and
8.33 % for k = 1, 1.2, 1.5, 2 and 3.

**Origin of the constants (checked by calculation):**

| Constant | Rule that reproduces it | Remark |
| --- | --- | --- |
| 3 of 1,000 | largest count with a two-sided 95 % Wilson upper endpoint < 1 % | the rule reapplied at a smaller n |
| 19 of 3,000 | the same rule | adequate n |
| 281 of 300 | smallest count with a Wilson lower endpoint ≥ 0.90 | adequate n |
| 937 of 1,000 | 281/300 in proportion | the Wilson rule at n = 1,000 would give 919 |

The two real gates were derived in different ways, and both came out tighter than the synthetic
ones.

**The null gate: probability of passing**

| k | Real, ≤ 3 of 1,000 | Synthetic, ≤ 19 of 3,000 (one cell) | Synthetic, ten cells |
| --- | --- | --- | --- |
| 1 (calibrated) | 0.714 | 0.9997 | 0.997 |
| 1.2 | 0.136 | 0.605 | 0.007 |
| 1.5 | 0.0003 | 0.00003 | ~0 |
| 2 and 3 | ~0 | ~0 | ~0 |

- The real gate has power to spare, but it rejects the good test 28.6 % of the time per class (49 %
  for both).
- The panel failed with 51 and 79, far beyond any reasonable tolerance; the failure is not an
  artefact of the "3".
- If the calibration varies from star to star (a log-normal factor, median 1, standard deviation 0.2
  in ln k), the chance of the test "calibrated at the median" falls from 0.71 to 0.49; with 0.4, to
  0.15 (simulation, 6,000 repetitions). Near 3 sigma, a 20 % error in the variance multiplies the
  rate by 2.3.

**The red control.** With a = σ_real/σ_ref and b = σ_F1/σ_ref, the rejection rate is
`Φ((5 − 3b)/a)`.

| k | Honest F1 (b = a = √k): rate; P(≥ 937) | F1 that underestimates (b = 1, a = √k): rate; P(≥ 937) |
| --- | --- | --- |
| 1 | 0.977; 1.000 | 0.977; 1.000 |
| 1.2 | 0.941; 0.737 | 0.966; 1.000 |
| 1.5 | 0.860; 0.000 | 0.949; 0.957 |
| 2 | 0.704; 0.000 | 0.921; 0.034 |
| 3 | 0.455; 0.000 | 0.876; 0.000 |

- **What it measures.** In the synthetic cells, the depth uses the generating covariance (5 true
  sigma). There it measures loss of sensitivity: a variance overestimated 1.5 times passes only 4.5 %
  of the time, at 2 times never. Against underestimation it has no power, which is correct, since
  that is the null's role.
- **The coupling on the real panel.** The depth is 5 σ_ref, and σ_ref does not contain the
  detrend's interpolation error. The gate comes to measure the ratio σ_F1/σ_ref mixed with the real
  noise. It sits at the knee of the power curve: 977 expected against 937 required leave only 22 % of
  slack in variance.
- **Exact limits:** the honest test reaches 0.937 up to k = 1.218; the one that underestimates, up
  to k = 1.709.
- **Consistency with what is known:** stage A at ν₀ = 2 gave quiet red 848 of 998, which corresponds
  to k ≈ 1.5. BM measured a reduced chi-square of 1.65 in the quiet windows. At k ≈ 1.5 the two
  gates are incompatible by construction.

**D3 (a), zero `not_assessed`.**

- With 5 % of stars affected (2 of 40 in the panel): 0.358 per class and 0.129 for both.
- The 23 losses were all "non-evaluable at sizing", that is, failures of the injection harness,
  before F1 saw any data. The gate punishes F1 for something that is not its own.
- **Joint:** a perfect F1 passes the real panel with probability ≈ 0.714² × 0.129 ≈ 0.066 (0.087
  with the blind review's 17 %).

## 3. Gate proposals

**Common to the three sets:**

- Gates per class, not pooled: the classes differ (5.1 % against 7.9 %) and pooling would hide the
  active class behind the quiet one.
- The synthetic gates unchanged.
- `not_assessed` never counts as a pass. In the sensitivity arm it counts as "not rejected". In the
  null it leaves the denominator, but uses up the budget.
- **Budget:** at most 5 % of the planned rows per class and per arm. Harness losses and F1's losses
  are reported separately, with the reason.
- **Stars are the scarce resource.** DEV-T has 167 free positions (121 to 287). From v0.5.13's yield
  (18 active in 110), the chance of finding 20 active is 0.95; 25, 0.72; 30, 0.32. One raises the
  number of slots per star, not the number of stars.

| | **Set 1: the same Wilson rule, a larger n** | **Set 2: a binomial tolerance, the current n** | **Set 3: two tails and a power curve** |
| --- | --- | --- | --- |
| Null rows per class | 2,000 (20 × 100) | 1,000 (20 × 50) | 2,000 (20 × 100) |
| Null gate | ≤ 11 fails | ≤ 6 fails | ≤ 11 fails and the core scale `median|z|/0.6745` in [0.85; 1.10] |
| Sensitivity | red at 7.5 σ_ref, ≥ 937 of 1,000 | the same | alternating arm, SNR band ≥ 30: ≥ 304 of 320; curve at 4, 5, 6, 7.5 and 10 σ_ref only reported |
| P(passing the null), k = 1 | 0.990 | 0.980 | 0.990 |
| k = 1.2 | 0.423 | 0.579 | ≈ 0.3 (two conditions; the core alone 0.55, not simulated jointly) |
| k = 1.5 | 0.0001 | 0.011 | ~0 |
| A true rate of 1 % | 0.021 | 0.129 | 0.021 |
| k = 1, heterogeneous stars (deviation 0.2) | 0.886 | 0.890 | not simulated |
| Overestimation of the variance | caught above ~4 times | the same | caught at 1.5 times (core: 0.07 of passing at k = 0.67) |
| Honest test, sensitivity, k = 1.5; 2; 3 | 1.00; 1.00; 0.001 | the same | passes up to k ≈ 5 |
| Loss budget, the panel's scenario | 0.987 per class | 0.987 | 0.987 |
| A perfect F1 passes everything (two classes) | ≈ 0.96 (0.77 with heterogeneity 0.2) | ≈ 0.94 (0.77) | ≈ 0.96 |

Additional assumptions: the loss scenario assumes 2.5 % of stars with a small loss (2 slots) and
2.5 % with a large loss (21 slots); the alternating arm uses the approximation `OE ≈ SNR/(4a)`,
which I did not check against the sizing code.

**Sample sizes (independence):**

- False rejection ≤ 5 % and power ≥ 90 % against k = 1.5: 500 rows suffice (≤ 3).
- Against k = 1.2: 3,100 rows (≤ 13).
- Showing a rate < 1 % with 5 % error on each side: 1,200 rows (≤ 6).
- No feasible size separates k = 1 from k = 1.2. The honest tolerance is "a rate below 1 %",
  equivalent to k ≤ 1.36.

**Recommendation: Set 1 as the gate, with Set 3's core scale and power curve reported.**

- It creates no new rule for the null: it keeps the original statement and corrects only the sample
  size.
- The only new parameter is the 7.5. It is declared as "F1 may cost at most 1.5 times in sigma over
  the reference" (5 × 1.5), and the decision is the maintainer's.
- **I do not recommend sizing the red on F1's own noise.** The rate would become `Φ(2b/a)`: an F1
  that inflated the variance 100 times would always pass. The rule "neither depth uses an F1 output"
  must stay.

**Honesty warnings:**

- Set 2's "≤ 6" coincides with stage A's quiet count (6 of 998, ν₀ = 2). It is one more reason not
  to choose it.
- The known results suggest that the 7.5 would pass (a ≈ 1.24 in the quiet class). That has to be
  in the charter.
- 100 slots per star on a 27-day curve overlap. The effective n is smaller than 2,000, and the
  interval by resampling stars must stay in the report.

## 4. Published practice

Every page was read on 2026-11-30 by automated extraction, not checked line by line.

- **Kepler DR25 Robovetter** (Thompson et al. 2018, https://arxiv.org/pdf/1710.06758):
  - The odd-even statistic `σ_OE = |d_odd − d_even| / sqrt(σ_odd² + σ_even²)` (Eq. A16), with
    thresholds 1.1 (the medians method) and 11.2 / 19.8 (model-shift).
  - The thresholds were "empirically derived using manual checks and transit injection"; they are
    not among the optimized metrics.
  - Reliability measured with 14,953 inverted and 13,782 scrambled TCEs; completeness with
    injections on 146,294 targets.
  - Optimization with target completeness C₀ = 0.8; effectiveness 0.9956; 85.2 % of the injected
    passed.
  - In the hard box (200 to 500 d): 76.7 % completeness and 50.5 % reliability.
- **LEO-Vetter** (Kunimoto et al. 2025, https://arxiv.org/html/2509.10619v1), the source of F1's
  Eq. 11:
  - It fails with `OE_box > 3`, combined with trapezoid and model versions, with Pont et al.'s pink
    noise.
  - Thresholds optimized by minimizing `sqrt((1−C)² + (1−R_FA)²)` over 62,410 injections and 15,655
    scrambled TCEs.
  - Completeness 91.00 %, effectiveness 99.91 %, reliability 96.97 %.
  - **Table 1 gives 1.65 % of the injected planets failed by the odd-even tests**, about 6 times the
    Gaussian 0.27 %, accepted within a total loss of 9 %. That is the set of odd-even tests and
    another population (M dwarfs), but it shows that 0.3 % on real curves is stricter than the
    source's own practice.
- **Kepler DV** (Twicken et al. 2018, https://ar5iv.arxiv.org/html/1803.04526): a chi-square with 1
  degree of freedom; it reports significance and applies no threshold. The text says that DV "was
  specifically not tasked with rating, ranking or otherwise classifying". A systematic validation
  does not appear in the excerpt read.
- **DAVE** (Kostov et al. 2019, https://ar5iv.arxiv.org/html/1901.07459):
  - It started with `σ_odd-even > 4` and moved to `(σ_odd-even / F_red) > 4` to discount red noise.
  - No injection-recovery and no simulated alarms.
  - Validation by agreement: 2,609 of 2,886 dispositions (about 90 %) and 276 confirmed planets
    passed.
- **TRICERATOPS** (Giacalone et al. 2021, https://arxiv.org/abs/2002.00691v2): it has no odd-even
  gate; it validates with FPP < 0.015 and NFPP < 10⁻³, tested on 68 TOIs.

**Reading.** None of these pipelines requires a Gaussian nominal rate of an isolated test on real
data, nor zero non-computable cases. They budget total completeness (80 to 91 %) against the
rejection of false alarms (97 to 99.9 %) and measure both on thousands of injections and simulated
alarms. Tests that do not apply are handled by applicability rules.

## 5. An honest procedure for the change

1. **A new charter** (or a dated amendment before the work) that declares the change as post-result
   and cites the table `known-results-r2.md` with every attempt.
2. **Each parameter with its written derivation:** n, 11, 7.5, 5 %. None derived from the panel's
   counts; the known coincidences are declared.
3. **A new blind review** of the rule, before adoption (a rule change, up to three Codex rounds).
4. **Pre-registration with an order proof**, and a single measurement on new stars only (DEV-T 121
   on), new seeds and a collision check.
5. **The panel R, S2 and stage A are not re-scored** under the new rule, not even as an
   "illustration".
6. **The old result stands:** `panel_passes: false`, #224 not met in v0.5.13.
7. **A single attempt.** A failure becomes a record, not a new calibration of the gate.

**A paragraph for the charter (in English):**

> **Gate redesign for #224's real-curve panel, adopted after results were known.** This charter replaces the real-curve limits of #224 (the v0.5.13 charter, step 3: per activity class, at most 3 null rejections of 1,000, at least 937 red-control rejections of 1,000 at five reference sigma, zero `not_assessed`). The change is made with every result of section 3 known, in particular: the panel R failed (null 51 and 79; red 972 and 976; 2 and 21 planned slots lost); stage A found no ν₀ meeting every limit (quiet null 6 to 24 of 998, quiet red 848 to 949); correction 4 was not adopted. No earlier verdict, record or label changes: `panel_passes: false` stands and #224 remains unmet for v0.5.13. The reasons for the change are properties of the old limits that do not depend on those results: under an exactly calibrated test, "at most 3 of 1,000" passes with probability 0.714 per class; the zero-`not_assessed` rule makes any harness loss fatal; and the five-reference-sigma control can be met by an honest test only if the true contrast variance exceeds the reference variance by at most 22 %. The new limits, per activity class, are: (1) null: 2,000 planned rows (20 stars, 100 slots each); at most 11 rejections among assessed rows, the largest count whose two-sided 95 % Wilson upper endpoint is below 1 %, the same rule that gave 3 of 1,000 and 19 of 3,000; (2) sensitivity: 1,000 planned red-control rows at 7.5 reference sigma, sized as before with no F1 output; at least 937 rejections, a lost row counted as not rejected; the five-reference-sigma arm is reported, not gated; (3) coverage: at most 5 % of the planned rows of each gated arm lost or `not_assessed`, harness losses and F1's own `not_assessed` reported separately with reasons; `not_assessed` is never a pass. Declared: the value 7.5 allows F1's effective noise to exceed the reference by a factor 1.5 and was chosen knowing that stage A implies a factor of about 1.24 for the quiet class; the count 11 was fixed by the stated rule and sample size, not by any recorded count; rows on one star are not independent, and the star-cluster interval is reported beside each gate. The synthetic limits do not change. These limits take effect only after a fresh blind review returns `APPROVABLE` and the maintainer adopts them in #218 citing this commit. They are measured once, on DEV-T positions 121 onward and fresh seeds, under a pushed manifest with its order proof. No exposed case is re-scored under them. A failure is recorded as a failure and does not reopen the limits.

## 6. Is F1 necessary?

**What F1 is:** the only "core" test of version 5. `compute_screen` rejects if F1 fails; therefore
planet retention ≈ 1 − F1's null rate.

**What Part B requires downstream** (the targets proposed for v0.6): retention with a Wilson lower
bound ≥ 0.80 and coverage ≥ 0.70.

- With 137 planets assessed, 118 retained (86 %) suffice.
- With the 5 to 8 % measured, retention would be 92 to 95 %, with a Wilson lower bound between 0.87
  and 0.91: it passes.
- The gate of 0.3 % and zero losses is about 50 times stricter than the downstream use.

**Risks of carrying F1 with a declared limit:**

- False rejection of a real planet 20 to 30 times above nominal, worse near flares (12 % in the
  active class).
- In `replicate` mode, this pushes a correct paper towards `NOT_REPRODUCED` or `FRAGILE`: harm to
  third parties and to the project's reputation.
- The rates come from 40 already exposed stars, with heavy tails.
- The production detrend differs from AM2 (a limit already declared).
- Part B's calibration would absorb a bias that would later have to be undone.

**My assessment.** The gate on real curves is necessary before any confirmatory use (v0.6): it was
the only one that found the interpolation error, and the synthetic one passed. For Part B, which is
exploratory and on development data, F1 could go on with a declared limit and a reported operating
characteristic (the null rate per class with an interval by star, a power curve, the `not_assessed`
rate). That goes against the sentence in force "A close with declared limits does not satisfy a
failed precondition". It is a rule change, the maintainer's decision, with a dated amendment and
the results declared; it cannot be done by interpretation.

## 7. What I checked and what I did not check

**Checked:**

- I read the v0.5.13 charter (step 3 and sections 1, 2, 4, 5), `plan-proposed.md`, the v0.5.14
  charter (sections 1 to 4, 5.2, 5.4, 11 to 16), `s3-result-r.json` (counts per star),
  `bo2-report.md`, section 9 of correction 4, `_noise_f1`, `_f1_box` and `compute_screen`, and
  `s3-screening-log-2.json` (yield 51 quiet, 41 intermediate, 18 active in 110).
- I recomputed 0.714; 0.358 and 0.129; the limits 1.218 and 1.709; and the origin of the constants
  3, 19, 281 and 937.

**Not checked:**

- Stage A and the blind review's result: I used the numbers as the v0.5.14 charter copies them; I
  did not open the JSON files of `c4a/` nor Codex's answers.
- The range "780 to 897" of the prompt: the charter has "897 to 950"; I did not find the origin of
  780.
- The panel's sizing code: the approximation `OE ≈ SNR/4` of the alternating arm is mine.
- I did not run the repository's code nor use `gh`.
- The validity of the Gaussian model: BM shows a core 1.30 times wider and tails 350 to 600 times
  above expectation beyond 4 sigma. The tables in k are a translation, and what counts is the rate.
- The independence between slots of the same star and the heterogeneity values 0.2 and 0.4: they
  are scenarios, not measurements.
- The external sources beyond the extracted excerpts. In particular, LEO-Vetter's section IV.4 came
  summarized, and the fraction of injections failed by the odd-even tests in DR25 did not appear.
