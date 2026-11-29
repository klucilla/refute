<!--
English record (block BN, #218): a faithful translation, by the agent, of Codex's BM1 round 1
answer, which Codex wrote in Portuguese. The original, codex-bm1-answer.md (SHA-256
797d3f8ff036e8913a9d27a1efc3383a530587e09cdc8d2f3c0030a0324a9018, commit b575ff17), is the record
and is not edited. Links and file:line references are kept as in the original.
-->

**BM1 must stop before the launch.** The diagnostic recomputes a per-slot output that is already
recorded, and republishes counts of the decision. The two z use the same contrast as F1, with
different denominators. They may be kept as exploratory measures, without giving the slots a new
state.

## This would be a rerun

1. **No.** The code does not call `f1_box` and uses the recorded class and evaluability. However,
   the detrend call recomputes `upper_clip_would_remove` for each null; the discard with `_`
   happens after the computation. The diagnostic also recomputes `null_fails` per star and
   `recorded_null_fails` per class, and reproduces the count of 23 non-evaluable slots. I checked
   that the 40 per-star counts match the decision. The rates of the **new subgroups** have their
   own denominators and are new quantities. For the 23 slots, the maximum depths are new, but
   `over_0_20` reapplies the limit that grounded the recorded non-evaluability.
   [bm_diag.py:365](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:365), [bm_diag.py:481](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:481), [bm_diag.py:547](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:547), [bm_diag.py:587](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:587), [s3_panel.py:347](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:347), [s3_panel.py:448](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:448), [s3_panel.py:1258](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:1258).

   **Are `z_white_det` and `z_ref_det` OE_box? No.** The numerator of both is the signed contrast
   between the detrended means, which F1 takes in absolute value. `z_white_det` uses the white
   uncertainty of the pre-detrend reference. `z_ref_det` adds that same reference's red term. F1
   estimates `s2`, the effective weights and the red term from the detrended curve. The `|z| > 3`
   cut in the diagnostic only subdivides fails already recorded.
   [bm_diag.py:363](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:363), [bm_diag.py:506](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:506), [screen_d5.py:342](/C:/Projetos/refute/src/refute/packs/tess/screen_d5.py:342).

## Tool blockers and the other checks

2. **Yes.** The states enter as labels and the OE_box values enter the distribution. I checked
   the stdout's SHA-256 against the journal and the hashes of the 40 records against the stdout.
   For this snapshot, the attempt ended with code 0, with no refusals and no pending stars. The
   tool validates the hashes, but omits the explicit success and completeness checks that the
   decision uses.
   [bm_diag.py:410](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:410), [bm_diag.py:535](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:535), [log.jsonl:5240](/C:/Projetos/refute/docs/validation/v0.5.13/log.jsonl:5240), [s3_panel.py:1090](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:1090).

3. **Yes** for the exposed and offline scope. **No** for failing closed on every differing file.
   The path opens only the curves of the `v0513-s3-screen-2` cache, plus the records and the local
   provenance metadata. The loader refuses a missing or differing FITS, and the code checks the
   curve and the rebuilt nulls. But `pools-r3.json`, manifest −3 and log −2 are accepted as long as
   they remain readable as JSON, even with different bytes. The three current hashes match the
   frozen bindings. I confirmed the presence of the 40 FITS without opening the curves.
   [bm_diag.py:333](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:333), [bm_diag.py:430](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:430), [bm_diag.py:530](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:530), [bm_diag.py:569](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:569), [s3_panel.py:568](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:568).

4. **No.** The four distance groups use `≤ 0.5` day and Wilson 95%. The flare groups give only
   numerator and denominator, with no rate and no Wilson. The per-star summary omits the spread of
   `z_white_raw`. The JSON's destination and labels match the plan. The unit and the plan are
   still outside `HEAD`, so the normal launcher would refuse the snapshot before starting. The
   3,000 CPU-s limit is configured, but the meter checks consumption at intervals of up to one
   second and interrupts only after exceeding it.
   [plan.md:76](/C:/Projetos/refute/docs/validation/v0.5.13/step3/bm/plan.md:76), [bm_diag.py:298](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:298), [bm_diag.py:495](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:495), [bm_diag.py:548](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:548), [bm-diag.json:11](/C:/Projetos/refute/docs/validation/v0.5.13/units/bm-diag.json:11), [launch_v1.py:343](/C:/Projetos/refute/docs/validation/v0.5.13/tools/launch_v1.py:343), [jobrun.py:365](/C:/Projetos/refute/docs/validation/v0.5.12/tools/jobrun.py:365).

5. **Yes** for the chain's integrity and for the absence of a silent retry through the launcher.
   I compared 311 files of `src/`, of the units and of the bindings with `main` and the index, with
   no divergences. The unit declares `retry_class: checker`, but `scientific` and
   `emits_case_values` disable that route. The separate route with `--approval` is recorded, but
   the launcher accepts the given value without verifying the authorization at its source for
   this unit.
   [s3-manifest-r.json:46](/C:/Projetos/refute/docs/validation/v0.5.13/manifests/s3-manifest-r.json:46), [bm-diag.json:8](/C:/Projetos/refute/docs/validation/v0.5.13/units/bm-diag.json:8), [launch_v1.py:255](/C:/Projetos/refute/docs/validation/v0.5.13/tools/launch_v1.py:255).

6. **Yes.** There are definition and interpretation problems.

   - **Parity and detrend check out.** The contrast uses odd minus even, with `inject`'s epoch
     convention, and applies the same AM2 detrend to the null whose hash was checked. The distances
     use the minimum over epochs with cadences inside the box. The gap edges come from the already
     filtered curve, so removals by quality and by mask can also produce a gap.
     [bm_diag.py:115](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:115), [bm_diag.py:169](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:169), [bm_diag.py:351](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:351), [s3_panel.py:222](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:222), [s3_panel.py:367](/C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:367).
   - **Flare and χ².** `flares_near` may count a peak near an epoch with no cadence inside the box.
     The synthetic test does not cover that case. `chi2_bins` anchors the bins at the first
     cadence **of the baseline**, and `chi2_window > chi2_bins` alone does not identify a noise
     excess caused by the mask. `chi2_point` is the version, without the weight cap, of F1's
     internal `s2`, which the panel did not record.
     [bm_diag.py:158](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:158), [bm_diag.py:203](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:203), [bm_diag.py:388](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:388), [screen_d5.py:248](/C:/Projetos/refute/src/refute/packs/tess/screen_d5.py:248), [test_v0513_bm_diag.py:88](/C:/Projetos/refute/tests/test_v0513_bm_diag.py:88).
   - **Viability.** The marginal binomial tail is correct for a fixed `p`. The code mixes DEV-H and
     DEV-T to estimate `p`, projects onto **167 positions, all beyond the cap of 120**, and does not
     compute the joint probability of getting 20 quiet **and** 20 active, although the docstring
     announces that reading. Within the authorized list, zero DEV-T positions remain to be
     examined.
     [bm_diag.py:52](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:52), [bm_diag.py:235](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:235), [bm_diag.py:430](/C:/Projetos/refute/docs/validation/v0.5.13/tools/bm_diag.py:430), [plan.md:97](/C:/Projetos/refute/docs/validation/v0.5.13/step3/bm/plan.md:97).

The review was read only. The diagnostic and the tests were not run.

VERDICT: REFUTED
