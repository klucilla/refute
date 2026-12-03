Verdict on the whole package: `APPROVABLE`

It is approvable as it stands at `77ab38a78595073297c3cfb8596dda42fa3168c8`, under **Path 2** and with **σ_ref = the contrast scale**. I request no edit to any reviewed file. The approval is conditional on the lock carrying the items of section 9 (L1 to L8), which are new lock text, not changes to the frozen texts. No number of the rule is found unacceptable.

## 1. Choices that bind the lock

| Choice | Decision |
| --- | --- |
| Path | **Path 2**: only the quiet class decides (three gates on 100 quiet stars); the active class is scored once and reported descriptively; F1 abstains (`not_assessed`) on every non-quiet star in later use. |
| Intermediate class | Under Path 2, F1 abstains. Had Path 1 been chosen, I would have frozen **I-a** (abstention). |
| σ_ref | **The contrast scale**, sqrt(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)), for both roles of the symbol (b = s × σ_ref and the added D × σ_ref). |
| Numbers | G, m, N, c_N, D, c_R, c_L unchanged; none unacceptable. |

## 2. σ_ref: the determination (traced before opening the harness)

**What the derivation establishes.**

- The row is the *standardized signed odd–even contrast*. `d2_sim.py` lines 18–22: the signed contrast is `q . flux` with `q = +1/n_odd` and `−1/n_even`, and `Z` is that contrast standardized by the exact covariance (lines 141–159). The v0.5.16 D1 record, lines 18–21, says the same; the v0.5.17 D1 record, lines 28–35, inherits it; `sim17.py` imports `d2_sim` (line 36) and uses the same `z` (lines 424, 454).
- σ_real is therefore the true standard deviation of the odd–even contrast. The v0.5.16 charter, lines 35–37: "F1 uses the true contrast variance".
- a = σ_real/σ_ref and δ = D/a is the shift *of the standardized contrast*. v0.5.16 charter, lines 48–51: "the signed Gaussian rate is Φ(D/a − 3k), where a = σ_real/σ_ref". v0.5.16 D1 record, lines 39–45: "δ = D/a the delivered shift in true sigma (D/1.5 ≤ δ ≤ D)", with the envelopes `Zo + D/1.5 > 3` and `Zo + D > 4.5`. The code applies exactly these to the standardized contrast: `d2_sim.py` lines 230–232 and 249–250; `sim17.py` lines 459–461.
- Hence adding D × σ_ref to one parity's depth moves the contrast by D × σ_ref = (D/a) × σ_real. σ_ref is a reference value **for the standard deviation of the odd–even contrast**; a = 1 means the reference equals the true contrast SD.
- The same σ_ref sizes b. v0.5.16 D1 record, lines 29–33: "b = s × σ_ref ... the red arm adds D σ_ref to one parity", bounded by "the contrast's standard deviation ... 2.33e-3, and σ_ref ≤ σ_real (a ≥ 1), so b + D σ_ref ≤ (45 + 4.25) × 2.33e-3". One symbol, bounded by the contrast's SD, in both roles.

**Which Manifest R quantity this supports.**

- The contrast scale is Manifest R's reference SD of the odd–even contrast: manifest line 102 (`red_control_approximation`) and line 115 (`arms.red`); `s3_panel.py` lines 334–338.
- `se_common` is the standard error of the *common depth* (manifest line 101; `s3_panel.py` lines 305 and 332). With balanced parities (W_odd = W_even, N_eff,odd = N_eff,even) its square is exactly one quarter of the contrast scale's square, so `se_common` is half the contrast scale. Taking it as σ_ref would put a near 2 on every row whose reference is accurate, outside the range [1, 1.5] the certification assumes, by construction.
- The evidence therefore supports the contrast scale and excludes `se_common`. The mapping is established; no definition is missing.

**A consequence to declare (not a defect).** The gate rule's phrase "Manifest R's sizing reference" could be read as the manifest's `sizing` field, which is `se_common`. Manifest R as run used two quantities: mean depth = target × `se_common`, added depth = 5 × contrast scale. The gate rule and the D1 record use one symbol, so b = s × (contrast scale): about twice Manifest R's as-run common depth at the same slot, and s is no longer the expected SNR of the common depth. b does not enter the certified model except through the valid-depth rule, so the certification is unaffected; the lock should say it (L1).

