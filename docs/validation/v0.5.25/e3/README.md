# E3: the page check (block HL, 2026-12-12)

E3 ran once, from a second clean clone of `3de83af36d68490354c66434a368d905ce00fbf8`, after E2 passed. The C-07 controls passed in
that commit's CI ([run 48942796580](https://github.com/klucilla/refute/actions/runs/48942796580)). Entries:
[`../run-log.jsonl`](../run-log.jsonl).

## Outcome
54 rows looked for: **53 matched, 1 `unresolved` (C1-33)**. So E3's exit code is 1, criterion 1 is unmet and **the lock stays
stopped** (charter, section 9; OPEN-V0525, item 4). The result stands as it came out; nothing was run again.

| File | What it is | SHA-256 |
|---|---|---|
| [`rows.csv`](rows.csv) | per row: page, line, tokens, the glyphs of its lines, outcome, reason | `822b0b1633056321a9a52690c27804f47d0d909709f342831ec8acfad422fc35` |
| [`events.jsonl`](events.jsonl) | the order: inputs verified, transcription fixed and hashed, matching | `d913fa0314a6b87126d9a18cc4200fde478edb41bbd123270ca8102542a80950` |
| [`summary.json`](summary.json) | counts | `e554fd29e9dccb18563e8b914b98c21e49750c069a7c6a797e4dc827650786b1` |
| `transcription.jsonl` (private, `.cache/v0525/e3-out/`) | the glyphs of pages 1, 2, 3, 6 and 7 | `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5` |

The first three are E3's own bytes. `rows.csv` quotes the preprint (CC BY 4.0; source:
[`v0.5.22-charter-sources.md`](../../../plans/v0.5.22-charter-sources.md), section 1). Every glyph had a width and a
character. `from_top_percent` is empty in all rows: the page box was not on the page object itself. The line numbers
stand in its place.

## C1-33
The context is at one place, page 6, text line 27, and the token there is the excerpt's: `8 × 10^{−5}`. The reason is "a token in
doubt: a decimal point and a digit after it". The sentence ends there with a full stop, and the next text on the page is the title of
section 3.3, which starts with a digit. The matcher treats a point and a digit across a line end as a possible
decimal continuation, as C-07 asks ("an ambiguous continuation"), and it has no rule for a paragraph's end. The
synthetic controls had no sentence end followed by a numbered title. This was read in the recorded transcription, after E3.

## Known defects of the matcher (round review, 2026-12-12; [findings](../../../backlog/v0.5.25-round-review-findings.md))
Two ways to match a wrong number, shown on synthetic pages or by reading: a minus sign tight between a comma (or `;`, `:`) and the
first digit, when the excerpt starts at the number; and an exponent that goes on in a line far from its own. By reading `rows.csv`,
no recorded row is such a case: no value has a sign tight before it, and the two exponents (C1-33, C1-43) stand whole
on one line. The maintainer's read of the page covers the same 54 values.

## What a second attempt needs (not approved, not started)
The log refuses a second E3, and OPEN-V0525 counts one. So it needs, in #218: the approval of a second attempt with its own names
in the log, the corrected tools, and the count of executions raised. The two defects above are corrected first, each with a synthetic
control that fails before and passes after. For C1-33 the rule still has to be written: a larger gap between lines
(here about 24 points against 12.5) does not by itself show the end of a paragraph, and the grammar does not receive the
heights today. An ambiguous gap must stay `unresolved`, with its own control. Then full CI, one run over all 54 rows, and
both results kept.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
