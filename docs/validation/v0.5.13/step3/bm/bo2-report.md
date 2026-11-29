# Block BO2 (#218): the exploratory report of the diagnostic of Part R's failed panel

Labels: `exploratory`, `post hoc`, `method_status: not_validated`. This report generates
hypotheses only. It changes no verdict and re-scores no recorded result: the panel's
`s3-result-r.json` (SHA-256 `69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da`,
`panel_passes` false) stands as it is.

**The source.** The approved rerun `bm-diag-v2` (#218 comment 7264151266; record
`step3/bm/rerun-approval.json`) ran once.
- It used 248.9 CPU-s and downloaded nothing.
- Its output is `step3/bm/bm-diagnostic-v2.json`, SHA-256
  `4296271f62600a1f452b00cfcf0cd498245f8be1e92e62578761389c6fd06ac6`, commit
  `31ef935045e094df2ff55e97c80cf1fa8d2e88a7`.
- Every number below is read from that file.
- **Its coverage:** the null slots of manifest R that are evaluable, 998 quiet and 979 active.
  The recorded states and OE_box values are read from the panel's batch records.

## 1. The concentration

**By star.** The null fails are spread, not concentrated (counts read from the result).
- **Quiet:** 51 fails, per star 6, 6, 6, 4, 4, 4, 3, 3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0.
  **5 of the 20 stars** hold half of them.
- **Active:** 79 fails, per star 8, 8, 7, 7, 6, 6, 6, 5, 4, 4, 4, 3, 3, 3, 2, 2, 1, 0, 0, 0.
  **6 of the 20 stars** hold half.
- 17 quiet and 17 active stars have at least one null fail. No single star or handful of stars
  explains the failure.

**By position.** The recorded null fail rate is given near (at most 0.5 day) and far, with
Wilson 95 % intervals.

| Group | Quiet near | Quiet far | Active near | Active far |
| --- | --- | --- | --- | --- |
| Gap above 20 min (`d_gap`) | 49/894 = 5.5 % [4.2, 7.2] | 2/104 = 1.9 % [0.5, 6.7] | 71/837 = 8.5 % [6.8, 10.6] | 8/142 = 5.6 % [2.9, 10.7] |
| Orbit gap above 0.5 d (`d_orbit`) | 28/402 = 7.0 % [4.9, 9.9] | 23/596 = 3.9 % [2.6, 5.7] | 39/452 = 8.6 % [6.4, 11.6] | 40/527 = 7.6 % [5.6, 10.2] |
| Momentum dump (`d_dump`) | 41/758 = 5.4 % [4.0, 7.3] | 10/240 = 4.2 % [2.3, 7.5] | 69/814 = 8.5 % [6.8, 10.6] | 10/165 = 6.1 % [3.3, 10.8] |
| DEV-T mask edge (`d_mask`) | 46/829 = 5.5 % [4.2, 7.3] | 5/169 = 3.0 % [1.3, 6.7] | 66/743 = 8.9 % [7.0, 11.1] | 13/236 = 5.5 % [3.2, 9.2] |
| Flare-like cadence near a window | 18/232 = 7.8 % [5.0, 11.9] | 33/766 = 4.3 % [3.1, 6.0] (no flare) | 54/455 = 11.9 % [9.2, 15.2] | 25/524 = 4.8 % [3.3, 6.9] (no flare) |

**Reading.** Every group, near or far, stays far above the rule's 0.3 %. Proximity to gaps, to
orbit starts, to mask edges and, for the active stars, to flares raises the rate. Momentum dumps
show no clear effect: their intervals overlap. So the positions modulate the failure, but they do
not explain it. Most slots are "near" a gap above 20 minutes (894 of 998 quiet), because the
quality mask and the DEV-T masks cut many short gaps.

## 2. The noise term: what underestimates, and by how much

**The recorded OE_box against |N(0, 1)|** (the rule fails above 3):

| | Median | Robust scale (median/0.6745) | Above 2 | Above 3 | Above 4 | 99 % quantile |
| --- | --- | --- | --- | --- | --- | --- |
| Expected | 0.674 | 1 | 4.55 % | 0.27 % | 0.006 % | 2.58 |
| Quiet | 0.874 | 1.30 | 15.4 % | 5.1 % | 2.2 % | 6.35 |
| Active | 0.894 | 1.33 | 20.1 % | 8.1 % | 3.9 % | 12.5 |

The core is about 30 % too wide, and the tails are much heavier than a normal's: above 4 they are
350 to 600 times the expected rate. A single inflation factor would have to be very large to
bring the tail to 0.3 %, and would cost sensitivity in every case.

**The white term is right.**
- **Quiet:** the detrended baseline's reduced chi-square with the pipeline errors
  (`chi2_point`) has a median of **0.93** (q10 to q90: 0.86 to 1.03).
- **Active:** the median is 1.18.

**The window term is not.** For the in-box epoch means (one per epoch, white variances only) and
the baseline's duration-width bins:

| Reduced chi-square | Quiet median (q10, q90) | Active median (q10, q90) |
| --- | --- | --- |
| In-box epoch means (`chi2_window`) | **1.65** (0.64, 3.86) | **6.99** (1.82, 61.1) |
| Baseline duration-width bins (`chi2_bins`) | 0.77 (0.58, 0.99) | 2.77 (1.44, 15.0) |