**The harness against this finding.** `harness19.sigma_ref` (lines 302–314) computes exactly the contrast scale from `s3_panel.reference_terms`, returns NaN when `reference_problem` reports a problem, and `slot_arms` (lines 317–330) uses it for both b and D. `test_sigma_ref_is_the_term_of_manifest_rs_red_control` ties it to Manifest R's red control (red − mean depth = 5 × σ_ref); `test_size_star_builds_the_null_and_r_a_arms_on_manifest_rs_bands` checks b and b + 2.00 × σ_ref on the right parity. The harness and its tests agree with the determination. Its docstring also cites `nrr5.py`, `sim18.py` and the v0.5.18 D1 record, which were outside my inputs; my finding rests only on the sources above.

## 3. The Path, with reasons

**Path 2.**

1. **It is a legitimate confirmatory design.** The class split was chosen from exposed data (NR-R5; the charter declares it contaminated), but it is confirmed on prospective stars that did not inform it, with every number unchanged. That is the project's own rule for confirmation. It narrows the claim and loosens no limit, provided the abstention on non-quiet stars is enforced in use.
2. **The frozen σ_ref estimator does not carry the certified meaning in the active class.** This reason comes from the definitions, not from NR-R5's counts. σ_ref is computed on the raw, un-detrended curve; its σ_r² term is the excess variance of box-width bin means, which is what the activity statistic A measures (2-hour bins, `s3_screen.py` lines 195 and 784–798). To first order σ_ref ≈ A × the white-only contrast SD. F1 correction 5 scores the AM2-detrended curve, where slow variability is removed. For A ≥ 3 this puts a = σ_real/σ_ref well below 1, outside [1, 1.5]: the delivered shift exceeds D in true sigma, the red gate becomes nearly vacuous, and its bound against the defect R1 does not hold. "All six gates" would then certify less than it says for the active class.
3. **Path 1 risks the last round on a class the rule cannot measure well,** and needs a walk about three times longer (charter §7), which raises the chance of a short quota inside a prospective release window.
4. **Nothing is hidden.** Admitted active stars are scored once with the locked harness and reported, even for a partial quota.

**Costs of Path 2, which I accept as declared limits:** it is a second post-result narrowing; the claim covers under half of general targets (section 4.3); the active result is exposed and can never serve as a later confirmation.

**Intermediate class.** Never measured, so F1 abstains. Under Path 1 I would have chosen I-a: I-b's bracketing assumption is untested, and "no check may PASS without evidence that it examined data" does not allow coverage by interpolation between two classes.

## 4. The three points of §4, weighed (no number changed)

### 4.1 c_N = 17 of 2,000 against "Wilson upper bound below 1 %" (11)

- The arithmetic is right: the 95 % Wilson upper bound is 0.98 % at 11 of 2,000 and 1.05 % at 12. At 17 it is 1.36 %.
- So passing at 12 to 17 rejections does **not** show a null rate below 1 %. It shows what the v0.5.17 derivation certifies: an F1 whose variance is too small by a factor 1.5 (null rate about 1.43 %, about 29 expected) passes with probability at most 0.05 under the declared model, while the ideal (about 5.4 expected) passes.
- 17 is also looser than Panel R's registered 3 of 1,000. It is a post-result relaxation in count terms, declared as such.
- The Wilson wording assumed independent rows; rows within a star are correlated (design effect 1.05 to 1.40 at G = 100, gates spec lines 89–92), so a row-level Wilson bound was never exact either.
- Correction 5 uses an estimated variance (specification §9, limit 9), so its null rate exceeds the ideal's even when unbiased; the margin to 17 is smaller than the ideal's.
- **Weighing: acceptable as the gate.** The condition is on wording (L6): a pass is reported as "passes the v0.5.17 gates", never as "null rate below 1 %"; the report gives the count, its Wilson interval and a star-cluster interval, and says whether the count is at most 11.

### 4.2 c_R = 61 as weak evidence of sensitivity

