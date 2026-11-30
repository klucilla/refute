> **English translation** of `charter-review-answer.md` (Brazilian Portuguese, stored unchanged in
> this folder; SHA-256 `4163577f802b84d17f1dbc128bb734fb2c81700073952008b2efdaa14d102844`).
> Translated by the agent on 2026-11-30 under block BY (#218). The original is the record; where
> the two differ, the original prevails. Quoted English passages in the original are kept as
> written.

# Independent review of the v0.5.14 charter (draft, commit 451e93a9)

Every number I computed below is **exploratory, post hoc, a proxy** (not E1, not F1, not a
verdict). I worked read-only, with `python3 -I` on committed files; no light curve was opened,
nothing was downloaded and I did not use the web.

## 1. Verdict

**`APPROVABLE_WITH_CHANGES`**

The text is consistent with CLAUDE.md and section 9's arithmetic closes. But E1 as written spends a
third of the phase's CPU on a part (S2) whose result is fixed by construction, and my proxy points
clearly to branch B. I recommend approving only with the two blocking changes below and,
preferably, with the reduced scope of simplification S1.

## 2. E1's forecast (proxy)

**Expected result: branch B.** No variant I tested meets both gates of the quiet class, and the
active class fails the null gate in all of them.

| Variant of the τ̂² stand-in | quiet null (≤ 3) | quiet red (≥ 937) | active null (≤ 3) | active red (≥ 937) |
| --- | --- | --- | --- | --- |
| F1 as recorded (check) | 51 | 972 | 79 | 976 |
| **C: 3 other slots of the same star (best proxy; median and 5–95 % of 400 draws)** | **21 (16–25)** | **780 (763–797)** | **29 (24–35)** | **937 (929–946)** |
| A: the real window itself (ν = K−2) | 5 | 812 | 21 | 953 |
| B: the star's mean τ² (all slots) | 7 | 676 | 7 | 901 |
| B′: the star's median τ² ("typical") | 22 | 897 | 35 | 976 |
| The sizing's reference σ | 29 | 950 | 15 | 973 |

Denominators 998 (quiet) and 979 (active). In variant C, the fraction of the 400 draws that meets
both gates is 0 in both classes; the best quiet draw gave null 12 and red 812.

**How it was built**
- **Sources:** rows of `bm-diagnostic-v2.json` (1,977 null slots), rows of `c4a-stage-a.json`
  (`oe3`, `nu`, `Q`, `phi` of the null and red arms) and manifest R's `reference`.
- **F1's variance per slot:** `vF = (delta_det / recorded_oe_box)²`. White part:
  `a = chi2_point × sigma_white²`. `b = 1/N_eff,odd + 1/N_eff,even`.
- **Per-epoch excess in the real window:** `τ̂² = (φ·vF − a)/b`, signed.
- **E1's score:** `V_E1 = a + max(0, τ̂²)·b` and `OE_E1 = oe3 × sqrt(vF / V_E1)`, on the null and
  red arms.
- **Variant C:** as the records have no phantom windows, I used the real windows of 3 other slots of
  the same star (weighted by ν) in place of the 3 phantom phases.

**Checks**
- The join reproduces the panel exactly (51/972 and 79/976) and stage A's table at ν₀ = 2 and 64
  (6/848, 24/949, 9/957, 35/973).
- The "median" and "reference" variants reproduce the two ends of the earlier blind review (897 and
  950).

**Why quiet red falls so much**
- E1's estimator is a sum of squares, and AM2 keeps every cadence, flares included.
- In several quiet stars the excess is concentrated in a few epochs. TIC 80029842: the 5 largest
  slots of 50 carry 98 % of the excess; TIC 134315574: 95 %.
- When a phantom window catches one of these events, the slot's variance explodes and the red
  control stops rejecting. With the star's mean τ², those two stars get 3 and 2 red rejections of
  50.
- Even without events (the median variant), red stays at 897: the red depth is 5 reference σ, and
  the typical honest noise is larger than the reference.

**Assumptions, and what the records do not allow**
- Equal weights across epochs (an approximation).
- Real windows of other periods play the role of the phantoms. Real phantoms accept epochs with ≥ 3
  points (closer to gaps), which tends to worsen red.
- E1's `not_assessed` count cannot be predicted, nor the real τ̂² slot by slot.
- The proxy's uncertainty is of the order of tens of cases; the distance to the gate is about 125 to
  260 for quiet red and 2 to 22 for quiet null.

**E1's S2 part: predictable without running.** The tally uses the generating variance, the same
one that sized S2's red control (`s3_synth2.py`, lines 346–361:
`red = 5·sqrt(1/W_odd + 1/W_even + var_red)`). With a Gaussian generator:
- null ~ Binomial(3,000; 0.0027), mean 8.1, P(≤ 19) = 0.9997 per cell;
- red ~ Binomial(300; 0.97725), mean 293.2, P(≥ 281) = 0.99998 per cell;
- the ten cells pass with probability about 0.997.