- **What separates the windows from the baseline.** The windows are masked from the trend fit;
  the baseline is fitted. Every one of the 20 quiet stars has its median `chi2_window` above its
  median `chi2_bins`, about twice as large. Most active stars show the same.
- **Why the noise model misses it.** F1 estimates its red term from the baseline's bins. Those
  bins look *quieter* than white (0.77) because the trend absorbs part of their variance. The
  windows the trend does not see carry the extra epoch-to-epoch noise.
- **How large the miss is.** The detrended contrast against the pre-detrend reference
  (`z_ref_det`) has a robust spread of 1.05 and a standard deviation of 1.73 (quiet). Against the
  white term alone (`z_white_det`), the robust spread is 1.26 and the standard deviation 1.99.

## 3. The detrend: before or after?

The same frozen null input was measured without the detrend (median normalization only) and with
the panel's detrend.

| | Quiet | Active |
| --- | --- | --- |
| `z_white_raw`: robust spread, standard deviation | 1.16, 1.19 | 6.35, 34.1 |
| `z_white_det`: robust spread, standard deviation | 1.26, 1.99 | 2.93, 8.65 |
| Recorded fails with \|z_white_raw\| > 3 | 5 of 51 | 61 of 79 |
| Recorded fails with \|z_white_det\| > 3 | **50 of 51** | **79 of 79** |
| Fail rate among \|z_white_det\| ≤ 3 | 1 of 947 (0.1 %) | 0 of 647 |

- **For the quiet stars, the excess appears with the detrend, not before it.** Without the
  detrend the contrast is close to normal: standard deviation 1.19, with 18 of 998 slots above 3,
  13 of which passed F1. With the detrend the tail grows (standard deviation 1.99), and 50 of the
  51 recorded fails sit in it.
- **For the active stars,** the raw contrast is dominated by stellar variability, and the detrend
  is needed. Its residual still carries heavy tails.
- **The hypothesis** (exploratory, not established): the trend is fitted with each window masked,
  so inside each window it is interpolated across the gap. Its error is independent from epoch to
  epoch, so it adds a per-epoch term that F1's noise model, built from the fitted baseline, does
  not see.

## 4. The 23 non-evaluable slots

No limit is re-applied here. The depths are computed from manifest R's reference terms.
- **The quiet star TIC 67512645, slots 39 and 45** (band 3, target SNR 45):
  - the null depths are 0.171 and 0.164;
  - the alternating arm's deep parity (1.25 × the mean) is the largest, 0.214 and 0.205;
  - the red term is 61 to 62 % of SE² (σ_r² about 3.2 to 3.5 × 10⁻⁵), with N_eff about 4.
- **The active star TIC 100267480:**
  - 6 slots of band 2 (target 22.5), where the red control's deep parity is the largest;
  - 15 slots of band 3 (target 45), where the alternating deep parity is the largest;
  - its stress case: a single depth of **0.281** at SNR 45.

  The red term is **99.8 %** of SE² in every one of these. Its activity A is 20.2.
- **The cause:** sizing at a fixed expected SNR on a star whose red term is large gives transits
  deeper than the 0.20 ceiling. The ceiling then makes the slot non-evaluable, and the frozen
  rule counts it as `not_assessed`.

## 5. The viability, by pool

**DEV-T (pools-r3: 287 eligible).**
- **Positions so far:**
  - 120 are listed in manifest -3 (a prefix of pools-r3's order, checked), and 110 were screened;
  - 10 were listed but not screened;
  - **167** are free from position 121 (amendment 10, proposed).
- **Classes among the 110 DEV-T stars read:**
  - quiet 51 (46.4 %, Wilson [37.3, 55.6]);
  - active 18 (16.4 %, [10.6, 24.4]);
  - intermediate 41 (37.3 %).
- **Expected in the 167 free positions:** about 77 quiet, 27 active and 62 intermediate.
- **Exact binomial probabilities**, under a fixed rate equal to the fractions observed:
  - P(at least 20 quiet) is 1.000;
  - P(at least 20 active) is **0.954**;
  - **the joint (multinomial) probability of at least 20 quiet and 20 active is 0.954.**

  The rate's own uncertainty is not included in these. At the Wilson lower bound for active
  (10.6 %), about 18 active stars would be expected, below 20.

**DEV-H:** 8 eligible, all 8 walked (3 read, 5 masked without a read), **0 free**.

## What this suggests for correction 4 (hypotheses only)

1. F1's noise model should include an epoch-level term that sees the windows as the detrend
   leaves them.
   - **The candidate:** the scatter of the per-epoch in-window means about their parity means,
     measured in the window itself.
   - **Why it is a candidate:** `chi2_window` is about twice `chi2_bins` for the quiet stars, and
     about 2.5 times for the active stars.
   - **Its cost:** with few epochs per parity, such an internal estimate has few degrees of
     freedom, so its threshold must follow its own distribution.
2. Flare-like cadences near the windows double the active stars' fail rate. A robust treatment of
   the in-window points, such as excluding positive outliers, could be considered.
3. The 23 non-evaluable slots come from the panel's sizing, not from F1. With the same rule (zero
   `not_assessed`), a new star with a red term as large as TIC 100267480's would fail the panel
   again, whatever F1 does.

These are exploratory leads, to be fixed in a proposed specification correction before any new
star is read. They are not results.
