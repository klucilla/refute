# End-of-round review of block HO (2026-12-13)

One pass, read-only, of `96f8ddf4..cb0d53eaa835ec99ea4ed2b837ed9298852790a4`: Codex (`gpt-6.3-astra`, effort high, sandbox read-only, thread
`01a26fca-e3d8-7753-831b-8693b990f766`). The [prompt](prompt.md) and the [answer](codex-answer.md) are stored as given, except for the end
of the file. It found nothing on the three executions' results, and it asked for no change to the tools.

| # | Finding | Codex | Done |
|---|---|---|---|
| 1 | the reading sheet, table (b): a "yes" was allowed on either the same question or a fair transformation, so a disagreement with one part could be answered "yes" | blocking | fixed: "yes" only with agreement on the data, the expression, the test and each transformation; the same in the draft of the comment |
| 2 | table (b): the author's default tolerance was called `exact`, though it allows 1e-12 between two numbers | non-blocking | fixed: `0.0 (default)` |
| 3 | table (a) gave E3b's outcome before the reading, and asked nothing about what follows C1-33's exponent | non-blocking | fixed: the outcome comes after the table, and the comment asks what stands after the exponent and on the line below |
| 4 | `J` and `ROWS()` refuse inputs that the author's loaders accept (a repeated key or column, `NaN`, a row of another length) | non-blocking | fixed: stated in their two rows |
| 5 | `e2b/README.md`: the expressions name ten files; the eleventh is `SHA256SUMS` | non-blocking | fixed |

The corrections were not read by a second review: this block has one pass. They change [`reading-sheet-b.md`](../reading-sheet-b.md) and
`e2b/README.md` only; no output of E1b, E2b or E3b changed.