## 3. Blocking items

**B1. `docs/plans/v0.5.14-charter.md`, lines 252–273 (§5.2.2) and line 481 (§9): E1's S2 part
does not inform the decision and is the largest cost.**
- **Problem:** 22,830.1 CPU-s (33 % of 68,306.4) for a tally fixed by construction. A tool failure
  there becomes `INCONCLUSIVE` and one more stop.
- **Text to insert after line 273:**

> **E1 runs in two stages, in this order.** Stage 1 is the panel part; its table is committed first. Stage 2, the S2 part, runs only if stage 1 meets the exposed-panel counts on the fixed subset with zero additional `not_assessed`; otherwise it is recorded as `not run: stage 1 missed its counts`, and the valid stage 1 table goes to Branch B. Stage 2's tally uses S2's generating variance, the variance that sized S2's red control (`s3_synth2.control_depths`). Under S2's Gaussian generator its expected counts are therefore fixed in advance: about 8.1 null fails of 3,000 and 293.2 red fails of 300 per cell. Stage 2 checks the rebuild and the oracle; it is never evidence for or against the phantom estimator.

- **In §7 (b), after "E1 may launch only after Step 0 and verification of the pushed E1
  protocol.", insert:** "E1's stage 2 may launch only after a committed stage 1 table that meets
  its counts."
- **Line 525, replace the "Branch B" item with:**

> - **Branch B** uses step 0, E1's stage 1, the evidence record and its reviews, the seal, the gate and the report: about 15,400 CPU-s at the high end (600 + 3,954.9 + 20 + 5,400 + 1,200 + 3,428.7 + 4 × 210.422).

**B2. Lines 57–124 (§3): the known results are incomplete from this review on.**
- **Problem:** Process diet 2, item 1 requires declaring what was known. The forecast above becomes
  known before the approval.
- **Text to insert as item 8:**

> 8. **The independent review of this charter** (2026-11-30; a language-model review, exploratory, post hoc, a proxy, not E1). From `bm-diagnostic-v2.json`, `c4a-stage-a.json` and manifest R, with the real windows of three other slots of the same star standing in for a slot's phantom windows (equal epoch weights assumed, 400 draws): quiet null about 21 (16 to 25) and red about 780 (763 to 797); active null about 29 (24 to 35) and red about 937 (929 to 946), on 998 and 979 rows. No variant met both quiet gates (own window: 5 and 812; the star's pooled value: 7 and 676; the star's median: 22 and 897). It expects Branch B. It also notes that an exactly calibrated test misses the null gate by chance: P(at most 3 of 1,000 at 2Φ(−3)) = 0.714 per class.

The review must be stored unedited in `v0.5.14-charter-prep/`, as the Codex rounds were.

## 4. Simplifications

None removes pre-registration order, a lock, hidden data, rerun approval, a deterministic verdict
or the evidence of a PASS.

**S1. Approve today only step 0, E1 and branch B (the one with the largest effect).**
- **Where:** in the approval comment itself, without rewriting the charter.
- **Line to add:** "Approved for step 0, E1 and Branch B only. Branch A (section 5.3) needs my new
  approval in #218 after E1's committed table."
