# Block BN (#218): the plan of the diagnostic of Part R's failed panel, version 2 (a rerun to be approved)

Labels: `exploratory`, `post hoc`, `method_status: not_validated`.

**Status.** Proposed, not run. It runs only after the maintainer's explicit approval of this rerun
in #218, with its reason and this exact procedure (Process diet 2, item 4).

**Version 1 stays as the record.** Version 1 (`plan.md`, `tools/bm_diag.py`, `units/bm-diag.json`,
commit `b575ff17`) is what Codex's BM1 round refuted, and it is not edited. This version is a set
of new files that cover that round's findings (`codex-bm1-answer.md`, with its English record
`codex-bm1-answer-en.md`).

## Why it is a rerun, and the reason for it

**The reason.** To understand why the panel's null arm failed (`step3/s3-result-r.json`, SHA-256
`69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da`, `panel_passes` false: null 51
of 1,000 quiet and 79 of 1,000 active against at most 3; 23 non-evaluable slots) before
correction 4 is written.

**Why it is a rerun.** The "with detrend" measure repeats the panel's detrend (`detrend_parts` with
the default `DetrendParams`, the scheduled windows masked from the fit, division at every
cadence) on the same frozen null inputs. That makes it a rerun under item 4, and it runs only with
the maintainer's approval of this rerun.

**What is never recorded:**
- The detrend's upper-clip mask is not counted or written.
- F1 is never called.
- No OE_box, pass or fail state, activity class, evaluability or decision count is computed.

## Codex's BM1 findings and how version 2 covers them

| Finding (BM1 round 1) | Version 2 |
| --- | --- |
| The detrend forms the recorded `upper_clip_would_remove` | `detrend_flux` calls `detrend_parts` and keeps only the trend; the clip mask is never counted. The repeated detrend is covered by the rerun approval. |
| Null fail counts per star and class recounted | Read from `s3-result-r.json` (`classes.<cls>.null` and `per_star[].null.fail`), never recounted; the per-slot states are read from the batch records as labels only. |
| `over_0_20` re-applies the recorded limit | Removed. For each non-evaluable slot and stress case: each arm's depth on the deeper parity, the largest arm, and the white and red parts of SE² and of the controls' added variance. No limit is applied; the recorded reason is copied. |
| Record files not bound | Manifest R, `s3-result-r.json`, `pools-r3.json`, manifest -3 and log -2 must be committed as they are (equal to HEAD), and their blob SHA-256 are written in the output. |
| No panel-run success check | The panel run's single `after` entry must show status ok and exit 0, its stdout must be the journal's, with no refusal, no star left and 40 stars run. |
| Flare groups without rate or interval | Rates with Wilson 95 % intervals; a flare cadence counts only within one box width of an epoch that holds an in-box cadence. |
| `z_white_raw`'s spread missing per star | Added (`z_white_raw_robust_sd`). |
| Viability mixes the pools; no joint probability | By pool. The class fractions come from the DEV-T stars read (110), and the free DEV-T positions are amendment 10's (proposed): position 121 onward of pools-r3's frozen order. The output gives the exact binomial probabilities of at least 20 quiet and of at least 20 active, and the exact joint (multinomial) probability of both. DEV-H: 8 eligible, all screened, 0 free. |
| `chi2_window > chi2_bins` alone does not identify a mask effect; `chi2_point` is F1's s2 without the cap | Reported as an indication only, not as an identification. `chi2_point` is named as F1's internal s2 without the weight cap, which the panel did not record. |

## Codex's BN1 round 1 findings (tool only) and the fixes

