# v0.5.16 D1 record: the design, fixed before D2

Labels: `exploratory`, `method_status: not_validated`. The charter's section 4, step 1 ("Before
D2, record the finite candidate grid, deterministic tie-break, nuisance bounds and their analytic
or synthetic justification, run sizes and simultaneous 95% Monte Carlo decision bounds"). Written
and committed before the exact selection (`oc_exact.py run`) and before D2 (`d2_sim.py run`).
Before it, only the tools' self-tests ran: `oc_exact.py selftest` (outside the run log, which did
not exist yet; it computes the known value 0.714 and writes nothing) and `d2_sim.py selftest` (run
log, seq 1; toy design, its own stream). No F1 outcome of any recorded case, and nothing of D3, is
used here.

## 1. The model (the charter, section 3)

- **Per class:** 20 stars, m slots each, N = 20 m planned rows per gated arm (null, red); the two
  classes share the model and the thresholds.
- **Rows:** a slot's standardized signed contrast Z; jointly Gaussian within a star, independent
  across stars. The ideal F1 (I) uses the true variance. N1 uses the true variance divided by 1.5;
  R1 multiplies it by 2.25; both change only that feature.
- **Losses L:** each star independently loses 0, ⌈0.04m⌉ or ⌈0.42m⌉ slots with probabilities 0.95,
  0.025, 0.025, chosen uniformly and shared by the paired arms; in D2, a slot whose geometry is
  exhausted is also lost. A lost row is never a rejection.
- **Gates, per class:** null passes if the rejections among assessed rows are at most c_N (and at
  least one row is assessed); red passes if the rejections among the N rows are at least c_R;
  coverage passes if the lost rows are at most c_L. Six gates in all.

## 2. The red control: R-a searched, R-b unresolved

