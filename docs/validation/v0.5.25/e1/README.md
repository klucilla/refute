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
