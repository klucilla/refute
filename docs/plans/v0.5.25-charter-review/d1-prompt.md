Doubt 1 of the v0.5.25 charter draft: one question for a second opinion. A new, separate, read-only
conversation. Answer in English only, in at most about 900 words. Do not modify any file, do not run
repository code, do not use the network, do not post anything.

Repository: the working directory, a clean clone of `klucilla/refute` at
`4646980a7a5f8e415f366faa25e930ce042ba4c3`. No phase is open. The maintainer has decided that the next
attempt at C1 (v0.5.25) is a local, offline execution, and that two prerequisites come before any
execution machinery: C-07 (each printed number matched on the page as a complete, signed numeric token)
and C-09 (each of the 54 manifest expressions audited, statically, against the author's own check). The
maintainer reads the 54 rows on the PDF and every non-literal transformation by hand, with dated
records.

Material (SHA-256 of each file at this commit):
- `CLAUDE.md` (the binding rules): `70e9b06fd5f119bba35b2272667a6b4b8919f01a130709bd1610efec3052d182`
- `calibration/v0.5.24/c1_manifest.csv` (the 54 rows; columns `id, check_line, page, printed_form, expr,
  scale, predicate, printed_value, note`): `c3b4a925793d7160de15ce38707ad049acae32c442ba46138633434cf5e7a9be`
- `calibration/v0.5.24/revalidation/check_rows.py` (lines 50-69: the notes on translated rows and on
  significant digits): `d6e5acbe63a6ac62b480c70fdc0535926fb22392f18a0122c0695b3f1e91e6b5`
- `calibration/v0.5.24/compare/c1.py` (the predicates `exact`, `round:k`, `sig:k`, `range:a:b`):
  `b45b50de3e9657d87ae3b4846d29ec62697e73dbcdc5e70694eb711eb10016d3`
- `docs/plans/v0.5.22-lock-spec.md` (lines 40-50: the files were read before the manifest was written):
  `bbf722871e5fa55ddcb606061bb1f6bc9b26ce6c15ae349738dd4703d380bdca`
- `docs/validation/v0.5.24/open-v0524-body.md` (item 0: the earlier direct-replication authority):
  `db8fa4381f40c57090d3e5f7e29cb895e1765827f320ad8c5692a69602675bb6`
- `docs/plans/consult-2026-12-12/r1-answer.md` (sections 3.9, C-34, and 4.2):
  `b65d6b760300a5947e004b0e3d7e00e37fb65f8086c2c59750746fde87cde7cf`
- `docs/plans/consult-2026-12-11/r0-answer.md` (C-03, C-09 and "(1) Forbidden", last item):
  `84790b16c4ac15dcdf0852a7a03eeae65c84a68f94b31ae9b06d5c922b840ace`

The author's script `check_paper_numbers.py` and the preprint are not in this clone; the manifest's
`check_line` and `note` columns cite them.

The question:

In some rows the comparison rule is partly Refute's interpretation, fixed in block GA after the author's
output files had been read: the integers with trailing zeros C1-39 (`6450` read as 3 significant digits),
C1-46 (`780` as 2) and C1-48 (`300 000` as 1); C1-08 (printed "one more pair", the manifest compares a
difference with 1, the author's script checks the absolute count 253); C1-23 (printed 99.6%, the file value
times 100 rounded to one decimal, the script's literal 0.996); C1-49 (only the printed range 0.04 to 0.39,
which is what the author's script checks; the printed point value 0.17 is not compared). What rule should
the v0.5.25 charter fix, before any new execution, so that (a) every row's predicate is derived from the
printed token or from the author's own check, never from the known outputs; (b) the authority for a C1
verdict on these already-exposed files holds (CLAUDE.md, Process diet 2, item 4: "Claims, acceptance and
verdicts require locked, pre-registered confirmation on targets or data that are unexposed and did not
inform the choices"); and (c) the 54 row IDs are kept where that is honest? Options include: (i) one fixed
typographic rule applied to every row (for example: an integer's trailing zeros are not significant; a
decimal keeps the digits printed), with the author's check as corroboration; (ii) for each such row, the
author's own check in `check_paper_numbers.py` (its literal and its tolerance) as the predicate, replacing
Refute's; (iii) such rows out of the verdict, as a manifest change before the lock with its reason; or
another rule. Say which you recommend and why, quoting the binding rule; say how it handles each of the
six rows named; say what the maintainer must read by hand; and say whether any row should be marked
`unresolved` rather than decided.