- **R-a** (depth D × σ_ref, no F1 output). With a = σ_real/σ_ref in [1, 1.5] (the charter's range)
  and δ = D/a the delivered shift in true sigma, the ideal rejects a red row when |Z + δ| > 3 and R1
  when |Z + δ| > 4.5. Since D/1.5 ≤ δ ≤ D, pathwise, for **every per-star a in [1, 1.5]**:
  - ideal rejections ≥ #{Z + D/1.5 > 3};
  - R1 rejections ≤ #{Z + D > 4.5} + #{Z < −4.5}.
  Both D1 and D2 use these bounds, so the a-range is covered conservatively.
- **D grid:** 2.00 to 4.25 in steps of 0.25 (10 values). Above 4.5 the ideal's worst rate cannot
  exceed R1's best (Φ(D/1.5 − 3) < Φ(D − 4.5) for D > 4.5), so no larger D can separate them.
- **R-b is recorded unresolved.** Section 3 requires its masks, detrend, estimator, bias, scatter,
  dependence on the measured contrast and missing estimates. The bias of a phantom-window estimate
  under the detrend's interpolation error, and its dependence on the in-window contrast, cannot be
  derived in a synthetic model without a detrend (D2 has none); a placeholder model would make the
  result model-bound on an unchecked assumption. R-b is therefore not searched.
- **Valid-depth bounds (0, 0.20]:** a contrast-level model has no depth scale. A depth outside the
  bounds is a sizing failure, which enters only through L. For 2-minute TESS noise the red depths
  are far below 0.20; this is an assumption, stated as a limit.

## 3. The exact selection (`oc_exact.py`, independent rows)

- **Budget:** the ideal's 0.05 is split equally, ε = 0.05/6 per gate. By the union bound the
  ideal then passes all six gates with probability ≥ 0.95 under any dependence between gates.
- **For every integer m in 1 to 100:** c_N, the smallest count with P_I(null pass) ≥ 1 − ε; c_L =
  ⌈0.10N⌉ − 1 (the largest limit below A1's cutoff, so A1 fails by logic), required P_I(cov pass) ≥
  1 − ε; for each D, c_R, the largest count with P_I(red pass) ≥ 1 − ε. Losses enter by the exact
  20-fold convolution of L.
- **m meets** if N1's null pass probability ≤ 0.05 and, for some D, R1's red pass probability ≤
  0.05 (and the coverage condition holds). **m\*** is the smallest m that meets. **Tie-break for
  D:** the smallest R1 pass probability, then the smaller D.

## 4. The verification (`d2_sim.py`, correlated rows)

- **Synthetic sector:** `refute.packs.tess.synthetic.sector_times(2000.0, 2.0, 13.2)`: two 13.2-day
  orbits at 2-minute cadence with a 1-day gap, 27.4 days (TESS sectors are two orbits of 13.7 days,
  27.4 days in all: Ricker et al. 2015, https://arxiv.org/html/1406.0151v3; "about 27 days",
  https://tess.mit.edu/observations/; both read 2026-12-01). No panel R cadence, gap or mask is used.
- **Noise scenarios (S2's design definitions, not its outcomes):** white σ0 = 600 ppm (v0.5.12 M1's
  recipe); AR(1) RMS 3e-4 and 1e-3 × time constant 1 h and 6 h added to it, covariance
  RMS² exp(−|Δt|/τ). Five scenarios. S2's block cells are not used: they are defined on one fixed
  ephemeris's transit windows, not on random slots.
- **Geometry pool:** 400 synthetic stars × 100 slots, by manifest R's geometry rule (log-uniform
  period over 1 to 6 days, epoch uniform over one period from the first time, 2.5-hour box, good
  epoch ≥ 60 in-box cadences, ≥ 2 good epochs per parity, ≤ 128 draws). Each slot's contrast weight
  is +1/n_odd on its odd in-box cadences and −1/n_even on its even ones; the within-star
  correlation is exact for each scenario.
- **The grid V:** {m\*, ⌈1.1 m\*⌉, ⌈1.25 m\*⌉, ⌈1.5 m\*⌉, 100}, those ≥ m\* and ≤ 100, deduplicated;
  at each, D1's exact design for that m (if that m does not meet in D1, its decisions fail).
- **Decisions** at each m of V and each scenario, 20,000 replicates on the stream
  `v0516-d2/mc/<scenario>/<m>`: (i) the ideal passes all six gates; (ii) N1 passes one class's
  null gate; (iii) R1 passes one class's red gate (the R1 bound). **K = 75** decisions at most
  (5 values of m × 5 scenarios × 3), fixed now whatever V's size. A decision **holds** when its
  one-sided Clopper–Pearson bound at level 0.05/75 is on the target's side: (i) lower ≥ 0.95;
  (ii), (iii) upper ≤ 0.05. The simultaneous level is 95 % by Bonferroni.
- **Selection:** the first m of V whose 15 decisions all hold, with d2f passing (section 5).
- **Reported, not binding:** the ideal's joint pass under between-star heterogeneity, sd of the log
  variance ratio 0.1 and 0.2 (white scenario, the selected m, streams `heterogeneity/<sd>`); the
  within-star pair rate of the ideal's null rejections (a design-effect check); the mean and
  maximum within-star correlations per scenario.

## 5. d2f: the model's check against F1 (no `src/` change)

- **(a) Equality:** on pool stars 0 to 9, slots 0 to 4, all five scenarios, one realization each
  (stream `v0516-d2f/contrast/<scenario>`), F1's signed contrast (`delta_even − delta_odd` of
  `f1_box`) equals the model's `q · flux` within 1e-12, and F1 returns no `not_assessed`.
- **(b) Covariance:** on stars 0 to 9, their first 10 slots, all five scenarios, 2,000
  realizations each (stream `v0516-d2f/covariance/<scenario>`), every entry of the empirical
  contrast covariance is within 5 standard errors of the model's (SE² = (C_jj C_kk + C_jk²)/n).
- F1's rejection rate is not compared (its own noise estimator would confound it).
- **A failure of (a) or (b)** leaves the model unchecked: criterion 1 is recorded unresolved, and
  D2's decisions are reported only.

## 6. What "meets", "excluded" and "unresolved" mean (the charter, section 9)

- **Excluded:** an m whose exact OC misses a target (section 3), or whose verification decisions
  do not all hold.
- **Met (criterion 1):** an m selected by section 4 with d2f passing; its m, c_N, c_R, D and c_L are
  the proposed gates.
- **Unresolved:** no m of V holds every decision, or d2f fails, or no m in 1 to 100 meets in D1.
  The affected target is recorded unresolved with its evidence; no infeasibility is claimed (that
  needs the advance rule's reviews and approval). R-b is unresolved by section 2.

## 7. Seeds, runs and caps

- **Seeds** (OPEN-V0516, item 3(a)): base = SHA-256 of `c80110d54a1b068676ae2bcfb9de8043a692cc23`;
  a stream's seed = int(first 16 hex of SHA-256('<base>/<ID>/<label>')), IDs `v0516-d2` and
  `v0516-d2f`, the labels of `seeds.py`. `seeds.py check` compares every possible seed with the
  prior ranges and seeds (S2's identity check and range, manifest R's slot and stress seeds,
  v0.5.12's explorations) and runs, logged, before D2.
- **Single use:** `oc_exact.py run` and `d2_sim.py run` each run once, logged before and after.
  A relaunch after a failure that wrote no result gives no case a new value (none is on record),
  so it is not a rerun; it is logged with the failure. Any other repeat is a rerun and needs the
  maintainer's approval first.
- **CPU:** D1 a few seconds; D2 projected at most 0.5 CPU-h (the self-test: 11 CPU-s for a pool of
  10 × 10 at 200 replicates), against D2's 3 CPU-h. Each `after` entry records the tool's measured
  CPU seconds, its workers included. At most 8 workers, CPUs 8 to 31, BelowNormal.
- **Sources** (read 2026-12-01): two-point OC plans, NIST/SEMATECH e-Handbook 6.2.3.2,
  https://www.itl.nist.gov/div898/handbook/pmc/section2/pmc232.htm; the design effect, Kish (1965),
  *Survey Sampling* (OPEN-V0516, item 3(d)), and https://en.wikipedia.org/wiki/Design_effect.
