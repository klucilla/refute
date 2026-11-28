# Blind review: v0.5.13 charter, amendment 6 (DEV-T's screening cap, 40 to 120)

## 1. Verdict

`NOT_APPROVABLE`

The direction is sound and the numbers hold. The frozen order is a content-independent hash, no step 3 light curve has been read, and the feasibility argument is correct. Three gaps in the text block adoption as written; each is fixed by wording alone, with no change to the cap, the order, the thresholds or the decision rule.

## 2. Blocking items

**1. Incomplete statement of known results** — `amendment-6.md`, lines 71 and 75.

- **Problem.** Line 71 says "These results are known; no other result exists." Line 75 says the earlier reads are "the exposure evidence, not a step 3 measurement".
- `records/pools-r3.json` itself carries a v0.5.6 part B outcome for every eligible DEV-T star, in `product.evidence[].reveal_evidence`.
- Among the first 120 stars of the frozen order I count 89 `INCONCLUSIVE`, 16 `REFUTED`, 9 `WEAKENED` and 6 `SURVIVED` (first 40: 25, 9, 4, 2; next 80: 64, 7, 5, 4).
- That evidence text also names the tests part B ran on those same light curves, including `odd_even`, `sinusoid` and `systematics`. These are prior per-star results on proxies of activity and on an odd-even test.
- Process diet 2, item 1, requires an amendment to state which results were known. This is also the main channel by which a cap chosen after the counts could be steered, so it must be declared and bound.
- **Exact replacement text for line 75:**

> - **Earlier phases did read these products, and their per-star results exist.** The DEV-T stars are exposed because v0.5.6's part B read their light curves, and the DEV-H stars because v0.4's funnel did. Those reads are the exposure evidence, not a step 3 measurement. `pools-r3.json` quotes, for every eligible DEV-T star, its part B outcome: among the first 120 stars of the frozen order, 89 `INCONCLUSIVE`, 16 `REFUTED`, 9 `WEAKENED` and 6 `SURVIVED` (first 40: 25, 9, 4, 2; next 80: 64, 7, 5, 4). The part B records also hold each star's results of the tests they enumerate, among them `odd_even`, `sinusoid` and `systematics`, and v0.4's stage 1 holds a `verdict.json` for each DEV-H star. These results were available when this amendment was written. Neither the value 120, nor the order, nor any star's eligibility uses them: the order is the SHA-256 key alone, eligibility depends only on whether a completed run read the product and on the protection rules, and the value 120 is the maintainer's choice (AP4) made from the eligibility counts of section 2. No step 3 selection, classification or exclusion may use a part B or stage 1 outcome or test result.

- **And line 71 is replaced with:**

> These results are known. No other step 3 result exists.

**2. The cap and stopping rule are not fully deterministic** — `amendment-6.md`, lines 35 to 37.

- **Problem.** "Screen at most … 120 DEV-T stars … its walk stops as soon as both classes have 20 stars" leaves four things open that deterministic code must decide:
  - **(a) Which list.** The screening manifest is not pushed and will be rebuilt (line 97, AP5). The list whose first 120 entries count is therefore not bound, and eligibility can still change after the cap is known.
  - **(b) What consumes a position.** It is not stated whether a star that is skipped, fails its pre-read check, fails to download or is unusable counts toward 120 or is replaced by entry 121.
  - **(c) How the 20 are counted.** It is not stated that DEV-H is walked first and whole, and that the 20 per class count DEV-H and DEV-T together.
  - **(d) Read timing.** Reads run two at a time and in parts (lines 115 and 128), so a star beyond the stopping position can be read. The panel must be defined by position, not by which reads happened to finish.
- **Exact replacement text for the quoted block at lines 35 to 37:**

> Screen at most 40 DEV-H and 120 DEV-T stars and use DEV-T only for a class shortfall. DEV-H is walked first, over its whole frozen list up to its cap. DEV-T is walked in the same frozen order (SHA-256 of `v0513-f1-real-20261126/<TIC>`, with numeric TIC as the tie-breaker). The DEV-T cap is the first 120 entries of the DEV-T order of the pushed screening manifest. An entry that is skipped, fails its pre-read check, fails to download, or is intermediate or unusable consumes its position and is not replaced. The screening manifest lists every difference between its DEV-T list and that of `pools-r3.json` (SHA-256 `b4aaa92f020d63cf45bce5c88be3113d88e3d118c2415c3e6fcbc3b6b3dccb1f`), each with its reason, decided before any step 3 light curve is read. The panel is the first 20 quiet and the first 20 active distinct TICs in walk order, DEV-H then DEV-T, counted over both pools together. The DEV-T walk stops at the first position at which both classes have 20 stars. A star read beyond that position is logged and is never selected. The selection is computed from the classification log by position alone, never from the order in which reads completed.

**3. No bar on a second raise once class counts are known** — `amendment-6.md`, line 59.

- **Problem.** This amendment is defensible because it is written before any activity class is measured. After the screening, the per-class counts of the first 120 are known, and nothing in the text stops a later raise or a threshold change chosen with that knowledge.
- AN3 already requires a stop with the counts and the options, but it does not say what a later change must satisfy.
- **Exact replacement text for line 59:**

