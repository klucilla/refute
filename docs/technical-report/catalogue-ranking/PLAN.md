# The battery against what the catalogue already says, on the 300 objects of the locked claim

**A plan, written before any run on real numbers. Exploratory and post hoc:** the 300 objects and their outcomes
have been public since 2026-11-23. It changes no verdict and no recorded result, and a finding only suggests what to
test next. `method_status: not_validated`. Limits label of the battery: "WEAKENED; does not meet D1, D2, D4, T2a".

## Why

Section 5 of the technical report says that our locked claim survived: the battery refuted the catalogued signal of
17 of 150 false positives and of 1 of 150 planets. It declares two gaps: the two groups differ in depth and period, and the
battery was never compared with something simple on these objects. **Would the catalogue's numbers alone have done the same?**
This plan looks at the catalogue's numbers only. A comparison with the odd and even depths, or with another tool, stays undone.

## Question 1. Does the difference remain among objects that the catalogue ranks alike?

The 300 are ranked by a score made of four numbers of the NASA Exoplanet Archive's TOI table (read on 2026-11-22): period, depth, duration and the star's brightness, with their squares
and products (logistic regression with a small penalty, fitted on the 300 with their classes). The ranking is cut into five equal groups.
Neither step looks at the battery. Inside the groups, an exact test asks if the battery refuted the catalogued signal of false
positives more often than that of planets (one-sided, the totals of each group held fixed). A run that ended in an error
counts as not refuted, as in the claim. Exactly one of these sentences is written, always after the words
"Exploratory, post hoc (battery: WEAKENED; does not meet D1, D2, D4, T2a):".

- **A, p at most 0.05:** "among objects that these four catalogue numbers rank alike, the battery still refuted the signals labelled
  false positive more often than those of the confirmed planets. So this ranking alone does not explain the difference."
- **B, p above 0.05:** "among objects that these four catalogue numbers rank alike, this test does not show the difference. It may come
  from the four numbers, or the test may lack the power to see it."
- **C, no result could have reached 0.05:** "the refuted signals sit in groups with too few planets. This test cannot answer."
- **D, decided before the test:** "the one refuted planet lacks a catalogue number. This test cannot answer." (Without that one planet, the same groups could turn a B into an A. In this case no p is written.)

Written with it: the counts of each group, the medians of the four numbers by class and group, the smallest p that was within
reach, the share of false positives in the groups that hold a refuted object, the exact 90 % interval of the odds ratio, and the same test with 10 groups, beside it and never in its place.

**How often it errs, on invented numbers** (`worlds.py`, 1,500 rounds for each of 24 invented worlds, 18 refuted signals on average):

| Invented battery | Classes as in the report | Planets of two kinds, small and giant | Classes farther apart |
|---|---|---|---|
| Blind: reacts to depth, to signal to noise or to faintness | A in 2 to 3 % | 1 to 2 % | 1 to 2 % |
| Blind: refutes what is both deep and of short period | 2 to 3 % | **13 to 25 %** | 0 to 1 % |
| Sees the class: planets refuted less often (odds 17 times lower, before a ceiling of 60 % for every signal) | 57 to 97 % | 55 to 97 % | 5 to 86 % |

- **So an A can be wrong,** in up to one round in four, if the planets are of two kinds and the battery looks only at a corner of the same four numbers.
- **When the totals look like ours, a wrong A is more frequent:** 6 to 38 % of such rounds in the two shapes that fit the report's medians.
- **A B is weak evidence:** when the battery did see the class and the classes were as in the report, B still came in 3 to 41 % of the rounds.

## Question 2. How many false positives would a simple ranking catch? A description, with no test

If a ranking lets 0, 1, 2, 5 or 7 of the 150 planets through, how many of the 150 false positives stand above the cut? Two
rankings: depth alone (deeper is worse), and the four numbers together, each object scored by a fit that did not see it (ten
parts). The table gives the counts next to the battery's published 17 at 1, and, for 2 planets or more, their spread when the objects are drawn again.
Objects that lack a number are not ranked, and their count is written beside the table.

**Rules for reading it, fixed now:** the table is always shown whole. A sentence about it quotes the row for **0** planets, for both rankings, because a cut placed after seeing
these 150 planets lets about one more through on new ones. That row, with this paragraph under it, is the only answer to the question in bold above.

**The battery's 17 and 1 are not a cut on a ranking,** so the table cannot say which is better. The search did not find the
catalogued signal in 63 false positives and 50 planets, which therefore could never count; and 13 planets, not 1, ended
refuted, 12 of them on another signal.

## What it cannot say

- **That the battery recognises false positives.** Any other property that differs between the two groups, such as crowding or the length of the light curve,
  would give an A too.
- **That the four numbers mean the same in both groups.** We expect the catalogued period of some false positives to be half the true one, and the depth of a blended eclipse to be diluted.
- **How the battery does on new candidates.** The planets are confirmed ones, discovered by TESS, one per star. Planets known before
  TESS are not in the group. The candidates had already passed checks of the same kind as ours.
- **That the labels are independent.** They rest in part on the same light curves.
- **That nothing else differs.** Two objects ranked alike can still differ in each number; the table of medians shows how much.
- **That the rule needs no light curve.** The catalogue numbers were measured on light curves.

## What was known when this was written

All that section 5 of the report publishes: 17 and 1; the first failure of the 17 (9 by aperture, 7 by odd and even, 1 by a
smooth wave); 87 and 100 signals found, 30 and 24 decided; median depth 1810 and 1410 ppm, median period 2.22 and 5.29 days; the
missing long periods; the 13 refuted planets. With 17 and 1 known, p depends only on which groups hold the refuted objects and on how many false positives
those groups have. The field names of the two input files were read. No score, group or cut was computed on a real object. An earlier draft of this plan fitted the rule on other stars of the list; a review showed that they were
chosen in another way than the 300, so this one uses the 300 alone.

## How it runs

1. **`compare.py check`** reads the two input files and stops unless it finds the published counts (17 and 1; 87 and 100; 30 and 24). It says
   how many objects lack a number, and how many of those were refuted. It also stops if a field has another name. It computes no score. The run follows whatever this count is.
2. **`compare.py run`**, once, in the one folder where the program sits: it does not write over its result. An object that lacks a number leaves the groups and is counted apart. No download, no light curve, a few seconds.

The inputs are `calibration/v0.5.6/part-b-draw.json` and `docs/validation/v0.5.6/part-b-records.json`. The output holds the SHA-256 of both, of the program
and of this plan. A failure is recorded and goes to the maintainer: no second run without a new approval.

**Not a rerun:** the ranking, the test inside groups and the two rankings of question 2 were never computed on these objects, and the recorded outcomes are read, not computed again. The claim's own test, without groups, is not repeated: its p is
quoted from the report.
**Public log:** a comment on #218, posted before `check`, with this whole plan, the SHA-256 of the program and the two commands. A second comment, after the run, says that it ran or failed.
**Use of the official labels:** the TFOPWG disposition defines the false positives; the planets come from the Archive's list of confirmed planets. The two classes are compared, and the ranking is fitted to them. The plan of v0.5.6 asks for a dated record before any comparison by disposition. That comment is the
record, if the maintainer reads NExScI's answer ("This column is fine to use in your project.") as covering this use. Any public text carries ExoFOP's acknowledgment.
