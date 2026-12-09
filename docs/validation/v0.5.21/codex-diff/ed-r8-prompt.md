# Codex review, v0.5.21 round 8 of 8: the phase report, final version (not committed)

Same conversation as rounds 1 to 7. A new working directory: a fresh clone of `main` at
`330583894857dbea00d41b24641d0579956c1ad6`, with two tracked files modified in the working tree
(not committed; `git diff` shows them):

- `docs/reports/v0.5.21-report.md`: the phase report, from the draft to the final version for the
  maintainer's approval (the charter's stop "the phase report, before the gate");
- `docs/validation/v0.5.21/errata.md`: a new entry of 2026-12-09 for that change.

Review only; do not write files. Answer in English. This is the last round of the budget (8 of 8):
a blocking finding that cannot be fixed without changing a rule, a threshold or a case list stops
the phase for the maintainer.

## What changed since the draft you last saw (your final review of block DZ)

Blocks after DZ: EA (`2c5b0051`, `e07c5aa0`, `71b0a1a2`: the approved README section and the
draft's record of it), EB (`cee98812`, `529e2ad6`, `346902da`: DECISIONS-2026-12-08 and the audit
stored, the public text corrections, ROADMAP lines, an errata entry), EC (`33058389`: the
date-dependent tests of `tests/v059/test_prototype.py`). None of them had a Codex review: the
maintainer's message for each said not to run Codex. The report now:

1. records **criterion 4 as not met (missing evidence)**, per the charter, section 7, item 4;
2. counts the blocks as 7 of 7 (CAP-V0521, `docs/validation/v0.5.21/cap-v0521-body.md`) and names
   a raise to 8 for the gate and the closing as decision 3 of END-V0521, the maintainer's closing
   comment (drafted, not posted; it will also carry decision 1 on criterion 4, the approval of this
   report by commit SHA and SHA-256, and the gate's authorization under the charter, section 9);
3. counts Codex as 8 of 8 (this round); the subsection "Codex round 8" is a placeholder filled in
   after your answer, with the verdict and what was applied;
4. adds a section on block EC, limit L6, deviations and the errata line.

## Inputs you cannot check from the clone (stated here)

- **The maintainer's statement**, in chat on 2026-12-08 at 22:34 BRT (2026-12-09T01:34Z), in
  Portuguese, which the report renders in English: no outside person delivered the record with the
  required fields; a colleague reported orally having run it successfully, without evidence, and
  that does not count as proof. The maintainer asked that criterion 4 be recorded as not met for
  missing evidence, that no name, system or command be invented, and that the definitive record
  be his END-V0521 comment.
- **The read of #218** (`gh api`, read only, 2026-12-09T03:05:03Z): 417 comments; two created
  after PUBTEXT-V0521: 7505499448 (DECISIONS-2026-12-08) and 7516621832 (CAP-V0521), both by the
  maintainer, neither edited; neither holds a trial record.
- **CI of `33058389`**: push run 48059029682 success; `scripts/ci_evidence.py
  330583894857dbea00d41b24641d0579956c1ad6 --level full` printed "run 48133811082 (schedule): 32
  jobs, all success / evidence holds", exit 0.
- **Block EC's JUnit** (local): `tests/v059/test_prototype.py` 38/38, `tests/v057` 14/14,
  `tests/v058` 9/9, `tests/test_v052_driver.py` 49/49, `tests/test_v0519_runner.py` 191/191, no
  failure, error or skip.

## What to check

1. Each criterion assessed on its own, with its state and evidence at the tested SHA
   (`64cee073`); criterion 4's record against the charter's section 7, item 4, and the inputs above:
   nothing invented, nothing claimed beyond them.
2. Every number, SHA, hash, run id and count in the changed text against the records in the clone
   (`docs/validation/v0.5.21/`, `git log`, the stored decisions).
3. The block count, the Codex count and the final reviews, the decisions list, the limits (L1
   coverage units, L2 D21-1/D21-2, L6 criterion 4) and the deviations: complete and accurate.
4. The errata entry against Process diet 2, item 5 (a working report corrected in place; the
   approved, published, locked or hashed records untouched).
5. Vocabulary: no result called a discovery, confirmation or validation; labels kept; nothing
   about authors; no rule of CLAUDE.md or the charter broken.

## Answer format

First line: `VERDICT: APPROVABLE` or `VERDICT: FIX_REQUIRED`. Then blocking findings (file:line,
what is wrong, the fix, and whether the fix changes a rule, threshold or case list), then
non-blocking ones. Mark as blocking only what would mislead the reader or break a rule. Keep it
short.
