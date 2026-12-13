# E1b: the audit of the author's 54 checks, second attempt (block HO, 2026-12-13)

Approved by RERUN-V0525, item (a) ([#218, comment 7673938630](https://github.com/klucilla/refute/issues/218#issuecomment-7673938630),
[stored](../rerun-v0525-body.md)). E1b ran once, from a clean clone of `96f8ddf408ccb90b57b8f9db1bf33495ce9baf5a`, after that commit's full
CI passed ([run 49034196409](https://github.com/klucilla/refute/actions/runs/49034196409)). Its entries are in
[`../run-log.jsonl`](../run-log.jsonl). Nothing of the author's ran and no manifest expression was evaluated. [E1](../e1/README.md), the first
attempt, stays as it is.

- [`table.csv`](table.csv), SHA-256 `ff5a8ce39a058aaec26c57fa76a81940f3d0d59e07a2b74d7b91408bacddc47d`
- [`summary.json`](summary.json), SHA-256 `6af7b918b2c2d6d5acdb51e39d1de9193ec56e0ea13bf0a5d07ab0efbd658266`

Both are E1b's own bytes. They quote the author's script (`check_paper_numbers.py`, MIT; source:
[`v0.5.22-charter-sources.md`](../../../plans/v0.5.22-charter-sources.md), section 1).

## Outcome
**Passed:** exit code 0, 54 checks and 54 rows, one to one; **0 `unresolved`**; no change asked of the manifest
(SHA-256 `9d7ec59c77eeb3852e3447938ce781e0cd876fb45ff850eb3bc24f963a294225`). 8 rows equivalent, 46 justified translations.

## Against E1
E1 had 24 equivalent rows and 30 translations. The author's script is the same file; the table is more exact about it:
- **The author's 1e-12.** In 21 rows with an `exact` predicate the table now says that the author's comparison of two numbers allows 1e-12 and
  Refute's allows nothing (HL-1). 16 of them were "equivalent" in E1. In C1-08, C1-22 and C1-29 the predicate is now the author's own,
  `rel:0.0`.
- **C1-49:** the table shows the author's comparison of two truth values, and why it is an equality.
- **The four rows that E1 changed** (C1-08, C1-39, C1-46 and C1-48) now agree with the manifest.
- In 20 rows the printed token's precision stands in place of a tolerance of the author's, as in E1.

## Limits carried (charter, section 2)
- v0.5.22: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'
- v0.5.23: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'
- v0.5.24: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'
- "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".
  This is not a blind confirmation.
