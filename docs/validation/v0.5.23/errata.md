# v0.5.23 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-10: the report, from draft to final (block HC)

- **Source commit:** `9338912c84100de287d998a804b53a2d58ad9672`, where `docs/reports/v0.5.23-report.md`
  was a draft (SHA-256 `48ff36ea3366cc723b6be18416580faa96ab4c988b1e9ac153c01c83ed1ffc94`), the version
  the gate checked.
- **Correction:** the report becomes the final version for the maintainer's approval. Criterion 1 now
  gives both the revalidation record (54 of 54 unchanged) and the gate's `UNVERIFIABLE` (C1-33's exponent
  sign, G-1 and R3-6), where the draft said "Met". It adds the gate's verdict and findings, the caps used
  and the link to the findings file.
- **Impact:** no verdict, run or record changes; the gate's findings are recorded, not applied. The
  findings file `docs/backlog/v0.5.23-lock-spec-findings.md` gains the gate's findings G-1 to G-8 in the
  same commit.
