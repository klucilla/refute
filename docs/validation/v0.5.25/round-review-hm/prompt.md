# End-of-round review (v0.5.25, block HM): one pass, read-only

Read only this clone, at commit b9881e5d9a87f036a439b740fd6166ae4c8224e0. Do not write, run project code, use the network or post anything. Answer in
English, at most 900 words. Start with the model you are.

## What to review
The block's one commit: `git diff b668e276fda965e48868a5bb626375203fd0bdcb..HEAD`. It applies findings HL-1 to HL-6 of
`docs/backlog/v0.5.25-round-review-findings.md` to `calibration/v0.5.25/`, with synthetic controls in `tests/test_v0525_c1.py` and
`tests/test_v0525_pages.py` (the names `test_hl*`). The record: `docs/validation/v0.5.25/tools-hm/README.md`.
`calibration/v0.5.25/audit_b/audit_checks.py` comes from `audit/audit_checks.py`: review the difference
(`git diff --no-index calibration/v0.5.25/audit/audit_checks.py calibration/v0.5.25/audit_b/audit_checks.py`).

**What comes next:** the maintainer may approve, citing this commit, a second attempt of E1, E2 and E3 (E1b, E2b, E3b), once each. There is
no third attempt. Nothing ran in this block. So a defect that would make one of the three crash, or leave a correct row
`unresolved`, or match a wrong one, matters most now.

The rules: `docs/plans/v0.5.25-charter-r2.md` (4.1 to 4.6), `docs/plans/v0.5.25-conditions-r2.md` (C-05, C-06, C-07, C-09, C-26, C-39, "Named
executions"), `docs/validation/v0.5.25/open-v0525-body.md`, `CLAUDE.md`. The records of the first attempt:
`docs/validation/v0.5.25/e1/table.csv`, `e2/`, `e3/` and `run-log.jsonl`.

## Questions
1. Is each of HL-1 to HL-6 fixed as the backlog asks, and does its control fail before for the stated reason?
2. By reading, with `e1/table.csv` and the manifest: would E1b resolve all 54 rows with no manifest change? Would E2b pass? With the
   printed lines that `e3/README.md` and the manifest quote, would E3b lose one of the 53 rows matched before (HL-1's
   predicate on C1-08, HL-3's new doubts, HL-4's longer span, the new field `title_after`)?
3. The rule for a numbered title (`page_check.numbered_title`, `grammar._before_title`; decision in
   `docs/validation/v0.5.25/doubts/README.md`, doubt 2): can it close a number that goes on? Is its exposure stated honestly?
4. `record.py`: are the order, the single run, the approved commit, the admission, the disk parts and the measured CPU time right? Can it crash
   after the before-entry, or before it in a way that leaves no record? Does it add a guard, a limit, a reservation, a recovery or
   an automatic repetition (it must not)?
5. Anything that breaks a rule of `CLAUDE.md`, or a record that states more than the evidence shows.

## Output
A list of findings, each with: **blocking** or **non-blocking** (Convergent reviews, item 1), file and line, the concrete failure, and
the smallest fix. Then one line: what you checked and found correct. Do not propose new machinery beyond a finding.
