# A05 and A04: the corrections from the external audit (block HN, 2026-12-12)

Labels: exploratory; `method_status: not_validated`; battery v0.5: WEAKENED; does not meet D1, D2, D4, T2a.

The findings: [external audit](../../../plans/audit-2026-12-12-external/README.md). No named execution ran, and no
tool of the bundle ran on the author's repository, the PDF or E3's transcription. The controls are synthetic, except for two checks of
records: one compares the manifest with E1's recorded table, and one reads the first attempt's entries of the run log.

## Controls, before and after
### The findings A04 and A05
The same two test files, run against the tools of `ffc9f462ff3172358a1b1074817e76d0c21f1f17` (before) and against the corrected ones (after: the
commit that adds `round-review-hn/`, named in the report's commit list and in the approval request). Counts
from JUnit; each case, with the message of its failure before, is in [controls.csv](controls.csv).

| Finding | Cases | Before: failed | Before: passed | After: failed | After: passed |
|---|---|---|---|---|---|
| A04 | 6 | 6 | 0 | 0 | 6 |
| A05 | 31 | 28 | 3 | 0 | 31 |
| other | 322 | 0 | 322 | 0 | 322 |
| all | 359 | 34 | 325 | 0 | 359 |

- **Failed before** is what shows a finding corrected. Four A05 cases and two A04 cases fail before because the entry or the
  summary had no such field (`consumption`, `earlier_executions`, `tokens_sha256`); the others because of what the tool did.
- **A05, passed before** are guards: the first attempt's own entries still stop nothing, a known use over a limit is no
  stop, and a readable folder has the same files and sizes.

### The findings of this block's own review
[round-review-hn](../round-review-hn/README.md), findings 1 to 5. Before: the tools of `38aadf2d1cdbf491253cfaae27d3b03b1aad69ef`.

| Finding | Cases | Before: failed | Before: passed | After: failed | After: passed |
|---|---|---|---|---|---|
| HN-1 | 1 | 1 | 0 | 0 | 1 |
| HN-2 | 6 | 6 | 0 | 0 | 6 |
| HN-3 | 9 | 9 | 0 | 0 | 9 |
| HN-4 | 2 | 2 | 0 | 0 | 2 |
| HN-5 | 1 | 1 | 0 | 0 | 1 |
| all | 19 | 19 | 0 | 0 | 19 |

Three of the six HN-2 cases show the matching inputs of each execution, which the entries did not hold before. One of them takes E3b through the
recorder whole, on synthetic pages of the 54 rows.

## A05: what changed in `record.py`
- **Three states** for what an execution used, from its two entries: `known`, `unknown` (the CPU time, the folder or, from E1b on, the
  phase's folder and the three disk parts is not a finite number of at least zero, an output is missing after exit code 0, or the entries are
  not one pair) and `interrupted` (no after-entry, or `interrupted` says why it does not count). Only `known` lets the next execution start (C-26). The after-entry holds its own state (`consumption`) and what
  failed (`not_measured`); the before-entry holds the state of the earlier ones.
- **A sum is whole or `null`.** The CPU time used, the folder and the disk parts are never added up with a part missing.
- **The folders are listed with `os.scandir` and `os.lstat`,** and every error is raised. `Path.rglob` passed over a folder it could not read.
  A link counts as itself and is not followed; the folders measured here hold none.
- **An overrun is not an unknown use:** it is in `over_a_declared_limit`, and stops nothing by itself (OPEN-V0525, item 10).
- Measurement only: no guard, hard limit, reservation, recovery or automatic repetition was added.

Read on the real folders, names and sizes only: the new listing gives the same count and total as an independent `os.walk` that raises its
errors. On the real run log, the three pairs of entries are `known`, the CPU time used is 5.546 s, and E1b would not be refused. The numbers
are in [comparison.json](comparison.json).

## A04: what changed
- **Between the recorder and the execution** (the review's finding 2): they read the files apart, so each execution's own record gives the SHA-256 of
  the bytes it used (the pins, the manifest, `tokens.csv`, the author's script and files, the preprint). The after-entry holds them, names each
  one that is not the before-entry's, and then counts as not completed (C-36: a change during the run is detected). The Python files of the
  bundle are hashed before the start, and are not compared again: Python loads them.
- `audit_b/audit_checks.py` and `revalidation/page_check.py`: the pins, the manifest and `tokens.csv` are read once each, and the same bytes
  are hashed and parsed. The SHA-256 of the pins is in both `summary.json` files; that of `tokens.csv` is in E1b's `summary.json`
  and in the first event of E3b.
- **Also, not named by the audit:** `inputs.py` (E2b) and `record.py` read the manifest twice, in the same way. They are corrected too.
  `compare/c1.py`, `files_named`, takes the manifest's bytes instead of its path: its only change.
- On the synthetic script and pages, the tools of `ffc9f462` and the corrected ones write the same `table.csv`, `rows.csv` and
  `transcription.jsonl`, byte for byte, and the same input record apart from the new fields ([comparison.json](comparison.json)). `pdf_pages.py`, `grammar.py`, the manifest, the pins and `tokens.csv`
  did not change, so E3b's transcription is expected to have E3's SHA-256,
  `d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5`.
