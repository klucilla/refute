# CONSULT-224: the answer, English translation

Translated by the agent from [`answer.md`](answer.md) (Brazilian Portuguese, stored unchanged). The
original prevails. Labels: `exploratory`, `method_status: not_validated`. Advice only: not a verdict
of Refute, not a rerun, not a phase, and not a correction round.

---

Verdict: RECOMMEND_COMBINED

**Summary.** I do not recommend spending the third and last round on a correction 6 measured against
Panel R's registered rule. That rule fails even a perfect test most of the time (about a 7 % chance
of passing, by the arithmetic of 2026-11-30, which I partly redid), so the round would fail almost
surely, whatever F1 were. I recommend combining: (B) reformulate the rule for the reasons that were
already written before NR-R5, using the text that v0.5.17 already left ready and not adopted; (C) in
part, record the active class as outside F1's use for now; and demote (A) to cheap exploration on
data already exposed, outside the round count. The last round becomes the confirmatory
measurement, once, on new stars. Everything here is exploratory advice, not a verdict of Refute,
not a rerun, and it does not count as a round.

## 1. What I checked in the repository

- **The table in the prompt is correct.** I summed the 80 per-star records in
  `docs/validation/v0.5.18/nrr5/runs-0005/nrr5-stars/` and got the same numbers as
  `nrr5-recount.json`: quiet null 51/2 and 4/4; quiet red 972/2 and 852/4; active null 79/21 and
  27/24; active red 976/21 and 957/24.
- **The registered rule** (`s3-result-r.json`, field `rule`) is the one quoted: at most 3 of 1000,
  at least 937 of 1000, zero `not_assessed`. `panel_passes: false`.
- **Round count:** 2 of 3 (ROADMAP, CLOSE-V0518 item 4).

Three readings of mine from the records already committed (exploratory, post hoc, Panel R exposed,
nothing of Refute run; I saw the numbers before fixing the questions, so they are worth only as a
hypothesis):

1. **Quiet class: correction 5 looks calibrated.** The median OE5 in the null arm is 0.635 (the
   Gaussian ideal is 0.674); 5.5 % lie above 2 (ideal 4.6 %) and 0.40 % above 3 (ideal 0.27 %).
   The fall of red from 972 to 852 goes with that: the red median falls from 6.01 (baseline F1) to
   4.36. It is the price of an honest variance, not a defect to fix.
2. **Active class: the failures come from a few events, not from average variance.** 19 of the 27
   null rejections are in 4 of the 20 stars (TIC 400515645: 6; 464646604: 5; 348054109: 4;
   230086768: 4). In 400515645 the failures have OE5 between 10 and 40, while the same star's
   median is 0.17. Eleven active stars have zero rejections.
3. **Two different designs reach the same place.** Stage A of correction 4 (per-epoch scatter)
   recorded, at ν₀ = 2, quiet 6 null and 848 red, active 9 null and 957 red. Correction 5
   (propagated covariance) gave 4 and 852, 27 and 957. In eight configurations already measured on
   Panel R, none brought the active class below 9 in 979 (0.9 %).

