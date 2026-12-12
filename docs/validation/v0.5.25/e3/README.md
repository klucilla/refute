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

## What a second attempt would need (not approved, not started)
The maintainer's approval in #218, with the reason above and this procedure: one rule in `grammar.py`, that a point at a
line's end is not a decimal point when the next line does not follow it in the same paragraph (the drop between
the two lines is larger than the text's own line spacing; here about 24 points against 12.5); paired controls (a numbered title after the
gap matches; a digit on the paragraph's next line stays `unresolved`); full CI; then E3's command again, once, on all 54
rows, with both results kept.