- 61 of 2,000 is a 3 % rejection rate at an added depth of 2 σ_ref. Under the model the ideal rejects 4.8 % to 15.9 % of rows (δ from 1.33 to 2), and R1 about 0.6 % at most.
- The gate therefore shows only that F1's variance is not inflated by about 2.25 or more. It does not show useful sensitivity: Manifest R required at least 937 of 1,000 at 5 reference sigma. Correction 5's V = max(V_white, V_cov) is biased upward by design (specification §9, limits 10 and 11), so real loss of power below that factor would pass.
- The R1 bound needs a ≥ 1, which the measurement does not check. By point 2 of section 3, σ_ref tends to overestimate the detrended contrast SD wherever σ_r² > 0. In the quiet class (A < 1.5) a can fall to about 0.67; R1's expected count reaches 61 once a is below about 0.76. So even in the quiet class the red gate's defect side is fragile at the top of the class.
- For a falsification test, low sensitivity fails safe in one direction (it refutes less) but weakens the attack; it must be labelled.
- **Weighing: acceptable as a floor only.** Condition (L6, L7): the claim carries "red gate weak: at least 61 of 2,000 at 2 σ_ref; sensitivity to realistic odd–even differences not established", and the report gives, descriptively, the distribution of σ_ref over the white-only scale sqrt(1/W_odd + 1/W_even) (no F1 output) and, after the gates are counted, of sqrt(V)/σ_ref.

### 4.3 Path 2's coverage risk for Part B

- At the DEV-T yields (51 quiet, 41 intermediate, 18 active of 110), F1 would assess about 46 % of stars and abstain on about 54 %. Path 1 with I-a would cover 63 % only if the active class passed.
- Abstention is `not_assessed`, never a pass, so it produces no wrong verdict; it removes the odd–even leg for most stars. Part B's targets may be more active than general 2-minute targets, so the share could be lower.
- **Weighing: acceptable as a declared limit, not a reason against Path 2.** Part B must plan for it: the battery's limits label names it, no verdict on a non-quiet star counts F1, and the quiet class is computed in use exactly as in the walk (L5).

## 5. The frozen texts

- **Hashes.** The five SHA-256 abbreviations of charter §3 match the files (gate rule, pool rule, specification, oracle, Manifest R).
- **Gate rule (§5).** Exact and complete for G, m, N, c_N, D, c_R, c_L, lost rows, the null gate's zero-coverage case and the coverage gate per arm. Its one ambiguity is σ_ref, resolved in section 2. Slots 0 to 19 fall in Manifest R's bands as 0–16 at 12.5 and 17–19 at 22.5; the 45 band is unused. Ten slots per star have the odd parity deeper, ten the even.
- **Pool rule, revision 3.** Consistent with the gate rule and with the harness. Its seed text (§5) is unambiguous. Left to the lock, and stated as such: sector priority, both cutoffs, index captures, acquisition window and retries, product lookup and version priority, the three exclusion lists. The quality bitmask is not named in the rule; Manifest R used 17087 (L3).
- **Path 2's rereading.** The gate rule's all-six sentence and the pool rule's two quota sentences are reread by the charter's §4; the lock restates the reread (L2).
- **Specification and oracle.** Consistent with each other on §§1–8 as far as I traced them (h, S, the sample, the cadence map, K, the estimator, taper, clipping, V, the order of `not_assessed` reasons, the metrics).
- **Manifest R's geometry and sizing.** The manifest's top-level fields (lines 1–182) agree with `s3_panel.py` (`draw_geometry`, `reference_terms`, `slot_depths`, `deeper_parity`, `BANDS`).

## 6. The port and its equivalence tests

- **The port is the oracle.** I compared `screen_d5.py` lines 418–864 with `f1c5.py` lines 47–500 after normalizing names. The only differences are the declared ones: no `parts`, no `trend_at` or `contrast_fixed_fit`, `_c5_*` names, imports inside helpers, live `F1_THRESHOLD` and `F1_UNIT`, the segment gap read at call time, a fresh copy of `LABELS`, `length > size` for `length + 0 > size`, and the self-check prefix.
- **`f1_box` is untouched.** `git diff 6070644d 77ab38a7 -- src/` is one file, 481 inserted lines and no removed line; nothing listed changed between `77ab38a7` and the reviewed checkout.
- **One inexact sentence (non-blocking).** The comment at `screen_d5.py` lines 399–400 lists the self-check prefix among "departures that change no record value"; it does change the `reason` string on those three paths. The test file's docstring states it correctly ("one mapped difference"). No verdict or count depends on it. I do not ask for a `src/` edit; the lock should state the prefix (L8).
- **The tests show it.** Records are compared exactly, float for float, on 11 cases × 2 modes reaching pass, fail and both branches of the maximum; plus the sector and wider-box pass-through, keyword call, NaN cadences, bad inputs, bad mode, and these `not_assessed` paths: F1's own, off-grid cadence, short segment, non-positive step, fewer than 100 pairs (including the real 99/100 boundary), γ̂(0) not positive, a numerical failure, a fallback at an in-transit cadence, both rank checks, an influence cadence off the map, and all three self-checks. Helpers are compared one by one. I read the tests as source; I did not run them.

