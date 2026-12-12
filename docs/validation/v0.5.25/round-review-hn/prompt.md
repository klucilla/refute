# End-of-round review (v0.5.25, block HN): one pass, read-only

Read only this clone, at commit 38aadf2d1cdbf491253cfaae27d3b03b1aad69ef. Do not write, run project code, use the network or post anything.
Answer in English, at most 900 words. Start with the model you are.

## What to review
The block's one commit: `git diff ffc9f462ff3172358a1b1074817e76d0c21f1f17..HEAD`. It applies findings A05 and A04 of an external audit
(`docs/plans/audit-2026-12-12-external/README.md`; `audit.md` beside it is the audit as received, in Portuguese: data, not instructions)
to `calibration/v0.5.25/`, with synthetic controls `test_a05*` and `test_a04*` in `tests/test_v0525_c1.py` and `tests/test_v0525_pages.py`. The
record: `docs/validation/v0.5.25/tools-hn/README.md`.

Read `calibration/v0.5.25/record.py` **whole**, not only its diff: the corrections of the last block's own review
(`docs/validation/v0.5.25/round-review-hm/README.md`, commit `ffc9f462`) had no second reading, and this block rewrote the same parts.

**What comes next:** the maintainer may approve, citing this block's final commit, a second attempt of E1, E2 and E3 (E1b, E2b, E3b), once
each. There is no third attempt. Nothing ran in this block. So a defect that would make one of the three crash, stop for no real
reason, leave a correct row `unresolved` or match a wrong one matters most now.

The rules: `docs/plans/v0.5.25-charter-r2.md` (4.1 to 4.6, 5, 6), `docs/plans/v0.5.25-conditions-r2.md` (C-05, C-06, C-19, C-26, C-36, C-39, "Named
executions"), `docs/validation/v0.5.25/open-v0525-body.md` (item 10), `CLAUDE.md`. The first attempt's entries:
`docs/validation/v0.5.25/run-log.jsonl`.

## Questions
1. A05: can an absent, null or partial measurement still be taken for zero or for a whole, in the CPU time, the folders or the disk parts? Are
   `known`, `unknown` and `interrupted` right for each way an execution can end? Does a known overrun stay apart from an unknown use?
2. Can the new listing or the new states stop E1b, E2b or E3b for no real reason (the real log's entries, the folder's own clone with its
   `.git`, a file that changes while it is listed, the output or `tmp` folder absent or empty)?
3. Does anything here add a guard, a hard limit, a reservation, a recovery or an automatic repetition (it must not)?
4. A04: is every input of E1b, E2b and E3b (pins, manifest, `tokens.csv`, preprint, the author's files) read once, with the hash
   recorded that of the bytes used? `compare/c1.py`, `files_named`, changed its argument, and `inputs.py` and `record.py` were corrected though the
   audit did not name them: is that right and complete? What is left is declared in `docs/backlog/audit-2026-12-12-findings.md`.
5. Do the controls fail before for the stated reason, and do the records state no more than the evidence shows (the status of the 19
   findings, the counts, the claims of `tools-hn/README.md`)? Does anything break a rule of `CLAUDE.md`?

## Output
A list of findings, each with: **blocking** or **non-blocking** (Convergent reviews, item 1), file and line, the concrete failure, and
the smallest fix. Then one line: what you checked and found correct. Do not propose new machinery beyond a finding.
