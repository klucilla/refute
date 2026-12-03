# CONSULT-224 diagnostic recount: the note

Labels: `exploratory`, `method_status: not_validated`, post hoc, NR-R5 (reported only); carried,
literally, as in [`plan.md`](plan.md). DECIDE-224
([#218, comment 7366993321](https://github.com/klucilla/refute/issues/218#issuecomment-7366993321)),
item 3. A new diagnostic under Process diet 2, item 4, run once (attempt `diag-1`) after the plan's
commit `b1a4f7acc5684b9e18a116d609e47093c57e910c`. It re-scores nothing: NR-R5's recorded counts
(`docs/validation/v0.5.18/nrr5/nrr5-recount.json`) stand as recorded, and Panel R's
`panel_passes: false` stands. Nothing here is a verdict, a rerun or a correction round.

| | |
| --- | --- |
| Output | [`result.json`](result.json), SHA-256 `775a74a768fe229b2309551808fef53c2118f097711d64a64ccb8d41e180af5f` |
| Script | [`diag224.py`](diag224.py), SHA-256 `d5c46e0185c192c42f32be7e5ff1c863be908da24c3d7775af9aa288bfd2fb89` (as committed in the plan commit; `result.json` records it and HEAD at run time) |
| Inputs | the 80 records, each equal to `run-0005-manifest.json` (80 read, no problem); manifest R's classes, 20 quiet and 20 active, its SHA-256 equal to NR-R5's |
| Reconciliation | every per-class, per-arm `rejected`, `lost` and `lost_by_reason` total of both versions equals `nrr5-recount.json` |
| Log | [`run-log.jsonl`](run-log.jsonl): the `before` line, and a late `after` line (see "Slips") |

## The three readings, under the plan's rule (§4)

**R1, the quiet null arm's OE5 tails: confirmed.** Correction 5, quiet stars, null arm: 1,000
planned rows, 996 assessed, all with a finite OE5 (none negative). Median OE5 0.6349 (claimed
0.635; the half-normal median is 0.6745). OE5 > 2: 55 rows, 5.52 % of the assessed (claimed 5.5 %;
half-normal 4.55 %). OE5 > 3: 4 rows, 0.40 % (claimed 0.40 %; half-normal 0.27 %). The planned
denominator gives the same printed values (5.5 % and 0.40 %).

**R2, the concentration of active null rejections by star: not confirmed.** Four of its six claims
hold: 27 fails in total; the four stars with most fails are TIC 400515645 (6), 464646604 (5),
230086768 (4) and 348054109 (4), summing to 19; 11 of the 20 active stars have no fail; TIC
400515645's median OE5 over its 47 assessed null rows is 0.1714 (claimed 0.17). Two claims fail as
written in the plan:
- **the order:** 230086768 and 348054109 tie at 4 fails; the plan's rule (fails descending, then TIC
  ascending) puts 230086768 first, while the consult listed 348054109 first. The set of four stars
  and their counts are as claimed;
- **the range:** TIC 400515645's six fails have OE5 from 9.93 to 40.22, so not all lie in [10, 40]
  as the plan required for "between 10 and 40".

Neither difference changes a count. Beside them, as context: TIC 400515645 has 3 null rows lost
(the "detrend fallback" losses of R3); the quiet class's 4 null fails sit on 4 stars, one each.

**R3, the `not_assessed` cases by star and reason: confirmed.** In each arm, correction 5 loses 24
active rows (21 with the harness reason `a depth outside (0, 0.20]`, 3 with `detrend fallback at an
in-transit cadence`) and 4 quiet rows (2 and 2). The harness losses sit on one star per class: TIC
100267480 (active, 21 per arm) and TIC 67512645 (quiet, 2 per arm), and are the baseline's only
losses (21 and 2 per arm). Every one of the 46 correction 5 rows with the harness reason is marked
not evaluable in Stage A, so F1 never assessed it. The detrend fallback losses are correction 5's
own: TIC 400515645 (active, 3 per arm) and TIC 80029842 (quiet, 2 per arm).

**Overall:** two of the three readings confirmed (R1, R3); R2 not confirmed on two claims (a tie's
order and the range's endpoints), with every count reproduced. The consult's own "reading 3"
(correction 4's stage A, the eight configurations) and its red medians were not checked (the plan,
§4).

## Slips

- **The run was not pinned.** The committed launcher `run_diag.ps1` set the affinity with
  `[IntPtr]0xFFFFFF00`; in Windows PowerShell 5.1 that literal is the Int32 −256, the setter threw
  after the process had started, and the launcher stopped. The Python process ran once, as one
  single-threaded process, unpinned and at normal priority, and wrote `result.json` (its time is in
  the late `after` line). Its PID, exit
  code, stdout and CPU time were not recorded, and the launcher wrote no `after` line; the agent
  appended a late `after` line marked `late_entry` (output SHA-256 and time; the rest `null`). The
  diagnostic was not executed again. The launcher is kept as it ran; the agent's helper now uses the
  mask 4294967040 and checks it.
- **The synthetic self-test** (`diag224.py selftest`, before the plan's commit) also ran unpinned:
  the helper then swallowed the same error.
- `diagnostic_folder_clean_at_run` is `false` in `result.json`: the launcher had appended the
  `before` line to the then untracked `run-log.jsonl` before starting the script. The plan did not
  anticipate this; the script and plan blobs at HEAD equal the files that ran.

## What this does not do

It does not support a choice between Path 1 and Path 2 by itself, and it is not evidence for the
confirmatory round: the records are NR-R5's, on the exposed Panel R, and were read after the
consult's numbers were known. Any use in the v0.5.19 draft cites it as exploratory and post hoc.
