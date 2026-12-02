# v0.5.17 D1 record: the design, fixed before any binding run (revision 6)

Labels: `exploratory`, `method_status: not_validated`; carried, literally: v0.5.13: 'closed with
declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null
gate and the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5
not run)'; v0.5.16: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate design
in V was certified under the declared model; criterion 2 not run)'.

The charter's §4, step 1. Committed and pushed before any binding run. **Chronology:** revision 1
(`7a503017`): Codex round 1 `FIX_REQUIRED`, seven blocking items ([codex-r1/](codex-r1/README.md)).
Revision 2 (`9a59af30`) applied them, with S1 read as a floor; Codex round 2 `FIX_REQUIRED`,
`TARGET_CHANGE` on the floor, five blocking items ([codex-r2/](codex-r2/README.md)). Revision 3
(`d409a230`) restored the per-state target with a two-parameter S1 law (§2); Codex round 3
`FIX_REQUIRED`, `READING` on the law, one blocking item, the floating-point error budget of the
enclosures ([codex-r3/](codex-r3/README.md)). Revision 4 (`a0f9996e`) added it; Codex round 4
`FIX_REQUIRED`, two blocking items on that budget ([codex-r4/](codex-r4/README.md)). Revision 5
(`3e9717d3`) closed them; Codex round 5 `FIX_REQUIRED`, one item: the budget assumed the
platform's sin and exp accuracy ([codex-r5/](codex-r5/README.md)). This revision 6 encloses sin
and exp directly. Revisions 2 to 6 were written **with the toy self-test's results known** (run log seq 1, attempt
`selftest-toy-1`, its own self-test streams, 12 stars: the one-factor λ 0.219 to 0.230 per G, the
N1 ratio 4.25 to 4.36 when the I ratio is 4, base ρ_I 0.0027 to 0.0029 and ρ_N1 0.0052 to 0.0055;
the toy thresholds on the plateau of §3). Before it, only that toy and the collision check
`seeds-1` (seq 2) ran. No F1 outcome on real data, fitted correlation, pass rate or binding result
sets anything here; S1's law was chosen with toy-1's ratios known, as §2 states.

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

- **S1, the law (revision 3 on):** a two-point mixture of the common factor. Per star and replicate,
  one B ~ Bernoulli(π) and one U ~ N(0, 1), both shared by the star's slots and both arms; Z =
  √(1 − λ) Z_base + √λ U if B = 1, Z = Z_base otherwise. The same law for all states (I, N1, R1 and
  the ideal). Each contrast's marginal stays N(0, 1); losses are independent of Z; pairing is
  kept; each component's covariance is valid for λ in [0, 1] (a convex combination of a
  correlation matrix and the all-ones matrix). Under S1 a star's contrasts are Gaussian given B,
  so S1 departs from §1's joint Gaussianity within a star (a mixture of Gaussians with different
  correlation matrices); the base cells keep it.
- **Why this law, by a rule fixed here:** exactly two free parameters (π, λ) for the two targets
  (I and N1), so nothing is left to tune; the base law at π = 0 or λ = 0; N(0, 1) marginals,
  losses independent of Z, one stress draw shared by both arms, a valid covariance. The one-factor
  law of revision 1 has one parameter and cannot meet both targets (toy-1: the N1 ratio 4.25 to
  4.36 when the I ratio is 4); Codex round 2 called revision 2's floor reading a target change.
  This law was chosen after round 2, **with toy-1's ratios known**; no pass rate was computed.
- **Existence, from the analytic ends and toy-1's base ρ (no pass rate):** the mixture's ratio for
  state s is R_s = 1 + π (g_s(λ) − 1), g_s(λ) = ρ_s(λ)/ρ_s(0), since the mixture's indicator
  correlation is (1 − π) ρ_s(0) + π ρ_s(λ) with the marginal unchanged. Both R_s = 4 iff g_I(λ) =
  g_N1(λ) = g and π = 3/(g − 1). At λ = 1, g_s = 1/ρ_s(0) exactly, and toy-1's base ρ_I (0.0027
  to 0.0029) is below ρ_N1 (0.0052 to 0.0055), so g_I(1) > g_N1(1); at toy-1's λ (0.22 to 0.23),
  g_I = 4 < g_N1. If these sign inequalities hold for the exact ratios, continuity gives a
  crossing after the point where g_I = 4; g_I is convex in λ with g_I(0) = 1, so g ≥ 4 at that
  crossing and π ≤ 1. Toy-1's estimates are evidence of feasibility, not a proof: the finite scan
  can miss a crossing or find an earlier one with π outside (0, 1], which is then "attainment not
  established". The binding pool may differ; the check decides.
