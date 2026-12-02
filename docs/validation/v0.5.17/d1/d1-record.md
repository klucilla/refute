# v0.5.17 D1 record: the design, fixed before any binding run

Labels: `exploratory`, `method_status: not_validated`; carried, literally: v0.5.13: 'closed with
declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null
gate and the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5
not run)'; v0.5.16: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate design
in V was certified under the declared model; criterion 2 not run)'.

The charter's §4, step 1. Committed and pushed before any binding run. **Chronology:** before it,
only the toy self-test ran (run log seq 1, attempt `selftest-toy-1`, its own self-test streams; it
writes nothing). No prior F1 outcome, fitted correlation or result sets anything here.

## 1. The model (the charter, §3)

- **Rows, losses, gates and valid depths** are those of the v0.5.16 D1 record, revision 2, §1:
  standardized signed contrasts Z, jointly Gaussian within a star; losses L (0, ⌈0.04m⌉, ⌈0.42m⌉
  slots with probabilities 0.95, 0.025, 0.025, shared by the paired arms; exhausted slots lost);
  null pass = at most c_N rejections among assessed rows and at least one assessed; red pass = at
  least c_R rejections among the N rows; coverage pass = at most c_L lost; the red contrast oriented
  to manifest R's alternating deeper parity. R-a's two-tail envelopes over a ∈ [1, 1.5]: ideal red
  rejection ⊇ {Zo + D/1.5 > 3} ∪ {Zo < −3 − D}; R1 ⊆ {Zo + D > 4.5} ∪ {Zo < −4.5 − D/1.5}. N1:
  |Z| > 3/√1.5. R-b unresolved.
- **Designs:** G = 20, 40, 60, 100 stars per class with m = 100, 50, 33, 20 slots (the first m
  slots of each pool star); N = Gm; c_L = ⌈0.10N⌉ − 1, so A1 fails by logic.
- **Pool:** 400 synthetic stars × 100 slots on v0.5.16's synthetic sector and geometry rule
  (`d2_sim.py`, imported), seeds `v0517-derive/pool/<i>`; two scenarios, white 600 ppm and that
  plus AR(1) RMS 1e-3, τ = 6 h; their exact within-star contrast correlations are saved by the check
  run in `.cache/v0517/pool.npz`, whose SHA-256 the check records and the later runs verify.

## 2. The stresses (charter §3), the 6-hour scenario

- **S1:** Z = √(1 − λ_G) Z_base + √λ_G U, with U ~ N(0, 1) one per star and replicate, shared by
  its slots and both arms: marginals, losses and pairing preserved, positive semidefinite by
  construction. **One λ per G**, set in the check run (pushed before the derivation) by bisection so
  that min(ρ_I(λ)/ρ_I(0), ρ_N1(λ)/ρ_N1(0)) = 4 within 0.01, where ρ is the within-star
  null-indicator correlation, computed exactly: the bivariate normal tail probability
  P(|X| > t, |Y| > t) on a 2,001-point grid of r, interpolated and averaged over the pool's
  within-star pairs of the first m slots (exhausted slots excluded), t = 3 for I and 3/√1.5 for N1.
  **Attainment:** that equation met within 0.01; otherwise the G's S1 cell is unresolved and that G
  cannot be selected. **Declared:** the common factor acts on Z, so on the oriented red contrast it
  alternates in sign across slots; it stresses the null counts more than the red counts.
- **S2:** one k per star and replicate, shared by its slots and arms, ln k ~ N(0, 0.2²); F1's
  variance × k, so every rejection cutoff (null and red, for I, N1 and R1) × √k in true-sigma units;
  the injected shift and a unchanged.

## 3. The derivation (charter §4, step 2), applied literally

- **Data:** base 6 h, 10,000 replicates per G (`v0517-derive/derive/<G>`); both classes of each
  replicate are pooled as **20,000 class samples** (same law), with losses and zero coverage.
- **Null:** for c_N = 0…N, P_I = frequency of (ideal null count ≤ c_N and assessed > 0), P_N1 the
  same for N1; maximize min(P_I − (1 − ε), 0.05 − P_N1), ε = 0.05/6; ties: the smaller c_N.