> A class shortfall still leaves the real-curve check unmet. If the first 120 DEV-T entries do not fill both classes, the work stops under AN3 with the per-class counts, and the check is unmet. This amendment is the only change of the screening caps made before any step 3 light curve is read. Any later change of a cap, of the activity thresholds, of the bins or of the class targets is a scientific rule change: it needs a new dated amendment that states the per-class counts and every other result then known, and a fresh blind review before adoption. No such change is made after any F1 result on a real light curve exists. The phase report states the cap of 40 in the charter, this raise to 120, the date of the raise, and how many panel stars come from each pool.

## 3. Non-blocking items

1. **`amendment-6.md`, line 47.** The override names one sentence of the plan. The plan's projections also say 80 stars (`step3-plan-approved.md`, line 203, "up to 80 stars"; line 226, "up to 80 SPOC 2-minute light curves … about 0.25 GB"; lines 354 to 356). Say that section 4 of the amendment supersedes those figures.
2. **`amendment-6.md`, lines 81 to 83 (table).** DEV-T's total goes from 317 (310 + 7) in r1 to 321 in r2 and r3 (292 + 29, 287 + 34), and the star rows from 419 to 423. The four added candidates are not explained.
3. **`amendment-6.md`, lines 63 to 65.** The text does not say why 120 rather than another value. One sentence on that would help; blocking item 1's replacement text covers it.
4. **`amendment-6.md`, lines 114 and 123.** The 1 to 2 CPU-s per screened star is not measured by the cost probe. Label it an estimate.
5. **`amendment-6.md`, lines 22 to 23, 86 and 134.** Statements attributed to Codex's round cannot be checked here, since its record is not in the package. The count at line 86 does hold on my own recount.
6. **`records/pools-r3.json`, fields `decisions` and `screened`.** `decisions` still reads "Codex's screening round 1 applied", the same as r2. `screened.DEV-T` holds 40 entries. The rebuilt manifest must carry the 120 and a correct label.
7. **`records/pools-r3.json`, `stars[].mask`.** All 287 eligible DEV-T stars carry exactly one mask, each for a TOI numbered `.01`. The charter says "Mask each previously recorded DEV-T transit". The TOI table is not in the package, so I cannot tell whether any of these stars has a second recorded TOI. The manifest's review should confirm it, since at least 37 of the 40 panel stars will now come from DEV-T.
8. **`amendment-6.md`, section 2.** The panel will be drawn almost wholly from the fallback list of TOI hosts. The charter already allowed that, so nothing is weakened, but the report should carry it as a declared limit. Blocking item 3's last sentence covers it.
9. **`amendment-6.md`, lines 101 to 103.** The ledger has `telemetry_complete: false`, and its charged CPU (11,566.015 s) exceeds the sum of its rows (9,625.415 s) by the charging rule. The "left" figures are correct against `charged`; saying they are read from `charged` would help.

## 4. What I checked and did not check

**Checked, by my own recount or recomputation:**
- All 20 package files against the SHA-256 values in `MANIFEST.md`: all match. The charter hash cited in the amendment and the plan hash cited in AM1 match.
- The amendment's quotations of the charter (lines 164 to 165, 465 to 466, 518) and of the plan (line 88): accurate.
- Pool counts in `pools.json`, `pools-r2.json` and `pools-r3.json`, from the star rows: 100 / 310 / 7; 100 / 292 / 29 with 29 of DEV-H's first 40 masks covering every phase; 8 / 287 / 34 with 5 of 8. All match the table.
- The frozen order: recomputed SHA-256 of `v0513-f1-real-20261126/<TIC>` for every eligible star in all three files. It equals each recorded `order` and `order_sha256`, and each `screened` list is a prefix of it.
- No DEV-T mask covers every phase in positions 1 to 40, 41 to 120 or beyond. Among the first 120 the largest masked phase fraction is about 0.28.
- Section 2's arithmetic: 3 usable DEV-H stars, at least 37 DEV-T stars needed, 3 spare at a cap of 40.
- No eligible DEV-T star lies inside the recorded Kepler-field region, has a missing position, or has a chosen sector above 107.
- `census-rows.json`: 2 route (d1) rows with empty overlap, 9 Kepler rows "unresolved: no position", 421 candidates tested.
- `caps-ledger.json`: charged 11,566.015 CPU-s and 3,770,302,526 bytes; caps 28,800 s and 6,000,000,000 bytes; hence 8,234 CPU-s after the 9,000 reserve and 2.23 GB left. No unit named `mast` exists, and every `s3-*` unit has zero download bytes and zero case outputs. That is consistent with "no light curve has been read".
- `cost-probe.json`: the five per-item timings, and the note that no F1 decision is recorded. The cost table's products and total (about 2,560; 320; 925; 600; about 4,400; margin about 3,800) are right.
- Consistency with AP4, AN3, AQ3, charter sections 6, 8 and 9, amendments 1, 3, 4 and 5b, and the four CLAUDE.md excerpts.

**Not checked:**
- Anything outside the folder: the repository, git history, order proofs, CI receipts, the Codex records, the v0.5.6 part B records, the TOI table.
- Whether part B or stage 1 records hold numeric variability quantities beyond the outcomes and test names quoted in `pools-r3.json`.
- `drive-evidence.json` and `dev-counts.json` beyond their structure and top-level counts.
- The per-product exposure evidence, star by star.
- The 614 `unresolved_catalogue_rows` and their position matching.
- The download-size and per-star CPU estimates, which are not measured in any record here.
- Amendment 2, which is not in the package.
