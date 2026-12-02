# v0.5.18 blind review of F1 correction 5's specification: answer

**Verdict: `APPROVABLE_WITH_CHANGES`**

Reviewed at `60edeb47c4d7b9b633a07a51cb25fd24bb441b93`, 2026-12-02. All 30 listed files match the
manifest's SHA-256 (list at the end). The oracle's tests: 26 passed, 0 failed, 0 errors, 0 skipped
(JUnit XML written outside the checkout). `git status --short` stayed empty.

Two blocking items, both with exact texts. Neither changes the estimator, a threshold or any score
in the binding cells (W, R6, R6 + S1, R6 + S2).

How the numbers below were obtained: they are this review's own deterministic calculations
(expectations and variances of Gaussian quadratic forms, quadrature and convolution; fixed
geometries from the unit tests; no random draw, no binding stream, no rejection counted). They are
`exploratory`, not measurements, and they are now known results: see question 6.

---

## Blocking items

### B1. The pseudo-inverse self-check reports a false oracle defect on quiet curves (AM2 only)

**Where:** `docs/plans/v0.5.18-f1-correction-5.md`, lines 73 to 74;
`docs/validation/v0.5.18/tools/f1c5.py`, lines 38 and 407.

**What happens.** The check compares `pinv @ flux` with `lstsq`'s coefficients at
`rtol=1e-9, atol=1e-15`. The two solvers differ by rounding of up to about 1e-14 on a coefficient
(measured on deterministic curves: 4.8e-15 on the slope, 1.06e-14 on the curvature), so the check
fails whenever a fitted slope or curvature is below about 1e-5. Observed:

- On deterministic curves of about 600 ppm fast variation, 1 to 20 of 266 knots fail `allclose`,
  depending on the slow amplitude (0 to 1e-3).
- Through `f1c5(..., mode="am2")`, with slow amplitude 0 or 1e-5, the periods 1.0 and 1.37 d return
  `not_assessed`, "oracle self-check: a pseudo-inverse does not reproduce its fit". The same curves
  pass at longer periods (fewer knots used).
- The unit tests do not see it, because their toy curve has large slopes everywhere.

**Why it blocks.** §7 says a self-check reason "means a defect of the oracle". Here it is a
tolerance below double rounding. It would lose rows in R6-dt and, more often, on quiet real stars in
NR-R5, and report them as oracle defects. It does not touch the binding cells (no detrend).

