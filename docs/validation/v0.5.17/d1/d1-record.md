# v0.5.17 D1 record: the design, fixed before any binding run (revision 2)

Labels: `exploratory`, `method_status: not_validated`; carried, literally: v0.5.13: 'closed with
declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null
gate and the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5
not run)'; v0.5.16: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate design
in V was certified under the declared model; criterion 2 not run)'.

The charter's §4, step 1. Committed and pushed before any binding run. **Chronology:** revision 1
(`7a503017`) was reviewed by Codex (round 1, `FIX_REQUIRED`, seven blocking items; [codex-r1/](codex-r1/README.md)).
This revision applies them and was written **with the toy self-test's results known** (run log seq
1, attempt `selftest-toy-1`, its own self-test streams, 12 stars: S1's λ 0.219 to 0.230 per G, with
the N1 ratio 4.25 to 4.36 when the I ratio is 4; the toy thresholds on the plateau of §3). Before
it, only that toy and the collision check `seeds-1` (seq 2) ran. No F1 outcome on real data, fitted
correlation or binding result sets anything here; the S1 reading of §2 was chosen with toy-1's
ratios known, and it goes to Codex's round 2 as a question (charter §6).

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
  run in `.cache/v0517/pool.npz` (created exclusively), whose SHA-256 the check records and the
  later runs verify.

## 2. The stresses (charter §3), the 6-hour scenario

- **S1, construction:** Z = √(1 − λ_G) Z_base + √λ_G U, with U ~ N(0, 1) one per star and
  replicate, shared by its slots and both arms: marginals, losses and pairing preserved; positive
  semidefinite for every λ in [0, 1] (a convex combination of a correlation matrix and the all-ones
  matrix). **One λ per G**, for all states, set in the check run (pushed before the derivation).
- **S1, ρ:** the null-indicator correlation of a pair with Gaussian correlation r is
  (p11(r) − p²)/(p(1 − p)), p11(r) = P(|X| > t, |Y| > t), t = 3 for I and 3/√1.5 for N1, averaged
  over the pool's within-star pairs of the first m slots, exhausted slots excluded (random losses
  are independent of Z, so the assessed pairs have this law). p11 is even in r and nondecreasing in
  |r| (Šidák 1968). It is tabulated at n equally spaced knots of |r| ∈ [0, 1], the ends exact (p²
  at 0, p at 1), the interior by scipy's two-dimensional `multivariate_normal.cdf`, which in the
  pinned scipy calls Genz's deterministic bivariate algorithm (no Monte Carlo); the table's
  monotonicity is checked (tolerance 1e-14) and the knot at 0 is also computed and its error
  against p² recorded. Each pair's p11 is **bounded** by its two neighbouring knots (each bound
  widened by 1e-14); the linear interpolation gives the point estimate. Ratios are bounded by
  dividing the stressed bounds by the base bounds.
- **S1, λ:** the scan λ = 0, 0.01, …, 0.99 on f(λ) = min of the two interpolated ratios; the first
  scan point with f ≥ 4 brackets λ with the previous one; 40 bisection steps; λ is the bracket's
  upper end. Whether f is monotone on the scan is recorded.
- **S1, attainment (the floor reading, declared):** S1 is attained for a G if and only if, at its
  λ, the **lower bounds of both ratios are at least 3.99** and the **smaller of the two upper
  bounds is at most 4.01**: both states are stressed at least fourfold and the weaker exactly
  fourfold, within 0.01. The table is refined, 2,001 → 8,001 → 32,001 → 128,001 knots, until the
  bounds establish attainment; if none does, or the base ρ is not positive, or 4× is not reached
  for λ < 1, or the table is not monotone, that G's S1 cell is **unresolved**, with its reason.
  **Why a floor:** §3 asks a target of 4× for I and N1 under one common stressed law; one common
  factor cannot put both ratios at 4 (toy-1: N1's ratio 4.25 to 4.36 when I's is 4), so an
  "equal to 4 for both" reading would leave every S1 cell unresolved by construction. The floor
  takes the target as a minimum for both states. **Direction, reported not assumed:** in toy-1
  the N1 ratio was the larger. More within-star correlation widens the N1 null count's
  distribution; where c_N lies below N1's mean count this raises P(N1 null pass), so decision (ii)
  is then tested under at least the targeted stress. The check records both ratios and their
  bounds, and the specification states which was the larger.
- **S1 and the red gates:** the common factor acts on Z, so on the oriented red contrast it
  alternates in sign across slots. S1 is a null-calibrated stress with no red-correlation target;
  its effect on the red decisions is empirical (the control helps read it).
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
- **Declared consequence (a conditional plateau).** The ideal's term is at most ε = 0.0083 while
  the defect's can reach 0.05. If every ideal class sample is assessed and the defect's term still
  reaches ε there, the null maximin is flat at ε and the tie chooses the smallest c_N with empirical
  P_I = 1 (the largest ideal null count among the 20,000 class samples). For red, the tie chooses
  the smallest D that reaches the global maximum, and at it the largest c_R reaching it; D = 2.00
  with the smallest ideal red count seen only if D = 2.00 reaches the plateau at that count.
  Equality with ε qualifies. The thresholds therefore depend on this fixed sample size and on the
  pooling. This is the charter's §3 as written.
- The thresholds are committed and pushed before the verification.

## 4. The verification, the control and the heterogeneity (charter §4, steps 3 to 5)

- **Verification** (`v0517-verify/verify/<G>/<cell>`): 20,000 panel replicates per G and cell
  (white; 6 h; 6 h + S1; 6 h + S2), all at the derived c_N, c_R, D and c_L. Decisions: (i) the ideal
  passes all six gates (both classes), one-sided Clopper–Pearson lower bound ≥ 0.95; (ii) N1 passes
  one class's null gate (class 0), upper bound ≤ 0.05; (iii) R1 passes one class's red gate (class
  0), upper bound ≤ 0.05. **K = 48**, level 0.05/48.
