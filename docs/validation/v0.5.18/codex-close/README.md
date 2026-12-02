# v0.5.18 block DB: the Codex check round on the closing records

Labels: `exploratory`, `method_status: not_validated`. CLOSE-V0518
([#218, comment 7362198766](https://github.com/klucilla/refute/issues/218#issuecomment-7362198766)),
item 6; block DB ([#218, comment 7362215521](https://github.com/klucilla/refute/issues/218#issuecomment-7362215521)),
step 4: one Codex round, a check only, on the stored gate, the 120 committed NR-R5 per-star records
and the report's dated correction.

| | |
| --- | --- |
| Reviewed | `5fdb40ddcf81bf85c47da5115f1904f052af2849` (the diff from `96776473`), in a clean detached checkout |
| Prompt | [`prompt.md`](prompt.md), 4,202 bytes, SHA-256 `919c1ac0ce6cc8e4f216911034b324ade1bec908d850ce0a9c50921720d0e52c` |
| Answer, unchanged | [`answer.md`](answer.md), 4,046 bytes, SHA-256 `90fff70f2a1ed3723a925f31dc707a104c3df9635acb23533bcdfa7948093446` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23925-61f0-71a1-bd71-0bcdc4f8c5a7` (new) |
| Usage | 673,964 input tokens (589,568 cached), 8,015 output tokens (1,970 reasoning) |
| Verdict | `FIX_REQUIRED`: five wording fixes |

Codex checked:

- the 120 blobs against `nrr5/run-0005-manifest.json`: path, bytes and SHA-256, 1,945,811 bytes;
- the gate answer's and prompt's SHA-256, and that the prompt regenerates from the template at
  `96776473`;
- the eight counts and the quiet red intervals against `nrr5-recount.json`, and the rule against
  `s3-result-r.json`, with each arm's reading;
- the four phi = 1 figures, and `binding_above_cap` false;
- the statements about `nrr5_recount.py` and `sim18.py`;
- the deleted-path totals;
- that the nested `.gitattributes` applies only to `nrr5-stars/**`;
- that the approved report, the hashed JSON files, rules, thresholds, case lists, `src/` and the
  dependencies are unchanged.

**Applied, all five, with Codex's text:**
1. The record: the size check is attributed to block DB (CLOSE-V0518 gives the SHA-256, not the
   size).
2. The record: "The gate thread ID is unavailable in the recorded handoff."
3. The translation's CI sentence: "All completed jobs had succeeded".
4. The correction, §2: "The binding part with its reserve would still exceed that budget even after
   all R6-dt work was trimmed."
5. The correction, §5: the link targets `nrr5-stars/`.

The fixes change no rule, threshold, case list or number, so they do not go back to Codex (Process
diet).
