# E3b: the page check, second attempt (block HO, 2026-12-13)

Approved by RERUN-V0525, item (a) ([#218, comment 7673938630](https://github.com/klucilla/refute/issues/218#issuecomment-7673938630),
[stored](../rerun-v0525-body.md)). E3b ran once, after E2b passed, from a third clean clone of
`96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a`, whose controls passed in its full CI
([run 49034196409](https://github.com/klucilla/refute/actions/runs/49034196409)). Entries: [`../run-log.jsonl`](../run-log.jsonl).
[E3](../e3/README.md), the first attempt, stays as it is.

## Outcome
**Passed:** exit code 0. 54 rows looked for, **54 matched, 0 `unresolved`**. The transcription has E3's SHA-256, as the approval asks.

| File | What it is | SHA-256 |
|---|---|---|
| [`rows.csv`](rows.csv) | per row: page, line, tokens, the glyphs of its lines, outcome, reason, the title after it | `9e70b4c02559931905ec0a31f2e11176fb859f82da306a16fcaaa018d0bb21f7` |
| [`events.jsonl`](events.jsonl) | the order: inputs verified, transcription fixed and hashed, matching | `5ed1f5dac723fdfc8441f4b2906ec8733b1f22f17329abf02bf26ce658b0a2a2` |
| [`summary.json`](summary.json) | counts, and the SHA-256 of what was used | `78183360d3695b81601a8b9527e55d8b6137851a68d1ca6f51e57ad24fae842f` |
| `transcription.jsonl` (private, `.cache/v0525/e3b-out/`) | the glyphs of pages 1, 2, 3, 6 and 7 | `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5` |

The first three are E3b's own bytes. `rows.csv` quotes the preprint (CC BY 4.0; source:
[`v0.5.22-charter-sources.md`](../../../plans/v0.5.22-charter-sources.md), section 1).

## C1-33, and what this result does not show
The other 53 rows have the page, the line, the tokens and the outcome of E3. C1-33 went from `unresolved` to `matched`, with the same
glyphs on the page: `8 × 10^{−5}.` Only the rule changed. The matcher now takes the numbered title on the next line ("3.3.") for a title,
and not for the decimals of the number, because the gap before it is 23.7 points against a usual step of 12.5 and its font is another one.
**That rule (HL-6) was written after E3, with the layout around C1-33 known. So E3b is not an independent test of it**, and the
maintainer's reading of the printed page is the check that does not depend on it.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
