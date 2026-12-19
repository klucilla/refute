You are an independent, read-only adviser to the maintainer of Refute (this repository). Do not modify files and do not use the network. Read the repository at commit 5cb4c19326bcd42bf4be5571e7e59a109c4796dd. Another adviser receives the same question separately; answer on your own. The maintainer will act on a clear decision, so decide; do not hedge.

## Where things stand
- No phase is open. Read ROADMAP.md, CLAUDE.md and the reports and backlogs of v0.5.22 to v0.5.28 (docs/reports/, docs/backlog/).
- C1 (the 54 printed numbers of the TYC 7188-1606-1 search) failed to reach a lock in six confirmatory attempts, v0.5.22 to v0.5.27. In each, review passes found new blocking findings, mostly in code written to fix earlier ones, and the later ones increasingly exotic (for example, Python opening a file behind a symlink on import).
- v0.5.28, exploratory only, ran the unchanged comparison once in 0.22 seconds: 53 of 54 rows agree, 1 disagrees (C1-45), 0 not decided, coverage 54 of 54; gate SURVIVED. It is not a verdict. C1 stays paused for confirmatory work (CLOSE-V0528, item b). Backlog X-01 records C1-45 and that any change of the comparison rule made now comes after this result.
- An open question recorded in docs/backlog/v0.5.27-freeze-review-findings.md: should a blocking finding require an executable reproduction that changes the result, with a short reviewer checklist (the AEA third-party protocol, the ACM "Results Reproduced" badge)? Studies cited there report that LLM reviewers over-reject correct code and that longer prompts raise false rejection (arXiv 2603.00539, arXiv 2611.39209).
- Other open work: core findings R11 and R12, the external audit's findings (docs/backlog/audit-2026-12-12-findings.md), the author's unpublished check1/ script (escape speed, masses, binding energy), the public site and a release.

## Hard constraints
- Zero cost, absolute: no paid service, no paid API, nothing that could create a charge.
- One maintainer, with a full-time job; his time and attention are the scarcest resource. Fewer approval stops matter.
- The rules on integrity stay: pre-registration order, locks, deterministic verdicts and their vocabulary, evidence for every PASS, zero coverage is INCONCLUSIVE, "results are never tuned to pass a gate", "no earlier verdict changes", and every rule change needs a blind review first.

## Candidate next steps (choose, order, or replace)
1. Change the review rule (blocking needs an executable reproduction that changes the result; short checklist; short prompts), with its blind review.
2. A confirmatory C1 phase after step 1, declaring the exploratory run and C1-45.
3. Ask the author privately for the unrounded masses behind C1-45 (or wait for check1/).
4. Core hardening: R11, R12 and the external audit.
5. Visibility: the site and a release.
6. Pause Refute.
7. Something else you judge better.

## Decide by these criteria, in this order
1. Integrity: no wrong verdict, no hidden change, no rule relaxed without its blind review.
2. The probability of reaching Refute's first confirmatory verdict on a real claim.
3. The maintainer's time and number of stops.
4. The project's future and visibility.

## Answer format (English)
1. First line, exactly: `DECISION: <the step numbers in the order you recommend, for example 1, 2, 5>`.
2. Why, in at most 10 bullets, citing files and lines.
3. For step 1, whatever you decide: the exact rule text you propose (at most 15 lines), what it changes, what it keeps, and how it would have classified F1 to F8 of v0.5.27 (blocking or not, one line each).
4. For your first two steps: scope, what is out, the expected number of maintainer stops, and the three most likely ways each fails.
5. Anything in the current rules or records that blocks your plan.
