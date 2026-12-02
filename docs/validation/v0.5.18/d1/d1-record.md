# v0.5.18 D1 record (revision 2, 2026-12-02; revision 1 with Codex rounds 4 to 6 applied, then section 10)

Labels: `exploratory`, `method_status: not_validated`. Charter: `docs/plans/v0.5.18-charter.md` at
2cb2b8999e03549a933309a2fb6875c0305b0f66 (OPEN-V0518), amended by AMEND-V0518-1. Specification:
`docs/plans/v0.5.18-f1-correction-5.md` as revised at e2a37129 (the oracle `tools/f1c5.py`).
This record fixes D1's model, seeds, NR-R5 protocol, timing and sizing rules **before any run that
counts**. Revision 2 adds the numbers the timing fixes (`d1/frozen.json`, written by
`tools/size18.py`) before NR-R5. No binding run is made in block CY (AMEND-V0518-1, item 3).

Tools (all outside `src/`): `tools/sim18.py` (the harness), `tools/seeds18.py` (the seeds),
`tools/size18.py` (sizing and projection), `tools/nrr5.py` (NR-R5), `tools/runlog18.py` (the
launcher and run log). Tests: `tests/test_v0518_d1_tools.py` (synthetic arrays and fabricated
records only).

## 1. The binding model (the charter, section 4)
- **Geometry.** v0.5.17's fixed pool, regenerated, not read: star i in 0..399 has the slots of
  `d2_sim.draw_slots(times(), PCG64(seeds17.seed("v0517-derive", "pool/<i>")), m)` with m = 20.
  The draws are sequential, so these are the first 20 of v0.5.17's 100-slot draw (tested).
  `pool.npz` is on the Drive only; nothing is downloaded. Provenance: `d2_sim.py`, `seeds17.py`,
  `synthetic.py`, `seeds.py` and `screen_d5.py` have the SHA-256 of v0.5.17's `d17-check` before
  line, with numpy 2.5.3 and scipy 1.18.1. A slot that `draw_slots` cannot place is lost as
  `exhausted`.
- **Star occurrence.** One fresh noise realization per star occurrence, shared by its 20 slots
  and both arms. White 600 ppm (W), plus a stationary AR(1) of RMS 1e-3 and tau 6 h (R6,
  `d2_sim.ar1_batch`). Flux = 1 + noise; error 600 ppm at every cadence.
- **sigma_true.** sigma_true² = qᵀCq, where q is the slot's signed normalized contrast weight
  (`d2_sim.q_matrix`) and C = s0² I (+ RMS² K for R6). No F1 enters it. `geometry-1` records, for
  all 400 stars, sigma_true per slot (W and R6), the invalid-sizing slots, the smallest
  eigenvalue of the R6 contrast covariance Q C Qᵀ over each star's active slots and whether its
  Cholesky factor exists, and a geometry hash.
- **Arms** (R-a). sigma_ref = sigma_true / a; a = 1.5 for the joint pass. Common depth
  b = target × sigma_ref, with manifest R's bands: 12.5 for slots 0–16 and 22.5 for 17–19. The
  null arm has b on both parities. The red arm has b + D × sigma_ref on the deeper parity (odd for
  an even slot, even for an odd one), with D = 2.00. Injection is manifest R's multiplicative box
  (`s3_panel.inject`, re-stated in `sim18.inject` and tested equal). A slot whose depths at
  a = 1.5 or a = 1 fall outside (0, 0.20] is lost as `invalid sizing`.
- **Multiplicative injection, stated.** In mode none, F1's contrast is c = qᵀF, with q
  supported on the box's in-transit cadences and qᵀ1 = 0. So the null arm's contrast is
  (1 − b) qᵀn. The signed red shift is +D sigma_ref times the deeper parity's mean flux for even,
  and negative for odd (Codex round 4). The null contrast's true SD is therefore
  (1 − b) sigma_true, slightly below sigma_true. This is inherited from manifest R and is not
  corrected.
