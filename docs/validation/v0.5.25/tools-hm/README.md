# HL-1 to HL-6: the corrections of the Part 1 tools (block HM, 2026-12-12)

Labels: exploratory; `method_status: not_validated`; battery v0.5: WEAKENED; does not meet D1, D2, D4, T2a.

The findings: [backlog](../../../backlog/v0.5.25-round-review-findings.md). Synthetic controls only: no named execution
ran, the PDF was not read, and no tool ran on E3's transcription. Seven recorded lines of that transcription were read again
by eye for HL-6 (run log, `dev-read-6`).

## Controls, before and after
### The findings HL-1 to HL-6
The same two test files, run against the tools of `b668e276fda965e48868a5bb626375203fd0bdcb` (before; `audit_b/` was a copy of
`audit/`) and against the corrected ones (after: the commit that adds `round-review-hm/`). Counts from JUnit; each case is in
[controls.csv](controls.csv).

| Finding | Cases | Before: failed | Before: passed | After: failed | After: passed |
|---|---|---|---|---|---|
| HL-1 | 8 | 5 | 3 | 0 | 8 |
| HL-2 | 11 | 10 | 1 | 0 | 11 |
| HL-3 | 34 | 27 | 7 | 0 | 34 |
| HL-4 | 2 | 2 | 0 | 0 | 2 |
| HL-5 | 3 | 3 | 0 | 0 | 3 |
| HL-6 | 15 | 2 | 13 | 0 | 15 |
| other | 241 | 5 | 236 | 0 | 241 |
| all | 314 | 54 | 260 | 0 | 314 |

- **Failed before** (the first number) is what shows a finding corrected. HL-5: the before-entry had no SHA-256 of the files read from
  the repository, no approval, and the after-entry no CPU time from before the job object.
- **Passed before** is a guard: a case that had to stay as it was (for HL-6, each ambiguous layout stays `unresolved`).
- The pages are synthetic. Those of HL-6 have the proportions of the page around C1-33. One HL-1 control is a check of records: it
  compares the manifest with E1's recorded table.
- The other failures before are the tests that follow from HL-1 and from the new names of the executions.
- HL-6: each sign of the rule was also taken out, one at a time, in a scratch copy; every time at least one guard failed.

### The findings of this block's own review
[round-review-hm](../round-review-hm/README.md), findings 1 to 4. Before: the tools of `b9881e5d9a87f036a439b740fd6166ae4c8224e0`.

| Finding | Cases | Before: failed | Before: passed | After: failed | After: passed |
|---|---|---|---|---|---|
| HM-1 | 2 | 2 | 0 | 0 | 2 |
| HM-2 | 2 | 2 | 0 | 0 | 2 |
| HM-3 | 3 | 2 | 1 | 0 | 3 |
| HM-4 | 1 | 1 | 0 | 0 | 1 |
| all | 8 | 7 | 1 | 0 | 8 |

## Rows changed in the manifest
`c1_manifest.csv`: SHA-256 `4605d04e29666a64b5d5251c6503c331f6340997a5bc781b43c42a9f41be298e` before,
`9d7ec59c77eeb3852e3447938ce781e0cd876fb45ff850eb3bc24f963a294225` after. Only the predicate changes, in three rows. Charter section
4.3, step 2, takes the author's comparison, `abs(found - paper) <= 0.0 * abs(paper) + 1e-12`, which is `rel:0.0`.

| Row | Before | After | Why step 2 applies |
|---|---|---|---|
| C1-08 | `exact` | `rel:0.0` | the page prints a relation, "one more pair", not the number 253 |
| C1-22 | `exact` | `rel:0.0` | 41 540 ends in a zero: the printed token has several readings |
| C1-29 | `exact` | `rel:0.0` | 2000 ends in zeros: the printed token has several readings |

C1-02 (1065, 1028, 240) also has a token that ends in a zero. It stays `exact`: the author compares two lists with `==`.
The other `exact` rows take the printed token (step 1). For those that compare two numbers, E1b's table records that the author
allows 1e-12 more.

## What else changed
- **E1b stops on a manifest change:** the new audit's exit code is 1 if its rule gives another predicate, scale or value than the
  manifest, so that no correction comes after the approved manifest.
- **`record.py`:** E1b, E2b and E3b, with the approval's number in the log. It starts at the approved commit even if a later commit of a
  record is on `main`. It refuses what it refused before (a second entry, the order, the CPU time left, a clone that is
  not clean or not pushed). It now also writes an entry for a failure to read or to measure, and counts it as not completed.
- **`pdf_pages.py` and the transcription's format did not change,** so E3b's transcription must have E3's SHA-256,
  `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5`.
