# The round's final review of the v0.5.28 charter (2026-12-18)

One pass, a new Codex conversation, `01a2892c-2a17-74c1-8e1d-310ec3c5ee68` (read from its events file), never resumed, gpt-6.3-astra, effort high, sandbox read-only, on a
clean clone of `601072b64c6cc53dadfad356d11739b4589dd4ac`, with a short prompt, as the maintainer asked. Tokens: 157,331 input (130,623 cached) and 1,288 output.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 1,174 | `255c9e061e8643e852ec93dcdf9df20afc3951ada8ca8e32f82d7a4eb2a41c80` |
| [`answer.md`](answer.md) | 2,741 | `1a963f63219bb31e92ccdc06d0996f6b621848d574dfe7ccaf572979510c0dc9` |

**Answer: `3 BLOCKING FINDINGS`**, one not blocking. Each was corrected once, as the maintainer's block message allows, in the commit that stores this review; the evidence is
that commit's diff of `docs/plans/v0.5.28-charter.md` (documentary findings, Convergent reviews, item 2). There was no second pass.

| # | Finding | Correction |
|---|---|---|
| B1 | RR1, run in `calibration/v0.5.27/`, writes `inputs.json` there (`inputs.py:263`), so X1's check of the bundle against `V` would refuse | RR1 runs from `.cache/v0528/rr1/`, with absolute paths to the clone's unchanged files |
| B2 | the log did not require the quantity and the 54 cases before X1, the summary did not say `post hoc` or link the log, and the outputs carry no labels | the before-entry names the quantity and the cases (by the manifest's SHA-256); every entry is labelled; the after-entry binds each private output by SHA-256; the summary says `exploratory` and `post hoc`, links the log and stands beside E1b, E2b and E3b |
| B3 | a failed RR1 stopped the phase but the criteria required both executions and a summary; "a difference" could mean a row; `comparator_errors` can come with exit code 0 | execution and integrity failures are told apart from rows that disagree; `comparator_errors` is read whatever the exit code; a skipped X1 is recorded; each criterion is assessed on its own; the summary is written whatever happened |
| (not blocking) | the cumulative caps, the Codex budget and the report's approval as stops | added to section 5's stops; the Codex budget is one pass, on the driver before X1 (section 4) |