- **True variance per arm** (Codex round 4, item 3). Each row reports, per arm, q_dᵀ C_cell q_d
  with q_d,i = q_i (1 − d_i), d the arm's injected depth at cadence i and C_cell the generating
  raw-noise covariance (W: s0² I; R6 and R6 + S2: C = s0² I + RMS² K). "For S1, use
  C_cell = C + πλ L(ssᵀ − QCQᵀ)Lᵀ, where L = CQᵀ(QCQᵀ)⁻¹ and s = sqrt(diag(QCQᵀ))." (Codex round
  5, item 4.) The pre-injection sigma_true² is kept beside it (`sim18.arm_variances`,
  `sim18.cell_quadratic`; tested).
- **Scoring.** The oracle runs on the null and the red arm of every scored slot, in mode none:
  `f1c5(t, F_arm, err, P, t0, 2.5 h, mode="none")`. Its embedded baseline is F1 at 774ce6e8 on
  the same input.
- **Invariance.** On each scored slot, the null and red calls must agree on assessment, V,
  V_white, V_cov, lag support and sample size. A cell with any row that fails this has an
  **unresolved envelope** (the charter, section 4). Its binding decision then does not hold, and
  the cell is reported `unresolved`.
- **Loss L.** v0.5.17's law: per star occurrence, 0, ceil(0.04 m) or ceil(0.42 m) slots, with
  probabilities 0.95, 0.025 and 0.025, chosen uniformly. It is shared by the arms. A lost row
  never rejects, and coverage is counted for each arm separately.

## 2. S1 and S2 (R6 only)
- **S1.** v0.5.17's law at G = 100, read from `docs/validation/v0.5.17/results/check.json`:
  (pi, lambda) = (0.3355222020656475, 0.35821497710902084), required `attained` with m = 20.
  - **Draw.** Per occurrence: B ~ Bernoulli(pi), U ~ N(0, 1), and Z_base ~ N(0, R) over the
    active slots (R is the R6 contrast correlation). Z* = sqrt(1 − lambda) Z_base + sqrt(lambda) U
    if B, else Z_base.
  - **Lift.** The raw noise n0 of the occurrence is lifted to n = n0 + C Qᵀ (Q C Qᵀ)⁻¹
    (sd ⊙ Z* − Q n0), so Q n = sd ⊙ Z* exactly (tested).
  - **Draw order.** White, AR(1), B, U, Z_base.
  - **Incompatible lift.** A star whose Q C Qᵀ has no Cholesky factor in `geometry-1` makes the
    lift incompatible. If any star is listed there, the S1 cell is `unresolved` and is not run.
- **S2.** One k per occurrence, ln k ~ N(0, 0.2²), drawn after the noise. Every denominator
  variance of the occurrence is multiplied by k: OE5 = |c| / sqrt(kV). The baseline's variance is
  multiplied by k too. The physical injection is unchanged.

## 3. The decision and the size (the charter, section 4; OPEN-V0518, item 3)
- **Replicate.** One replicate of a cell is one stream, `v0518-measure/rep/<cell>/<r>`. It draws
  2 × 100 star occurrences with replacement from the pool, then L, then each occurrence in order.
- **Gates per class.** Null rejections ≤ c_N = 17, with at least one assessed null row. Red
  rejections ≥ c_R = 61. Lost rows ≤ c_L = 199 on each arm.
- **Joint pass.** All six gates of both classes pass.
- **Binding rule.** In every binding cell (W, R6, R6 + S1, R6 + S2), the one-sided
  Clopper–Pearson lower bound of the joint-pass rate is ≥ 0.95 at alpha = 0.05/6 per bound
  (OPEN-V0518, item 3; this record keeps that alpha).
- **Replicate count** (the same n in every cell). n is the smallest n ≥ 107 at which the joint
  exact power reaches 0.80. The joint power is the product, over the four cells, of
  P(lower bound ≥ 0.95 | rate p_cell). The rates p_cell are the ideal F1's joint-pass tallies at
  G = 100 in `docs/validation/v0.5.17/results/verify.json` (SHA-256 53f7380a…, read by the tool):
  W 19998/20000, R6 19997/20000, R6 + S1 19982/20000 and R6 + S2 19918/20000. The label is "power
  if correction 5 behaved as the ideal". AMEND-V0518-1 records the forecast that R6 + S2 may do
  worse. `size18.replicate_count` gives n = 135 (at least 134 passes), with joint power 0.887.
  Revision 2 freezes n with the cost.