Of the losses, 21 of the 24 active and 2 of the 4 quiet come from the harness ("a depth outside
(0, 0.20]"), on one star per class. F1 does not even see those cases.

## 2. Comparison

| | (A) Correction 6 | (B) Reformulate the rule | (C) Infeasibility or pause |
| --- | --- | --- | --- |
| Feasibility | A technical idea exists for the active class. Against the registered rule, almost nil | High: text ready in v0.5.17 (§5) and pool rule rev. 3, both not adopted | Immediate |
| CPU | 134 CPU-h (phi = 1) to 199 (measured phi) for the synthetic §4 measurement, cap 150; plus about 0.54 CPU-h per pass on Panel R | About 1 to 3 CPU-h for the real measurement (my extrapolation from NR-R5: 1,945.5 CPU-s for 4,000 rows); 1.5 to 3.5 GB | 0 |
| Maintainer stops | 3 to 4, and the confirmation would still be another phase | About 6 | Pause: 1. Infeasibility: 2 to 3 |
| Credibility risk | High: a sixth correction tuned on the same 40 stars; a third failure almost certain | Medium: "moved the goalposts". Mitigable with a declaration, a blind review and new stars | Low |
| Success | The registered rule, on new stars | The v0.5.17 §5 gates, one attempt, new stars | Record approved |
| If it fails | 3 of 3; the maintainer's decision | 3 of 3; goes to (C) | Not applicable |

### (A) Correction 6

**Concrete idea.** Keep correction 5 and add a per-epoch guard before the odd-even comparison:
compute each transit's depth; discard an epoch that has an upward excursion (flare) in the window
or that departs from the others of the same parity by a fixed robust multiple; if fewer than 2 or 3
epochs remain in a parity, `not_assessed`. The final variance would be the maximum of correction
5's variance and the empirical variance between epochs.

**Why it would help in the active class.** The failures come from localized events (reading 2),
and the per-epoch scatter was what reduced them most (9 against 27). LEO-Vetter, where F1's
statistic comes from, does not use odd-even alone: it flags individual transits (reduced
chi-square above 5, more than 25 % of cadences missing, flux increase), fails when a single event
dominates (maximum SNR above 0.88 of the total, up to ten transits) and requires at least 3 transits
after cleaning; outlier removal is left to the user.

**Why it does not recover the quiet class's red.** With an honest variance, a 5 σ_ref injection only
gives 93.7 % rejection if the real noise in the window exceeds the reference noise by at most 10 %
in standard deviation (22 % in variance; arithmetic of 2026-11-30, which I redid). Only reducing the
real noise inside the masked window would help (a more robust interpolation, such as the biweight of
Hippke et al. 2019, or a Gaussian process, both cited in the v0.5.18 report), and that is changing
the detrend, not F1.

**Why it is not the right round.** The guard creates abstentions, and the registered rule requires
zero. The best plausible result in the active class is near 0.5 to 1 %, not 0.3 %. A Student-type
threshold is a rule change. And even a perfect test would pass the registered rule only about 7 % of
the time (0.714² × 0.129).

### (B) Reformulation

**Clean reasons** (arithmetic with no result, or written before NR-R5):

- "At most 3 of 1000" fails an exactly calibrated test 28.6 % of the time per class. I redid it:
  P = 0.7142. It depends on no result.
- #224's own body (2026-11-26, before Panel R) asks for "a decision on the rule of the sensitivity
  control under red noise". The red arm was open from the start.
- 937 came from 281/300 as a proportion; the Wilson rule used for the other limits would give 919.
  An inconsistency of derivation, with no result involved.
- The red arm at 5 σ_ref measures the ratio of F1's noise to the reference noise, not the
  sensitivity: an F1 that underestimates the noise passes, and an honest one fails. The arithmetic is
  result-free; it was written on 2026-11-30, before NR-R5 but after Panel R. Partly contaminated by
  Panel R; say so.
- "Zero `not_assessed`" mixes a harness loss with an abstention of the test. The argument is
  structural, but it was only noticed because of Panel R's 23 losses. Same caveat.

**Contaminated reasons** (would not be given before NR-R5): any limit chosen knowing 4, 852, 27 and
957; lowering red to near 852; a null ceiling between 0.4 % and 2.7 %; removing the active class or
treating it apart (including in my recommendation below); touching v0.5.17's c_N, D, c_R or c_L now;
the "use-linked" ceiling (Part B's retention of 0.80), which predates NR-R5 but postdates Panel R
and is too convenient.

**The v0.5.17 §5 text** (100 stars per class, 20 slots, N = 2,000; c_N = 17; D = 2.00 with
c_R = 61; c_L = 199) was fixed before NR-R5 and before correction 5 existed. It is now known that,
at NR-R5's rates, the quiet class would pass (0.4 % against a ceiling of 0.85 %) and the active
would not (2.7 %). That must be stated. Two points for the blind review to weigh, without changing
anything now: 17 of 2,000 is looser than the original wording "Wilson upper bound below 1 %" (which
would give 11); and c_R = 61 is weak as evidence of sensitivity, as the specification itself admits.
By the simple binomial, a true rate of 0.85 % passes 56 % of the time and 1.43 % passes 1.3 %.

**What it requires.** A new charter that declares the change as made after the results; citation of
every attempt (corrections 1 to 4, Part S, S2, Panel R, BM, stage A, the v0.5.14 draft, the opinions
of 2026-11-30, v0.5.16, v0.5.17 with its consult, v0.5.18 with the blind review's prediction,
NR-R5, D2 and the REFUTED gate, and this consult); a blind freeze review of the exact texts (gates,
pool, F1 version) with `APPROVABLE`; adoption by the maintainer citing the SHA; lock; one single
measurement on the prospective pool (a sector released after the lock, a wait of up to about 5
weeks); Panel R is never re-scored and `panel_passes: false` stays.

### (C) Infeasibility or pause

The pause costs one decision. The infeasibility record asks for evidence, Codex, an independent
review and approval. There is evidence for the active class (eight configurations, none below
0.9 %). But a general infeasibility of F1 would claim too much: in the quiet class correction 5
looks attainable under a resolvable rule, and the per-epoch guard was never tested. Consequence: F1
stays unused on real data and Part B stays blocked; other lines proceed under case (c).

## 3. Recommendation

1. **Do not open correction 6 as the third round** against the registered rule.
2. **Reformulate the rule (B)** using v0.5.17 §5 and the pool rule as they are, taken to the freeze
   review. No new number.
3. **Decide the class scope before any new data**, and send the choice to the blind review as a
   change motivated by NR-R5:
   - **Path 2 (I recommend it):** the confirmatory round decides only the quiet class, with
     correction 5 frozen. The active class is measured and only reported, if the pool yields it. For
     the active class, record a pause: F1 abstains (`not_assessed`) on non-quiet stars until there is
     a dedicated method and measurement for those stars. This narrows the claim; it does not loosen a limit. The
     intermediate class was never measured; the charter must say what F1 does on it.
   - **Path 1 (more conservative, if the review refuses the split):** the six gates as they are,
     with the per-class reading fixed before the lock. The likely outcome is quiet passes, active
     fails, #224 not met and 3 of 3.
4. **Demote (A) to exploration:** the per-epoch guard can be studied on the exposed Panel R (about
   0.54 CPU-h per pass, each with a rerun approval), without counting a round and without entering
   the confirmation now.
5. **Do not run the synthetic §4 as it is** (134 to 199 CPU-h): the blind review predicted that it
   would say little about the real problem, because the cells have no detrend. If the freeze review
   asks for synthetic evidence, a reduced version with detrend costs about 0.23 to 0.34 CPU-h per
   replicate and cell.

**Success, fixed beforehand:** the three gates of the quiet class (null, red, coverage) of v0.5.17
§5 pass, in one attempt, on 100 new stars. **If it fails:** 3 of 3, no fourth round; a pause or an
infeasibility record, and F1 stays off real data.

**Remaining risk.** Abstaining on non-quiet stars may hurt the coverage target proposed for Part B:
in the v0.5.13 screening only 51 of 110 stars were quiet. That needs to be weighed before adopting
Path 2.

## 4. Smallest next step

A decision comment by the maintainer in #218 that: (a) records that the third round will not be a
correction 6 against the registered rule; (b) authorizes a zero-CPU diagnostic recount, with its
question registered beforehand, of the 80 per-star records already committed, to check section 1's
three readings (exploratory, post hoc, no rerun); (c) asks for the draft of the confirmatory charter
with Paths 1 and 2 described, for the freeze review to choose. No data is downloaded and no round is
spent.

## 5. What I could not check

- The comments of #218, including the CONSULT-224 authorization: I read only the copies in the
  repository and #224.
- I ran no code, tests or measurements of Refute. I read no light curves; the physical cause of the
  events on the four active stars is a hypothesis.
- My per-star readings are post hoc and were seen before I fixed the questions.
- The binomial probabilities assume independent rows; with correlation within a star, the margins
  are smaller.
- The prospective pool's yield, the sector calendar and the cost of the real measurement: I used the
  v0.5.17 consult and an extrapolation from NR-R5.
- 0.129 (the chance of zero losses), Wilson's 919 and the limits 1.218 and 1.709 are from the
  opinion of 2026-11-30; I redid only 0.714 and the rate by noise ratio.
- Part B's targets (retention 0.80, coverage 0.70): cited from the same opinion.
- LEO-Vetter: I read only the first 100,000 characters (section III); the odd-even section and
  Table 1 (1.65 %) come from the opinion of 2026-11-30. Carter and Winn 2009, Hippke et al. 2019,
  Foreman-Mackey et al. 2017: not reread, cited through the repository.
- Whether the production detrend cuts flares differently from Panel R's AM2.

## 6. Sources

Repository, checkout `341eec55`: `ROADMAP.md`; `CLAUDE.md`; `docs/reports/v0.5.18-report.md` and its
correction of 2026-12-02; `docs/plans/v0.5.18-charter.md`; `docs/plans/v0.5.18-f1-correction-5.md`;
`docs/plans/v0.5.18-blind-review/answer.md`; `docs/gates/v0.5.18-review-translation-en.md`;
`docs/validation/v0.5.18/nrr5/` (recount and 80 records); `docs/plans/v0.5.17-gates-spec.md`;
`docs/plans/v0.5.17-pool-rule.md`; `docs/plans/v0.5.17-consult/answer-translation-en.md`;
`docs/plans/direction-2026-11-30/gates-review-answer-translation-en.md`;
`docs/validation/v0.5.13/step3/s3-result-r.json` and `c4a/note-2026-11-30-stage-a-exit-1.md`;
`docs/validation/v0.5.14/note/f1-real-noise-note.md`; `src/refute/packs/tess/screen_d5.py`; issue
#224 (today's copy).

External, all read on 2026-12-02 by automatic extraction, not checked line by line:

- Kunimoto et al. 2025, LEO-Vetter (per-transit tests, single-event domination, minimum of 3
  transits, outliers left to the user): https://arxiv.org/html/2509.10619v1
- Pont, Zucker and Queloz 2006 (abstract: the threshold with red noise can be much higher than with
  white noise): https://arxiv.org/abs/astro-ph/0608597
- Thompson et al. 2018, Robovetter DR25 (abstract: completeness above 85 % and reliability above
  98 % for periods below 100 days, measured on simulated data): https://arxiv.org/abs/1710.06758
- Lakens 2024, "When and How to Deviate From a Preregistration", Collabra: Psychology 10(1) (a
  deviation can reduce or increase a test's severity; not every deviation is a problem):
  https://research.tue.nl/en/publications/when-and-how-to-deviate-from-a-preregistration/
- Rubin, arXiv 2408.12347 (abstract: sample-based deviations inflate the type I error by an unknown
  amount): https://arxiv.org/abs/2408.12347

Drafts and arithmetic: `/home/claude/consult224/scratch/` (`tally.py`, `tails.py`, `arith.py`,
`notes.md`).
