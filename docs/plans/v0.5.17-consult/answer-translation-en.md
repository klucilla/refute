# The v0.5.17 consult: English translation

This is a translation of [`answer.md`](answer.md), which is stored unchanged in Brazilian Portuguese.
Where the two differ, the original binds. Numbers, paths, SHAs, links and code are copied as written;
decimal commas become decimal points.

# Opinion: "more stars, fewer measurements per star" as #224's next step

Read-only consult on the checkout `200940fc` (main), on 2026-12-01. Nothing was changed in the repository or published on GitHub. Every number computed here is **exploratory**, synthetic arithmetic in `/tmp` (a per-star beta-binomial model); no recorded case was read again or re-scored.

## Executive summary

- **Recommendation: PURSUE_MODIFIED.** Run one more short sizing round, but with its centre changed: what solves it is **fixing the thresholds in the correlated model, with margin on both sides**. "More stars" becomes a secondary design variable, not the central idea.
- **The proposal's diagnosis is only partly right.** v0.5.16 fell for three combined causes: thresholds with no margin at all, the Monte Carlo resolution and a modest correlation (design effect 1.11 to 1.29). In my model, **one more unit of c_N** would have certified 20 stars × 63 to 100 slots.
- **More stars helps little in the declared model** (10 to 25 % fewer rows) and **does not protect** against the larger real risk: a calibration that varies from star to star.
- **Feasibility of the pool: high.** A new TESS sector brings 12,000 2-minute targets; stars stop being the scarce resource. What is missing is a new eligibility rule, which requires a blind review.
- **Rounds:** 1 formal correction round (v0.5.16), 2 phases closed without success on #224, 4 failed attempts in practice. The letter of the rule does not yet force the three-round decision, but I recommend treating it as such.
- **Warning:** sizing the gates does not unblock Part B. The F1 on `main` rejects 5.1 % and 7.9 % in real noise; no reasonable gate approves it. A correction of F1 is missing.

## 1. Is the diagnosis right?

**What the records show** (`docs/validation/v0.5.16/d2/d2-result.json`, `docs/plans/v0.5.16-gates-spec.md`, `docs/reports/v0.5.16-report-correction-2026-12-01.md`):

| m | Where it failed | Cause |
| --- | --- | --- |
| 42 and 47 | N1 in every scenario, even white (0.051 and 0.050) | Resolution: the rule only accepts an estimate ≤ 902/20,000 = 0.0451; the exact independent value was already 0.0482 and 0.0455 |
| 53 | N1 in the two 6 h cells (0.055 and 0.054) | Correlation, with almost no margin (exact 0.037) |
| 63 and 100 | The joint ideal in the 6 h cells (0.943 to 0.946) | Correlation: null and red gates sized with ε = 0.05/6 exactly, with nothing to spare |

I recomputed the 902/20,000 limit (one-sided Clopper–Pearson, level 0.05/75): it matches. With 200,000 replicates it would rise to 0.0484.

**Reading.** The correlation exists, but it is small (ρ ≈ 0.003 in the null indicator). What brought the phase down was the design **without margin**: D1 chose the smallest m and spent the whole error budget; the grid V and the thresholds were frozen before the round (limit L1). Any deviation, even of 10 %, broke the certification.