- **Cost check.** Revision 2 also requires the cost to fit (section 7). If the binding projection
  is above the cap, the work stops before any binding run (OPEN-V0518, item 4).
- **Stream bound.** `MAX_REPLICATES` = 2000 bounds the enumerated streams; it is not a size.

## 4. Reported, not binding
- **N1** re-scores the null arm's contrast with V ÷ 1.5. **R1** scores the red arm at a = 1 with
  V × 2.25.
- **How R1 is scored.** By the linear identity of mode none: c_R1 = qᵀF_R1, with the geometry's
  q (`d2_sim.q_matrix`), checked on every red row against each version's own contrast (relative
  1e-9, absolute 1e-13). "Any failed `invariant` makes the cell `unresolved`. Any failed mode-none
  contrast identity makes that version's R1 bound `unresolved`. Evaluate baseline R1 on every
  baseline-assessed red row using the geometry's q, independently of correction 5's assessment."
  (Codex round 4, item 4.) The geometry preflight's incompatible-S1 result stays `unresolved`
  without running that cell. "Return `joint_pass=None` after any failed invariant and
  `r1_red_pass=None` for the version with a failed identity. Propagate either `None` as
  `unresolved` in the corresponding cell result." (Codex round 5, item 4.)
- **N1 and R1 bounds.** "Report one-sided N1/R1 Clopper–Pearson upper bounds for class 0 in each
  cell at α = 0.05/6." (Codex round 4, item 2.) Reported, not binding (OPEN-V0518, item 3).
- **Baseline.** F1 at 774ce6e8 is scored on the same inputs, with the same gates and bounds and
  with k applied. If both versions clear every binding decision, criterion 1 is recorded as
  `met, non-discriminating`.
- **V / true Var(c).** Reported per case and summarized per cell (AMEND-V0518-1, item 1): V, the
  true variance per arm (section 1) and sigma_true² per row. Floor use and the spectral negative
  fraction are also reported. (A requirement of the measurement, which did not run: the committed
  `tools/sim18.py` keeps the variance components but emits neither the per-case ratio nor the cell
  summaries; block DA, errata.)
- **R6-dt** (mode am2) reuses the R6 cell's replicates 0..n_dt − 1, with the same streams, curves
  and injections. It reports per-arm counts and the delivered red shift against a reference.
  - **Reference.** An independently simulated post-detrend contrast SD per slot. Each reference
    star i in 0..19 has K R6 realizations on its own stream `v0518-dt/reference/<i>`; each
    realization gets AM2 per active slot and F1's contrast on flux/trend.
  - "For R6-dt, report would-be clips and the delivered shift only for slots with an independent
    SD at the same geometry. If trimming leaves fewer than two reference draws, record that shift
    as unrun." (Codex round 4, item 2.)
  - **Sizes.** n_dt ≤ 20 and K ≤ 50; revision 2 freezes both.
  - **Criterion 1.** R6-dt is outside it.

## 5. NR-R5 (the charter, section 5; OPEN-V0518, item 5; AMEND-V0518-1, item 2)
Once, as attempt `nrr5-1`; it is never relaunched (no `nrr5-2` exists in the chain). It runs after
revision 2 is pushed and before any binding run. It is reported only, post hoc, and nothing is
downloaded.
- **Inputs, checked before launch.** Manifest R (`docs/validation/v0.5.13/manifests/s3-manifest-r.json`)
  and `docs/validation/v0.5.13/step3/s3-result-r.json`, both equal to their committed blobs, with
  the result naming the manifest's SHA-256.
  - The 40 products are in `.cache/v0513/s3-screen/v0513-s3-screen-2/lc`, listed against the
    manifest: all 40 present.
  - The batch records are in `.cache/v0513/s3-panel/fc0affe14f512f22` (80 files).
