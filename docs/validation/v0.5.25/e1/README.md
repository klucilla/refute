# E1: the audit of the author's 54 checks (block HL, 2026-12-12)

E1 ran once, from a clean clone of `1b4c80f282cec958c75e4ca286e2bdd50a359672`, after that commit's full CI passed
([run 48938121141](https://github.com/klucilla/refute/actions/runs/48938121141)). Its entries are in
[`../run-log.jsonl`](../run-log.jsonl). Nothing of the author's ran and no manifest expression was evaluated.

- [`table.csv`](table.csv), SHA-256 `7ce2a86fe0e6ab95ade552cd4b1de6014ad3b01168c3d50f1655f02368a970a9`
- [`summary.json`](summary.json), SHA-256 `9befc4372bb4cfaae2cfeb32dc352e1169c6a63b8f6313004d0fca62d274e2f1`

Both are E1's own bytes. They quote the author's script (`check_paper_numbers.py`, MIT; source:
[`v0.5.22-charter-sources.md`](../../../plans/v0.5.22-charter-sources.md), section 1).

## Outcome
Complete: 54 checks, 54 rows, one to one. 24 rows equivalent, 30 justified translations, **0 unresolved**.

## The manifest, corrected
Four rows change, each as the rule of charter section 4.3 gives it. The other 50 keep their bytes. The manifest's
SHA-256 goes from `c3b4a925793d7160de15ce38707ad049acae32c442ba46138633434cf5e7a9be` to
`4605d04e29666a64b5d5251c6503c331f6340997a5bc781b43c42a9f41be298e`, and `pins.json` names the new one.

| Row | Field | Before | After | Reason (step 2: the author's check, as it is) |
|---|---|---|---|---|
| C1-08 | expression | `plan/bound_pairs` minus `elbadry/bound_pairs` | `J('s3_summary.json', 'plan', 'bound_pairs')` | "one more pair" is a relation to the 252 of C1-06; line 55 checks the first pass itself |
| C1-08 | value | `1` | `253` | line 55's literal; 252 + 1 |
| C1-39 | predicate | `sig:3` | `rel:0.001` | 6450 ends in a zero, so its precision has several readings; line 104's tolerance |
| C1-46 | predicate | `sig:2` | `rel:0.05` | 780, the same; line 118's tolerance |
| C1-48 | predicate | `sig:1` | `rel:0.05` | 300 000, the same; line 120's tolerance |

## Rows looked at and kept
- **C1-23:** 99.6% has one reading, so the printed token decides (step 1): `round:1` on the fraction times 100. The
  author's own check is another one (0.996, relative tolerance 0.0005), and the table says so.
- **C1-49:** the two printed signed bounds, 0.04 and 0.39, both included, which is the author's comparison. The printed
  0.17 is not compared.
- In 20 rows the printed token's precision stands in place of a tolerance of the author's (`author_check_differs`).

## Known defects of the audit (round review, 2026-12-12; [findings](../../../backlog/v0.5.25-round-review-findings.md))
The table stays as it came out. (1) The author's comparison of two numbers allows 1e-12 even at tolerance 0; `exact`
does not, and the table does not say so. In C1-08, C1-22 and C1-29 the predicate comes from step 2, which asks for the
author's comparison as it is. (2) The tool takes a tuple for a list, and would propose a new expression, not `unresolved`,
for a check replaced by another one with the same expected value. The table quotes every expression of the script, and
none is a tuple; the script is bound by its git blob. C1-08 is the only row whose expression differed from the manifest's
(`expression_equal`), and its reason is in the table above.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
