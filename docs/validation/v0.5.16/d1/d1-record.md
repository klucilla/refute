# v0.5.16 D1 record: the design, fixed before D2

Labels: `exploratory`, `method_status: not_validated`. The charter's section 4, step 1 ("Before
D2, record the finite candidate grid, deterministic tie-break, nuisance bounds and their analytic
or synthetic justification, run sizes and simultaneous 95% Monte Carlo decision bounds").
**Revision 2**, after Codex's round on revision 1 (`11c9234f`; `FIX_REQUIRED`, six blocking items,
all applied before any binding run; [record](codex-r1/README.md); errata log entry 1). Committed
before the exact selection (`oc_exact.py run`) and before D2 (`d2_sim.py run`).
**Chronology:** before revision 1 only self-tests and checks ran: `oc_exact.py selftest` (outside
the run log, which did not exist yet; it computes the known value 0.714 and writes nothing), the
D2 tool's self-test (run log, seq 1; a toy design on its own streams) and the seed collision check
(seq 2). No F1 outcome of any recorded case, and nothing of D3, is used here.

## 1. The model (the charter, section 3)

- **Per class:** 20 stars, m slots each, N = 20 m planned rows per gated arm (null, red); the two
  classes share the model and the thresholds.
- **Rows:** a slot's standardized signed contrast Z; jointly Gaussian within a star, independent
  across stars. The ideal F1 (I) uses the true variance; N1 divides it by 1.5; R1 multiplies it by
  2.25; each defect changes only that feature. The red shift's sign alternates by slot, as manifest
  R's deeper parity does (odd for an even slot); D2 orients each contrast to it.
- **Losses L:** each star independently loses 0, ⌈0.04m⌉ or ⌈0.42m⌉ slots with probabilities 0.95,
  0.025, 0.025, chosen uniformly and shared by the paired arms; in D2, a slot whose geometry is
  exhausted is also lost. A lost row is never a rejection.
- **Gates, per class:** null passes if the rejections among assessed rows are at most c_N and at
  least one row is assessed (zero assessed rows is `INCONCLUSIVE`, never a pass); red passes if
  the rejections among the N rows are at least c_R; coverage passes if the lost rows are at most
  c_L. Six gates in all.
- **Valid depths.** A slot's common depth is b = s × σ_ref with s its target SNR (manifest R's
  bands: 12.5, 22.5, 45), and the red arm adds D σ_ref to one parity; both parity depths must lie in
  (0, 0.20], that is b > 0 and b + D σ_ref ≤ 0.20. In D2's synthetic model this holds for every
  slot: ‖q‖₁ = 2 bounds the contrast's standard deviation by 2 (σ0² + RMS²_max)^½ = 2.33e-3, and
  σ_ref ≤ σ_real (a ≥ 1), so b + D σ_ref ≤ (45 + 4.25) × 2.33e-3 = 0.115 < 0.20. In the
  confirmation, a slot that fails it is non-evaluable at sizing: a harness loss, counted once in
  coverage and reported apart from F1's own `not_assessed` (carried into the pre-registration).

## 2. The red control: R-a searched, R-b unresolved