- **Stage A,** every star, before any correction 5 call. It checks the product's bytes against
  the manifest's SHA-256 and the normalized curve against `curve_input_sha256`. Then, on every
  evaluable slot, it rebuilds the null and red arms through the recorded path, with
  `s3_panel.run_case` checking the injected input's SHA-256 before F1 at 774ce6e8. Recorded
  non-evaluable rows are preserved. Each star's null and red `fail` and `not_assessed` counts over
  its 50 slots are compared with `s3-result-r.json`.
  - **Stops.** Exactly three: a missing input, a SHA-256 mismatch, or a count mismatch. Each is a
    gap. The run writes its record and exits 3 before the first correction 5 call. "A missing
    expected TIC or arm count is a recorded Stage A gap. Exit 3 before any correction 5 call."
    (Codex round 4, item 1.)
  - **Reported only.** A row's recomputed OE_box that differs from its batch record (relative
    1e-9).
- **Stage B,** only if Stage A has no gap. The same inputs are scored once with
  `f1c5(..., mode="am2", sector=<the product's sector>)`. "Stage B uses the verified Stage A
  arrays. Record worker failures as gaps and preserve Stage A baseline counts independently of
  Stage B completion." (Codex round 4, item 1.) "Record exceptions from both `submit()` and
  `result()` as per-star worker gaps." A Stage B curve-hash difference raises, so it is recorded
  as that star's gap and its rows count as lost (Codex round 5, item 3). The baseline column of the report comes from Stage
  A's rows; a star Stage B did not complete counts its correction 5 rows as missing (lost).
  - **Baseline check.** The embedded baseline is compared row by row with Stage A. A difference
    is a recorded gap of that row, reported.
  - **Interruption.** A star interrupted at Stage B is a recorded gap and is never rescored. The
    `.b.started` marker is created exclusively.
- **Report.** Per class (quiet, active) and arm, for correction 5 beside the F1 baseline: planned,
  rejected and lost (by reason). The rejected and lost fractions get 95 % star-bootstrap
  intervals: 2,000 resamples on seed `v0518-nrr5/bootstrap/<class>/<arm>`, with the same resamples
  for both versions. The red arm is the original 5 sigma_ref control of manifest R.
- **One batch.** NR-R5 is one batch of at most 25 minutes. Revision 2's projection must show that
  it fits at 20 workers, and the launch must be outside business hours. The launcher refuses
  otherwise; that refusal is a stop to report, not a gap.

## 6. Seeds (the charter, section 4; OPEN-V0518, item 1)
- **Base and rule.** base = SHA-256 of "2cb2b8999e03549a933309a2fb6875c0305b0f66". A stream's
  seed is int(first 16 hex of SHA-256("<base>/<ID>/<label>")).
- **IDs and labels** (`seeds18.labels()`):
  - `v0518-measure`: `rep/<cell>/<r>`, cells W, R6, R6-S1, R6-S2, r < 2000.
  - `v0518-dt`: `reference/<i>`, i < 20.
  - `v0518-nrr5`: `bootstrap/<quiet|active>/<null|red>`.
  - `v0518-selftest`: `selftest/timing-<1..5>/<cell>/<j>` (j < 40), `selftest/timing-<1..5>/dt/<j>`
    (j < 20), and `selftest/timing-<1..5>/pick`.
- **Reused on purpose.** The pool seeds `v0517-derive/pool/<i>` are reused as v0.5.17's geometry,
  never as new streams; the check requires them to be among v0.5.17's recorded seeds.
- **The check** (`seeds-1`). Collisions against every prior seed and range v0.5.17 checked
  (`seeds17.prior`) and v0.5.17's own seed check 2. Duplicates within this phase are refused.

