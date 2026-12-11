# v0.5.24 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-11: the report, from draft to final (block IG)

- **Source commit:** `0b7990bbb38983fb81106813a72a67b4ca26b0e8`, where `docs/reports/v0.5.24-report.md`
  was a draft (SHA-256 `e5fac3e3c03a256ade31cb5d0e39466c8be6924909ea81f4e4d1be6ca910db40`, 6,933 bytes),
  the version the gate checked.
- **Correction:** the report becomes the final version for the maintainer's approval. Criterion 1 adds
  the gate's `UNVERIFIABLE` (G-2, G-3) beside the record of `check-3`; it adds the gate's verdict and
  findings; it cites the stop's run-log line 7 with its SHA-256, and the findings file now holds the
  gate's findings (G-6).
- **Impact:** no verdict, run or record changes; the gate's findings are recorded, not applied. The
  findings file `docs/backlog/v0.5.24-lock-spec-findings.md` gains G-1 to G-6 in the same commit.