- **Red:** for D in 2.00…4.25 (step 0.25) and c_R = 1…N, P_I = frequency of (ideal red count ≥
  c_R), P_R1 the same for R1's envelope; maximize the same minimum; ties: the smaller D, then the
  larger c_R.
- **Declared consequence (a plateau).** The ideal's term is at most ε = 0.0083 while the defect's
  can reach 0.05. Where the ideal's empirical pass reaches 1 with the defect's term above ε, the
  maximin is flat at ε and the ties choose the smallest c_N with empirical P_I = 1 (the largest ideal
  null count among the 20,000 class samples) and, for red, D = 2.00 with the largest c_R with P_I =
  1 (the smallest ideal red count seen), unless a defect term binds first. The thresholds therefore
  depend on this fixed sample size and on the pooling. This is the charter's §3 as written.
- The thresholds are committed and pushed before the verification.

## 4. The verification, the control and the heterogeneity (charter §4, steps 3 to 5)

- **Verification** (`v0517-verify/verify/<G>/<cell>`): 20,000 panel replicates per G and cell
  (white; 6 h; 6 h + S1; 6 h + S2), all at the derived c_N, c_R, D and c_L. Decisions: (i) the ideal
  passes all six gates (both classes), one-sided Clopper–Pearson lower bound ≥ 0.95; (ii) N1 passes
  one class's null gate (class 0), upper bound ≤ 0.05; (iii) R1 passes one class's red gate (class
  0), upper bound ≤ 0.05. **K = 48**, level 0.05/48.
- **Disposition per G:** certified (all 12 decisions hold), not certified, or unresolved (S1 not
  attained). **Selection:** the smallest certified G, only if the model checks pass (§5). All four
  G always run; an unresolved smaller G is disclosed beside a certified larger one, which may be
  selected. **Criterion 1 is met** iff a G is selected.
- **Control** (`v0517-control/control/<G>`): 20,000 panels per G with independent signed contrasts
  (identity correlation), same thresholds, geometry and losses; reported, never selecting.
- **Heterogeneity, unconditional:** sd 0.1 (`v0517-het/het/<G>`, 20,000 per G, 6 h) and sd 0.2 (the
  S2 tallies). Reported per cell: the null-indicator ρ for I and N1 and each decision's estimate
  and bound.

## 5. The model checks (the check run, before the derivation)

v0.5.16's d2f on 10 pool stars, both scenarios (streams `v0517-derive/check/...`): (a) F1's signed
contrast equals the model's within 1e-12, no `not_assessed`; (b) the empirical contrast covariance
within 5 standard errors at 2,000 realizations. A failure makes `check_ok` false: no G is
selected (criterion 1 unresolved); the derivation and verification still run and are reported.

## 6. Seeds, attempts and CPU

- **Seeds:** base = SHA-256 of `f23f1bb71cae2a4d2d72977366825fffe0db4919` (OPEN-V0517, item 1);
  seed = int(first 16 hex of SHA-256('<base>/<ID>/<label>')); the labels of `seeds17.py`
  (self-test labels `toy-1` to `toy-5` and `timing-1` to `timing-5`, each used once). The collision
  check (`seeds17.py check`, against S2's ranges, manifest R, v0.5.12's explorations and v0.5.16's
  seeds) runs, logged, before the binding runs.
- **Attempts**, each launched once by `runlog17.py` (job object; the executed files' SHA-256 in the
  `before` line): `d17-check` (binding), `selftest-timing-1`, `d17-derive` (binding, needs the
  check), `d17-verify` (binding, needs the check and the derivation). Any repeat that could give a
  recorded case a new value needs prior issue approval; a self-test after a fix uses a new label.
- **CPU:** the toy self-test used 52.6 job CPU-s. Before the binding derivation, the timing
  self-test (one batch of 1,000 replicates per G and run type, at real sizes, on the pool) projects
  the derivation and verification; if the CPU used plus that projection exceeds 80 % of 3 CPU-h,
  the work stops and the maintainer is asked for a cap raise first.
