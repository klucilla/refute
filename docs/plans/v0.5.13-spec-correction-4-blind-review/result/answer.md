## 1. Verdict

- **Correction 4: `NOT_APPROVABLE`** as written.
- **Amendment 10 rev2: `NOT_APPROVABLE`** as written.

Both become approvable as text with the replacements in section 2. That does not make the path likely to succeed: my read-only recomputation indicates the calibration will end at its own exit ("no grid value meets every gate") in the quiet class.

**The recomputation (exploratory, post hoc, a proxy, not F1).** From `records/bm-diagnostic-v2.json` and `records/s3-manifest-r.json`, for the 998 quiet and 979 active evaluable null slots:
- Within-parity scatter: `Q_white = (K−1)·chi2_window − z_white_det²`, an exact identity for the diagnostic's pooled chi-square.
- K is approximated by the good-epoch counts.
- F1's denominator is recovered as `|delta_det| / recorded_oe_box`.
- Red control modelled as `|z_F1 ± 5·sigma_ref/sigma_F1|`. With no inflation this reproduces 971 quiet and 976 active, against 972 and 976 recorded.

Rule 3 scored with V_k taken proportional to F1's own variance:

| ν₀ | Quiet null (≤ 3) | Quiet red (≥ 937) | Active null (≤ 3) | Active red (≥ 937) |
| --- | --- | --- | --- | --- |
| 2 | 6 | 849 | 12 | 960 |
| 4 | 8 | 873 | 12 | 963 |
| 8 | 8 | 894 | 14 | 963 |
| 16 | 10 | 918 | 18 | 966 |
| 32 | 18 | 937 | 30 | 971 |
| 64 | 28 | 952 | 36 | 974 |
| none | 51 | 971 | 79 | 976 |

- **No grid value meets both quiet gates.** This holds in every variant I tried: K proxy +0, +1, +2, +4; V_k white-only; V_k with the manifest's reference σ_r².
- **Why.** φ is not centred on 1 on real curves: its median is about 1.2 to 1.7 (quiet), because V_k lacks the very per-epoch term being diagnosed. Rule 3 therefore inflates most slots, not only the bad ones. The quiet red gate has only 35 slots of slack (972 against 937).
- **Low ν.** 307 of 1,000 quiet slots have ν ≤ 4 by the proxy (recomputed, matches the text). Five of the 51 quiet fails and 10 of the 79 active fails have even an unshrunk φ below the inflation they need.
- **An oracle bound.** Inflating only the null-failing slots, exactly to 3, would keep red at 969 and 974. So the gates are not jointly impossible in principle, but they need a far more specific indicator than a few-epoch scatter.
- **An honest noise level alone costs the quiet red gate.** Rescaling each quiet star's variance to its typical in-window scatter gives red between about 897 and 950, against 937. The red control is sized on reference noise that does not contain the detrend's interpolation term; it passes today partly because F1's denominator is too small.

## 2. Blocking items

**Correction 4**

