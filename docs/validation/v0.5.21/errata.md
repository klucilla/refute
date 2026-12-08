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

## 2026-12-08: the phase report's errata line, after the general audit (block EB)

- **Source commit:** `4f016ef59b9425ef99bc07e1bdf46812aa6cbda4` (the draft's line "Errata: ...,
  no entry"), left unchanged by `839d990ea9d312a2367ac451db41530d1f0744a8`, which added the entry
  of 2026-12-06 above.
- **Correction** (`docs/reports/v0.5.21-report.md`, a working draft, not approved; the general
  audit of 2026-12-08, A1, P2, stored in `docs/plans/audit-2026-12-08/`): the line now cites the
  entries of this log, 2026-12-06 and this one, instead of "no entry".
- **Impact:** no criterion's state, number, hash or verdict changes.