## 7. Timing and projection (the charter, sections 4 and 9; OPEN-V0518, item 4)
- **`timing-1`** runs at the launcher's worker count: 20 outside business hours, the binding
  run's count. Its streams are self-test streams only. Per cell it times 10 star occurrences with
  all their slots and both arms; the stars are at evenly spaced ranks of the pool's mean slot
  period, with no random draw. It also times 4 R6 occurrences in mode am2 and 6 R6-dt reference
  realizations.
  - **Output.** CPU seconds per component (noise, lift, oracle, geometry) and call counts only:
    no rejection, OE5 or tally.
- **Projection** (`size18.projection`):
  - **Per occurrence.** Each cell's occurrence costs mean + 2 SE.
  - **phi.** timing-1's job-object CPU (run log) over the CPU its jobs and parent measured, at
    least 1.
  - **Geometry.** 20 workers × 400 stars × the per-star geometry CPU.
  - **Binding.** phi × n × 200 × the per-occurrence cost, summed over the four cells.
  - **R6-dt.** phi × 200 × the am2 occurrence cost per replicate, plus phi × 20 slots × the
    reference cost per realization, per reference star.
  - **NR-R5.** phi × 40 × 100 × (the reference cost + the am2 per-call cost); its wall time is
    ceil(40/20) × 100 × the case cost.
  - **The comparison.** (1 + 10 %) × (binding + R6-dt + reference) ≤ 80 % × 150 CPU-h − CPU
    used − NR-R5 (`budget = SHARE * CAP_S - used_s - nrr5_s`; the charter's 80 % applies to the
    total projected spend, Codex round 4, item 5).
  - **The timing input.** `size18.py` freezes only the committed timing output whose SHA-256
    matches the successful 20-worker launch receipt (Codex round 4, item 2).
  - **Trimming.** Reported work is trimmed first: K by 10 down to 0, then n_dt. If the binding
    part alone does not fit, the work stops before any binding run. If it is above the cap, the
    stop carries the projection (OPEN-V0518, item 4).

## 8. The launcher and the run log (`tools/runlog18.py`)
- **The chain.**
  - `seeds-1`: no prerequisite.
  - `geometry-1`: after `seeds-1`.
  - `timing-1`: after `seeds-1` and `geometry-1`.
  - `nrr5-1`: after `seeds-1` and `timing-1`, with `d1/frozen.json` committed.
- **Refusals.** An attempt outside the chain or already in the log is refused. "Refuse
  `timing-1` and `nrr5-1` unless the worker count selected at launch is 20 and the full window is
  outside business hours." (Codex round 4, item 5.)
- **Prerequisites** need a single clean launch with unchanged outputs and pinned files, and the
  same environment.
- **geometry-1's pin.** `sim18.py` changed after `geometry-1` ran (Codex rounds 4 and 5: the
  binding form, the per-arm variance and the tally only). Its later users pin every other file of
  the simulation whole, `docs/validation/v0.5.16/tools/seeds.py` included, and, for `sim18.py`:
  "Verify the historical blob against the launch receipt and compare the complete ordered module
  AST. Exempt only the bodies of `occurrence` and `tally` and the verified undecorated
  `arm_variances` addition. Preserve all other nodes, including entry points, decorators and
  defaults." (Codex round 5, item 2.) The undecorated helper `cell_quadratic`, added by round 5's
  item 4, is exempt with `arm_variances` (`runlog18.module_shape`, `pin_ast_ok`; tested). An
  addition must be undecorated, have no type parameters and use only literal defaults (Codex
  round 6).
- **Night launches.** The check uses the worker count selected at launch (one snapshot, Codex
  round 5, item 1).
- **Locked versions.** numpy and scipy are those of `uv.lock`; read files are their committed
  blobs.
- **Every launch** needs a clean tree at a `HEAD` equal to `origin/main` and to `git ls-remote`.
  So each result is committed and pushed before the next launch.
- **The meter.** The v0.5.12 job object: CPUs 8–31, BelowNormal, kill on close, a CPU allowance
  equal to the cap remaining less 120 s, a write allowance equal to the 2 GB disk cap less the
  bytes earlier launches wrote (their job count, or their outputs' sizes where the count was not
  yet logged), and a 30-minute timeout; NR-R5's timeout is 1,500 seconds (Codex round 4,
  item 5). `-B`.
