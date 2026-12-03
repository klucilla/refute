# CONSULT-224 diagnostic recount: the plan (committed before the run)

Labels: `exploratory`, `method_status: not_validated`, post hoc, NR-R5 (reported only); carried,
literally: v0.5.13: 'closed with declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not
met: F1 fails the real-curve null gate and the zero not_assessed requirement; criterion 6: X8 and
X2-r21 recorded late; steps 4 and 5 not run)'; v0.5.18: 'closed with declared limits (gate REFUTED:
criterion 1 not run by the maintainer's decision; criterion 2 met; correction round 2 of 3 on
#224)'.

**Authorization.** DECIDE-224 ([#218, comment 7366993321](https://github.com/klucilla/refute/issues/218#issuecomment-7366993321)),
item 3; block DC (comment 7367020849), step 3. A new diagnostic under Process diet 2, item 4: (i) it
yields quantities no recorded run yielded; (ii) its question, quantities and cases are logged here
before it runs; (iii) it replaces or re-scores no recorded result and is reported beside NR-R5 as
exploratory and post hoc. It is not a rerun: it gives no case a new value of a test status, class,
score, door or criterion; it only re-aggregates the states and OE5 values the records hold. It
counts as no correction round and changes no verdict, limit or label.

## 1. The question

Do the 80 committed NR-R5 per-star records reproduce the three readings that CONSULT-224
([answer](../../../plans/consult-224/answer.md), section 1 and the paragraph after it) reported, in
DECIDE-224 item 3's words: (R1) the quiet null arm's OE5 tails; (R2) the concentration of active null
rejections by star; (R3) the `not_assessed` cases by star and reason?

## 2. The cases and inputs

- **Cases:** only the 80 records `nrr5-stars/star-NN-<TIC>.a.json` and `.b.json` under
  [`docs/validation/v0.5.18/nrr5/runs-0005/`](../../v0.5.18/nrr5/runs-0005/) (40 stars: 20 quiet,
  20 active). The `.b.started` files and the run's stdout and stderr are not read.
- **Integrity input:** `docs/validation/v0.5.18/nrr5/run-0005-manifest.json`. Each record's size and
  SHA-256 are checked against it before it is parsed; a mismatch stops the run with no quantity.
- **Identifier input:** `docs/validation/v0.5.13/manifests/s3-manifest-r.json`, only each star's
  `tic` and `class` (the star index is the position in `stars`; the file name repeats index and
  TIC). Its SHA-256 must equal the one `nrr5-recount.json` recorded in `inputs_sha256`.
- **Reconciliation input:** `docs/validation/v0.5.18/nrr5/nrr5-recount.json`, field `report` only:
  the per-class, per-arm `rejected`, `lost` and `lost_by_reason` totals of both versions are
  recomputed and compared; a difference is reported, never corrected, and scores nothing.

## 3. The quantities (fixed now)

"Correction 5" means the `state`, `oe5` and `lost_reason` fields of the `.b.json` rows; "baseline"
means Stage A's `state` and `reason` in the `.a.json` rows. A row is **assessed** when its state is
`pass` or `fail`; every other planned slot (`not_assessed`, or no row: "missing row") is lost. Slots
are 0 to 49 per star and arm. Medians are `statistics.median` (the mean of the two middle values for
an even count).

- **R1** (quiet stars, null arm, correction 5): planned and assessed rows; assessed rows with a finite
  OE5; the median OE5 over those; the counts with OE5 > 2 and OE5 > 3 (strict); their percentages over
  assessed rows with a finite OE5 (**primary**) and over the 1,000 planned rows (secondary); the
  count of negative OE5; beside them, the half-normal reference (median `NormalDist().inv_cdf(0.75)`,
  `erfc(2/√2)`, `erfc(3/√2)`).
- **R2** (active stars, null arm, correction 5): per star, fails, assessed and lost rows, the median OE5
  over its assessed rows, and the minimum and maximum OE5 of its fails; the total of fails; the stars
  with at least one fail and with none; the top four stars ranked by fails descending, then TIC
  ascending, and their sum. The quiet class's per-star fails are reported beside it as context.
- **R3** (both classes, both arms, both versions): lost rows by star and reason (correction 5's
  `lost_reason`, the baseline's Stage A `reason`, or "missing row"), with per-class totals; the
  stars carrying the harness reason `a depth outside (0, 0.20]` in correction 5; whether every
  correction 5 row with that reason has `evaluable: false` in the matching Stage A row (F1 never saw
  it).

## 4. The consult's printed claims and the confirmation rule

A reading is **confirmed** only if every one of its claims below holds; otherwise it is **not
confirmed**, with the failing claims named. A number printed with decimals is reproduced when the
computed value, rounded half-even to the printed decimals, prints exactly as the consult printed it
(R1's percentages on the primary denominator; the secondary is reported for information only).
Integers must be equal.

- **R1:** median OE5 `0.635`; `5.5` % above 2; `0.40` % above 3.
- **R2:** 27 fails in total; the top four are TIC 400515645 (6), 464646604 (5), 348054109 (4),
  230086768 (4), in that order under the ranking rule, summing to 19; 11 active stars with no fail;
  every fail of TIC 400515645 has OE5 in [10, 40]; that star's median OE5 over its assessed null rows
  is `0.17`.
- **R3:** in each arm, 24 active and 4 quiet rows lost by correction 5, of which 21 and 2 carry the
  harness reason; in each class and arm, the harness losses sit on exactly one star; every harness row
  is not evaluable in Stage A.

**Not checked** (outside DECIDE-224 item 3's list): the consult's own "reading 3" (correction 4's
stage A against correction 5, and "eight configurations" on Panel R) and its red medians (6.01 and
4.36).

## 5. What was already seen

The consult's numbers; NR-R5's aggregate counts and `lost_by_reason` in `nrr5-recount.json`, and
its `completeness` entry for star 0; while
this plan was written, the full `.b.json` of star 0 (TIC 88096786, quiet: no null fail, no loss), the
first row of its `.a.json`, and the key names of the run manifest, of manifest R and of a star of
manifest R. No other record was opened. The script was tested only on its synthetic fixture
(`diag224.py selftest`).

## 6. The run

Once, after this plan's commit, with [`run_diag.ps1`](run_diag.ps1) `-Attempt diag-1`: it appends a
`before` line (UTC time, HEAD, the script's SHA-256) to `run-log.jsonl`, runs
[`diag224.py`](diag224.py) `run` with the venv Python pinned to CPUs 8 to 31 at BelowNormal
priority, and appends an `after` line (PID, exit code, wall and CPU seconds, output SHA-256). The
output, `result.json`, records HEAD at run time and the script's SHA-256, so the order is checkable
against this commit. Expected CPU: about one second; no download. A second execution, after a crash
or a review finding, would be a new execution of this diagnostic: it does not run without the
maintainer's approval in #218; the agent stops and reports instead.

## 7. The report

A short note beside NR-R5 (`note.md` here) states, per reading, confirmed or not and the numbers,
labelled exploratory and post hoc; it re-scores nothing and changes no recorded result. One Codex
round checks it.