| Finding (BN1 round 1) | Fix |
| --- | --- |
| The launch check does not bind the live run to the journaled attempt (only the last argument checked; an abandoned attempt could look open) | `single_launch_problems` follows `s3_panel.run_launch_problems`: exactly one `before` of the unit, the journal's last entry with no `after` or `abandoned` for its attempt, `REFUTE_RUN_OUT` in that attempt's own run folder, the exact argv of the committed unit, `launch_v9.py`, no approval and no retry. |
| The approval record is not required to come from `bm-approval` | `s3_screen.metered_output_problems`: the committed record must be the output of a successful metered `bm-approval` launch (exit 0, by `launch_v9.py`, the record's blob SHA-256 in its `outputs_sha256`). |
| The gate trusts stored flags; the hashes may be substrings; the commit is not checked; missing timestamps pass | Every check is made on the hashed body: the line alone on a line, and the tool's and unit's SHA-256 and the procedure's commit (the last commit touching the plan, tool or unit) as whole hexadecimal tokens. `created_at` must be present and equal to `updated_at`, in the gate and in the recorder. |
| The non-evaluable stress case reported with arms it never had | `stress_terms`: its single equal-parity trapezoid depth (45 × SE) with the white and red parts of SE², and the recorded reason. |
| `mask_edges` kept edges up to one day outside the curve's span | Only edges within the span are kept. |

## The single use

`bm_diag_v2.py` refuses unless all of these hold:
- **The approval record.** `step3/bm/rerun-approval.json` is committed as it is, and it is the
  output of a successful metered `bm-approval` launch, made from the maintainer's #218 comment.
  - Its hashed body holds the line `APPROVE-BM-DIAG <this plan's SHA-256>` alone on a line.
  - The body names the tool's and the unit's SHA-256, and the commit that holds them.
  - The comment is the maintainer's and unedited, with both timestamps present and equal.
- **The files.** The plan, the tool and the unit are committed as they are.
- **The launch.** This is the live run of the unit's only launch: the journal's last entry, still
  open, in its own run folder, by `launch_v9.py` with exactly the unit's argv, with no approval
  and no retry.
- **The marker.** The exclusive consumption marker `step3/bm/bm-diag-v2-consumed.json` does not
  exist. It is created before any curve is read.

## The cases (exposed only)

- **The curves:** the 40 panel stars of manifest R (SHA-256
  `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391`), read as the cached screened
  products of `v0513-s3-screen-2` and checked by SHA-256. A missing or different file fails
  closed, and there is no download.
- **The slots:** manifest R's evaluable null slots (its recorded evaluability, read). Each null
  input is rebuilt and checked against manifest R's frozen SHA-256.
- **The non-evaluable slots and stress cases:** manifest R's reference terms.
- **The viability:** `pools-r3.json`, manifest -3 and the selection log -2.

## The quantities (per evaluable null slot)

- **`delta_raw`, `delta_det`:** the odd minus even in-box weighted means, before the detrend and
  after the repeated detrend.
- **`sigma_white`:** sqrt(1/W_odd + 1/W_even).
- **`sigma_ref`:** adds σ_r² (1/N_eff,odd + 1/N_eff,even), manifest R's pre-detrend reference.
- **The z values:** `z_white_raw` and `z_white_det` are delta / `sigma_white`; `z_ref_det` is
  `delta_det` / `sigma_ref`. They are signed, and not OE_box (other denominators).
- **The chi-squares:**
  - `chi2_point` is the detrended baseline's reduced chi-square with the pipeline errors (F1's
    internal s2 without the weight cap);
  - `chi2_window` is that of the in-box epoch means with their white variances;
  - `chi2_bins` is that of the baseline's duration-width bins, anchored at the first baseline
    cadence.
- **The distances (days):** `d_gap` (gaps above 20 minutes), `d_orbit` (above 0.5 day), `d_dump`
  (quality bit 32 from the product's raw QUALITY column) and `d_mask` (DEV-T mask edges), each
  the minimum over the epochs with in-box cadences.
- **`n_flare_near`:** see the table above.

**Per class:**
- the recorded counts read from the result, and the fewest stars holding half of the null fails;
- the recorded OE_box distribution against |N(0, 1)|;
- the robust spread of each z;
- the medians and quantiles;
- the fail rates (Wilson 95 %) near and far for each distance at 0.5 day, by flare, and by
  |z_white_raw| and |z_white_det| above 3.

## Cost and machine

- **The estimate:** about 1,977 detrend passes, at the panel's measured rate (988.7 CPU-s for
  about 8,000 cases with detrends), so about 250 to 400 CPU-s. The cap is 3,000 CPU-s, and there
  is no download.
- **The machine:** the workers follow `s3_panel.workers()` (10 in business hours, 20 outside),
  BelowNormal, on processors 8 to 31, in one batch well under 30 minutes.

## Order and stops

1. **Before the run:** the maintainer approves this rerun in #218 (the comment names this plan,
   the tool and the unit by commit and SHA-256). Then `bm-approval` records the approval, and the
   record is committed.
2. **The run:** `bm-diag-v2` runs once.
3. **After the run:** the output is committed beside the result, as exploratory and post hoc.

**The stops:** a refusal, a missing or different file, an exit other than 0 or the CPU cap stops
the work. There is no resume and no retry without the maintainer's new approval.

## The files

- `docs/validation/v0.5.13/tools/bm_diag_v2.py`;
- `docs/validation/v0.5.13/tools/bm_approval.py`;
- `docs/validation/v0.5.13/units/bm-diag-v2.json`;
- `docs/validation/v0.5.13/units/bm-approval.json`;
- the tests, on synthetic data only: `tests/test_v0513_bm_diag_v2.py`.
