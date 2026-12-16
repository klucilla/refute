You are an independent, read-only adviser to the maintainer of Refute (this repository). Do not modify files and do not use the network. Read the repository at commit 55caa92e7d43849b7ed8e71ff233e94e96662bec. Another adviser receives the same question separately; answer on your own. The maintainer will act on a clear decision, so decide; do not hedge.

## Context
- CLAUDE.md and ROADMAP.md hold the rules. Relevant: Convergent reviews (blocking definition, item 1; one freeze review of the whole frozen commit with one fix round and one delta round; a blocker left means no lock); proportionate checks (item 5); the rerun rule (any execution that gives a case a new value of an output it already has is a rerun and needs approval, which a charter may give in advance for a named rerun); "agents propose, deterministic tests decide"; "no check may PASS without evidence that it examined data".
- The open goal: Replicate C1, 54 printed numbers of the TYC 7188-1606-1 search (ipaulsmith/tyc7188-gaia-dr4-search at 5c1808b2979a8e8eb5b6e98c7fa8295d675609e2) compared with the author's published files, reaching a lock, one run, a verdict and the gate. There is no hidden data in C1: the author's files were read in v0.5.22, and criteria 1 and 2 (54 of 54 rows, the maintainer's reads) are settled and reused by hash.
- Five attempts, v0.5.22 to v0.5.26, all closed with the lock not reached. See docs/reports/v0.5.25-report.md, docs/reports/v0.5.26-report.md, docs/plans/consult-2026-12-11/A1-diagnosis.md, docs/plans/consult-2026-12-14/answer.md.
- v0.5.26 cut the run bundle from 23 files and 6,599 lines to 17 files and 3,570 lines and closed G1 to G3. Its freeze review found 8 blockers; after the one fix, the delta round found 1 new one in the fix itself, and the round's final review found 4 more. The backlog, docs/backlog/v0.5.26-freeze-review-findings.md, says where each was born. The comparator, calibration/v0.5.26/compare/c1.py (byte for byte v0.5.25's), is deterministic; the measured preliminary executions took about 15 CPU-seconds in all.

## The paths (recorded in that backlog, not decided)
1. **Verify by recomputation, not by recording the execution.** A deterministic re-execution of the comparison from the lock, named and approved in the charter, must give the same bytes; the recorder, admission and after-record state machinery is removed.
2. **Change the freeze review's convergence rule** (a rule change, so a blind review first), for example further delta rounds when each new blocker lies only in the previous fix's diff.
3. **Pause C1** and turn to other work.
4. **Something else** you judge better.

## Decide by these criteria, in this order
1. Integrity: no wrong verdict, no hidden change, no rule broken or relaxed without its required review.
2. The probability that the next C1 phase reaches a lock and a verdict.
3. The smallest code a freeze reviewer must read.
4. Time to a verdict.

## Answer format (English)
1. First line, exactly: `DECISION: 1`, `DECISION: 2`, `DECISION: 3` or `DECISION: 4`.
2. Why, in at most 10 bullets, citing files and lines.
3. For your path: what the next charter must state; what code is removed, kept or added (with an estimate of the lines a reviewer reads); what the gate and the recount check.
4. For path 1, whichever you choose: does re-execution as verification fit the current rules (the rerun rule, "evidence for every PASS", criterion 4 of the earlier charters)? What does it lose compared with recording the execution, and does that loss matter when no data is hidden?
5. The three most likely ways your path fails anyway, and what the charter should state now to prevent each, within the existing rules.
6. Anything in the current rules or records that blocks your path. Propose no rule text unless your decision is 2.