- **Effect:** it adds a stop only in the unlikely branch and removes from the likely path the
  covariance model, correction 5, E2, the blind review and the checkpoint chain. Branch B can close
  on day 3.
- **Complement for day 1 (lines 326–328), replace the item with:**

> - **The raw covariance model.** If it is not frozen and pushed before E1, Branch A is closed in this phase: a valid E1 table that meets its counts returns to the maintainer, and correction 5 needs a later charter.

- **Caveat:** this trades day-1 work for a new charter in the unlikely case. The protection "E1
  does not choose the model" stays intact.

**S2. E1 in two stages (B1).** It saves up to 22,830 CPU-s in branch B.

**S3. E2, stage B′: an identity check by sample.**
- **Where:** lines 319–321.
- **Problem:** the no-detrend path is "correction 3 bit for bit"; re-scoring the 33,000 cases only
  reproduces S2's recorded result.
- **Replace "Stage B′ applies the frozen S2 counts using correction 5's unchanged no-detrend path."
  with:**

> Stage B′ checks that correction 5's no-detrend path is correction 3 bit for bit: it re-scores the first 30 null and the first 30 red-control seeds of each of S2's ten cells (600 cases) and requires every state and `oe_box` to equal S2's archived score records exactly. Any difference stops Branch A. S2's counts are not tallied again; S3 measures them on new seeds.

- **Saving:** about 7,000 of the 7,134.4 CPU-s (line 483).

**S4. Branch B with a single final stop.**
- **Where:** after line 385 (§5.4).
- **Text to insert:**

> In Branch B no `src/` file changes, so the seal runs right after E1's record. The evidence record, the seal, the gate review and the report are presented in **one** #218 comment, each with its own explicit approval (the disposition, the report, the close). The independent review (a2) runs only if the evidence record proposes an infeasibility record under option (b).

- **Effect:** from two stops (the disposition, then the report) to one; the review (a2), of about
  300,000 tokens, runs only if option (b) is proposed.

**S5. Branch B's gate: one new Codex session.**
- **Where:** lines 603–604 (§13).
- **Replace "this phase may change a rule in `src/`, so the single-Codex gate of Process diet 2,
  item 6 does not apply." with:**

> in Branch A the phase changes a rule in `src/`, so the single-Codex gate of Process diet 2, item 6 does not apply. In Branch B with no infeasibility record (no `src/` change, lock, verdict or acceptance), one fresh read-only Codex session is the gate, as item 6 allows; an infeasibility record keeps both reviews.

- **Effect:** one Fable review fewer on the likely path.

**S6. Open choices resolved in the same approval comment (§17).**
- **Name:** whichever you choose.
- **M:** adopt (≤ 1 and ≥ 950). A branch A at the edge almost certainly fails later, and costs five
  days.
- **(e):** adopt; it removes stop 4.
- **(a2):** adopt, conditioned as in S4.

## 5. Minor items

1. **§14, the risk table: the risk of the null gate by chance is missing.** An exactly calibrated
   test has a mean of 2.7 fails in 1,000 and passes "≤ 3" with probability 0.714 per class (0.51
   for both). "An honest level" is not enough; a conservative margin is needed, which quiet red
   does not have. Suggested line: "| 8 | An exactly calibrated F1 misses the null gate by chance:
   P(≤ 3 of 1,000) = 0.714 per class, 0.51 for both. | Declared now; no limits change. |"
2. **§14: the risk of not finding 20 active stars in 167 positions is missing** (0.87 to 0.95 in
   the earlier blind review).
3. **§5.2.2, line 279: also record, per slot and phase, the largest single-epoch share of `Q_Δ`.**
   Without it branch B cannot separate "typical interpolation error" from "events" (flares), which
   is what the proxy points to. Text: "and, per slot and phase, the largest single-epoch share of
   `Q_Δ`".
