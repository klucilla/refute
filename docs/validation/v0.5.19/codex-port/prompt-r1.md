# v0.5.19 block DD: Codex review of the correction 5 port, its equivalence tests and the harness (round 1 of the charter's budget of 20)

You are a read-only reviewer for Refute (`CLAUDE.md`). Do not modify any file. The working folder is a
clean checkout of `main` at `6addb7dac28b42781f858478465eb73a8df8a0a6` with one uncommitted patch applied: the correction 5 port in
`src/refute/packs/tess/screen_d5.py` and `tests/test_v0519_f1c5_port.py` (`git status`, `git diff`,
`git diff --cached` show it; the new test file is added with intent-to-add). The patch is the charter's
stop before the first commit in `src/` (`docs/plans/v0.5.19-charter.md`, sections 3, 6.2 and 10.2);
it is not committed or pushed. The harness (`docs/validation/v0.5.19/tools/harness19.py`) and its tests
(`tests/test_v0519_harness.py`) are in `6addb7dac28b42781f858478465eb73a8df8a0a6`.

Frozen inputs (at `341eec55`; unchanged since): the specification `docs/plans/v0.5.18-f1-correction-5.md`,
the oracle `docs/validation/v0.5.18/tools/f1c5.py`, the gate rule `docs/plans/v0.5.17-gates-spec.md`
section 5, the pool rule `docs/plans/v0.5.17-pool-rule.md` revision 3, Manifest R's geometry and sizing
(`docs/validation/v0.5.13/tools/s3_panel.py`, `docs/validation/v0.5.13/manifests/s3-manifest-r.json`).
The charter is `docs/plans/v0.5.19-charter.md`; OPEN-V0519 approved it.

## 1. The port (`git diff -- src/`)

- Is `f1_c5` (with its `_c5_*` helpers and constants) a statement-for-statement copy of the oracle's
  `f1c5` and helpers, with only these declared departures: self-check reasons start `self-check:`
  instead of `oracle self-check:`; no `parts` argument; no `trend_at` or `contrast_fixed_fit`;
  `_c5_cadence_grid` reads `DetrendParams().segment_gap_days` at call time instead of a module
  constant? Name any behavioural difference, on any input, including exceptions and NaN paths.
- Is the diff purely additive: `f1_box`, `compute_screen`, `report_only` and every existing path
  unchanged, nothing calling `f1_c5`? The port is not wired into `compute_screen`; is that right for
  this stop, given the charter's section 3 ("Correction 5 is ported into F1")?
- The labels: the port returns `LABELS` (`exploratory`, `method_status: not_validated`), as the
  oracle and F1 do. Correct for a function that the lock will use?

## 2. The equivalence tests (`tests/test_v0519_f1c5_port.py`)

Exact record equality against the oracle on synthetic curves in both modes, pass and fail, both
`floor_used` branches, the binding periods 1 and 6 d, and the `not_assessed` paths they reach. Which
paths of the port are not reached (I list: the trend and pseudo-inverse self-checks, both
rank-deficient reasons, `h not finite`, `gamma(0)`, the spectral sums, `V not finite`, the numerical
failure catch)? Is any of them reachable on a synthetic curve cheaply enough to add?

## 3. The harness (`harness19.py`) against the charter's section 3, the gates spec section 5 and the pool rule

Check each against the frozen texts, and say where the code reads them wrongly:
1. **sigma_ref (please check, not choose).** The gates spec: "R-a injection adding 2.00 × σ_ref ... on
   top of the slot's common depth b = s × σ_ref in Manifest R's bands; σ_ref is Manifest R's sizing
   reference, computed with no F1 output". The harness takes the contrast-scale reference
   sqrt(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)) (the term of Manifest R's red
   control; `nrr5.py` calls it "sigma_ref"), for both b and the R-a shift, following the v0.5.16 D1
   record (section 2: a = σ_real/σ_ref, δ = D/a in contrast sigma) and the v0.5.18 D1 record and
   `sim18.py` (σ_ref = σ_true/a, σ_true² = qᵀCq, b = target × σ_ref). The alternative is Manifest R's
   `se_common` (its common depth's standard error, b = target × se_common in manifest R): with
   balanced parities the contrast SD is about 2 × se_common, so a ≈ 2, outside the certified
   [1, 1.5], and the ideal F1's red rejections would be about 2,000 × P(Z > 2) ≈ 46 < 61. Is my
   arithmetic right, and which reading do the frozen texts and the certified model support? The
   freeze review decides; say what it should be shown.
2. The slot seeds (`<pool seed>/v0519-f1c5-confirm/<TIC>/<slot>`, first 16 hex digits, PCG64) and the
   pool seed and order (pool rule section 5). Anything the lock must still fix?
3. The walk: positions consumed, admission, Path 2's stop at the quiet quota with active stars still
   admitted up to G, the cutoff asked before each position, read failures consuming a position.
4. The arms, the valid-depth rule (b > 0 and b + D σ_ref ≤ 0.20), harness losses in both arms, and the
   scorer receiving the injected un-detrended flux with `mode="am2"` and the product's sector
   (Panel R and NR-R5 used AM2 with the product's sector).
5. The gate count and the check: the null gate's zero-assessed `INCONCLUSIVE`; a lost row never a red
   rejection; coverage per arm; a missing planned row counted as lost; the check `INCONCLUSIVE` for an
   upstream cause, a short deciding quota, zero assessed rows in a deciding arm or an interrupted
   measurement, else `fail` on a deciding miss, else `pass`; Path 2's active class descriptive; the
   measurement's status apart from the check (charter section 5).
6. What the harness leaves to the lock's runner and is untested here: the product read and
   download, the frame and index captures, the exclusion lists, the eligibility evidence, the caps
   ledger, the records. Is anything that section 3 lists missing?

## 4. Tests of the harness (`tests/test_v0519_harness.py`)

Do they test the boundaries (17/18, 60/61, 199/200 per arm, zero assessed, 99 stars, a row lost in
one arm only) and the reuse of Manifest R's code? Anything weak or tautological?

## Answer

A verdict on the first line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings, each with file and
line, blocking or not, and the exact fix. Keep separate what the freeze review (not this round) must
decide. Be concise.
