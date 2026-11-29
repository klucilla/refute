# Literature review: correction 3, revision 2 (F1 weight cap and shift-averaged red term)

All web sources were read on 2026-11-28 through a fetch tool that returns extracts, so every quotation below is a short extract, not a full-text check. Anything I could not open is marked "not verified".

## 1. Summary verdict

**Rule 1 is partly grounded; Rule 2's average is grounded but its floor and K = 4 are not.**

- **Rule 1 (cap at 100 times the median weight).** Its *form* has direct published precedent: the US NAEP survey trims any weight above a fixed multiple of the group's median weight. Its *value* (κ = 100) has no source, and survey practice uses multiples of about 3 to 6. Its *purpose* differs from survey trimming: here a capped inverse-variance weight means a reported uncertainty is not believed. The astronomy-standard tool for that is an error floor added in quadrature, which is better established but changes every weight. I would keep the cap, cited to the right sources and labelled as an input guard.
- **Rule 2 (K = 4 shifted grids, max of current grid and shift mean).** Averaging over window positions is exactly what Pont et al. (2006) do, at *every* position, and it matches standard practice elsewhere (overlapping Allan variance, averaged shifted histograms). The single fixed grid is what Hartman & Bakos (2016) and LEO-Vetter describe. I found no precedent for K = 4, and none for `max(current grid, shift mean)`. The nearest analogue is taking the largest β over several bin *sizes* (Gillon et al. 2010), which is not about bin phase.
- **A better-grounded standard exists for the average, not for the floor.** The plain average over all offsets (Pont's sliding window) is the literature method. The multi-bin-size β factor (Winn et al. 2008) addresses time scale, not phase, and would not fix the half-bin offset.
- **No published odd-even test I found calibrates its threshold to a nominal false-alarm rate under red noise.** Thresholds are set empirically, so the literature offers no ready estimator that would pass the project's 19-of-3,000 rule.

## 2. Rule 1: the weight cap

**Grounding**

| Element | Supported by | Evidence |
| --- | --- | --- |
| Cap at a multiple of the median weight | NAEP 2015 weighting procedures | Weights "greater than a specified multiple of the median weight value" are scaled back to that threshold; the multiples are 3.5 and 4.5. |
| Capping as a general technique | Elliott (2009), abstract | "weight trimming reduces large weights to a maximum value, reducing variability but introducing bias." |
| Cutpoint is a judgement call | Elliott (2009), abstract and section 2 | "Most standard approaches are ad hoc"; the cutpoint is "say 3 times or 6 times the mean weight". |
| Kish's effective n as a diagnostic | R `svyweight::eff_n`, citing Kish (1965) | Formula `sum(w)^2 / sum(w^2)` confirmed. Kish (1965) itself was not read. |
| κ = 100 | Nothing | The correction says so itself. |

**Weaknesses**

- **Different estimand.** Survey trimming trades bias against variance for design weights. Here the weights are inverse variances, so the cap is equivalent to a hard floor on σ (the correction states `σ ≥ median/10`). The survey literature does not cover the effect on a reduced chi-square such as `s²`.
- **κ is 20 to 30 times looser than published cutpoints.** That is defensible for a guard meant to leave legitimate families untouched, but it is not "weight trimming as practised".
- **Inconsistent application.** Baseline weights are capped and in-transit weights are not, so `s²/W_par` mixes the two. The correction already declares the resulting low bias of `s²`. Published trimming applies one rule to all weights of the estimator; `survey::trimWeights` also redistributes the trimmed weight, which Rule 1 does not.
- **The red estimator is algebraically the DerSimonian-Laird moment estimator** (my own derivation from `screen_d5.py`: `C = B − ΣW_k²/B`). Langan et al. (2018) report that DL is "negatively biased in scenarios with small studies" and recommend REML instead. This is relevant background the correction does not cite; that paper does not treat the single-dominant-weight case.

**Alternatives**

- **Error floor in quadrature.** Skowron et al. (2016, OGLE-IV), Eq. 5: `δm_new = √((γ δm_i)² + ε²)`, with ε modelling "the fixed error floor". Astier et al. (2013), section 6.1, add a "position noise floor" (astrometric). This is the better-established astronomical practice.
- **Robust reweighting.** Kepler DV (Li et al. 2019, section 6.1.3) recomputes weights "with a bisquare function"; this only downweights flux outliers and does not address an implausibly small σ.
- **REML or two-step DL for the red term.** Better grounded statistically, but iterative and a replacement of the estimator.

**Recommendation.** Keep the cap. A quadrature floor would alter every weight and break the bit-identity the correction relies on. Cite NAEP for the median-multiple form and Skowron et al. for the floor alternative, state that κ = 100 is far outside published cutpoints, and describe the rule as a guard against implausible uncertainties, not as survey trimming.

## 3. Rule 2: the shift-averaged red term with a floor

**Grounding**

| Element | Supported by | Evidence |
| --- | --- | --- |
| Bin width equal to the transit duration | Pont et al. (2006) section 2.6; Hartman & Bakos (2016) section 2.2.1.6; LEO-Vetter section II.1 | HB16: "binning in time with a bin-size equal to the duration of a transit". |
| Single fixed binning (current rule) | Hartman & Bakos (2016), Eq. 16; LEO-Vetter Eq. 3 | Neither says where bins start or mentions bin phase. |
| Means at many window positions | Pont et al. (2006) section 2.6 | "The interval slides along the whole time series, in steps smaller than the time sampling interval". |
| Averaging estimates over shifted bin origins | Scott (1985); Riley (2008) section 5.2.4 | Scott: "average these shifted histograms". Riley: "forming all possible overlapping samples at each averaging time". |
| K = 4 | Nothing | The 5 % phase-coverage criterion is the project's own. I checked its arithmetic (12.5 %, 5.56 %, 3.125 %) and it is correct. |
| `max(R_0, mean)` | Nothing found | See below. |

**Weaknesses**

- **The floor has no precedent and is biased upward.** The maximum of one estimate and a mean that includes it has an expectation at or above the mean's. Under stationary noise this inflates the red term and costs power; the correction admits the size is "not derived".
- **The floor exists for one synthetic cell.** The correction declares that the aligned-block cell passes only because its blocks share the grid origin `t_min`. That is a property of the generator, not of real light curves, so the floor reads as tuning to a test cell.
- **Pont's procedure is not quite what Rule 2 does.** Pont groups the sliding means by point count `n_j` and takes the variance in each group to estimate V(n). It uses all positions and a plain variance, and never selects a privileged grid.
- **Time averaging is known to be imperfect.** Carter & Winn (2009, section 4.4) found time-averaging and residual permutation "both underestimated the true uncertainties by approximately 15-30%". Cubillos et al. (2017) give the rms uncertainty as about `rms_N/√(2M)` and do not discuss bin starting points.
- **Bin-phase sensitivity is not treated in the transit literature I found.** Neither Pont, Hartman & Bakos, Winn, Carter & Winn, Cubillos nor LEO-Vetter discusses it.

**Does K = 4 and the max have precedent, and would a standard practice be better grounded?**

- **Averaging over all offsets** is the better-grounded form: it is Pont's own method and the overlapping-Allan convention. K = 4 is an approximation of it. Riley notes overlapping samples "are not completely independent", so the spread of the estimate does not shrink by K.
- **β over several bin sizes** has two published conventions: Winn et al. (2008, section 3) take "the median of these factors when using averaging times ranging from 15-30 min" and then `β = max(β_1, β_2)` across two methods; Gillon et al. (2010, section 3.4) use "The largest value obtained with the different binnings". Carter & Winn describe averaging β over a range of bin sizes.
- **These support "take the larger of alternative estimates" only by analogy.** They vary bin size or method, not phase, and β rescales the white error instead of supplying Pont's `σ_r²/N_tr` term. I would not recommend β in place of Rule 2.

**Recommendation.** Ground the shift average on Pont section 2.6 plus Scott (1985) and Riley (2008), and say that K = 4 approximates the all-offsets average. Label the floor explicitly as a conservative project choice without precedent, cite Gillon and Winn only as an analogy, and derive or measure its bias under AR(1) noise before relying on it. Whether to drop the floor and treat the grid-locked cell differently is the maintainer's decision.

## 4. Odd-even tests in practice

| Pipeline | Depth-uncertainty method | Red-noise treatment | Source |
| --- | --- | --- | --- |
| Kepler DV | Separate transit-model fits to odd and even transits; uncertainties from the fit covariance (Jacobian); chi-square with 1 degree of freedom; no pass/fail cut in DV | Fits run in a whitened domain: a "whitening filter is applied to the light curves before transit model fitting" | Twicken et al. 2018, section 3.3; Li et al. 2019, sections 6.1, 6.3 |
| Kepler Robovetter DR24 | Median of points within ±30 min of mid-transit; σ is the standard deviation of those points; fail at σ_OE > 1.7 | None in the statistic; threshold "empirically derived utilizing manual checks and transit injection" | Coughlin et al. 2016, section 3.3.3 |
| Kepler Robovetter DR25 | Method 1 as DR24 with cut 1.1; method 2 from Model-shift with cuts 11.2 (DV) and 19.8 (ALT) | None stated for the odd-even test; F_red is used in other Model-shift tests | Thompson et al. 2018, appendix A.4.1.4 (arXiv v1) |
| DAVE (K2) | Model-shift odd-even significance; the estimator is not described in the paper | Cut changed from σ > 4 to (σ / F_red) > 4 | Kostov et al. 2019, sections 2.2.1, 3.2 |
| LEO-Vetter (TESS) | Box: mean depths and "the noise over the corresponding transits", fail at OE_box > 3; also trapezoid and transit-model fits | Pink noise of Eq. 2 with σ_r from one binning at the transit duration, "Following Hartman & Bakos"; thresholds fixed on manually identified eclipsing binaries, not optimized | Kunimoto et al. 2025, sections II.1, IV.4, V.6 |
| TESS SPOC DV | Report gives "the significance of the difference between the odd and even transits"; no threshold stated | Not verified for TESS (Twicken et al. say TESS DV "does not include all of the diagnostic tests") | Guerrero et al. 2021, Fig. 2; Twicken et al. 2018, section 1.2 |
| QLP report | Depth difference flagged at > 5σ | Not verified | Guerrero et al. 2021, Fig. 3 caption |
| TRICERATOPS | Not verified | Not verified | Not read |

## 5. Claims in section 3 not supported or contradicted

- **"Their section 2.9 gives `V(n) = σ_w²/n + σ_r²`."** Partly unsupported. In the arXiv text the numbered equation, Eq. (9), is in section 2.10; section 2.9 introduces the single-parameter σ_r model in words. Worth a direct re-check.
- **"It backs rule 2's average over shifts."** Supported only for the plain average at all positions. Pont et al. give no support for four positions, and none for the floor. Section 4's sentence "The average over shifts is Pont et al.'s sliding window taken at four positions" should say it approximates it.
- **Error floor "is common in astronomical measurement", with one astrometric example.** The Astier quotation and section number are correct, and the correction is honest that it is astrometric. A single astrometric case does not show the practice is common for photometry; Skowron et al. (2016) is a direct photometric example.
- **Weight-trimming sources.** Both quotations are accurate. Neither supports a cap relative to the *median* or any particular multiple; NAEP does the former. Elliott's own abstract calls standard cutpoints ad hoc, which the section omits.
- **Kish.** Quotation and formula are accurate, but the source is an R help page citing Kish (1965); the book was not read by me and apparently not by the authors.
- **Pont et al. pages and DOI "as NASA ADS gives them".** Not verified: I did not open ADS. The DOI on the arXiv page matches.
- **Elliott at the PubMed URL.** Not verified at that URL (it failed to load); the same abstract sentence is confirmed in the journal PDF.
- **Carter & Winn.** Quotation and the 1/f^γ assumption confirmed from the abstract. Journal pages not verified on the arXiv page; the DOI is 10.1088/0004-637X/704/1/51.
- **Omissions.** The section cites none of Hartman & Bakos (2016), Winn et al. (2008), Gillon et al. (2010), Cubillos et al. (2017), Scott (1985) or Riley (2008), which bear directly on Rule 2.
- **Side note on correction 2, section 3.** It says "the noise over the corresponding transits" is not in the stored excerpts. That phrase does appear in LEO-Vetter section IV.4 (arXiv v1).

## 6. Sources

All read 2026-11-28.

| Title | Authors | Year | URL |
| --- | --- | --- | --- |
| The effect of red noise on planetary transit detection | Pont, Zucker, Queloz | 2006 | https://arxiv.org/pdf/astro-ph/0608597 |
| The Transit Light Curve Project. IX. Evidence for a Smaller Radius of the Exoplanet XO-3b | Winn et al. | 2008 | https://arxiv.org/pdf/0804.4475 |
| Parameter Estimation from Time-Series Data with Correlated Errors: A Wavelet-Based Method and its Application to Transit Light Curves | Carter, Winn | 2009 | https://arxiv.org/abs/0909.0747 and https://arxiv.org/pdf/0909.0747 |
| The thermal emission of the young and massive planet CoRoT-2b at 4.5 and 8 microns | Gillon et al. | 2010 | https://arxiv.org/pdf/0911.5087 |
| On Correlated-noise Analyses Applied to Exoplanet Light Curves | Cubillos et al. | 2017 | https://arxiv.org/pdf/1610.01336 |
| VARTOOLS: A Program for Analyzing Astronomical Time-Series Data | Hartman, Bakos | 2016 | https://arxiv.org/pdf/1605.06811 |
| LEO-Vetter: Fully Automated Flux- and Pixel-Level Vetting of TESS Planet Candidates to Support Occurrence Rates | Kunimoto et al. | 2025 | https://arxiv.org/html/2509.10619v1 |
| Kepler Data Validation I: Architecture, Diagnostic Tests, and Data Products for Vetting Transiting Planet Candidates | Twicken et al. | 2018 | https://arxiv.org/pdf/1803.04526 |
| Kepler Data Validation II: Transit Model Fitting and Multiple-Planet Search | Li et al. | 2019 | https://arxiv.org/pdf/1812.00103 |
| Planetary Candidates Observed by Kepler. VII. The First Fully Uniform Catalog Based on the Entire 48-month Data Set (DR24) | Coughlin et al. | 2016 | https://arxiv.org/pdf/1512.06149 |
| Planetary Candidates Observed by Kepler. VIII. A Fully Automated Catalog With Measured Completeness and Reliability Based on Data Release 25 | Thompson et al. | 2018 | https://arxiv.org/pdf/1710.06758v1 |
| Discovery and Vetting of Exoplanets I: Benchmarking K2 Vetting Tools | Kostov et al. | 2019 | https://arxiv.org/pdf/1901.07459 |
| The TESS Objects of Interest Catalog from the TESS Prime Mission | Guerrero et al. | 2021 | https://arxiv.org/pdf/2103.12538 |
| Handbook of Frequency Stability Analysis (NIST SP 1065) | Riley | 2008 | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication1065.pdf |
| Averaged Shifted Histograms: Effective Nonparametric Density Estimators in Several Dimensions (Annals of Statistics 13, 1024-1040) | Scott | 1985 | https://www.stat.cmu.edu/~rnugent/PCMI2016/papers/ScottASH |
| Model Averaging Methods for Weight Trimming in Generalized Linear Regression Models (J. Official Statistics 25(1), 1-20) | Elliott | 2009 | https://www.scb.se/contentassets/ca21efb41fee47d293bbee5bf7be7fb3/model-averaging-methods-for-weight-trimming-in-generalized-linear-regression-models.pdf |
| Trimming of Student Weights for the 2015 Assessment (NAEP technical documentation) | NCES | 2015 | https://nces.ed.gov/nationsreportcard/tdw/weighting/2015/trimming_of_student_weights_for_the_2015_assessment.aspx |
| `trimWeights`, R package `survey` | Lumley | n.d. | http://r-survey.r-forge.r-project.org/pkgdown/docs/reference/trimWeights.html |
| `eff_n`, R package `svyweight` (cites Kish 1965, Survey Sampling) | package authors | n.d. | https://search.r-project.org/CRAN/refmans/svyweight/html/eff_n.html |
| Photometry of supernovae in an image series: methods and application to the SuperNova Legacy Survey (A&A 557, A55) | Astier et al. | 2013 | https://www.aanda.org/articles/aa/full_html/2013/09/aa21668-13/aa21668-13.html |
| Analysis of photometric uncertainties in the OGLE-IV Galactic Bulge microlensing survey data | Skowron et al. | 2016 | https://arxiv.org/pdf/1604.01966 |
| A comparison of heterogeneity variance estimators in simulated random-effects meta-analyses (Research Synthesis Methods) | Langan et al. | 2018 | https://eprints.whiterose.ac.uk/134365/1/Langan_et_al_2018_Research_Synthesis_Methods.pdf |

Not opened or failed to load: NASA ADS record for Pont et al.; https://pubmed.ncbi.nlm.nih.gov/23275683/; Project Euclid page for Scott (1985); Kish (1965); Potter (1990); any TRICERATOPS paper.