**Quantitative check.** Model: a per-star beta-binomial count, the charter's losses L, exact convolution across stars.
- With ρ = 0 it reproduces D1: m = 42, c_N = 6, ideal 0.9919, N1 0.0482.
- With ρ₀ = 0.003 (ideal) and ρ₁ ≈ 0.005 (N1, fitted to D2's 6 h cells) it reproduces D2 within the Monte Carlo error.

| Design (stars × slots) | c_N in the correlated model | Ideal passes the null | N1 passes |
| --- | --- | --- | --- |
| 20 × 63 | 9 (D1 used 8) | 0.994 | 0.030 |
| 20 × 80 | 11 | 0.995 | 0.014 |
| 20 × 100 | 13 (D1 used 12) | 0.995 | 0.005 |
| 40 × 50 | 12 | 0.994 | 0.001 |
| 100 × 20 | 12 | 0.996 | 0.001 |
| 20 × 100, balanced threshold | 16 | 0.9995 | 0.024 |
| 40 × 50, balanced threshold | 17 | 0.9999 | 0.026 |

- **With 20 stars it already works**, provided c_N (and c_R) is derived in the correlated model. The red gate has a huge margin: R1 passes with probability below 1e-7 even with c_R reduced.
- **What "more stars" buys:** the smallest design with margin falls from 1,220 rows per class (20 × 61) to 1,120 (40 × 28) and 1,100 (100 × 11). The design effect falls from 1.30 (m = 100) to 1.15 (m = 50) and 1.06 (m = 20).
- **Where more stars really matters:** if the real correlation is 4 times the synthetic one, 20 stars do not certify with up to 150 slots; 40 × 40 and 60 × 23 certify. It is insurance against an unknown ρ.
- **Where it does not help:** heterogeneity between stars. With a deviation of 0.2 in ln k, the mean null rate rises from 0.27 % to 0.38 % and the ideal passes only 0.93 to 0.95 with minimal thresholds, with 20 or with 200 stars. What protects is the **balanced threshold at N ≈ 2,000**: the ideal passes 0.986 (20 × 100) to 0.996 (40 × 50).

**A hint from the real noise** (my arithmetic on the intervals already published in the note `f1-real-noise-note.md`, without reading cases): the per-star interval is 1.17 and 1.29 times wider than the binomial, which suggests a design effect of 1.4 and 1.7 at m = 50. It is measured on a miscalibrated F1, at rates of 5 to 8 %, and cannot fix a threshold; it serves only to justify the "ρ × 4" stress scenario.

## 2. Feasibility: how many stars per class?

- **Exposed pools.** DEV-H exhausted; DEV-T 1 to 120 used in development; 121 to 287 read in v0.5.6 Part B (the v0.5.16 charter, section 5). Only the prospective pool of OPEN-V0516 item 3(c) remains.
- **TESS cadence.** Sector 107 was observed from 9 August to 7 September 2026 and is already in MAST's release notes (DRN 145; page changed on 2026-11-12). The MAST panel indicates the ingestion of Sector 108 around 11 November 2026. My reading: a new sector every 4 weeks, released 1 to 2 months after it is observed. After a lock, the wait is up to 4 or 5 weeks.
- **Targets per sector.** The Sector 107 page reports 12,000 stars at 2-minute cadence, up to 3,000 at 20 seconds and full images every 200 seconds.
- **Yield per class.** There is a measure only for TOI hosts: 51 quiet, 41 intermediate and 18 active in 110 screened (`s3-screening-log-2.json`). If the yield is similar, a sector gives thousands per class; 40, 100 or 200 stars per class fit easily.
- **Not verified:** the yield in general 2-minute targets (the list comes from researchers' proposals: more M dwarfs, variables and binaries). I could not count products directly at MAST (the API was blocked by this session's proxy).
- **What this requires:** the current eligibility rules were written for the DEV pools, with a TOI mask. A general pool needs a new rule: exclude already exposed TICs, TOIs and known eclipsing binaries, order by SHA-256, class by the existing rule A. It is a rule a lock uses, so it requires a **blind review**.
- **Cost of the future measurement:** screening 300 to 700 curves (about 1.5 to 3.5 GB, by the charter's estimate of ~0.2 GB for 40 products); about 990 CPU-s per pass of 2,000 rows × 4 arms (v0.5.14 draft, line 480).

## 3. Alternatives

| Alternative | Assessment | Rules |
| --- | --- | --- |
| **Thresholds in the correlated model, with margin** (analytic beta-binomial checked by simulation) | **It is the core that works.** It reproduces D1 and D2; cheap. With few stars, ρ cannot be estimated on the panel itself (the cluster-inference literature treats "few clusters" as a separate complication); it has to come from the model, with a stress scenario | A new, post-result, declared derivation; thresholds fixed before the verification |
| **One statistic per star** (a robust per-star z scale, a test between stars) | It removes the correlation by construction and is much more powerful against N1 as defined (about 5 sigma with 20 × 50, my estimate). But it measures the core, and the real failure is in the tails: alone, it would approve a heavy-tailed F1 | Only as a second condition, reported or added to the count (the "set 3" of the 2026-11-30 opinion); a rule change, blind review |
| **Permutation within the star** | Does not apply: there is no permutable label when the target is an absolute tail rate | Discard |
| **A red-noise-aware F1** (Pont et al.'s term; DAVE's F_red factor) | It is the work that is really missing: the current F1 errs 19 to 30 times. It is not gate sizing | Specification correction 5: known results listed, blind review, tests before the code, approval of the diff. Corrections 3 (twice) and 4 already came back `NOT_APPROVABLE` |
| **Changing 0.95 / 0.05** | Unnecessary: with N ≈ 2,000 and a balanced threshold there is margin on both sides. There is no reason independent of the results | Do not; it would be loosening a target after the result |
| **Reformulating #224's gates** (a rate ceiling tied to the use: Part B asks retention ≥ 0.80; LEO-Vetter accepts 1.65 % of odd–even failures on injections, according to the 2026-11-30 opinion) | Legitimate as a change of approach, with reasons that do not depend on the results. It is the path if the round below fails | A dated rule change, blind review, the maintainer's decision; `panel_passes: false` stays |

## 4. The advance rule: how many rounds?

ROADMAP does not number rounds for #224. I counted as follows:

| Attempt | Phase | Result |
| --- | --- | --- |
| Part S | v0.5.13 | `part_s_passes: false` |
| Correction 3 (rev. 4) → S2 → panel R | v0.5.13 | S2 passed on synthetic data; `panel_passes: false` (51 and 79) |
| Correction 4 and amendment 10 → stage A | v0.5.13 | `NOT_APPROVABLE`; no ν₀ meets |
| v0.5.14 charter draft (correction 5) | not opened | not approved; does not count |
| Gate sizing | v0.5.16 | criterion 1 not met |

- **Formal count:** v0.5.13 is the phase of origin; v0.5.16 is the **1st correction round** (the charter calls it "Correction on #224"). The proposal would be the 2nd. The limit of three **is not reached by the letter**.
- **Practical count:** 2 phases closed with a `REFUTED` gate on this line and 4 failed attempts. The battery version 5 line has 5 phases closed with limits (v0.5.10 to v0.5.13 and v0.5.16), and the v0.5 line has already spent its three rounds and two changes of approach.
- **Caveat:** v0.5.16 was exploratory, without pre-registration or a confirmation set, and the rule describes rounds with both. The count is therefore ambiguous, and it is the maintainer's to fix.
- **Conclusion:** the next step **may** be one more round, but it opens only by the maintainer's decision (a charter approved in the issue, Process diet 2, item 1). I recommend that this decision record the count ("2nd of 3 on #224") and what happens if it fails.

## 5. Recommendation

**PURSUE_MODIFIED**, in a single, short round, with these changes:

1. **Centre:** thresholds derived in the correlated model, **balanced** (margin for the ideal and for N1), at N ≈ 2,000 rows per class. Do not search for the smallest m.
2. **Stars as a variable:** a grid of 20, 40, 60 and 100 stars per class; choose the smallest number that also certifies under stress (ρ × 4; heterogeneity 0.2 in ln k). By my calculation, 40 × 50 is the natural candidate.
3. **Correct the yardstick:** a control run with independent rows; the heterogeneity report without condition; fewer simultaneous decisions. With a balanced threshold, 20,000 replicates are enough (N1 near 0.025, far from 0.0451).
4. **The pool in the same charter:** the prospective pool's eligibility rule, with the targets counted only from the sector's public list, without reading curves.
5. **Declare everything as post-result**, cite v0.5.16 and the earlier records; the targets 0.95 / 0.05 and the defects N1, R1 and A1 stay as they are.
6. **Stop:** a single attempt. If it fails, there is no new sizing round: the maintainer decides between reformulating #224 (section 3) or pausing the line.

**A single next step:** a decision comment by the maintainer in #218 that (a) fixes the round count, (b) authorizes this round's charter and (c) says whether, after it, the project funds an F1 correction 5 or reformulates #224. Without (c), the gate specification has no use.

**Approximate cost of the round:** 1 to 2 days; up to 3 CPU-h; 0 GB; 1 to 3 Codex rounds; two Fable sessions (rule review and gate, about 300,000 tokens each, as in v0.5.16). The confirmatory measurement is another phase: a wait of up to 5 weeks for the sector, 1.5 to 3.5 GB, less than 1 CPU-h per pass.

**Limits of this opinion.** The beta-binomial model is an approximation: ρ₁ was fitted by eye to D2's 6 h cells, and the real correlation between slots is not exchangeable. The numbers serve to decide the direction, not to fix thresholds; the pre-registered derivation fixes them. I did not run the repository's code.

## Sources

Repository (checkout `200940fc`): `ROADMAP.md`; `docs/plans/v0.5.16-charter.md`; `docs/plans/v0.5.16-gates-spec.md`; `docs/reports/v0.5.16-report.md` and its correction of 2026-12-01; `docs/gates/v0.5.16-review-translation-en.md`; `docs/validation/v0.5.16/` (`d1/d1-record.md`, `d1/d1-oc.json`, `d2/d2-result.json`, `approvals/`); `docs/reports/v0.5.13-report.md`; `docs/validation/v0.5.13/manifests/s3-screening-log-2.json`; `docs/validation/v0.5.14/note/f1-real-noise-note.md`; `docs/plans/direction-2026-11-30/`; `docs/plans/v0.5.14-charter.md`; issue #224 and its 4 comments (`gh api`, read on 2026-12-01).

External, all read on 2026-12-01 by automated extraction, not checked line by line:

- TESS, Sector 107 (dates, 12,000 2-min targets, up to 3,000 at 20 s): https://tess.mit.edu/observations/sector-107/
- HEASARC, Sector 107 summary (9 August to 7 September 2026): https://heasarc.gsfc.nasa.gov/docs/tess/sector107_summary.html
- HEASARC, Sector 101 summary (1 to 27 March 2026, cycle 8): https://heasarc.gsfc.nasa.gov/docs/tess/sector101_summary.html
- MAST, TESS release notes (Sector 107 = DRN 145; page changed on 2026-11-12): https://archive.stsci.edu/tess/tess_drn.html
- MAST, holdings by service and the notice of Sector 108's ingestion (11 November 2026; the page declares itself under construction): https://outerspace.stsci.edu/display/TESS/TESS+Holdings+Available+by+MAST+Service
- TESS, target lists (complete lists up to Sector 112): https://tess.mit.edu/observations/target-lists
- Cameron and Miller (2015), "A Practitioner's Guide to Cluster-Robust Inference", J. Human Resources 50(2), 317 (abstract only): https://jhr.uwpress.org/content/50/2/317
- The design effect 1 + (m − 1)ρ, Kish (1965), already cited in the v0.5.16 charter, section 11: https://en.wikipedia.org/wiki/Design_effect (not re-read today; I use the charter's citation)
- Pont et al. (2006), DAVE (Kostov et al. 2019) and LEO-Vetter (Kunimoto et al. 2025): not re-read today; I use what the opinion `gates-review-answer-translation-en.md` recorded on 2026-11-30.

Verification scripts: `/tmp/q0517/` (`oc.py`, `run2.py`, `run3.py`, `run4.py`), outside the repository.