- **ρ:** the null-indicator correlation of a pair with Gaussian correlation r is
  (p11(r) − p²)/(p(1 − p)), p11(r) = P(|X| > t, |Y| > t), t = 3 for I and 3/√1.5 for N1, averaged
  over the pool's within-star pairs of the first m slots, exhausted slots excluded (random losses
  are independent of Z, so the assessed pairs have this law); at λ = 1 it is exactly 1.
- **Validated enclosures:** by Plackett's identity and r = sin u, p11(sin v) − p² =
  (1/π) ∫₀^v h(u) du with h(u) = exp(−t²/(1 + sin u)) − exp(−t²/(1 − sin u)), nondecreasing on
  [0, π/2]. On 2²⁰ segments of u (the floating-point u_k themselves, their differences exact by
  Sterbenz's lemma), each segment's integral is enclosed by its end values; the cumulative sums
  give lower and upper values at the knots r_k = sin u_k (each known by a bracket). p11 is even in r and nondecreasing
  in |r|, so a pair's value is enclosed by the knots around it. **Error budget** (each term an
  outward widening, with its bound): (i) **h at each knot** is enclosed without the platform's
  sin or exp, in IEEE double arithmetic only (+, −, ×, ÷, each correctly rounded): sin u_k by the
  partial sums of its alternating series with 13 and 14 terms (the terms decrease on [0, π/2]),
  widened by 1e-13 absolute (their rounding, ≤ 1.4e-14); A = exp(−t²/(1 + sin u)) and
  B = exp(−t²/(1 − sin u)) with their arguments enclosed outward from the sine bracket and from
  t² (one rounding each, 2.3e-16 relative), A at the bracket's ends that make it smallest and
  largest, B likewise (B decreases in u; 1 − sin u ≤ 0 means u = π/2 and B = 0); exp(x) for
  x ∈ [−1152, 0] as exp(x/1152)^1152, exp(y) on [−1, 0] bracketed by the alternating partial sums
  with 21 and 22 terms widened by 3e-14 absolute (rounding ≤ 2e-14), raised by ten squarings
  (z^1024 · z^128), widened by a relative 1e-9 (the power multiplies the relative error by 1152:
  ≤ 1e-10); below −1152, exp(x) ∈ [0, 1e-300]; every upper value plus 1e-300 for subnormal or
  zero results. h ∈ [A_lo − B_hi, A_hi − B_lo]; (ii) each
  **cumulative sum** is widened by a relative 1e-9, covering the sequential sum of 2²⁰ terms
  (γ ≤ 1.2e-10), the products and the division by π; (iii) the **last knot** is r = 1, its upper
  value raised by 1e-17 for the integral from fl(π/2) to π/2 (h ≤ 0.05 over less than 1e-16);
  (iv) each **stored pair correlation** r is enclosed by [r − 1e-12, r + 1e-12] ∩ [−1, 1], and a
  stored |r| above 1 + 1e-12 is an invalid input (S1 unresolved); the stored coefficients are the
  fixed inputs of the calibration; (v) the **transformed interval** (1 − λ)[r_lo, r_hi] + λ is
  taken in absolute value [a_lo, a_hi], and the **lower** value is read at the last knot whose
  sine bracket's running maximum is at or below a_lo − 1e-12, the **upper** at the first knot
  whose bracket's running minimum (from the right) is at or above a_hi + 1e-12 (the transform's
  rounding, about 3e-15); (vi) **ρ = q/q(1)**, since q(1) = p(1 − p): the
  lower mean is divided by q(1)'s upper value and the upper mean by its lower value, each widened
  by a relative 1e-9 (pairwise summation of at most 2²¹ terms, ≤ 2.3e-10); λ = 1 gives ρ = 1
  exactly; (vii) each **final ratio** widened by 1e-12 absolute (its divisions and products,
  ≤ 1e-13). scipy's normal tail enters only the cross-check of q(1). The enclosure is **valid** only if the
  total encloses p − p² (r = 1), every value is finite, and scipy's
  deterministic bivariate values at r = 0.1, 0.3, 0.5, 0.7, 0.9 lie inside (within 1e-12); an
  invalid enclosure, or a pair correlation outside [−1 − 1e-12, 1 + 1e-12] or not finite, leaves S1
  unresolved; these comparisons are cross-checks of the budget, not its basis. Ratios are enclosed
  by dividing the stressed enclosures by the base enclosures.