- **Workers.** 20 only if the launch and the next 30 minutes are outside Monday–Friday
  08:00–18:00 local time; otherwise 10.
- **Sequence numbers** are the largest `seq` + 1 (the late entry is seq 1).
- **Cap and downloads.** 150 CPU-h; 0 GB of downloads; 2 GB peak disk.

## 9. Stops in this block
Stop and report to the maintainer on:
- a launcher refusal that a commit cannot cure;
- any NR-R5 gap;
- a projection that does not fit the run about to launch. Carry §4's over-cap projection in the stop report after NR-R5 and D1's timing (AMEND-V0518-1, item 3).

After NR-R5 and the timing, stop in every branch (AMEND-V0518-1, item 3). No binding run.

## 10. Revision 2: the frozen numbers (2026-12-02, after `timing-1`)
Sections 1 to 9 were unchanged from revision 1 when this section was written (`41f1c97e`); section
9's bullet was then clarified in `a5d979e4` (Codex round 7; errata). This section adds the numbers that `timing-1` fixes,
written by `tools/size18.py freeze` with no change to the tool or its constants.

- **Known when this was written:** `seeds-1` (8,929 streams, no collision), `geometry-1`, and
  `timing-1` (run-log seq 4: 20 workers, exit 0, job CPU 308.6 s, wall 27.2 s; output
  `d1/timing-1.json`, SHA-256 c50ae2f4cf9967cc07ed4564ebc5bc9e5286af44dbfc82d3b59b9400f4839b37,
  equal to the launch receipt). No rejection count, OE5 or tally of this phase exists.
- **The frozen record:** `d1/frozen.json`, 2,139 bytes, SHA-256
  5a08c567b9f800b6d4befcc19250ddf2c1dbbdac17b77324839bd2e86ac98793.
- **Size:** n = 135 replicates per cell (at least 134 joint passes), joint power 0.887149 at the
  ideal F1's rates; unchanged.
- **Timed cost per star occurrence** (CPU seconds, mean and SD over 10): W 2.433 (0.060), R6 4.511
  (0.183), R6 + S1 4.767 (0.115), R6 + S2 4.173 (0.136); R6-dt am2 10.020 (0.254, n = 4); one
  reference realization per slot 0.349 (0.038, n = 6).
- **phi** = 1.4888 (308.6 s of job CPU over the CPU the jobs and the parent measured).
- **Projection:** binding 181.32 CPU-h (W 27.59, R6 51.66, R6 + S1 54.04, R6 + S2 47.56, geometry
  0.48), 199.45 CPU-h with the 10 % reserve; NR-R5 0.99 CPU-h, about 120 s of wall time at 20
  workers (`nrr5_fits_one_batch`: true); CPU used before 406.7 s; budget (80 % of 150 CPU-h, less
  the CPU used and NR-R5) 118.90 CPU-h.
- **Trimming:** R6-dt is trimmed to nothing (`dt_replicates` 0, K 0, the delivered shift unrun). The
  binding part alone does not fit (`fits`: false) and is above the cap (`binding_above_cap`: true:
  200.56 CPU-h with the reserve, the CPU used and NR-R5, against 150).
- **How the stops apply** (the texts, not a new rule): OPEN-V0518 item 4 and sections 3 and 7 stop
  the work *before any binding run* and carry the projection to the maintainer; the charter's
  section 9 stops "before the affected run", which is §4's binding measurement. NR-R5 is not
  binding, is approved (OPEN-V0518, item 5), runs before §4's binding measurement and within its own
  one-batch condition (AMEND-V0518-1, item 2), and AMEND-V0518-1 item 3 places the stop after NR-R5
  and the timing, with the projected cost in the report. So section 9's "a projection that does not
  fit" is applied as that report: no binding run is made, NR-R5 runs once, and the stop that
  follows carries this projection. Whether §4's binding measurement runs, at what cap, is the
  maintainer's decision (AMEND-V0518-1, item 3).
