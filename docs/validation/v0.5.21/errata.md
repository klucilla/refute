# v0.5.21 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-06: the phase report's draft, after Codex's final review of block DZ

- **Source commit:** `4f016ef59b9425ef99bc07e1bdf46812aa6cbda4` (the draft), as amended by
  `912dce982e970f11b2a2df6707a5133a77addddc` (its cleanup line).
- **Correction** (`docs/reports/v0.5.21-report.md`, a working draft, not approved; Codex's final
  review of block DZ, `FIX_REQUIRED`, four blocking findings): (1) criterion 4 waits for approved
  instructions, and a trial on the ZIP pinned to `64cee073` names the instructions given; (2) "none
  skipped" removed from the CI shard's counts, and the transition tests described as markup checks,
  with the script's separate exercise recorded; (3) a deviation: round 5's finding was still partly
  open at `3eb997a3`, and STOPPT-V0521, item 4, accepted the remainder afterwards; (4) the review
  clones' deleted roots and file counts listed, with the missing per-file log stated.
- **Impact:** no criterion's state, number, hash or verdict changes; the text says what the records
  show.