- **Disposition per G:** certified (all 12 decisions hold), not certified, or unresolved (an S1
  cell not attained). **Selection (§4, step 3, literally):** only with valid model checks (§5) and
  a **complete grid**, all 16 (G, cell) decision rows present once with their three decisions:
  then the smallest certified G. An unresolved S1 cell, or failed model checks, leave no G
  selected: criterion 1 is not met, with the reason ("unresolved") recorded, and every per-G
  result and reason is still reported. **Criterion 1 is met** iff a G is selected.
- **Control** (`v0517-control/control/<G>`): 20,000 panels per G with independent signed contrasts
  (identity correlation), same thresholds, geometry and losses; reported, never selecting.
- **Heterogeneity, unconditional:** sd 0.1 (`v0517-het/het/<G>`, 20,000 per G, 6 h) and sd 0.2 (the
  S2 tallies), for every G whatever the selection.
- **Reported for every row** (verification, control, heterogeneity): the raw tallies; each
  decision's estimate and bound; the **margins** ideal_all_lower − 0.95, 0.05 − n1_null_upper and
  0.05 − r1_red_upper; the null-indicator ρ for I and N1 on **two labelled bases**, planned rows (a
  lost row counts as a non-rejection; v0.5.16's diagnostic) and assessed pairs (pairs of assessed
  rows within a star, each with its own denominator; S1's basis); and the **design effect**
  1 + (m − 1)ρ for I and N1 on each basis.

## 5. The model checks (the check run, before the derivation)

v0.5.16's d2f on 10 pool stars, both scenarios (streams `v0517-derive/check/...`): (a) F1's signed
contrast equals the model's within 1e-12, no `not_assessed`; (b) the empirical contrast covariance
within 5 standard errors at 2,000 realizations. A failure makes `check_ok` false: no G is
selected (criterion 1 not met, unresolved); the derivation and verification still run and are
reported.

## 6. Seeds, attempts, provenance and CPU

- **Seeds:** base = SHA-256 of `f23f1bb71cae2a4d2d72977366825fffe0db4919` (OPEN-V0517, item 1);
  seed = int(first 16 hex of SHA-256('<base>/<ID>/<label>')), with the labels of `seeds17.py`. A
  self-test draws each part from its own hashed label `selftest/<label>/<part>` (`selftest_parts`:
  toy labels `toy-2` to `toy-5`, timing labels `timing-1` to `timing-5`); an undeclared or used
  label is refused; the offset seeds `toy-1` drew are enumerated as used. The collision check
  `seeds-2` (against S2's ranges, manifest R, v0.5.12's explorations, v0.5.16's seeds) writes
  `seed-check-2.json`; `seed-check.json` (seq 2) stays as recorded.
- **The chain** (`runlog17.py`, `CHAIN`): `seeds-2` → `selftest-toy-2` → `d17-check` (binding) →
  `selftest-timing-1` → `d17-derive` (binding) → `d17-verify` (binding). Each id is bound to one
  command and one output (`docs/validation/v0.5.17/results/{check,derive,verify}.json`) and
  launched once. Each prerequisite must have ended with exit 0, not stopped, no overrun, with its
  recorded output unchanged and the same executed files' SHA-256 (one frozen tool set). The files
  an attempt reads must equal their committed blobs. A binding attempt needs a clean tree at a
  `HEAD` equal to `origin/main` and to the remote's main read by `git ls-remote`. `derive` and
  `verify` refuse a pool, check or derivation whose recorded hashes or core files differ; `verify`
  refuses a derivation made from another check. Any repeat that could give a recorded case a new
  value needs prior issue approval; a self-test after a fix uses a new label.
- **toy-2** runs the check at toy size, a derive and a verify cell, and the derivation's and
  verification's assembly on fabricated inputs (every S1 attained; G = 60's S1 unresolved), with
  the JSON round trip. If it fails, if the toy's S1 is not attained at some G, or if the
  fabricated unresolved case does not leave the grid incomplete and no G selected, the work stops
  before the check.
- **Provenance:** every output records the SHA-256 of the core files (`sim17.py`, `seeds17.py`,
  v0.5.16's `d2_sim.py` and `seeds.py`, F1's `screen_d5.py`, `synthetic.py`) and of every loaded
  repository module, the interpreter and the numpy and scipy versions; each `before` line records
  the executed files, the `src` tree, `uv.lock`'s SHA-256 and the same versions.
- **CPU (cap 3 CPU-h = 10,800 s; planning stop at 80 %, 8,640 s):** used before this revision 52.8
  job CPU-s (seqs 1 and 2). Budgets: toy-2 ≤ 200 s (toy-1 52.6 s, plus S1's finer tables); the
  check ≤ 900 s (toy-1's per-star pool and d2f costs scaled to 400 stars and 2,000 realizations,
  about 250 s; S1's scan about 60 s per knot level and the tables up to 128,001 knots, about 400 s;
  worker start-up); the timing self-test ≤ 600 s; the derivation and verification at the charter's
  planning reference, 5,320 s. Sum 7,073 s ≤ 8,640 s. Before `d17-derive` the launcher applies the
  planning stop to the CPU used plus the timing forecast: the projected worker CPU and `balance()`
  CPU of the derivation and the verification, plus two runs' fixed overhead (the timing run's job
  CPU less its worker and `balance()` CPU), all × 1.25; if it passes 8,640 s, the work stops and the
  maintainer is asked for a cap raise. Each allowance keeps 120 s of headroom for the meter's
  one-second poll; a run whose CPU passes its allowance is recorded as an overrun (a stopped
  attempt).
