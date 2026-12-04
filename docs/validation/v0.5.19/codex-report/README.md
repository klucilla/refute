# v0.5.19 block DQ: Codex on the phase report

Labels: `exploratory`, `method_status: not_validated`. Block DQ, step 5 (END-V0519, #218 comment
7425888757; #224): one Codex round on the draft phase report `docs/reports/v0.5.19-report.md`
(facts, numbers, hashes, links). This is budget round 26 of 30 (charter amendment 1); 4 remain.
Codex ran read only (sandbox read-only), on CPUs 8 to 31, through
`.cache/v04/tools/codex_affinity.ps1 -Workdir`, in the clean detached checkout
`.cache/v0519dd/codex-co` at the commit named below, in a new thread.

| Round | Reviewed | Prompt | Answer, unchanged | Verdict |
| --- | --- | --- | --- | --- |
| 1 (budget 26) | `0008e38dd648b252b0eaccb5a74f8ae4dd2e4e30` | [`prompt-r1.md`](prompt-r1.md), 2,709 bytes, SHA-256 `615d8eab6e01061d68b639081a4d369ef7a290a96ead82264e7a94dc1a3446e7` | [`answer-r1.md`](answer-r1.md), 7,263 bytes, SHA-256 `310b5d6b9ce7cfaaa7cb2fda8332a20dd843aae0eeb76b20bd6cd144605df7f6` | `FIX_REQUIRED` (11 blocking, 1 non-blocking) |

Thread `01a2432f-2ed3-72c1-837b-6fe694a824e7`. Usage as the run reports it: 1,425,669 input tokens
(1,302,016 cached), 9,593 output (2,075 reasoning).

## Applied

All twelve findings were applied to the report, with Codex's replacement text, in the commit that
stores this record. None changes a criterion's status: Codex found criterion 1 `not run` as §5 and
END-V0519 give it, and criterion 2 `met` supported by the cited evidence. Two adjustments to
Codex's text:

- Finding 3: the CONSULT2-V0519 sentence follows Codex's text; PROBE-V0519, item 1, is named as the
  record of the withdrawn catch-all (Codex's record for it, `probe-v0519.json`, line 11).
- Finding 11: the replacement lesson keeps the heading word "Proportionality", the theme block DQ
  asked the lessons to cover, and the lessons were renumbered.

No second round was run (block DQ allows one); the fixes change no rule, threshold or case list.