4. **§6, line 391: S3's seed becomes known at the approval, before correction 5 exists.** Cleaner:
   "the base seed is the SHA-256 of the ID of the commit that freezes correction 5 and its tests".
5. **§2: it does not cite the advance rule's clause "after three correction rounds without
   success"** (ROADMAP.md, lines 25–27). Say where this phase sits in that count.
6. **§5.2.2, line 269: make explicit** that a `not_assessed` created by E1 itself (a phantom phase
   without `_noise_f1`, ν < 4) sends the table to branch B.
7. **Section 9's arithmetic: no error.** I recomputed from `projection-r3.json`: CPU 68,306.4 and
   × 1.1 = 75,137.0 (slack 7,663.0); routine 3,428.7; downloads 3,538,065,006 and × 1.1 =
   3,891,871,507; disk 2,938,405,119 and × 1.1 = 3,232,245,631. The bases 988.719, 6,226.391,
   526.547 and 210.422 are in `cost-basis-r2.json`. 36,000 = 10 × 3,600 and 33,000 = 30,000 +
   3,000 check.
8. **Name:** ROADMAP.md (lines 76–79) still calls Part B v0.5.14; the approval needs to resolve that
   in the same commit that links the charter.

## 6. Probability and the most likely end state

- **#224 passing in this phase: well below 1 %** (my estimate: of the order of 0.01 % to 0.1 %).
  Factors, each a judgement: E1 opening branch A, 1 to 2 %; E2 and the blind review, about 0.3; S3,
  about 0.8; 20 active stars, about 0.9; no non-evaluable slot in 40 stars (D3), 0.13 to 0.17; null
  and red on new stars, at most 0.3 to 0.5.
- **A ceiling independent of F1:** even a perfect test would pass the panel part with at most about
  7 to 9 % (0.13 to 0.17 × 0.714²).
- **The most likely end state:** branch B on day 2, with E1 near quiet 21/780 and active 29/937.
  E1 alone does not establish infeasibility (the oracle bound, 969/974, shows that the gates are not
  impossible in principle). Then: #224 recorded as unmet, a new close with declared limits (option
  (c)), criterion 1 unmet and Part B still blocked.
- **The decision that really unblocks** lies outside this phase: a new charter that reviews the red
  control's sizing, D3 and the null gate, with a blind review and new data; or an infeasibility
  record. E1 is a good first step only as a cheap conversion of the proxy into a record (about
  1,000 to 4,000 CPU-s, one day), as stage A was.

## 7. What I checked and what I did not check

**Checked**
- The charter's SHA-256 (49af23ce…) and the whole charter.
- CLAUDE.md and ROADMAP.md ("How phases work", "Current phase").
- `screen_d5.py` (F1 and `_noise_f1`), `detrend.py`, `params.py` (DetrendParams) and the sizing and
  `run_case` of `s3_panel.py`.
- `s3_synth2.py` (`control_depths`, the generating variances) and `part-s-diagnosis.md`.
- `bm-diagnostic-v2.json`, `plan-v2.md`, `c4a-stage-a.json`, its plan and its note,
  `s3-result-r.json`, `s3-manifest-r.json`, `s3-result-s2.json` and `s3-manifest-s2.json`.
- The answer of correction 4's blind review.
- `projection-r3.json`, `cost-basis-r2.json` and Codex's round 3.

**Not checked**
- Real phantom windows (they require the light curves).
- The GitHub comments and the approvals cited.
- Codex's rounds 1 and 2 in full.
- The v0.5.13 report and its two gates, the v0.5.13 charter, correction 4 itself and
  `bo2-report.md`: I used only what the v0.5.14 charter cites from them.
- The external sources of section 16.
- `known-results-r2.md` and its hashes.
- The launcher `launch_v9.py`.

**Files**
- No file was created in the repository.
- The proxy's scripts stayed only in `/tmp/px/` in the review environment (`load.py`, `p1.py`,
  `p2.py`, `p3.py`), outside the checkout.
- Nothing was copied to the user's computer.

**Memory:** I used only the language preference (Brazilian Portuguese). There is nothing new worth
keeping.