- **R-a** (depth D × σ_ref, no F1 output). With a = σ_real/σ_ref in [1, 1.5] (the charter's range)
  and δ = D/a the delivered shift in true sigma (D/1.5 ≤ δ ≤ D), on the oriented contrast the ideal
  rejects when Z + δ > 3 or Z + δ < −3, R1 when Z + δ > 4.5 or Z + δ < −4.5. Pathwise, for
  **every a in [1, 1.5], even varying by row**, the two-tail envelopes are:
  - ideal rejection ⊇ {Z + D/1.5 > 3} ∪ {Z < −3 − D};
  - R1 rejection ⊆ {Z + D > 4.5} ∪ {Z < −4.5 − D/1.5}.
  D1 uses their Gaussian tail sums, D2 the same events.
- **D grid (declared, finite):** 2.00 to 4.25 in steps of 0.25. At D = 4.5 the two envelopes
  coincide; above it the ideal's lower envelope is smaller than R1's upper one, so no larger D can
  separate them under these envelopes.
- **R-b is recorded unresolved.** Section 3 requires its masks, detrend, estimator, bias, scatter,
  dependence on the measured contrast and missing estimates. The bias of a phantom-window estimate
  under the detrend's interpolation error, and its dependence on the in-window contrast, cannot be
  derived in a synthetic model without a detrend (D2 has none). R-b is therefore not searched, and
  the search across both methods (section 4, step 3) is incomplete.

## 3. The exact selection (`oc_exact.py`, independent rows)

- **Rows independent:** the design effect 1 + (m − 1)ρ, the variance approximation for exchangeable
  row indicators within a star, is taken with ρ = 0 here; D2 verifies with the correlated rows.
- **Budget:** ε = 0.05/6 per gate. By the union bound the ideal then passes all six gates with
  probability ≥ 0.95 under any dependence between gates.
- **For every integer m in 1 to 100:** c_N, the smallest count with P_I(null pass) ≥ 1 − ε (with
  zero assessed rows counted as no pass); c_L = ⌈0.10N⌉ − 1 (the largest limit below A1's cutoff,
  so A1 fails by logic), with P_I(cov pass) ≥ 1 − ε required; for each D, c_R, the largest count
  with P_I(red pass) ≥ 1 − ε. Losses enter by the exact 20-fold convolution of L: the null count is
  binomial on the N − l assessed rows, the red count binomial on N − l possible rejections.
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
  is +1/n_odd on its odd in-box cadences and −1/n_even on its even ones; the within-star correlation
  is exact for each scenario. A singular correlation (duplicate contrasts) is factored by its
  eigendecomposition (a PSD factor that preserves it) instead of Cholesky, and counted.
- **The grid V:** m\* and the integer ceilings of 1.1, 1.25 and 1.5 times m\* (computed as
  (11m\*+9)//10, (5m\*+3)//4, (3m\*+1)//2), and 100, those in [m\*, 100], deduplicated; at each, D1's
  exact design for that m (if that m does not meet in D1, its decisions fail).
- **Decisions** at each m of V and each scenario, 20,000 replicates on the stream
  `v0516-d2/mc/<scenario>/<m>`: (i) the ideal passes all six gates; (ii) N1 passes one class's
  null gate; (iii) R1 passes one class's red gate (the R1 envelope); (ii) and (iii) bound passing
  all six, and the two simulated classes share one law. **K = 75** decisions at most (5 values of m
  × 5 scenarios × 3), fixed now whatever V's size. A decision **holds** when its one-sided
  Clopper–Pearson bound at level 0.05/75 is on the target's side: (i) lower ≥ 0.95; (ii), (iii)
  upper ≤ 0.05. The simultaneous level is at least 95 % by Bonferroni, conditional on the frozen
  geometry pool.
- **Selection:** the first m of V whose 15 decisions all hold, with d2f passing (section 5).
- **Reported, not binding:** the ideal's joint pass under between-star heterogeneity, sd of the log
  variance ratio 0.1 and 0.2 (white scenario, the selected m, streams `heterogeneity/<sd>`); the
  ideal's null-indicator correlation ρ = (p11 − p²)/(p(1 − p)) with p the null rejection rate and
  p11 the within-star pair rate, both over all batches on the planned-row basis, and its design
  effect 1 + (m − 1)ρ; the mean, maximum and pool maximum of the within-star correlations.

## 5. d2f: the model's check against F1 (no `src/` change)

- **(a) Equality:** on pool stars 0 to 9, slots 0 to 4, all five scenarios, one realization each
  (stream `v0516-d2f/contrast/<scenario>`), F1's signed contrast (`delta_even − delta_odd` of
  `f1_box`) equals the model's `q · flux` within 1e-12, every difference finite, and F1 returns no
  `not_assessed`; checked plus exhausted slots must equal the 50 expected.
- **(b) Covariance:** on stars 0 to 9, their first 10 slots, all five scenarios, 2,000
  realizations each (stream `v0516-d2f/covariance/<scenario>`), every entry of the empirical
  sample covariance is within 5 standard errors of the model's, SE² = (C_jj C_kk + C_jk²)/(n − 1),
  with every SE finite and positive; the entries and exhausted slots are recorded.
- F1's rejection rate is not compared (its own noise estimator would confound it).
- **A failure of (a) or (b), or an incomplete fixed sample,** leaves the model unchecked:
  criterion 1 is recorded unresolved, and D2's decisions are reported only.

## 6. What the search establishes (the charter, section 9)

D1 identifies the smallest independently certified R-a design on its grid. D2 identifies the
smallest certified design among the verification candidates. Skipped candidates and decisions
whose bounds fail to certify the target remain unresolved for the correlated model. A certified
R-a design establishes the section 1 targets for R-a under the declared model; the full correlated
minimum and the search across both methods stay unresolved (R-b, section 2). **Met (criterion 1):**
a design selected by section 4 with d2f passing. **Unresolved:** no m of V holds every decision,
or d2f fails, or no m in 1 to 100 meets in D1; no infeasibility is claimed (that needs the advance
rule's reviews and approval).

## 7. Seeds, attempts and caps

- **Seeds** (OPEN-V0516, item 3(a)): base = SHA-256 of `c80110d54a1b068676ae2bcfb9de8043a692cc23`;
  a stream's seed = int(first 16 hex of SHA-256('<base>/<ID>/<label>')), IDs `v0516-d2` and
  `v0516-d2f`, the labels of `seeds.py`, plus the self-test's ten offset seeds (enumerated there;
  its two scenarios share one toy stream on purpose). `seeds.py check` compares them with the prior
  ranges and seeds (S2's identity check and range, which cover Part S, AU3, AV1 and v0.5.12's
  explorations; manifest R's slot and stress seeds) before D2.
- **Attempts:** each binding command has one launched attempt. Record every outcome, including
  partial, failed and abandoned attempts. Any repeat that could give a recorded case a new value
  requires prior issue approval of the reason and exact procedure. In doubt, treat it as a rerun.
  A verified pre-launch failure may be corrected and logged before the first launch.
- **The launcher** (`runlog.py`): stable attempt IDs (`d1-binding`, `d2-binding`, `d3-binding`;
  an ID already logged is refused); for a binding attempt, a clean tree at a `HEAD` equal to
  `origin/main`; D2 requires that `d1-binding` ended with exit 0 and recorded the D1 output with the
  SHA-256 it has at launch; exclusive output creation. Every command runs in a Windows job object
  (`docs/validation/v0.5.12/tools/jobrun.py`): the whole tree's CPU, failed and interrupted runs
  included, recorded in each `after` line, and the job terminated at the attempt's allowance (the
  smallest remaining of the phase's 4 CPU-h, D2's 3 and D3's 0.5) or at 30 minutes. An earlier
  attempt with no CPU figure refuses every later launch (the consumption is then unknown: a stop).
- **CPU projection:** D1 a few seconds; D2 at most 0.5 CPU-h (the self-test: 11 CPU-s for a pool of
  10 × 10 at 200 replicates); D3 a few minutes. At most 8 workers, CPUs 8 to 31, BelowNormal.
- **Sources** (read 2026-12-01): two-point OC plans, NIST/SEMATECH e-Handbook 6.2.3.2,
  https://www.itl.nist.gov/div898/handbook/pmc/section2/pmc232.htm; the design effect, Kish (1965),
  *Survey Sampling* (OPEN-V0516, item 3(d)), and https://en.wikipedia.org/wiki/Design_effect.
