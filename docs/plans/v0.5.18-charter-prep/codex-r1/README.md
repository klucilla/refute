# v0.5.18 charter draft: Codex's round (one round, block CW)

Labels: `exploratory`, `method_status: not_validated`. Block CW (#218, comment 7347793536), step 4.

| | |
| --- | --- |
| Reviewed | `1f24fcd54892b6c126611ac597c261141313e4c4` (the first draft), in a clean detached checkout under `.cache/v0518cw/` |
| Prompt | [`prompt.md`](prompt.md), 3,747 bytes, SHA-256 `5e052cecc54cd1013cb1141d044fad8bc918b85ed293421e40a533d0b2a7eb23` |
| Answer, unchanged | [`answer.md`](answer.md), 13,341 bytes, SHA-256 `1040dab789c8fd678e1291d4df166cae010270d61373299e41242794b2db7ea7` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a2372d-1129-7a51-898a-86e72c17661c` (new) |
| Usage | 2,028,205 input tokens (1,877,632 cached), 14,678 output tokens (6,105 reasoning) |
| Event log | archived to the Drive (CRLF line endings); see `../drive-archive-manifest.json` |
| Verdict | `APPROVABLE WITH CHANGES`: two blocking items (1, sizing and criterion 1; 4, process and NR-R5), three changes (2, 3, 5) |

## What was applied (the two of us reached the verdict; Working mode, item 2)

| Item | Codex | Applied |
| --- | --- | --- |
| 1 | BLOCKING: row-level Clopper–Pearson on effective counts does not give the stated coverage; criterion 1 must count the six gates jointly on panel replicates, with S1, S2 and the defect bounds | Applied: §1 and §4 take its texts (panel replicates, α = 0.05/12, at least 107 per cell, not run if no size fits). Changed: the N1 and R1 bounds bind only if the opening comment so decides (a question of targets, the maintainer's); a = 1.5 for the joint pass and a = 1 for R1, from v0.5.16 D1 §2; N1, R1 and S2 re-score the same contrasts. The prep now sizes the panel criterion: about 150 replicates per cell (joint pass) or 1,500 (with N1), 346 or 3,459 CPU-h at the recorded one-curve-per-case cost |
| 2 | CHANGE: R6-dt reported only, defined on Panel R's `detrend_every_cadence` | Applied as written, and its baseline text |
| 3 | CHANGE: the derivative must include F1's weights g²/s² and the fit state | Applied as a definition (h is the gradient with the fit selections and clips fixed); the closed form goes to the specification, tested by finite differences. Checked: F1's contrast is the parities' weighted in-transit means (`screen_d5.py`, `_f1_box`) |
| 4 | BLOCKING: "pushed before" orders, three Codex rounds and a mandatory blind review breach Process diet 2 item 1; NR-R5 needs the committed tallies | Applied: no push orders, one Codex round per question, NR-R5's text with `s3-result-r.json`. **Declined in part:** the blind review stays, as the maintainer's commission in block CW (a rule and threshold change), before the measurement; it no longer gates execution and is not the freeze review of ROADMAP.md item 6. Codex's dissent stands for the opening comment |
| 5 | CHANGE: stops, caps, post-result text, a and b on Panel R | Applied its texts; kept the block's sentence that the maintainer decides between reformulating #224 and pausing, and the a > 1.5 limit (without a per-class a on Panel R) |

No second round was run (the block asked for one).
