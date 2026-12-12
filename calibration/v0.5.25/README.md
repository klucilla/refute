# Bundle of v0.5.25: the 54 rows of claim C1, before any run

Charter: [v0.5.25-charter-r2.md](../../docs/plans/v0.5.25-charter-r2.md), section 4. Conditions:
[v0.5.25-conditions-r2.md](../../docs/plans/v0.5.25-conditions-r2.md). Standard library and `git` only; nothing
downloads, and the author's script is never imported or run. It comes from `calibration/v0.5.24/` at
`d89fceab`, without its launcher.

| File | What it is |
|---|---|
| `c1_manifest.csv` | the 54 rows. v0.5.24's file until E1; then changed only where E1's table says so |
| `pins.json` | the pinned commit, script, preprint and manifest |
| `audit/audit_checks.py` | **E1.** The author's 54 `check(...)` calls, parsed with `ast.parse`, against the rows |
| `inputs.py` | **E2, E4.** The cached repository and preprint against the pins |
| `revalidation/page_check.py` | **E3.** Writes the transcription of pages 1, 2, 3, 6 and 7, then matches the rows |
| `revalidation/pdf_pages.py` | the page reader: glyphs with place, size and baseline; lines, levels and gaps |
| `revalidation/grammar.py` | the grammar of a printed number, the same for an excerpt and for the page |
| `revalidation/tokens.csv` | each row's value tokens, marked with `[ ]` in its printed form |
| `compare/c1.py` | the evaluator. It evaluates nothing before the lock |
| `record.py` | runs one named execution once, between its two entries in the run log, and measures it |

## Rules these files apply
- **Predicates** (charter, section 4.3): the printed token first; where it has several readings (an integer that
  ends in zeros) or prints a relation, the author's literal and comparison; else `unresolved`. An integer that does
  not end in zeros is `exact` where the author compares it exactly (a count), and otherwise a value rounded to
  the unit. `rel:<tol>` is the author's comparison, `abs(found - paper) <= tol * abs(paper) + 1e-12`.
- **The page:** a row is found by its context alone. Its tokens are whatever complete tokens stand there, and
  only then compared. A token that its neighbours, a line end or an unknown glyph leave open is `unresolved`.
- **`before` in `tokens.csv`:** C1-11 and C1-13 cite the same words on page 2 ("the numbers become ..."). For C1-13
  the column holds the words printed just before its excerpt. Found with synthetic pages made from the manifest's
  own excerpts; the words come from the page text v0.5.24 recorded.
- **Limits of the page reader:** it reads the page's own text. Text inside a figure or turned text is counted, not
  read. A structure it does not follow stops E3 with an error; it guesses nothing.

Tests: `tests/test_v0525_c1.py` (C-09, C-18, C-06) and `tests/test_v0525_pages.py` (C-07), all synthetic.