1. **`correction-4.md`, lines 259–268 and 283–284 (section 4.3, items 1 and 2).**
   - **Problem.** "S2's development seeds' synthetic inputs" is defined nowhere in the package (not verified), while the same item says it "re-scores S2's cases" and the gates are S2's 3,000 and 300. If S2's recorded cases are meant, the cost does not fit: S2's run alone measured 6,226.391 CPU-s, above the 6,000 CPU-s proposed for the whole calibration (amendment 10 rev2, line 171). Nothing lets the cheap, decisive part stop the work first.
   - **Replacement for lines 259–268:**
     > 1. **An exploratory, post hoc rerun on exposed data only**, approved separately by the maintainer in #218 (Process diet 2, item 4), by an oracle outside `src/`, in two stages. Each case is scored once: the oracle stores correction 3's `oe_box`, ν and Q, and the grid values are applied to those stored numbers by arithmetic.
     >    - **Stage A, the panel.** The 40 stars of manifest R: its frozen null, red, white and alternating inputs, rebuilt and checked by SHA-256. If no grid value meets the panel's gates of item 2, the calibration ends there (item 3) and stage B does not run.
     >    - **Stage B, S2.** Every recorded red-control case of the ten cells of manifest S2 (`docs/validation/v0.5.13/manifests/s3-manifest-s2.json`, SHA-256 `3b2c065ee869cbd509125dce7f7ab01ade259e3073f877a91b485e3424787ebd`), 3,000 cases, rebuilt and checked against that manifest's input hashes. No other synthetic input is used. S2's null cases are not re-scored: `φ̂ ≥ 1` never raises a case's OE_box, so no cell's null count can exceed its recorded 7 to 13.
     >
     >    Both stages are part of the same rerun approval. **The grid is frozen in the calibration's own plan before it runs:** ν₀ ∈ {2, 4, 8, 16, 32, 64}.
   - **Replacement for lines 283–284:**
     > - **S2's gate, per cell.** Red at least 281 of 300, with zero `not_assessed` among the red-control cases, on the recorded cases of stage B. S2's null gate and its zero-`not_assessed` rule for null cases are checked by S3, on fresh seeds.
   - If the maintainer prefers the full S2 re-score, line 171 of the amendment must carry 988.719 × 3 + 6,226.391 × 1.25 = 10,749.2 CPU-s. That does not fit amendment 9's caps before adoption (53,575.3 against 50,400, my arithmetic).

2. **`correction-4.md`, lines 285–288 (section 4.3, items 3 and 4).**
   - **Problem.** The calibration's scores exist before adoption and before S3 and R2, but nothing binds them as a known result. The exit does not say what is recorded.
   - **Replacement:**
     > 3. **If no grid value meets every gate,** correction 4 is not viable. The work stops, and the maintainer decides (section 9). The score table is committed as an exploratory, post hoc record, and no other grid, rule or subset is tried without a new dated correction and its blind review.
     > 4. **The freeze.** The calibration's full score table (every grid value, per class and per cell: null fails, red fails, `not_assessed`) is committed first. The chosen ν₀ is then written into this correction's frozen record and the tests, committed and pushed with an order proof, before any position from 121 on is read. The table is listed among the known results in the adoption comment and in the pre-registrations of S3 and R2, with every earlier attempt of section 1.

3. **`correction-4.md`, lines 360–363 (section 6, last bullet), with lines 233–236.**
   - **Problem.** "The versioned panel tool's only functional change is that it persists F1's three new metrics" contradicts amendment 10 rev2, lines 116–119 and 136–140. Those require a new launcher name, a pre-launch CPU check, a walk from position 121 and the exclusion of manifest R's TICs. The charter's step 3 also requires a new measurement ID and a collision check against the prior panel. This is the second open point, and it is real.
   - **Replacement for lines 360–363:**
     > - **Nothing in the panel's rules, sizing, arms, depth ceiling or decision changes.** The follow-up uses new, versioned tools and units (amendment 10, revision 2). The versioned panel tool differs from `s3_panel.py` only in these points, each listed in its review: (1) it persists F1's three new metrics in its batch records; (2) it names the launcher in force and its own new measurement ID; (3) it reads manifest R2 and refuses any TIC of manifest R; (4) it runs the geometry and input-identity collision check against the first panel before any F1 call; (5) it makes the pre-launch CPU check of amendment 10, revision 2, section 1.5.

4. **Soundness: `correction-4.md`, lines 195–224 and 343–346.**
   - **Problem.** `V_k = s2/W_k + σ_r²` omits the per-epoch term whose presence is the diagnosis, so φ sits above 1 on most real slots and the rule taxes the red control broadly. By the proxy above, no grid value meets the quiet gates.
   - I have no replacement text that makes rule 3 pass. Items 1 and 2 make the attempt cheap and its stop explicit: stage A is about one panel-sized pass.
   - **Replacement for lines 345–346**, so that the text does not leave the outcome as simply unknown:
     > - **No value of ν₀ is shown here to pass both gates, and the blind review's read-only proxy indicates that none does in the quiet class** (null 6 to 28 against 3 and red 849 to 952 against 937 across the grid; exploratory, post hoc, from `bm-diagnostic-v2.json` and manifest R, with K approximated by the good-epoch counts). Stage A of section 4.3 measures it with the real rule before anything else runs.

