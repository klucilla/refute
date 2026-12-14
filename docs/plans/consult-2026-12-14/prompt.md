You are an independent, read-only adviser to the maintainer of Refute (this repository). Do not modify files and do not use the network. Read the repository at commit 703914d340c690ba66461c66833ae37c1828f36b. The maintainer will follow your decision, so decide; do not hedge.

## Context
- CLAUDE.md and ROADMAP.md hold the rules. Relevant ones: a phase has a charter of at most 150 lines; Convergent reviews (blocking definition in item 1; one freeze review of the whole frozen commit, one fix round, one delta round, and a blocker that remains means no lock); proportionate checks (item 5); "agents propose, deterministic tests decide". No rule may be relaxed by your answer.
- No phase is open. v0.5.25 closed with declared limits: docs/reports/v0.5.25-report.md, docs/gates/v0.5.25-review.md.
- The goal still open: Replicate C1, the 54 printed numbers of the TYC 7188-1606-1 search (repository ipaulsmith/tyc7188-gaia-dr4-search, pinned 5c1808b2979a8e8eb5b6e98c7fa8295d675609e2), compared with the author's published files, reaching a lock, a run, a verdict and the gate.
- History: v0.5.22 to v0.5.25 never reached the lock. Review passes kept finding new blockers (in v0.5.25: 3, 2, 5 on the pack; 14 at the freeze review; 3 new in the delta round), mostly in code written to fix earlier findings. See docs/plans/consult-2026-12-11/A1-diagnosis.md and docs/plans/consult-2026-12-12/.
- v0.5.25 reached criteria 1 and 2 (54 of 54 rows, the maintainer's two reads), put the replicate pack in src/ and fixed five core defects (B1 to B5, F10, F11). The run bundle under calibration/v0.5.25/ is about 3,000 lines.
- Open findings: docs/backlog/v0.5.25-freeze-review-findings.md (G1 to G3 blocking; R11 high priority and R12 in the core; non-blocking ones; a recorded, undecided proposal to treat any interruption of the run as INCONCLUSIVE with a stop and no partial dossier). Also docs/backlog/v0.5.25-pack-review-findings.md and docs/backlog/audit-2026-12-12-findings.md (an external audit: A01, A02, M02, M03, M04, M09 and others).
- Note on R11: the backlog records that no claim under calibration/ uses a YAML merge key (<<), which R11 needs.
- The measured run is short: the run log records about 15 CPU-seconds for six executions.

## The options
- **A.** One phase, v0.5.26: fix G1 to G3, R11 and R12, apply the interruption proposal, then the freeze review, the lock, the run of C1, the gate.
- **B.** Two phases: v0.5.26 core only (R11, R12, and the audit's A01 and A02), then v0.5.27 C1 only (G1 to G3, the interruption proposal, freeze, lock, run, gate).
- **C.** Any other plan you judge better, for example a smaller C1 phase that removes code instead of adding it.

## Decide by these criteria, in this order
1. The probability that the C1 phase reaches a lock and a verdict, given that the freeze review has one fix round.
2. The integrity of the lock and the verdict (no wrong verdict, no hidden change).
3. The smallest code a freeze reviewer must read.
4. Time to a verdict.

## Answer format (English)
1. First line, exactly: `DECISION: A`, `DECISION: B` or `DECISION: C`.
2. Why, in at most 10 bullets, citing files and lines.
3. The exact scope of each phase you propose: what is in, what is explicitly out, and for C1 what code can be removed rather than fixed.
4. For R11 and R12: in or out of the C1 lock's path, with the reason.
5. The three most likely ways the next freeze review fails anyway, and what the charter should state now to prevent each one, within the existing rules.
6. Anything in the current rules or records that blocks your plan. Propose no rule change; say only what blocks.