**The three untested refusal paths (non-finite h, the spectral guard, non-positive V): not blocking.**

- Their text is identical in oracle and port, so equivalence holds by inspection.
- Each fails closed: the row becomes `not_assessed`, a lost row that never rejects and counts against coverage, bounded by c_L.
- Each has a second guard behind it. A non-finite h gives a non-finite V_cov, caught by the spectral guard. A non-finite or non-positive V cannot reach the comparison: the contrast is checked finite against F1's, and a zero V would raise a division error that is caught as a numerical failure.
- The one fail-open hazard would be a NaN OE5 read as `pass`; the guards above exclude it.
- Optional: three fault-injection tests in the style of the two fit-state self-checks. Tests are outside the code hash.

## 7. The harness and its tests

**Faithful to the rules on every point I checked:**

- TIC matching, frame (earliest eligible sector, exclusions), seed, order key and tie-break: the pool rule §§3 and 5.
- Classification: v0.5.13's statistic A through `s3_screen.activity`, thresholds 1.5 and 3, an unusable curve or non-finite A consuming its position.
- The walk: first G per class, full classes and intermediates consuming positions, the three stops; Path 2 stops at the quiet quota and still admits active stars up to G.
- The panel: Manifest R's geometry, bands, deeper parity, multiplicative injection and input hashes, reused from the pinned `s3_panel.py`; the slot seed is Manifest R's rule with this phase's seed and ID.
- The arms: null at b on both parities, red at b + 2.00 × σ_ref on the deeper parity; the valid-depth rule (0, 0.20] inclusive at 0.20; harness losses in both arms.
- Scoring: un-detrended injected flux, `mode="am2"`, the sector, the 2.5-hour box; the scorer's signature is `f1_c5`'s.
- The count: rejections among assessed rows against 17 with at least one assessed; rejections among N against 61 with lost rows contributing none; lost rows per arm against 199; harness, F1 and missing losses apart.
- The check: charter §5's order (upstream cause, short deciding quota, zero assessed rows in a deciding arm, interruption; otherwise a gate miss fails), the measurement's status kept apart.

**Observations (none blocking for the package):**

- `walk` logs *any* exception from `read_class` as a consumed position (lines 260–265). A systematic runner defect or outage would then consume and expose the whole frame. The runner must prevent it (L4).
- The harness takes the quality bitmask, the cutoff and the reader as arguments; it fixes none of them (L3).
- `PINNED` covers the three files `s3_panel` loads at import. `star_curve` also calls `refute.packs.tess.adapter.read_spoc_lightcurve`, covered by the lock's code hash but outside my inputs.
- The tests are on synthetic data and stubs, plus the frozen oracle on two slots. They cover every gate boundary (17/18, 60/61, 199/200 per arm), both Paths, and the `not run` and `INCONCLUSIVE` branches. I did not run them.

## 8. Charter §5's terminal outcomes and §11's limits

**§5.** Complete and consistent with the harness for: success, `not run`, the five `INCONCLUSIVE` causes, and a deciding gate miss. Every terminal non-success spends round 3, so the precedence of `INCONCLUSIVE` over `fail` changes no consequence. Two points are left open and must be fixed before data (L4): what counts as an "interrupted measurement" (in particular a pause at a cap stop that resumes unscored rows only), and how a harness refusal mid-run is recorded. One risk to see clearly: "no eligible sector by the cutoff" is `INCONCLUSIVE` and still spends the last round, so the release cutoff is the single most consequential lock parameter.

**§11.** What it declares is accurate. I would add, in the pre-registration (L7):

