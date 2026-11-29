# Codex, block BL5: one check round on Part R's result (read only)

You are a read-only reviewer of the repository at C:\Projetos\refute (branch main, HEAD
ba3d26e848ae01f65e2d3a43164e5ded247b2f19). Do not edit, run, download or write anything. This is a
check, not a decision: the result is the frozen rule's output, and nothing will be adjusted
whatever you find. Report only what the records show.

## What ran (v0.5.13, step 3, #224, Part R; the maintainer's single approval on #218, comment 7262979454)

1. The approval records: `docs/validation/v0.5.13/step3/prereg-approval-screen2.json` and
   `prereg-approval-chain2.json` (commit 3ae2f350), before any MAST access.
2. The screening rerun, measurement `v0513-s3-screen-2`, unit `s3-screen-r6`, part-1 only
   (complete), on `manifests/s3-screening-manifest-3.json`. Its output is the selection log
   `manifests/s3-screening-log-2.json` (evidence commit 9374daa9, pushed alone). Its receipt is
   `order-proofs/46c8d665707c774db78dc324a033b730b6a4946456b2bc85b4bd9b488f710ca1.v2.json`.
3. Manifest R, `manifests/s3-manifest-r.json`, unit `s3-panel-freeze` (evidence commit b7000432,
   pushed alone). Its receipt is
   `order-proofs/fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391.v2.json`. The
   evidence commit's message records, before the run, the 23 non-evaluable slots.
4. The panel, unit `s3-panel-run`, once. Its marker is
   `step3/panel/s3-panel-run-consumed-2ee870177a16d98b.json`.
5. The decision, unit `s3-panel-decide`: `step3/s3-result-r.json` (commit ba3d26e8),
   `panel_passes` false.

The meter's journal is `docs/validation/v0.5.13/log.jsonl`. It holds the `before` and `after`
entries of every launch: units `s3-approval`, `s3-screen-r6`, `order-proof-v2`,
`s3-panel-freeze`, `s3-panel-run` and `s3-panel-decide`. The tools are
`docs/validation/v0.5.13/tools/s3_screen.py` and `s3_panel.py`, and the units are under
`docs/validation/v0.5.13/units/`.

## Questions (answer each with yes, no or cannot tell, and the file and line you read)

1. Order. In git history, is the order the approval records commit, then the selection log's
   evidence commit, then manifest R's evidence commit, then the result commit? Does the journal
   show the panel's single `s3-panel-run` launch after manifest R's `order-proof-v2` launch?
2. Single use. Is there exactly one `before` entry of unit `s3-panel-run`, with no `--approval`
   and no `--retry-of`, an `after` entry with exit 0, and no other launch of it?
3. Selection. Does `s3-screening-log-2.json` have `shortfall` {} and 20 quiet and 20 active
   distinct TICs? Are the stars of manifest R exactly those 40, in the log's selection order?
4. The non-evaluable slots. Are exactly 23 planned slots of manifest R non-evaluable: 2 of TIC
   67512645 (quiet) and 21 of TIC 100267480 (active)? Is the stress case of 100267480 also
   non-evaluable? Does the result's `not_assessed` for null and red (quiet 2, active 21) match?
5. The rule. Does `s3-result-r.json` apply `s3_panel.py`'s frozen rule as written? Per class,
   null at most 3 of 1,000 with zero not_assessed, and red at least 937 of 1,000 with zero
   not_assessed. Is `panel_passes` false for both classes, given null 51 and 79, red 972 and 976,
   and not_assessed 2 and 21? Would it be false on the null alone, with the not_assessed set
   aside?
6. Labels and limits. Does the result carry `exploratory` and `method_status: not_validated`,
   the declared limits, AM2's limit and S2's four limits? Does any text in the result, or in the
   commit messages of 3ae2f350, 9374daa9, b7000432 and ba3d26e8, describe the result as a
   validation, a confirmation or a discovery?

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`, about whether the recorded
result is what the frozen chain produced. List any blocking finding first.