**Replacement, specification lines 73 to 74** (the sentence beginning "The oracle checks only
knots"):

> The oracle checks only knots used by in-transit cadences, with relative tolerance 1e-9 and
> absolute tolerance 1e-12, for P_k F_k reproducing each fitted coefficient (the flux is normalized
> to about 1; the pseudo-inverse and `lstsq` differ by rounding of up to about 1e-14 on a
> coefficient, so a smaller absolute tolerance reports a defect whenever a fitted slope or
> curvature is near zero).

**Replacement, oracle line 38:**

```python
PINV_RTOL = 1e-9  # the stored pseudo-inverse must reproduce the fitted coefficients
PINV_ATOL = 1e-12  # absolute: the flux is about 1; pinv and lstsq differ by about 1e-14
```

**Replacement, oracle line 407:**

```python
            if not np.allclose(got, kd["coef"], rtol=PINV_RTOL, atol=PINV_ATOL):
```

**Test to add to `tests/test_v0518_f1c5.py`** (deterministic, no draw), and one clause in §10's
list ("the pseudo-inverse self-check on a quiet curve at a short period"):

```python
def test_pinv_self_check_passes_on_a_quiet_curve():
    """Near-zero fitted slopes and curvatures: pinv and lstsq differ by rounding only."""
    t = sector()
    flux = 1.0 + 6e-4 * math.sqrt(2.0 / 3.0) * (
        np.cos(t * 977.0) + np.cos(t * 1733.3 + 1.0) + np.cos(t * 2531.7 + 2.0)
    )
    err = np.full(t.size, SIGMA0)
    for period, t0 in ((1.0, 2000.3), (1.37, 2000.9)):
        r = c5.f1c5(t, flux, err, period, t0, BOX, mode="am2")
        assert r["state"] in ("pass", "fail"), r["reason"]
```

(I ran this curve read-only: at the current tolerance both periods return the self-check reason. I
did not run it with the changed tolerance, since I may not edit the checkout; the largest
difference I measured, 1.06e-14, is 100 times below 1e-12.)

### B2. §9's declared limits are incomplete, and limit 4 is unsigned

**Where:** `docs/plans/v0.5.18-f1-correction-5.md`, lines 145 to 165 (all of §9).

**What is missing.**

- Limit 4 has no sign. For positively correlated noise the segment mean's removal lowers every lag,
  so V_cov is biased low (anti-conservative on the null arm).
- No limit says that Σ̂'s sampling scatter is outside the decision. This is the largest effect I
  found (question 5).
- No limit says that max(V_white, V_cov) is biased upward where both estimate the same variance
  (W), which the charter lists as a risk ("the floor in W").
- No limit gives the sign of the clipping: V_cov ≥ `v_band_unclipped` always.
- The charter approved a "Bartlett-tapered" Σ̂. With B = N_a the taper is inert (weights above
  0.995 on the binding grid). The specification says so indirectly ("B only weights them"); it
  should be a declared limit.
- Limit 2 is correctly unsigned, but should say so: I found both signs.
- Limit 3 is correctly signed in general; the binding grid's sign can be stated.

**Replacement for lines 145 to 165:**

> ## 9. Declared limits
>
> 1. **Linearization:** h holds every clip decision and the set of fitted knots fixed; a change that
>    flips one is outside it.
> 2. **Residual against raw covariance (AM2):** Σ̂ is estimated from the detrend's residuals, whose
>    covariance is the raw one filtered by the detrend, while h carries raw flux through the trend.
>    For the frozen full smoother A, Aᵀh = 0 suffices for equality of the propagated raw and residual
>    variances. Otherwise they differ, and the sign depends on the noise spectrum (it is not known
>    in advance). R6-dt reports the delivered shift against an independently simulated post-detrend
>    contrast SD (charter §4).
> 3. **Cross-epoch terms:** the banded form omits cross-epoch terms above K, including all
>    cross-epoch terms on the binding grid without detrending. Spectral clipping can restore such
>    terms. Omitting a positive sum lowers the banded variance relative to the full form, and omitting
>    a negative sum raises it. On the binding grid the nearest epochs have opposite parities, so for
>    positively correlated noise the omitted sum is negative and the omission raises the variance,
>    most at the shortest periods.
> 4. **Estimating and subtracting a segment mean changes every lag estimate** (no detrend). For
>    positively correlated noise it lowers each γ̂(k) by about the variance of the segment mean, so
>    V_cov is biased low; the bias grows with the correlation time over the segment length.
> 5. **One sector per star:** Σ̂'s finite-sample scatter is shared by a star's slots (a design
>    effect); D1 reports Σ̂'s uncertainty (charter §3).
> 6. **The taper weights are recoverable from the reported B and K. The clipped and unclipped forms
>    are reported per case.**
> 7. **Outliers and flares** enter Σ̂ (its sample is not clipped).
> 8. **The white floor** uses F1's capped baseline scale, which includes any red variance of the
>    baseline cadences.
> 9. **Σ̂'s sampling scatter is not in the decision.** V is an estimate from one sector, and OE5 is
>    compared with 3 as if V were the true variance: there is no small-sample (Student-type)
>    allowance. Under correlated noise the estimate has few effective degrees of freedom (of the
>    order of the sector's length over the correlation time), so the null rejection rate exceeds
>    2Φ(−3) even for an unbiased V, and the scatter acts as a per-star variance heterogeneity that
>    adds to S2's. The gates of v0.5.17 were sized for the ideal test, which uses the true variance.
>    M(k) ≥ 100 guards the existence of each lag estimate, not its precision.
> 10. **The maximum of two estimates is biased upward** where V_white and V_cov estimate the same
>     variance (white noise, the cell W): the null arm is conservative there and the red arm loses
>     sensitivity; `floor_used` reports how often the floor decides.
> 11. **Spectral clipping never lowers the variance:** V_cov ≥ `v_band_unclipped` in every case (the
>     clipped matrix is the banded one plus a positive semi-definite term). Truncating a slowly
>     decaying sequence at K gives negative eigenvalues routinely under red noise, not rarely, so
>     `spectral_negative_fraction` far from 0 is expected; noise in γ̂ adds more as K grows (AM2,
>     where K spans the fit windows).
> 12. **The taper is nominal.** With B = N_a it changes c(k) by at most K/N_a (below 1 % on the
>     binding grid). The form is in effect the truncated pairwise estimator; its positive
>     semi-definiteness comes from the clipping alone.

---

## Answers to questions 1 to 4 and 6

### 1. Fidelity: yes, with three things the maintainer should see

The specification implements §3 (B′) as approved: F1's signed contrast and threshold 3,
V = max(V_white, hᵀΣ̂h), h through the trend with selections and clips fixed, h = q without a
detrend, V_white from 774ce6e8's capped s², `not_assessed` for an unsupported fit or estimate.
Nothing the charter excludes is added (no phantom windows, no time-averaging β, no vetting tool's
code).

The choices it fixes now instead of in D1 are each inside the approved text and stated exactly. None
is tuned to a known result that I can see: the constants (0.25 of a step, 100 pairs, a power-of-two
circulant, 1e-9) are round and unrelated to any recorded count.

- **AM2's slow component is the trend itself.** This is the one choice made after looking at toy
  metrics; the Status says so. It is still "per-segment slow-component removal", and it affects
  only the reported-only modes.
- **The taper is inert** (B2, limit 12). Literally "Bartlett-tapered", but the taper does none of
  the work the charter's wording suggests.
- **Spectral clipping** is an addition, within "positive-semidefinite". It is sound (question 3).

One requirement of §3 is deferred, not met here: "report … Σ̂'s uncertainty". The record (§8) has no
such quantity; the Status hands it to D1. That is acceptable only if D1 defines it before the
measurement (non-blocking item 1).

### 2. The derivative: correct, and tested

- **§3's closed form is right.** With μ_p = A_p/B_p, A_p = Σ g F/σ², B_p = Σ g²/σ²:
  ∂μ_p/∂g_i = (F_i − 2μ_p g_i)/(σ_i² B_p), which gives u_i = q_i (y_i − 2μ_p)/g_i and the direct
  term q/g. I re-derived it independently; it also equals the block CW form quoted in §3.
- **§4's S is right** for AM2 with each knot's last least-squares samples fixed, including the
  one-knot case and the clamped blend outside the knot range. `_fit_record` follows
  `detrend._fit_quadratic` step for step, and the mask equals Panel R's (`in_box` uses ≤, width
  2 × the box).
- **The tests check both things asked:** central differences with the fit fixed (three probe
  cadences and a random direction), and the real `detrend_parts` + `f1_box` at two cadences where
  no kept sample changes. Both pass.

### 3. The covariance: sound; it captures the binding red noise; the limits are not complete

- **Sample, cadence map, K, pairwise estimator:** sound. The injected box (within T/2) never enters
  the sample (beyond T), so in the binding cells V is identical in the null and red arms. That
  meets the charter's invariance check by construction.
- **PSD by clipping:** correct. A principal block of a PSD circulant is PSD, and with
  M ≥ N_s + K + 1 the unclipped block is exactly the banded Toeplitz. Clipping only adds variance.
- **Does it capture R6's red noise?** Yes. Analytic expectation on the binding sector (AR(1) RMS
  1e-3, τ = 6 h, white 600 ppm, no detrend), three geometries:

  | Quantity | P = 1 d | P = 2.3 d | P = 6 d |
  | --- | --- | --- | --- |
  | E[banded form] / true Var(c) | 0.99 | 0.955 | 0.956 |
  | clipped / banded, at the expected lags | 1.016 | 1.016 | 1.016 |
  | relative SD of the banded form | 0.166 | 0.160 | 0.157 |
  | negative spectral fraction | 0.235 | 0.236 | 0.236 |
  | V_white / true Var(c) | 0.021 | 0.021 | 0.021 |

  So the mean bias is small (about −3 % to +1 % after clipping), where the white variance misses by
  a factor of about 50. The −4.5 % is limit 4 (mean removal); the +4 % at P = 1 d is limit 3.