- the reading of σ_ref, and b at about twice Manifest R's as-run common depth;
- a < 1 is the expected direction wherever σ_r² > 0 (raw-curve reference, detrended score), and then the red gate's bound against R1 does not hold;
- the gates' ideal uses the true variance, correction 5 an estimate;
- the measured scope: single-sector SPOC 2-minute products, 2.5-hour box, periods 1 to 6 days, AM2, bands 12.5 and 22.5 only, stars with no TOI and not in TESS-EBs v1.0.

## 9. What the lock must still fix (conditions of this approval; new text, no file edited)

- **L1, σ_ref (binding).** Verbatim: "σ_ref is sqrt(1/W_odd + 1/W_even + σ_r² (1/N_eff,odd + 1/N_eff,even)), computed by `harness19.sigma_ref` from `s3_panel.reference_terms` on the uninjected, un-detrended curve, with no F1 output; the same σ_ref gives the common depth b = s × σ_ref and the added depth 2.00 × σ_ref. It is the term Manifest R's red control multiplied by 5; it is not Manifest R's `se_common`, so b is about twice Manifest R's as-run common depth." With the SHA-256 of `harness19.py` and of the three pinned files.
- **L2, Path 2 (binding).** Verbatim: "Path 2. The check passes only if the quiet class's three gates pass on 100 quiet stars. The walk stops when the quiet quota is full, the frame is exhausted or the walk-completion cutoff is reached, whichever comes first; a quiet quota still short leaves the check `INCONCLUSIVE`. Admitted active stars are scored once and reported descriptively. F1 abstains (`not_assessed`) on every star that is not quiet."
- **L3, the read.** The quality bitmask value (Manifest R's 17087, or its derivation), the product lookup and version priority, retry limits, sector priority, both cutoffs, index captures and the three exclusion lists (pool rule §§2–5).
- **L4, the runner.** `read_class` returns a class of `None` only for the failures the pool rule names, after the locked retries; any other exception is raised as `WalkStop`. A deterministic definition of "interrupted", including cap stops and harness refusals; no row is ever scored twice. Every admitted TIC is passed to `decide`, with empty rows where it has none.
- **L5, the scope in use.** "Quiet" is a finite A < 1.5 from `s3_screen.activity` on the same read of the same sector product that F1 scores, with an empty transit mask.
- **L6, the wording of a pass** (sections 4.1 and 4.2).
- **L7, the limits and descriptive reports** (sections 4.2 and 8).
- **L8, the scorer.** `refute.packs.tess.screen_d5.f1_c5` at the locked code hash; rows whose reason starts with "self-check:" are reported apart (specification §7; the port's prefix).

## 10. Blocking findings

- **In the package: none.**
- **For the lock:** L1, L2, L3 and L4 must be in the lock before it is approved. L5 to L8 must be in the pre-registration text.
- **Requested changes to files: none.** The `screen_d5.py` comment (section 6) is noted and deliberately left, so that the `src/` commit approved as SRC-V0519 stays as it is.

## 11. Files read and SHA-256 values checked

All 24 files of `MANIFEST.json` and the prompt were hashed in full (bytes and SHA-256) and matched; none differed. The manifest's own SHA-256 is not given in it and was not checked against anything.

| File | SHA-256 | Read |
| --- | --- | --- |
| `docs/plans/v0.5.19-freeze-review/prompt.md` | `3def770e4b9a471633182def9ecf458a2975e78414180c0c9a4c93a5da397cbe` | whole |
| `docs/plans/v0.5.19-charter.md` | `360f835287d6283532827a2680e2cfe609db0e9b4907e64cc93eda60e42123f1` | whole |
| `CLAUDE.md` | `12e46f913cdc2014f570f2bec00131d01a0973b48e0ad75bc426bba0c9619f5e` | whole |
| `ROADMAP.md` | `3a9ec24b0837213b99ba0f777fec8b75744e790496475363c91d027f9d92eeb9` | lines 6–137 |
| `docs/plans/v0.5.17-gates-spec.md` | `1465479a8188a9f260ed05fd9941de32eea0c7adb07761c53dd62618dfddbf91` | whole |
| `docs/plans/v0.5.17-pool-rule.md` | `68347cfea741c2ba342c3bb2c38ad1c5c05028d6d97428b62ed3feb8fe9b2f39` | whole |
| `docs/plans/v0.5.18-f1-correction-5.md` | `b15f25603c9fbb99b553d0fcfd75605b2ece7db401d8d7a3561c977a8969ab0d` | whole |
| `docs/validation/v0.5.18/tools/f1c5.py` | `0d465988175f546258876c3a8921685cbd9453b5bff03a42d69a6fd6edb8469c` | whole |
| `docs/validation/v0.5.13/manifests/s3-manifest-r.json` | `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391` | lines 1–182 only |
| `docs/validation/v0.5.13/tools/s3_panel.py` | `baa34a50eda2764fa564e297964b590ff6a0a8f47ede6799e30ed7c32cf5b7b6` | lines 1–116, 154–178, 180–469; outline of the rest |
| `docs/validation/v0.5.13/tools/s3_screen.py` | `8b6802d7f72cd473c1700e18789eb57bd95645c39b186e89571545b5404b22dd` | lines 117–125, 195–199, 770–801; imports |
| `docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py` | `bc316e1dea03fc5e265822ef1b6985c1913bcefc90704b415c73c8c535354119` | function outline only |
| `src/refute/packs/tess/screen_d5.py` | `2448b8d30a0a6f4e3aa797150230fda9a9d062c7dff7e5b443e9c99c3c69cda1` | lines 380–866; outline of the rest |
| `tests/test_v0519_f1c5_port.py` | `622b01d6153681d570eb78b0ffb3fc56dba45159eb00b614e782577bb8ae73e4` | whole |
| `src/refute/packs/tess/detrend.py` | `5dc4cf517534f25a1f9bf582f2b4800c793f9039bb097758110f52eeff710d07` | lines 26–50, 112–124 |
| `src/refute/packs/tess/params.py` | `939df1b99d06b604817a2c52bec7ccb445ff93ceeec975ca7baf96af7b702264` | hashed, body not read |
| `src/refute/packs/tess/types.py` | `13a658fca1f87129061ecaf2bd873bc5b15d47d6cc7f0ae6cb7ede8f412adbde` | hashed, body not read |
| `src/refute/packs/tess/synthetic.py` | `c1650238af82c395caba57d0c61c26c018da60c0accdb7e3e2143c57bc1f725f` | hashed, body not read |
| `docs/validation/v0.5.19/tools/harness19.py` | `d92471b587f4ac75e0aa24c860e48a996dfdfb597a646633fc559c438b92caf7` | whole |
| `tests/test_v0519_harness.py` | `9131b968a5da9bb6f12168d40960ddf970e5736cd5efd8f2aa2f8cddd31655ed` | whole |
| `docs/validation/v0.5.16/d1/d1-record.md` | `0dd2f19b7993b3305da7f792e6d8e604d41ec3946cb96f137feda75b9daf2cca` | whole |
| `docs/validation/v0.5.17/d1/d1-record.md` | `5a9eb0e196bb5d5879e663b8880a43c448d6496983e1a99398e529e5ebc9e6fe` | whole |
| `docs/plans/v0.5.16-charter.md` | `c2a3341f38ac1fb2dec20fd08984b1cb85d39a89568317502bae602f6ee0aad3` | whole |
| `docs/validation/v0.5.17/tools/sim17.py` | `3cedb28f2605f1ac93db50ff7b0d6bb34b08b60569c0cb3a6bc859602695b220` | lines 1–100, 405–519; outline of the rest |
| `docs/validation/v0.5.16/tools/d2_sim.py` | `3ce9fabe59c5f255731d37aeb1d3d06a3883abdd48f2c29f6e0384b9080c2ada` | whole |

**How the review was done.** Static only: no test run, no import of the repository's modules, nothing fetched, nothing written to the checkout. Two read-only `git diff` calls (the one the prompt names, and `77ab38a7` against the checkout) confirmed the scope of the port. Small arithmetic (Wilson bounds, Gaussian tail counts, a normalized text diff of oracle and port) ran outside the checkout. The parts of files marked "not read" or "outline" above were not reviewed; my conclusions on `detrend.py`, `params.py`, `types.py`, `synthetic.py`, `s3_screen.py` and the probe module rest on their hashes and on the lines listed.
