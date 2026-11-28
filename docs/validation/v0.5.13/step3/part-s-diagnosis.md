# Part S's failure: a diagnosis (AS4)

Labels: `exploratory`, `post hoc`, `method_status: not_validated`. This is a hypothesis for the future correction, written from the records only, with nothing new run. It proposes no change of code or rule (AS4).

## 1. What differs between U and B6

Nothing in the geometry. Both families use the frozen M1 recipe (`docs/validation/v0.5.12/step1/m1_common.py`), and manifest S's ten cells use the same times, epochs and box:
- **Times and coverage:** 37,440 cadences, two sectors.
- **Box:** P = 3.7 d, T0 = 1326.3, duration T = 2.5 h, depth 0.002.
- **Epochs:** the same set of odd and even epochs, with the same in-transit cadences.
- **In-transit weights:** the same, as manifest S records. Every one of the ten cells has `W_odd` = `W_even` = 1,458,333,333.3, and the same white-control depth, 0.000185164.

**The only difference is one cadence's uncertainty.** In `m1_common.sigmas`, B6 sets `s[b_idx] = SIGMA0 / 1e6`.
- `b_idx` is "the earliest cadence of the baseline, `d(t, 0) > T`".
- That one out-of-transit cadence therefore has a weight `1/σ²` that is 10¹² times every other cadence's.
- U has every σ equal to σ0 = 600 ppm.

## 2. Which term of F1 stops modelling the correlated noise

F1 (`src/refute/packs/tess/screen_d5.py`, `_f1_box` and `_noise_f1`, correction 2 revision 1) scores `OE_box = |m_odd − m_even| / sqrt(v_odd + v_even)`, with `v_par = s2/W_par + σ_r²/N_eff,par`. The numerator does not involve the baseline. The two noise terms come from the baseline, through inverse-variance weights:
- `m_b` is the weighted baseline mean, and `s2 = Σ w_b (f_b − m_b)² / (n_b − 1)`;
- the bins of width T from the first time have weighted means `μ_k` and weights `W_k`, with `μ̄` their weighted centre, `Q0 = Σ W_k (μ_k − μ̄)²`, and `C = 2 Σ W_k (prefix_k / B)`;
- `σ_r² = max(0, (Q0 − s2 (M − 1)) / C)`.

**In B6 the one heavy cadence dominates every weighted sum.**
- **`m_b` and `μ̄`** both equal, to about 10⁻¹², that cadence's flux. Its white noise is negligible (σ0/10⁶), so they equal 1 plus **the red-noise value at that one time**, `r_b`.
- **The residuals in `s2` and `Q0`** are therefore measured about one realization of the red process, not about its mean. Each carries an extra term in `(r_b − r̄)²`.
- **The weight sum and `C`:** the heavy cadence is the earliest baseline cadence, so its bin is the first. That bin holds almost all of `B`, `prefix_k / B` is about 1 for every later bin, and `C` is about twice the light bins' weight, against about once in U.
- **In expectation,** these effects roughly cancel. Under a simple model with M bins of n cadences each, `E[σ_r²]` is close to the true value in both families.
- **The spread is not the same.** In B6 the estimate moves with `(r_b − r̄)²`, a single draw: close to one degree of freedom, where U averages over the bins. When `r_b` lies near the mean, the red variance, and with it `s2`'s red part, is underestimated and the denominator is too small. When `r_b` lies far, both are overestimated.

**The hypothesis.** The red term `σ_r²/N_eff` (with the `s2/W_par` term next to it) fails to model the correlated noise in B6. Its estimate is anchored to the red value at the single dominant-weight baseline cadence, so it varies far more than in U.
- That would give both observed failure modes at once:
  - too many null rejections (an underestimated denominator): 16 to 71 of 3,000 against U's 7 to 14;
  - too few red-control rejections (an overestimated denominator): 242 to 277 of 300 against U's 290 to 294.
- It would also explain why the white-only regression passed. Without red noise, `r_b` is 0 and the anchoring costs nothing (M2's recorded B6 result; v0.5.12).

**A prior exploratory record agrees.** v0.5.12's `docs/validation/v0.5.12/step4/explore-candidate3.json` used the same estimator form with per-epoch red blocks. At σ_r = 1e-3:

| Family | Null fails / 1,000 | Median σ_r estimate (true 0.001) |
| --- | --- | --- |
| U | 5 | 0.00099 |
| B6 | 16 | 0.00085 |

That record is exploratory and post hoc; it decided nothing, and it is quoted here, not rerun.

## 3. What this does not establish
- It is not a measured attribution: no diagnostic was run, and the per-case `σ_r` estimates of Part S are not in its batch records.
- It does not say which correction to make. That belongs to the charter's correction path: a dated specification correction stating the known results, a fresh blind review, tests before the source, the exact diff for approval, and a new measurement on fresh seeds and injections.
- Part S's result stays as recorded (AS1): `part_s_passes: false`, and #224 is not met in this measurement.
