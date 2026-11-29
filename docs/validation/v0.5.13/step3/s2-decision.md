# Step 3 (#224), S2: the decision record (block BF1, #218)

Labels: `exploratory`, `method_status: not_validated`.

**The rule** (manifest S2, frozen; correction 3, revision 4, section 7). In each of the ten cells:
- the null fails are at most 19 of 3,000, with zero `not_assessed`;
- the red-control fails are at least 281 of 300, with zero `not_assessed`;
- the white control is reported only.

**The run:** once, through `launch_v8.py`, with no argument, no approval and no retry. It was approved at
https://github.com/klucilla/refute/issues/218#issuecomment-7260069141 and recorded in
`step3/prereg-approval-synth2.json` (commit `c33ee7cb0f04ef4a8f1aab3d68fdb5d57a60d974`).
- 80 batches, none left, no refusal;
- 6,226.391 metered CPU-s.

**The result:** `step3/s3-result-s2.json`, written by `s3-synth2-decide` from the batch records only. Its committed blob's SHA-256 is
`e8da552e874cdc723d85a218a2c0e7d995b24f3bdd45b06199b6bb261a8b690d` (commit
`0877e2fad71ce43c8e0256392ab7f5e675ba9a3c`). It records `s2_passes: true`.

| Cell | Null fails (of 3,000) | Red fails (of 300) | White fails (of 300) | `not_assessed` |
| --- | --- | --- | --- | --- |
| U-ar1-0.0003-1h | 13 | 290 | 22 | 0 |
| U-ar1-0.0003-6h | 10 | 297 | 9 | 0 |
| U-ar1-0.001-1h | 7 | 294 | 3 | 0 |
| U-ar1-0.001-6h | 10 | 283 | 2 | 0 |
| B6-ar1-0.0003-1h | 10 | 289 | 25 | 0 |
| B6-ar1-0.0003-6h | 8 | 292 | 12 | 0 |
| B6-ar1-0.001-1h | 13 | 292 | 3 | 0 |
| B6-ar1-0.001-6h | 10 | 290 | 2 | 0 |
| B6-blocks-aligned-0.001 | 13 | 293 | 2 | 0 |
| B6-blocks-anchored-0.001 | 13 | 294 | 1 | 0 |

**The decision** (BF1, the maintainer's block): all ten cells pass, so **#224 advances to Part R**, the real panel of the approved step 3 plan. Part R runs under its own manifests and approvals:
- the screening manifest;
- the selection log;
- manifest R;
- the panel, run once.

Nothing was adjusted.

**What the result does not establish.** S2 passing is an engineering check of the corrected F1 on synthetic families. It is not a validation of F1, not a verdict on any claim and not a statement about real light curves.

**The limits S2's result carries,** in this record and in every later result that cites it: the four limits of revision 4, section 7 (item B3), recorded word for word in the result's `limits`:
- the aligned-block cell's shared grid origin;
- the white-only regression, unmeasured;
- the cap's declared limits;
- the calibration, unestablished for other block phases.

The result also carries the known risk (AW2) and the earlier attempts: Part S (failed), AU3 and AV1 (exploratory, post hoc).