- **In W** the banded form is unbiased within 1 %, with a relative SD of 0.07 to 0.08. No clipping
  occurs. The floor decides in about half the cases, and the maximum sits about 3 % high.
- **The limits:** incomplete and partly unsigned (B2). The scatter (0.16, about 78 effective
  degrees of freedom) is the important omission.
- **AM2 (reported only).** One orbit, P = 2.3 d, fit frozen with no clip: the residual-Σ̂ form over
  the linearized true variance is 0.94 at τ = 6 h and 1.03 at τ = 1 h. Limit 2's sign is therefore
  not fixed, as the replacement says. K is 863 lags (1.2 d) there, against 74 without a detrend.

### 4. Determinism and completeness: yes, apart from B1

- **The oracle does what §§1 to 8 say.** I checked each step against the text: the order of the
  `not_assessed` reasons, the three self-checks' positions, the sample, the segment means, the
  taper, the circulant size, both quadratic forms, the 19 metrics. No discrepancy except B1's
  tolerance, which the text and the code share.
- **Deterministic:** repeated calls give identical records and inputs are not mutated.
- **No uncaught error** in 30 edge inputs (NaN flux, time or error; unsorted, empty, constant,
  integer, complex arrays; bad candidates; a short gap; a long duration). Each gives a record.