**Amendment 10 rev2**

5. **`amendment-10-rev2.md`, lines 1, 85–90, 92–99 and 103–105.**
   - **Problem.** The amendment sets 57,600 CPU-s and 10 GB, and its own section 2 shows that neither fits. An amendment cannot be adopted with ceilings it proves insufficient.
   - **Replacement (option (a)):** in the title and in lines 92–99, read "64,800 CPU-s (18 CPU-h)" for "57,600 CPU-s (16 CPU-h)", with "the added 4 CPU-h are headroom". In lines 85–90, read "11,000,000,000 bytes (11 GB)" for "10,000,000,000". Replace both sentences "Section 2 shows that … does not fit the whole path's high end" with:
     > Section 2 shows that this ceiling fits the whole path's high end, with 1,480.7 CPU-s and 938,220,120 bytes left.

     In lines 103–105, read "to 64,800 CPU-s and 11,000,000,000 bytes" and delete "(or to the values the maintainer adopts)".

6. **`amendment-10-rev2.md`, lines 136–140 (the launch check's enforcement).**
   - **Problem.** This is the first open point, and it is real as far as the package shows. Section 2 itself says the ledger's `charged` was read "while Codex's BO3 round 3 ran", so the ledger does not hold work in flight. The launcher's code is not in the package, so what its `before` event records is not verified. `s3_panel.py` already requires its own `before` entry to be the journal's last, open entry (`run_launch_problems`), so the tool can bind the check to its own launch.
   - **Replacement:**
     > - **Its enforcement** (Codex BO4 round 1, item 2). The meter checks only a unit's own reservation against the ceiling, so the versioned panel tool adds a pre-launch check of its own, before any F1 call. It uses the charged CPU that the meter recorded for this very launch: the value in the `before` entry of the tool's own launch, which must be the journal's last, open entry, with no other unit open. It refuses unless `charged + 4,000 + 9,000 ≤` the ceiling that the same entry records for the launcher in force. If that entry holds no charged value, the tool refuses. It never falls back to `caps-ledger.json` or to an estimate. If `launch_v10.py` must record that value, that is a second declared change of the launcher, reviewed with it. The check is part of the tool reviewed before its use.

     Lines 103–105 must then read "changes only the two ceilings and, if needed, the charged value recorded in each `before` event".

## 3. Non-blocking items

1. **`correction-4.md`, lines 269–271.** "The largest value that meets every gate" sits on the edge of the null gate by construction. A value that gives exactly 3 of 1,000 on the tuning stars should be expected to exceed 3 on fresh stars. Consider requiring a margin on exposed data, for example null at most 1 and red at least 950; the numbers are the maintainer's choice.
2. **`correction-4.md`, lines 165–169.** LEO-Vetter is a weaker precedent than stated. Its odd-even threshold is fixed at 3 and is listed as not optimized in its Table 1; only other tests are tuned on injections and scrambled curves (https://arxiv.org/html/2509.10619v1, sections II.1, IV.4, V.4, V.6, read 2026-11-29). Say so.
3. **`correction-4.md`, lines 415–420 (tests 3 and 4).** "n" and "its binomial spread" are undefined, so the tests are not yet checkable. Fix n, the seed range and the ν values for test 3. Replace test 4's criterion with the exact per-case property "rule 3's OE_box ≤ correction 3's, with equality when φ̂ = 1", and report the φ̂ distribution.
4. **`correction-4.md`, lines 403–412 (test 1).** It catches omission, coverage-only epochs, centring on `m_in` and reporting without applying. Add mutations for V_k without σ_r², for ν = K − 1 (one pooled centre), and for inflating one parity only.
5. **`correction-4.md`, lines 274–282.** The calibration-only exception is sound and checkable. State that the active gate then reads "at least 937 of the 979 scored rows".
6. **`correction-4.md`, lines 19–32.** The calibration runs before amendment 10 is adopted, so its use of the 40 stars rests on Process diet 2, item 4, not on the amendment's section 1.2. Say so.
7. **`correction-4.md`, lines 449–453 (D3).** 0.95⁴⁰ = 0.1285 is right. With the uncertainty of a rate seen as 2 of 40, the chance of no affected star in 40 is about 0.17 (my beta-binomial, Jeffreys prior).
8. **`amendment-10-rev2.md`, lines 199–205.** "About 1,500 of routine units and Codex rounds" is less than the table's 1,750 + 510. With the table's values the charge at launch is 48,091.9, still under 51,800. Use one figure.
9. **`amendment-10-rev2.md`, lines 298–299, and `diagnostic-report-bo2.md`, lines 135–141.** 0.954 is reproduced exactly at the fixed rate. With the rate's uncertainty the chance of 20 active stars in 167 is about 0.87 to 0.88 (my beta-binomial).
10. **`amendment-10-rev2.md`, section 1.1.** Add that every position walked for R2 becomes exposed, that no third walk exists (the pool ends at 287), and name R2's measurement ID.
11. **`amendment-10-rev2.md`, line 171.** State the calibration cap's basis: stage A 988.719 × 3 = 2,966.2; stage B 3,000 cases at 6,226.391 / 36,000 s each, × 3 = 1,556.6; total 4,522.8 within 6,000 (my arithmetic).
12. **The ceilings' history.** CPU has gone 8, 12, 14 and now 18 CPU-h; downloads 3, 6, 8, 9 and now 11 GB. Each raise is recorded, but "the caps are limits, never targets" is wearing thin. The phase report should show the sequence.

## 4. Choices for the maintainer

**A. The rule against its alternatives**

| Option | What it changes | Risk under the frozen gates and the 2026-12-17 seal |
| --- | --- | --- |
| Rule 3 as written | F1's variance, by a few-epoch scatter | The proxy says it fails the quiet gates at every grid value. Cheap to confirm (stage A). |
| D1, phantom windows | The detrend masks extra windows, and F1 estimates the per-epoch term from them with many degrees of freedom | Better grounded: it measures the term where it arises. But it changes AM2 after results (a new amendment and blind review), and at periods near 1 day three 5-hour phantom masks leave almost no data to fit. An honest term also lowers quiet red to about 897 to 950. It does not fit the deadline. |
| Empirical threshold (LEO-Vetter, Kepler bootstrap, Robovetter) | The threshold, tuned on real curves | A single threshold is a uniform factor, already shown not to work: c ≥ 5.5202 against c < 1.2033 (recomputed: fourth-largest quiet null 16.5606). A threshold by covariate, tuned on 40 stars, is overfitting. |
| Modelling the interpolation error | A slot-specific variance from the smoother's weights under each masked window | The most principled of the four, and it targets gaps, edges and masks directly. For a centred window and white noise alone I estimate roughly 30 % extra variance (a rough calculation, not a result). It couples F1 to the detrender, needs design and validation, and meets the same quiet red squeeze. It does not fit the deadline. |

**Recommendation.** Run only stage A of the calibration, as an approved exploratory rerun, to replace my proxy with a recorded result. If it ends at the exit, as I expect, do not start S3, the screening or R2. Carry the interpolation-error model (with D1 as its empirical check) and a review of the red control's sizing into a newly chartered phase.

**B. D1, D2, D3**

- **D1.** No for this correction (see above); yes as the lead for the next phase.
- **D2, flares.** No. It would help only the active class (11.9 % against 4.8 %), 4.8 % still fails without a flare, and AM2 declared that keeping flares is the stricter case.
- **D3, non-evaluable slots.**
  - **(a)** keeps the frozen rule, but caps R2's chance of passing at about 13 to 17 %, whatever F1 does.
  - **(b)** meets "zero `not_assessed`" by choosing stars after that gate failed. That comes close to tuning a result to pass a gate, changes the population, and needs revision 3 and another blind review.
  - **Recommendation:** (a) if R2 ever runs, and treat that cap as a further reason not to run R2 in this phase.

**C. The ceiling option**

- **(a) 64,800 CPU-s and 11 GB.** The only option the projection supports. I reproduced every sum: 23,412.2; 63,319.3; 48,351.1; 10,061,779,880. The margin is 1,480.7 CPU-s (2.3 %), with no allowance for a repeated Codex round or freeze.
- **(b) Reduced scope.** No set of cuts is proposed, so there is nothing to approve.
- **(c) No start.** Honest and free.
- **Recommendation:** decide after stage A, which fits amendment 9's caps today (45,014 against 50,400 by my arithmetic). If a ν₀ qualifies, adopt (a) with the replacements above; otherwise (c).

## 5. Likelihood

- **As written: well under 1 %.** Roughly, each factor being a judgement:
  - a grid value qualifies in the calibration: 5 to 10 %;
  - S3 passes: about 0.8 (AW2's 10 to 20 % chance failure, plus the thin 283 against 281);
  - 20 active stars are found: 0.87 to 0.95;
  - no non-evaluable slot in 40 stars: 0.13 to 0.17;
  - fresh stars meet null ≤ 3 and red ≥ 937 after an edge-of-gate choice: at most 0.3.
- **With my recommended changes: still about 1 to 2 % at best,** and only if D3 (b) were also adopted. The replacements make the documents consistent and the stop cheap; they do not make rule 3 work.
- **Feasibility.** The time box ends 2026-12-18T00:13:24Z, with step 3 due by 2026-12-11. From today the path has at least eight maintainer stops (calibration approval, adoption, S3 manifest, screening manifest, manifest R2, the panel, step 4's `src/` diff, the report), and step 4 may not begin before #224 passes. It fits only if nothing slips, and correction 3 alone needed four revisions.
- **The honest alternative.** Record #224 as unmet, close Part A with declared limits under the 2026-11-21 amendment, option (c), with the failed targets listed and the limits label carried, and keep the budget for an orderly close.

## 6. What I checked and did not check

**Checked (read-only; `python3 -I` on the package's files):**
- All of `correction-4.md`, `amendment-10-rev2.md`, the diagnostic report, the three decision comments, amendments 6 rev3 and 9, the charter's step 3, exit criteria, caps and stops, `screen_d5.py`'s F1, `detrend.py`, and the relevant parts of `bm_diag_v2.py` and `s3_panel.py`.
- Recomputed from the records: 51 and 79 null fails; the 23 non-evaluable slots (TIC 67512645 slots 39 and 45; TIC 100267480, 21 slots and its stress case); the epoch counts 799, 558, 402, 281; 652 and 307 slots with ν ≤ 4; 16.5606 and 5.5202; the six Student-t quantiles and the Φ values of section 5.
- `pools-r3.json`: the DEV-T order reproduces from the SHA-256 key, with 287 eligible, 167 free from position 121, and no panel TIC among them.
- Every sum of the amendment's projection, and the 0.954 yield.
- LEO-Vetter (https://arxiv.org/html/2509.10619v1, read 2026-11-29): the pink-noise formula, OE_box failing above 3, the data-gap test, the scrambling and the minimized function.

**Not checked (not verified):**
- Rule 3 itself was not run. My table is a proxy: K from good-epoch counts, V_k taken proportional to F1's variance, no inverse-V_k centring.
- The red-control per-slot scores (the batch records are not in the package), so Codex's 3.60995 and c < 1.2033 are not verified.
- What "S2's development seeds" are; the launcher's code and what its `before` event records; `caps-ledger.json` (27,665.854 CPU-s and 7,571,379,696 bytes).
- The Codex rounds, commits and comment IDs cited.
- The other web sources of section 3 (Twicken et al., KSCI-19086-004, the MAST notebook, the sector 11 release notes) and the literature review's leads beyond LEO-Vetter. For Wotan (https://arxiv.org/abs/1906.00966, read 2026-11-29) I read only the abstract and draw no finding from it.
- `correction-3-r4.md`, the earlier specifications, `s3_synth2.py`, the approved step 3 plan and amendment 10 rev1 were not read in full.
