# Block BM (#218): the plan of the exploratory diagnostic of Part R's failed panel

Labels: `exploratory`, `post hoc`, `method_status: not_validated`.

**Status.** This plan is committed before the diagnostic runs (Process diet 2, item 4). The
question, the quantities and the cases below are also the question of the unit `bm-diag`, which
the meter's journal records, with a machine timestamp, before the launch.

## The question

Why did Part R's null arm fail? In the recorded result (`step3/s3-result-r.json`, SHA-256
`69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da`, `panel_passes` false), the
null arm failed 51 of 1,000 cases (quiet) and 79 of 1,000 (active), where the rule allows 3.
There were also 23 non-evaluable slots. The block's five items:

1. **The concentration.**
   - The null fails per star, and how many stars hold half of them.
   - The fail rate of the slots near and far from the edges of data gaps longer than 20 minutes,
     of gaps longer than 0.5 day (orbit gaps), of momentum dumps (quality bit 32), and of the
     DEV-T mask windows.
   - In the active stars, the rate near and far from flare-like cadences.
2. **The noise term.**
   - The recorded null OE_box distribution against |N(0, 1)|.
   - How much the empirical odd-even difference exceeds the estimate, with the white and red
     terms separated.
3. **The detrend.** Whether the odd-even difference of the nulls is already there before the
   detrend, or appears only after it: the same injected null, measured without and with the
   detrend, as a new quantity.
4. **The 23 non-evaluable slots.** Why their depths fell outside (0, 0.20].
5. **The viability.** How many eligible stars that Part R has not exposed remain, by class, for
   a new measurement on new stars.

## What is NOT computed (why this is not a rerun)

- **No recorded output is given a new value.** F1 (`screen_d5.f1_box`) is never called. No
  OE_box, no pass or fail state, no activity class and no evaluability is computed.
- **The recorded states and OE_box values are only read.** They come from the panel's 40 batch
  records, and each record is checked against the panel run's stdout, whose SHA-256 is in the
  journal. They are used only as grouping labels and as a recorded distribution.
- **The diagnostic writes only to its own file.** Its output is
  `step3/bm/bm-diagnostic.json`, reported beside the result as exploratory and post hoc. It
  replaces and re-scores nothing. `s3-result-r.json` and every other record stay as they are.

## The cases (all exposed already)

- **The curves:** the 40 panel stars of manifest R (`manifests/s3-manifest-r.json`, SHA-256
  `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391`). Each is the screening
  measurement `v0513-s3-screen-2`'s cached product, checked by SHA-256. A missing or different
  file fails closed, and there is no download.
- **The slots:** the 1,977 evaluable null slots. Each null input is rebuilt with `s3_panel`'s
  own functions and checked against manifest R's frozen null input SHA-256; any difference
  stops the run.
- **The 23 non-evaluable slots:** manifest R's reference terms only.
- **The viability:** `step3/pools-r3.json` (the frozen DEV-T order of 287 and DEV-H of 8), the
  screening manifest -3 and the selection log -2. No star outside the 40 is read.

## The quantities (new), per evaluable null slot

All are on the frozen null input.

| Quantity | Definition |
| --- | --- |
| `delta_raw` | The weighted in-box mean of the odd epochs minus that of the even epochs, before any detrend (the sector's median normalization only). |
| `delta_det` | The same after AM2's detrend (`s3_panel.detrend_every_cadence`, unchanged). |
| `sigma_white` | sqrt(1/W_odd + 1/W_even), from the pipeline errors (manifest R's reference terms). |
| `sigma_ref` | sqrt(1/W_odd + 1/W_even + sigma_r² (1/N_eff,odd + 1/N_eff,even)), manifest R's reference terms on the uninjected, undetrended curve. |
| `z_white_raw`, `z_white_det`, `z_ref_det` | delta / sigma, signed. This is not F1's denominator, which uses the detrended baseline's s2 and F1's own red term. |
| `chi2_point` | The reduced chi-square of the detrended baseline cadences (phase distance above one duration), with the pipeline errors: the white term's excess. |
| `chi2_window` | The reduced chi-square of the detrended in-box epoch means, with their white variances 1/W_k. |
| `chi2_bins` | The same for the detrended baseline's duration-width bins. |
| `d_gap`, `d_orbit`, `d_dump`, `d_mask` | The distances (days) from the in-box epoch centres to the nearest gap edge (above 20 minutes), orbit-gap edge (above 0.5 day), momentum dump and DEV-T mask edge. |
| `n_flare_near` | The detrended cadences above +4 robust sigma within one box width of an in-box window. |

- **Reading `chi2_window` and `chi2_bins`:** `chi2_window` above `chi2_bins` means the windows
  masked from the trend fit carry noise that the baseline does not.
- **Frozen groupings:** "near" is at most 0.5 day, half the detrend window. Rates by group come
  with Wilson 95 % intervals.

## The quantities per star and class

- **The concentration:** the recorded null fails, sorted, and the fewest stars that hold half of
  them.
- **The recorded OE_box:** its median, a robust scale (median / 0.6745), the 90 and 99 %
  quantiles, and the fractions above 2, 3 and 4 against the half-normal's.
- **The z spreads:** the robust spread (1.4826 MAD) of each z. A spread of 1 means the estimate
  matches; above 1, it is the empirical inflation.
- **Before or after the detrend:** the recorded fails with |z_white_raw| > 3, and those with
  |z_white_det| > 3.

## The 23 non-evaluable slots (records only)

- **Each arm's depth:** computed from manifest R's reference terms and the slot's target. The
  manifest does not hold these values.
- **Also reported:** which depths exceed 0.20, the red term's share of SE², and the effective
  epoch counts.

## The viability (records only)

- **DEV-T:**
  - the positions screened;
  - those listed in manifest -3 but not screened;
  - those beyond manifest -3's list (the cap of 120, amendment 6).
- **DEV-H:** what is left.
- **The class fractions** among the 113 stars read, with Wilson 95 % intervals. Also the expected
  counts, and the exact binomial probability of at least 20 of a class among the DEV-T positions
  not screened.
- **Caveats for the report:**
  - The charter and the approved plan allow only DEV-H and DEV-T in step 3, so any other pool
    needs a charter amendment.
  - A DEV-T star beyond the 120th also needs one, because of amendment 6's cap.
  - The DEV-T stars were exposed in earlier phases, as development targets. "New" here means not
    read in v0.5.13.

## Cost, machine and stops

- **The cost:** about 1,977 detrend passes at the panel's measured rate (988.7 CPU-s for about
  8,000 cases, including the detrends), so about 250 to 400 CPU-s.
- **The machine:** the cap is 3,000 CPU-s. The workers follow `s3_panel.workers()` (10 in
  business hours, 20 outside), at BelowNormal on processors 8 to 31, in one batch of well under
  30 minutes.
- **No download.**
- **The stops:**
  - a missing cached file, a SHA-256 that differs, a record that does not match the run's
    report, or an exit other than 0 stops the work;
  - nothing is retried without the maintainer's approval;
  - if Codex's round on this plan finds that it would re-score a recorded output, the work stops.

## The tool and the unit

- **The tool:** `docs/validation/v0.5.13/tools/bm_diag.py`, a new file. It imports `s3_panel`'s
  functions and edits none of them.
- **The tests:** its pure helpers are tested on synthetic data in `tests/test_v0513_bm_diag.py`.
- **The unit:** `docs/validation/v0.5.13/units/bm-diag.json`, one launch through `launch_v9.py`.
