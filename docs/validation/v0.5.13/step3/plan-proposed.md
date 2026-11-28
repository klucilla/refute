# Step 3 (#224): the plan, proposed (block AL2)

**Status: proposed, not approved.** Labels: `exploratory`, `method_status: not_validated`.
Codex's single round (`step3/codex/plan-r1-*`) gave `WEAKENED`, with six blocking findings and one
that does not block. Section 8 applies each finding. **Where section 8 adds to or changes a rule
of sections 2 to 7, section 8 governs.**
Nothing of step 3 has run. The plan follows the charter's step 3 (`docs/plans/v0.5.13-charter.md`,
"Step 3. #224", as written there), its section 6 (data and exposure) and section 8 (the meter, the
MAST reads, the order proof), and amendments 3 and 4 (the checkpoint of step 3 on 2026-12-11, and
J2's progress report the same day). Where this plan and the charter differ, the charter governs.

## 1. The question

Is F1 (the corrected F1 of `src/refute/packs/tess/screen_d5.py`, as at HEAD) calibrated under
correlated noise? The charter asks this two ways:
- on synthetic families with AR(1) red noise;
- on injections into real TESS light curves of quiet and active stars.

#224 passes only by step 3's rules (Part A's exit criterion 3). Ordinary real-data use of F1 waits
for #224. No `src/` change is planned: an estimator or decision-rule change needs a dated
specification correction, a fresh blind review, tests before source and the approval of the exact
diff (the charter's stops 3 and 4).

## 2. Part S: the synthetic families

**The recipes.** The frozen v0.5.12 M1 geometry and the white-noise recipes U and B6 are reused,
unchanged, from `docs/validation/v0.5.12/step1/m1_common.py`, the generator of M1 and M2.

**The cells.** There are ten:
- **Eight AR(1) cells:** {U, B6} × RMS {`3e-4`, `1e-3`} × τ {1 h, 6 h}.
  - Stationary Gaussian AR(1) noise, with `rho = exp(-Δt/τ)` between successive observed cadences,
    gaps included.
  - `flux_err` is unchanged by the added red noise.
- **Two B6 block cells at RMS `1e-3`:**
  - one with the v0.5.12 aligned red blocks (`docs/validation/v0.5.12/step4/explore_candidate3.py`,
    its block rule);
  - one with duration-width blocks anchored half a duration after the first cadence, with no
    transit-aligned override.

**The cases per cell:**
- 3,000 equal-depth (null) cases;
- 300 white-control cases;
- 300 red-control cases.

For each control pair the geometry and the noise are shared:
- The white control adds `5 sqrt(1/W_odd + 1/W_even)` to the odd depth.
- The red control adds `5 sqrt(1/W_odd + 1/W_even + Var_red(odd_mean − even_mean))`, with the
  generating covariance and the fixed inverse-variance weights. Neither depth uses an F1 output.

This is 3,600 F1 calls per cell, 36,000 in all.

**The seeds.** Disjoint ranges, frozen in the manifest before any F1 call:
- per cell and per arm (null, white control, red control);
- disjoint from M1 (1 to 3,000), M2 (100,001 to 103,000), M2's control (200,001 to 200,300) and the
  exploratory `explore_candidate*` ranges.

The intentional pairing (control pairs share geometry and noise) is frozen in the same manifest.

**Input identity.**
- Every case's realized-input hash is frozen in the manifest before F1 runs, and checked against
  prior case records: M1's `m1-inputs.json`, M2's `m2-inputs.json` and the exploratory candidates'
  records. A collision refuses the run.
- The historical white-only regression (M2's rule on U and B6) is retained and reported. The
  correlated white-control results are reported beside the red control.

**The rule, frozen before any F1 call.**
- `z = 1.959963984540054`.
- Every null cell: at most 19 F1 rejections of 3,000, and zero `not_assessed`.
- Every red-control cell: at least 281 rejections of 300, and zero `not_assessed`.
- Every attempt is retained and reported. A failed required check leaves #224 unmet.

## 3. Part R: injection into real TESS light curves

**The pools** (charter, section 6, and step 3's wording), frozen before any read:
- **DEV-H:** exposed hosts with a run record, SPOC 2-minute data, and no TOI, CTOI, known planet
  host or EB-catalogue entry. Derived again by a committed script over the run records.
- **DEV-T:** the exposed TOIs, the fallback list. Each previously recorded transit is masked within
  one recorded duration either side of its centre, and a star with an incomplete mask ephemeris is
  skipped.
- Both lists are deduplicated by TIC, with the provenance of each eligible product.
- Each list is reconciled against the committed exposure evidence, the protected identifiers and
  route (d1)'s census lists (KELT-FP and the ground-discovered planets are never read). Any
  unresolved identity fails closed, and eligibility and its reason are logged before the read.

**The screening:**
- Each pool is ordered by SHA-256 of `v0513-f1-real-20261126/<TIC>`, with the numeric TIC as the
  tie-breaker.
- At most 40 DEV-H and 40 DEV-T stars are screened; DEV-T is used only for a class shortfall.
- For each TIC, the lowest-numbered eligible SPOC 2-minute sector, with a deterministic product
  tie-breaker recorded in the manifest.
- The reads: finite PDCSAP flux and positive finite errors, with the repository adapter's fixed
  quality mask and sector normalization.
- **The activity statistic** is computed before injection and detrending:
  - nonoverlapping two-hour bins anchored at the first valid cadence, each with at least 45
    cadences, and at least 24 eligible bins;
  - `A` = the RMS of the weighted bin means about their mean, divided by `sqrt(mean(1/W_b))`;
  - quiet is `A < 1.5`, active is `A ≥ 3`;
  - intermediate and unusable stars are logged.
- The goal is 20 quiet and 20 active distinct TICs. A class shortfall leaves the real-curve check
  unmet.
- The classification and selection log is frozen and pushed before any F1 result. MAST reads are
  authorized only for the reconciled products of the pushed screening manifest.

**The injections:**
- **The slots:** 50 geometry slots per star.
  - PCG64, with the per-slot seed derived from the base seed (SHA-256 of the lowercase hexadecimal
    approval commit ID, ASCII), the measurement ID, the TIC and the slot number.
  - Allocated 17, 17 and 16 to the expected-SNR bands `[10,15)`, `[15,30)` and `[30,∞)`, with targets
    12.5, 22.5 and 45.
- **The geometry:**
  - 2.5-hour boxes; periods log-uniform over 1 to 6 days; epochs uniform over one period;
  - the first of at most 128 draws meeting the timestamp and mask rule: at least two epochs per
    parity with at least 80 % of their nominal cadences;
  - a slot that exhausts its draws is unassessed.
- **The sizing:** expected SNR is computed on the uninjected curve, by the independent
  injection-sizing prescription.
  - Inverse-variance cadence weights.
  - A red term from the variance of nonoverlapping duration-width out-of-transit bin means, minus
    their expected white variance, floored at zero.
  - Effective epoch counts from the epoch weight sums.
  - The reference terms are recorded.
- **The four arms, per slot,** on the same background:
  - equal depth;
  - alternating depths, with a shallow-to-deep ratio of 0.60 at the same mean depth, and the deeper
    parity alternating by slot;
  - the historical white control;
  - the red control, with `σ_r²(1/N_eff,odd + 1/N_eff,even)`.

  A non-finite reference, or a depth outside `(0, 0.20]`, makes the slot non-evaluable; it stays in
  the planned denominator.
- **The pipeline:**
  - injection into normalized flux;
  - the fixed detrending pass (the repository's `detrend`, with its default `DetrendParams`), with
    the scheduled transit windows masked from its trend fit;
  - F1 at the injected ephemeris.

  The original timestamps, gaps and quality masks are kept.
- **The stress case:** one equal-depth, high-SNR trapezoid per star (10 % ingress, 10 % egress),
  reported separately.

**The rule.** Per activity class there are 1,000 planned cases of each kind, that is 8,000 F1 calls
before losses, plus 40 stress cases.
- **Null:** zero `not_assessed`, and at most 3 rejections of 1,000 per class (the historical Wilson
  constant, a fixed panel criterion).
- **Red control:** at least 937 rejections of 1,000, and zero `not_assessed`.
- **Losses:** a missing, exhausted or non-evaluable planned null or red-control slot counts as
  `not_assessed` in its class.
- **Reported:** the alternating arm by class and SNR band; the white control beside the red
  control; per-star counts; a star-cluster resampling interval.
- **Declared limits** (charter):
  - sensitivity is gated on the five-reference-sigma contrast;
  - the 1 % criterion is an engineering check;
  - with 20 stars per class, the Wilson upper endpoint is about 16 % even at zero affected stars;
  - repeated injections on one star establish neither independent-target confidence nor a
    population-wide bound.

## 4. The order of work, and the stops

1. **This plan**, one Codex round. **STOP: your approval** (it gives the approval commit, hence the
   base seed).
2. **The cost probe** (section 5), before any step 3 measurement: a small, resumable timing run on
   synthetic development curves only. It reads no DEV product and calls no F1 on a step 3 input. If
   the refined projection does not fit, **STOP** with the options.
3. **The tools and the units, with tests:**
   - the AR(1) and block generators, the control depths, the input-identity freeze, the pool
     derivation, the screening and the activity statistic, the slot and SNR sizing, the panel
     runner and the decision, from the record only;
   - each unit committed before its first run, and no `src/` change.
4. **Manifest S** (synthetic: cells, seeds, pairing, input hashes, code hashes) and **the screening
   manifest** (the frozen DEV-H and DEV-T lists, the order, the exposure reconciliation). One
   Codex review. Then the push with `CI: order-proof`. **STOP: the pre-registration.**
5. **After your approval:**
   - the synthetic run;
   - the MAST reads of the screened products only;
   - the activity classification and the selection log, pushed before any F1 result;
   - **manifest R** (the selected stars, sectors, masks, slots, depths, detrending parameters,
     noise-reference code), pushed with its order proof;
   - the panel run.
6. **STOP: the results.** A failed required check stops at the charter's correction path (a
   specification correction, a fresh blind review, a follow-up measurement on fresh seeds and
   injections with its manifest approved in #218). Nothing is adjusted.

## 5. The CPU projection

**The basis, measured in v0.5.12's journal** (`docs/validation/v0.5.12/log.jsonl`), with the
corrected F1 of `6f83a91`:
- M2: 21,000 cases (rebuild, hash check, F1) in 879.5 unit CPU-s, about **42 ms per case**;
- M2's control: 2,100 cases in 72.4 CPU-s, about 34 ms per case;
- the input freeze of 23,100 cases: 56.2 CPU-s, about 2.4 ms per case.

**Not measured: the detrending pass.** The repository's `detrend` fits a robust quadratic, with up
to 3 rounds, at every 0.1-day knot (window 1 day, at least 30 points). A 27-day sector gives about
270 knots of about 720 points each. That suggests about 0.2 to 0.5 CPU-s per pass, an estimate
from the algorithm that the cost probe measures before any run.

**The overhead of routine units.** Each `git`, `gh`, stage or commit unit now costs about 6 to 7
CPU-s, rising with the journal's size. Step 3's work needs about 120 such units.

| Part | Work | CPU-s (low to high) |
| --- | --- | --- |
| S: inputs and identity | 36,000 inputs, AR(1) and blocks, hashes, prior-record check | 200 to 400 |
| S: F1 | 36,000 × 34 to 42 ms | 1,224 to 1,512 |
| R: screening | up to 80 stars: read, mask, activity | 100 to 300 |
| R: sizing | 2,000 slots: draws and reference terms | 100 to 300 |
| R: detrending | 8,040 passes × 0.2 to 0.5 s | 1,608 to 4,020 |
| R: F1 | 8,040 × 42 ms | 338 |
| Cost probe | 20 synthetic curves: detrend and F1 | 30 to 60 |
| Routine units | about 120 × 6.5 s | 780 |
| **Step 3, no failed check** | | **4,380 to 7,710 (1.22 to 2.14 CPU-h)** |

**Against the cap,** from `caps-ledger.json` at this plan:
- used: 9,354.486 CPU-s of 28,800 (2.60 CPU-h);
- left: 19,445.5 CPU-s (5.40 CPU-h);
- less the reserves for the reason map (1 CPU-h) and the seal and final review (1.5 CPU-h): **10,445.5
  CPU-s (2.90 CPU-h) for step 3.**

**The reading:**
- Without a failed check, step 3 fits: 1.22 to 2.14 of 2.90 CPU-h, a margin of 0.76 to 1.68 CPU-h.
- A follow-up measurement after a failed check repeats the failed part on fresh seeds:
  - Part S alone (about 0.4 to 0.5 CPU-h) fits at either end;
  - Part R alone (about 0.6 to 1.3 CPU-h) fits at the low end only;
  - both together do not fit at the high end.
- The cost probe narrows the detrending's range before any measurement. If the refined projection
  does not fit, the work stops with the options; the scope is not reduced on my own.

**Downloads:** up to 80 SPOC 2-minute light curves, about 2 to 3 MB each, so about 0.25 GB; plus the
`gh`, push and Codex units at their estimates. Left: 6 GB less 3.27 GB used = 2.73 GB.

**Disk peak:** about 0.4 GB for the curves and the records, within the 5 GB cap (1.20 GB peak so
far).

## 6. The use of the machine (block AL)
- **In business hours:** at most 10 workers and 2 downloads.
- **Outside business hours:** at most 20 workers and 6 downloads.
- **Priority** BelowNormal.
- **Batches** of at most 30 minutes, resumable: each batch writes its cases' records, and a resume
  skips the cases with a complete record, checked by hash.
- **Processors 0 to 7** stay free (affinity 8 to 31).

## 7. The calendar to the checkpoint of 2026-12-11

| Date | Work | Stop |
| --- | --- | --- |
| 11-28 to 11-29 | This plan, Codex's round | **your approval** |
| 11-29 to 11-30 | The cost probe; the tools, units and tests | a stop if the projection does not fit |
| 11-30 to 12-01 | Manifest S, the screening manifest, Codex's review, the order-proof push | **the pre-registration** |
| 12-02 to 12-04 | The synthetic run; the MAST reads; the selection log pushed; manifest R pushed; the panel run | **the results** |
| 12-05 to 12-10 | The margin for a failed required check (a correction with its blind review and follow-up) | each of its stops |
| 12-11 | The checkpoint (23:59:59 UTC) and J2's progress report in #218 | — |

## 8. Codex's round (`WEAKENED`): the findings, applied

**1. The synthetic arms.**
- `flux_err` is unchanged by the added red noise in all ten cells, the two block cells included.
- **The seeds:**
  - each null case has its own seed;
  - each control pair has ONE background seed, which draws its geometry and its white and red
    noise once; its white and red controls are two arms on that same background, with distinct arm
    IDs;
  - the seed ranges are disjoint by cell and by arm role.
- **The input-identity check** covers every applicable prior record:
  - v0.5.11's calibration inputs;
  - M1's `m1-inputs.json`;
  - M2's and the control's `m2-inputs.json`;
  - the exploratory `explore-candidate*.json`.

  A collision refuses the run.
- **The historical white-only regression is M2's recorded U and B6 results, cited, not run again.**
  A new white-only run would need its own authorization and budget.

**2. The real panel, made explicit.**
- **Expected SNR** = the mean injected depth / the fixed reference standard error of the common
  depth, on the uninjected curve (inverse-variance cadence weights, the red term floored at zero,
  `N_eff` from the epoch weight sums).
- **The white control** adds `5 sqrt(1/W_odd + 1/W_even)` to the deeper parity's depth, on the
  reference weights.
- **The red control** adds `5 sqrt(1/W_odd + 1/W_even + σ_r²(1/N_eff,odd + 1/N_eff,even))`, with the
  independent uninjected reference noise. This approximation is reported with both controls'
  results.
- **The stress case**, one per star:
  - an equal-depth trapezoid, its total duration 2.5 h with 10 % ingress and 10 % egress;
  - its target expected SNR is 45;
  - its geometry comes from the same draw rule, with the slot ID `stress`;
  - it is reported separately.
- **The detrending and the cadences.**
  - The repository's `detrend` removes, after division, the points more than `upper_clip_sigma`
    above 1. That is in tension with "Keep original timestamps, gaps and quality masks".
  - The plan proposes `detrend_parts` with the default `DetrendParams`: the flux is divided by the
    returned trend at **every** cadence, and no cadence is removed. The count of points the upper
    clip would have removed is reported as a diagnostic.
  - **This choice is yours to approve.** The alternative is the default `detrend`, which removes
    those points.
- **The adapter** (the repository's TESS adapter, its fixed quality mask and sector normalization)
  is frozen by code hash in manifest R.

**3. The pools and the exposure, reproducible.**
- **The inputs,** frozen by version and SHA-256 in the screening manifest before any selection:
  - every run record used to derive exposure;
  - the TOI and CTOI, known-host and EB catalogues at their recorded snapshots;
  - the full route (d1) census lists, KELT-FP and the ground-discovered planets;
  - the protected identifiers.
- **Aliases** are resolved by a committed rule (TIC as the key; the recorded TOI to TIC mapping).
- **Exposure is proved per exact product:** for each candidate, the evidence that this TIC's
  **product** (sector, SPOC 2-minute light curve) was read before. A run-record proxy alone does
  not authorize a product.
- **DEV-T's mask ephemerides** come from the recorded TOI parameters with their source and date. A
  star with an incomplete ephemeris is skipped.
- **The selection** walks each pool in its frozen order until each class is filled.
- **Before each selection or read,** the TIC, its aliases and its product are checked against the
  full (d1) lists and the protected identifiers. The decision and its reason are logged before the
  access. Missing evidence, or a possibly reserved product, fails closed.

**4. The order, the seeds and the resumption.**
- Every draw, probe and batch of step 3 starts only after its manifest is pushed in an isolated
  commit with `CI: order-proof`, and after its receipt (push, record-only) is journaled before the
  start.
- **The cost probe** gets its own small manifest and order proof:
  - it is exploratory timing on synthetic development curves;
  - it emits no F1 decision into any record.
- The selection log is published before any scoring. A draw's results are published before any
  acquisition or probe that uses them.
- **The base seed** is the SHA-256 of the full ID of the approval commit of THIS plan (the
  charter's rule), with the initial measurement ID `v0513-s3-initial`, preapproved here.
  - The derivation is frozen in the manifests.
  - A follow-up uses a new ID, passes a geometry and input-identity collision check, and needs its
    approval in #218.
- **Resumption:**
  - only an independent batch that never started may be resumed;
  - running again a scientific batch that started, even with no output, needs an approval
    (Process diet 2, item 4).

**5. The CPU projection, measured before it binds.**
- **Section 5's table is provisional.** Its basis is measured: M2 at 41.9 ms per case with
  rebuild, hash, F1 and record; the control at 34.5 ms; the freeze at 2.43 ms. Its detrending range
  is an estimate.
- **The cost probe,** offline and metered, on representative one-sector synthetic curves (the
  M1 geometry's cadence and gaps, about 20 curves), measures:
  - a detrending pass (up to three fits per knot, two clipping iterations);
  - AR(1) generation and rebuild;
  - the contrast variance without a dense matrix;
  - slot sizing with up to 128 draws;
  - the writing and checking of a batch.
- **Budget by unit type:** tests, Codex reviews, order proofs, pushes, `gh` and the units'
  reservations (each unit reserves its declared CPU before launch).
- **If the measured projection does not fit** the 10,445.5 CPU-s left after the reserves, the work
  stops with the options, their costs and their effect on scope. Nothing is reduced on my own.

**6. The arithmetic and the other caps** (not blocking).
- **CPU:** 4,380 to 7,710 CPU-s against 10,445.514, a margin of 2,735.514 CPU-s at the high end,
  pending the probe.
- **Downloads:** the ceiling is 6 GB by amendment 5b (approved at D1, #218 comment 7240923686,
  commit `184797cd`).
  - Used: 3.27 GB.
  - Step 3: about 0.25 GB of light curves, plus the units' declared estimates (`gh` 5 MB,
    push 2 MB, Codex 50 MB each; about 40 such units, about 0.4 GB).
  - Total about 0.65 GB of the 2.73 GB left.
- **Disk:** within the cap (above).

**7. The stops, explicit.**
- A missed checkpoint is reported in #218 the same day.
- **J2's progress report on 2026-12-11** gives, for each remaining item, the estimate, the time and
  CPU used, and what is left (amendment 3).
- **A correction** (a failed required check):
  - a dated specification correction that lists the results already known;
  - the authorization of a fresh blind review before its adoption;
  - the first results preserved;
  - if `src/` changes, the tests pushed first, then the exact diff with Codex's review submitted
    for your approval;
  - then a follow-up measurement on fresh seeds and injections, with its manifest approved in
    #218.
- **#227 is met** (ROADMAP, AL1), so step 3 may start under the charter's order.
