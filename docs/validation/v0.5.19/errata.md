# v0.5.19 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

Both entries are `exploratory`, `method_status: not_validated`, and post hoc.

- **2026-12-05, block DR (CLOSE-V0519, item 5; gate finding A3).** These entries replace the
  placeholder line "(No entry yet.)". They record in-place corrections that were made without an
  entry at the time:
  - **The report** (`docs/reports/v0.5.19-report.md`), then a working draft: `0b715443` applied
    Codex's twelve findings of the report round (budget round 26) to `0008e38d`'s draft, with Codex's
    texts. The findings and the two adjustments are listed in
    [`codex-report/README.md`](codex-report/README.md). Impact: no criterion's status changed
    (criterion 1 not run, criterion 2 met).
  - **The cleanup records** (`docs/maintenance/cache-archive-2026-12-04/README.md`): `3175eb05`
    corrected `e4166dc4`. Only the full manifest of `v0519-blocks` passes 5 MB; its deletion log
    (3,397,196 bytes) was restored to the repository byte for byte. Impact: none on any number.
- **2026-12-05, block DR (CLOSE-V0519, items 1, 3 and 5; gate finding A2).** The report is approved
  at `3175eb05` and is not edited. Its correction is in the separate dated file
  [`docs/reports/v0.5.19-report-correction-2026-12-05.md`](../../reports/v0.5.19-report-correction-2026-12-05.md).
  It records:
  - both full scans of block DN: 9,529,010,934 bytes read from the Drive, and 751.0 CPU-s left out
    of the report;
  - the seven supplementary passes, with no byte totals recorded, and their 3,878.1 CPU-s;
  - the breach of charter §7's download cap under the maintainer's reading.

  The numbers are read by `tools/a2_accounting.py` into `a2-accounting.json`. Impact: no result,
  threshold, case list or verdict.