- **The solver:** with the enclosures' midpoints, the scan λ = 0.01, 0.02, …, 1.00 (λ = 1 exact)
  of d(λ) = g_I(λ) − g_N1(λ); the first upward crossing (d < 0 then d ≥ 0) brackets λ; 50
  bisection steps; λ the final midpoint; π = 3/(g − 1) with g the mean of the two midpoints.
- **Attainment:** S1 is attained for a G iff the base ρ enclosures are positive, a crossing is
  found, 0 < π ≤ 1, and **each** ratio's enclosure 1 + π (g_s − 1) lies inside **[3.99, 4.01]**
  (the charter's per-state target, tolerance 0.01). Otherwise that G's S1 cell is unresolved with
  its reason: an invalid input or enclosure, a base ρ not established positive, or attainment not
  established (no crossing on the scan, π outside (0, 1], or the enclosures). No reason certifies
  impossibility.
- **Pre-committed:** this is the one construction change. If toy-2 does not attain S1 at all four
  G, the work stops and the maintainer chooses between the floor reading and leaving S1
  unresolved; no third construction is tried.
- **S1 and the red gates:** on the oriented red contrast the factor alternates in sign across
  slots. S1 is a null-calibrated stress with no red-correlation target; its effect on the red
  decisions is empirical (the control helps read it). The effect of S1 on the N1 null-pass
  probability is empirical.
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
  1 + (m − 1)ρ for I and N1 on each basis, an approximation (assessed cluster sizes vary).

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
  launched once. Each prerequisite must have ended with exit 0, not stopped, no overrun, no
  leftover process, with its canonical output recorded and unchanged, the same executed files'
  SHA-256 and the same environment (one frozen tool set). numpy and scipy must be the versions
  locked in `uv.lock`. The files an attempt reads must equal their committed blobs (for `seeds-2`,
  the fixed list of prior seed sources; a stray exploration file refuses it). The pool file must
  be absent before the check and match the committed check's `pool_sha256` after. A binding attempt needs a clean tree at a
  `HEAD` equal to `origin/main` and to the remote's main read by `git ls-remote`. `derive` and
  `verify` refuse a pool, check or derivation whose recorded hashes or core files differ; `verify`
  refuses a derivation made from another check. Any repeat that could give a recorded case a new
  value needs prior issue approval; a self-test after a fix uses a new label.
- **toy-2 is a gate** (exit 1 otherwise): the check at toy size with S1 solved at all four G, a
  derive through `designs_from`, a verify cell with the S1 mixture and S2, and the verification's
  assembly on fabricated inputs with deterministic tallies (G = 20 failing, the others passing):
  (a) complete grid, valid checks: G = 40 selected; (b) G = 60's S1 unresolved: nobody selected
  though G = 40 is certified; (c) complete grid, failed checks: nobody selected; (d) a misaligned
  result list refused; each case's full JSON round trip compared. It passes only if the toy's
  model checks pass, S1 is attained at every G and every assembly case is as expected; if not,
  the work stops before the check (for S1, the maintainer's choice of §2).
- **Provenance:** every output checks that the imported v0.5.16 tools, `seeds17` and F1's
  modules are loaded from the checkout's files, and records the SHA-256 of the core files (`sim17.py`, `seeds17.py`,
  v0.5.16's `d2_sim.py` and `seeds.py`, F1's `screen_d5.py`, `synthetic.py`) and of every loaded
  repository module, the interpreter and the numpy and scipy versions; each `before` line records
  the executed files, the `src` tree, `uv.lock`'s SHA-256 and the same versions.
- **CPU (cap 3 CPU-h = 10,800 s; planning stop at 80 %, 8,640 s):** used before this revision 52.8
  job CPU-s (seqs 1 and 2). Budgets, **estimates** (the launcher grants the remaining phase
  allowance; the job CPU is the authoritative figure): toy-2 ≤ 200 s (toy-1 52.6 s, plus S1's
  enclosures); the check ≤ 900 s (toy-1's per-star pool and d2f costs scaled to 400 stars and
  2,000 realizations, about 250 s; S1's enclosures and solver, about 150 s; worker start-up); the
  timing self-test ≤ 600 s; the derivation and verification at the charter's
  planning reference, 5,320 s. Sum 7,073 s ≤ 8,640 s. Before `d17-derive` the launcher applies the
  planning stop to the CPU used plus the timing forecast: the projected worker CPU and `balance()`
  CPU of the derivation and the verification, plus two runs' fixed overhead (the timing run's job
  CPU less its worker and `balance()` CPU), all × 1.25; if it passes 8,640 s, the work stops and the
  maintainer is asked for a cap raise. Each allowance keeps 120 s of headroom for the meter's
  one-second poll; a run whose CPU passes its allowance is recorded as an overrun (a stopped
  attempt).
