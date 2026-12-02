# The v0.5.17 consult: the record

Labels: `exploratory`, `method_status: not_validated`. Stored under the maintainer's block CS (#218,
block recorded in [comment 7330036898](https://github.com/klucilla/refute/issues/218#issuecomment-7330036898)),
step 2. A language-model opinion, run by the maintainer's adviser; its numbers are exploratory
arithmetic on a synthetic model, not verdicts of Refute's deterministic code. Nothing here changes a
verdict, a limit or a record.

| | |
| --- | --- |
| The answer, unchanged | [`answer.md`](answer.md), 14,897 bytes, SHA-256 `18e10570adfbb02c16b62155a88cafb0ff42cc93e00ffa3c460c8e864b571529` (Brazilian Portuguese); copied byte for byte by `docs/validation/v0.5.12/tools/store_file.py` from the adviser's file `.cache/v0517/consult/answer.md`, after its SHA-256 and size were checked against the values the maintainer gave in block CS |
| English translation | [`answer-translation-en.md`](answer-translation-en.md), by the agent; the original prevails |
| Model | Fable 5.2 (`claude-fable-5-2`), one read-only session run by the adviser, about 241,000 tokens |
| Base | `main` at `200940fc25bb1db3996aa03d412eb27b04541eee` (the v0.5.16 close) |
| Asked by | the maintainer, in chat on 2026-12-01: whether "more stars, fewer measurements per star" should be #224's next step |
| Verdict | **`PURSUE_MODIFIED`**: one short sizing round with thresholds derived under the correlated model and balanced margins at N ≈ 2,000 rows per class; stars per class as a secondary variable (20, 40, 60, 100) under stress scenarios; a corrected yardstick; the prospective pool's eligibility rule in the same charter; a single attempt; a red-noise-aware F1 (a correction 5) as the work that sizing does not replace |

The consult's scripts ran in the adviser's own `/tmp` (outside the repository) and are not stored
here. Its recommendation is the basis of the draft charter `docs/plans/v0.5.17-charter.md`; it binds
nothing until the maintainer approves a charter.