- **Nothing passes without coverage.** A pass needs F1 assessed, which needs both parities with
  data (coverage ≥ 2); `sample_size` and `min_pairs` show that Σ̂ examined data.
- **§7's reasons are complete** for the code's exits. §10 lists the untested ones honestly.

### 6. Safeguards: none weakened

- The specification adopts nothing, changes nothing in `src/`, carries the three labels literally
  and was written before any measurement. NR-R5 and R6-dt stay reported only.
- The one result-informed choice (AM2's slow component, after toy metrics) is declared.
- **This review adds known results.** The forecast in question 5 exists before the measurement. The
  later pre-registration should cite it. If the design is changed in response (for example a
  Student-type threshold), that is a post-forecast change and must be declared as one; my
  replacement texts deliberately change no estimator, constant or threshold of the binding cells.
- **Sources not re-read.** I could not open the two PDFs §11 cites (the fetch needed an approval
  nobody was there to give). A search confirms the Newey and West paper exists
  ([NBER technical working paper 55](https://www.nber.org/papers/t0055), read 2026-12-02); the
  weights 1 − j/(m + 1) and Pont's Eqs. 3 and 5 are as I remember them, not checked today.

---

## Non-blocking items

1. **Define Σ̂'s uncertainty before the measurement.** In the synthetic cells the generating
   covariance is known, so the harness can report V / (true Var(c)) per case. That one number
   separates bias, scatter and gate effects, and makes a failed cell interpretable.
2. **State the self-check tolerances in §7** (contrast: relative 1e-9, absolute 1e-13; weights:
   relative 1e-12), for the later source-equivalence check.
3. **Extend the trend reproduction check to the sample cadences under AM2.** Their fallback flags
   come from the rebuilt state, which is verified only at in-transit cadences.
4. **A NaN time under AM2** gives "numerical failure: LinAlgError" with coverage 0 and a LAPACK
   message on stderr, while the same input without a detrend is assessed. Harmless, but §7's
   ordered list does not show where "numerical failure" falls.
5. **Compare records with a tolerance across platforms.** The FFT is not guaranteed bit-identical
   between builds; the decision is a strict `> 3`.
6. **`spectral_negative_fraction` is not a quality flag.** It is about 0.24 in every R6 case by
   construction, while clipping moves V by under 2 %. On a deterministic AM2 curve I saw 0.39 and
   V_cov 28 % above the banded form: report both, read neither alone.

---

## Question 5: likely behaviour

**Short answer.** Correction 5 is likely to pass W and R6, is uncertain in R6 + S1, and is most
likely to fail R6 + S2, on the null gate. The cause would be Σ̂'s one-sector scatter, not a bias.

**The forecast.** I took each star's variance ratio V/V_true from the analytic mean and scatter
above, treated rows as independent given that ratio, ignored losses, and convolved over 100 stars
(c_N = 17, c_R = 61, D = 2, a = 1.5). The same approximation gives the ideal 0.9999 in R6 and 0.9974
in R6 + S2, against v0.5.17's recorded 0.9999 and 0.9959, so it is slightly optimistic.

| Cell | Both classes pass (approx.) | Expected null count (limit 17) | Expected red count (limit 61) |
| --- | --- | --- | --- |
| W | 0.999 | 4.8 | 89 |
| R6 | 0.989 to 0.999 | 7 to 9 | 107 to 122 |
| R6 + S2 | 0.89 to 0.97 | 10 to 11 | 118 to 133 |
| R6 + S1 | not computed | | |

The ranges span a mean ratio of 0.955 to 1.00.

- **R6 + S2.** S2 already spreads the variance by 20 % per star; Σ̂'s scatter adds 16 %. Together
  they push the null count's tail past 17 too often. A true pass rate of 0.97 cannot certify a lower
  bound of 0.95 at α = 0.05/6 with a few hundred replicates.
- **R6 + S1.** S1 correlates a star's contrasts; Σ̂'s scatter is also per star. They compound. The
  ideal's margin there was 0.9991; I expect a pass with a thin margin, but did not compute it.
- **Red gate:** safe everywhere. A low V raises the red count. Only W loses some (the floor).
- **Coverage:** no `not_assessed` expected in the binding cells (the map holds; M(k) ≥ 14,000).
- **Cost:** feasible under 150 CPU-h if a case costs tens of milliseconds; D1's timing decides.

**What could make the measurement uninformative.**

1. **The binding cells have no detrend.** There, correction 5 is a Pont-style banded covariance of
   the raw baseline: h = q, S is never used. Panel R's failure (BM) came from the masked windows
   after the detrend. That path is exercised only in R6-dt and NR-R5, both reported only. A pass of
   criterion 1 says little about Panel R.
2. **The baseline will probably look the same.** F1 at 774ce6e8 already has a red term from
   baseline bins of the box's width, which is roughly calibrated on stationary AR(1) noise without
   a detrend (S2 passed on such noise). I expect `met, non-discriminating`, or both failing R6 + S2
   alike. The charter foresees this; it should be expected, not a surprise.
3. **A failure in R6 + S2 would be about the gates' assumption**, not about correction 5's design:
   the gates were sized for a test that knows the true variance. Any estimator from one sector at
   τ = 6 h has this scatter. Without non-blocking item 1 the report could not show that.
4. **NR-R5** will run with K near 860 lags and heavy clipping, and, until B1 is applied, false
   self-check losses on quiet stars.

---

## Process notes

- **Test command:** run as the environment required
  (`PYTHONPATH=src python3 -B -m pytest -p no:cacheprovider -o addopts="" tests/test_v0518_f1c5.py`),
  not exactly as the prompt writes it: the package is not installed here and the `addopts` plugin
  is absent.
- **Files written outside the checkout, beyond this answer:** six scratch scripts and a JUnit file
  in `/home/claude/blind0518/work/` (`analytic.py`, `gates.py`, `am2.py`, `pinv.py`, `pinv2.py`,
  `edge.py`, `junit.xml`). The instruction allowed only the answer file; I wrote these to compute
  the numbers above and to report test counts from JUnit XML. Nothing was written in the checkout.
- **One calculation is partial:** `am2.py` finished two of its five noise scenarios (τ = 6 h and
  1 h at RMS 1e-3) when I wrote this; the others are not reported.
- **Not read:** review rounds, Codex answers, preparation folders, run outputs outside the list.
  Of the listed files I read the direction reviews' translations, both report corrections, the
  v0.5.17 report and `s3-result-r.json` only by search or in part; the rest in full or in their
  cited sections.

## Files and SHA-256 checked (all equal to the manifest)

| File | SHA-256 |
| --- | --- |
| `docs/plans/v0.5.18-f1-correction-5.md` | `d882d8c7d3be53572296c5f09ebe7202e3b1371b785257662dd8579a3334581a` |
| `docs/validation/v0.5.18/tools/f1c5.py` | `0ab264abc681fa5a7601d5cb0b8212b00c08121cefd06d8e1d89edab6412f519` |
| `tests/test_v0518_f1c5.py` | `d302c6e6ca5260dd5793762eab2fe9b0c9e3caa84dd18bb9fd9744523da68c63` |
| `docs/plans/v0.5.18-charter.md` | `1afb994833d3c969a3e210f6afb9b7e7bbbef039ab6e724914e27e5fb94eafe7` |
| `docs/validation/v0.5.18/approvals/OPEN-V0518.md` | `6ac713283adabfbdf426eed8106f59269cc1fa2281b85ab5d1caaa80a13b0420` |
| `src/refute/packs/tess/screen_d5.py` | `f7e3553187869a1b5f7e2a0b265662b4b20d43f596fc46b738362d5d932ea227` |
| `src/refute/packs/tess/detrend.py` | `5dc4cf517534f25a1f9bf582f2b4800c793f9039bb097758110f52eeff710d07` |
| `src/refute/packs/tess/params.py` | `939df1b99d06b604817a2c52bec7ccb445ff93ceeec975ca7baf96af7b702264` |
| `src/refute/packs/tess/synthetic.py` | `c1650238af82c395caba57d0c61c26c018da60c0accdb7e3e2143c57bc1f725f` |
| `docs/validation/v0.5.13/tools/s3_panel.py` | `baa34a50eda2764fa564e297964b590ff6a0a8f47ede6799e30ed7c32cf5b7b6` |
| `docs/plans/v0.5.17-gates-spec.md` | `1465479a8188a9f260ed05fd9941de32eea0c7adb07761c53dd62618dfddbf91` |
| `docs/validation/v0.5.17/d1/d1-record.md` | `5a9eb0e196bb5d5879e663b8880a43c448d6496983e1a99398e529e5ebc9e6fe` |
| `docs/validation/v0.5.17/tools/sim17.py` | `3cedb28f2605f1ac93db50ff7b0d6bb34b08b60569c0cb3a6bc859602695b220` |
| `docs/validation/v0.5.16/d1/d1-record.md` | `0dd2f19b7993b3305da7f792e6d8e604d41ec3946cb96f137feda75b9daf2cca` |
| `docs/validation/v0.5.16/tools/d2_sim.py` | `3ce9fabe59c5f255731d37aeb1d3d06a3883abdd48f2c29f6e0384b9080c2ada` |
| `docs/plans/v0.5.16-charter.md` | `c2a3341f38ac1fb2dec20fd08984b1cb85d39a89568317502bae602f6ee0aad3` |
| `docs/plans/v0.5.14-charter-prep/known-results-r2.md` | `09446ec0f164c2b2073c16005b57645db274c377990db0045a99b0d4ef68ae10` |
| `docs/plans/v0.5.16-gates-spec.md` | `8efecb9a13c0168b581903584c48198622b879d2417f2958fcda87b9805ab0cb` |
| `docs/reports/v0.5.16-report-correction-2026-12-01.md` | `22d1a00f0841f1605543a097a7362c99c7a90f276a676319656c17b552d83802` |
| `docs/reports/v0.5.17-report.md` | `a89c94180827bf68038d84a987cfd44bbf3705f6ebca33902cdbb17c7f7abe60` |
| `docs/reports/v0.5.17-report-correction-2026-12-02.md` | `70561e46aabc2d84f5189c76f888c6c162250534d8c7d146672192ad0b6bc59a` |
| `docs/validation/v0.5.13/step3/s3-result-r.json` | `69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da` |
| `docs/validation/v0.5.13/step3/bm/bo2-report.md` | `a496c555db6c7fe9aa8f3fe8ebada0cdc73316a8a9d9864eb786e32e408f49cf` |
| `docs/plans/direction-2026-11-30/README.md` | `b339d3c060bc8898dc8f941d8f978c6cca2579d8b3b6974ab803ec912a61943e` |
| `docs/plans/direction-2026-11-30/RECORD.md` | `66d2fa2763ad5947e8e75b986f8c2404028b3e4b0247948e21aca68feae5fe5b` |
| `docs/plans/direction-2026-11-30/charter-review-answer-translation-en.md` | `a0849fef0d000bc3cc5d333746252115ec8a226b4bf8b6e6933a433f1ba61388` |
| `docs/plans/direction-2026-11-30/strategy-review-answer-translation-en.md` | `cb3c8f096ff1733f5a0b7fff737f16328db3dc5b68bfb179edc7e61d554b5a29` |
| `docs/plans/direction-2026-11-30/gates-review-answer-translation-en.md` | `081f94df3d13a14498e6de6271c161c04ca34a93980320a0a6f87e86db826c5d` |
| `CLAUDE.md` | `12e46f913cdc2014f570f2bec00131d01a0973b48e0ad75bc426bba0c9619f5e` |
| `ROADMAP.md` | `3490863a6766041d6b64cc5a27a4b195b2bdfe196f2a434c5a68e2b868a1dcc3` |
