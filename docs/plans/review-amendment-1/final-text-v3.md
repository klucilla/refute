# Amendment 1 (reproduced blockers): the final text, v3

**Status:** final text v3, not adopted. It is [`final-text-v2.md`](final-text-v2.md)'s text with
the three edits of the second blind review applied once, exactly as written, and nothing more.
`final-text.md` and `final-text-v2.md` are unchanged.

- [`final-text-v2.md`](final-text-v2.md): SHA-256 `cf7113aa70150b0fba1848395520088e863108fa427abbb99b009b61c9345576`; its block, `0b6fb93fb176d32ca5c776f911bf26a203c13148104f5b5b35e4eead14910d85`.
- [`blind-review-2-answer.md`](blind-review-2-answer.md): SHA-256 `de1e8b69e263de02268c73086bffb1d784bcacb6b1793c49f401a0dfa4e765d8`.

The edit strings were taken from the answer by a script, not retyped; each old phrase occurred
exactly once.

## The final text, v3

### CLAUDE.md: Convergent reviews (after item 6)

The block between the fences, as bytes with a final newline, has SHA-256 `d11a0f205d8ab967ec22824dbfa42fd5a5620352b90900c7bfe9247fea5c22bb`.

```
**Amendment 1 (reproduced blockers).** For phases opened after its adoption is recorded. It replaces item 1 and adds item 7; items 2 to 6 stay. It changes no safeguard, stop, approval, evidence requirement, verdict or record. The phase gate and pre-adoption blind reviews keep their own rules; a round's final review held before a freeze or a lock classifies its findings by item 1.
1. **Blocking findings.** A finding blocks only as (a) or (b).
   (a) **Established.** It cites the rule and the record (file and line, or the named absent record) showing that, at the reviewed commit, an applicable rule is breached, a required prerequisite is unmet, or required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force. It also qualifies under (a), whether or not a (b) test can be written, if it cites the applicable rule and gives a complete, checkable trace that starts from the reviewed commit and from inputs the documented procedure accepts or from an edit after the lock that the lock must detect (the starting conditions and exclusions of (b) apply) and reaches a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
   (b) **Reproduced.** It gives a complete offline test on synthetic fixtures. The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect. A hand-made output, a planted link, an injected clock or a second independent fault is not such a start, except where the modification itself is the edit the lock must detect. No second independent fault is permitted. Its failure shows a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, protected data read out of order, or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The builder runs it unchanged on the reviewed commit, and it blocks only if it fails for the stated reason (JUnit XML, stored with the review). This grants no execution on real data, data access, rerun or first run of third-party code.
   Every other finding is non-blocking (item 6) and is stored with its test, if any: a scenario with no test, a bound, a hardening, a slip of record-keeping (an erratum). If the reviewer and the builder disagree on (a) or on the result of a (b) test, or a qualifying test cannot run where authorized or yields no conclusive evidence, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.

7\. **Prompt and checklist.** A review prompt has at most 40 lines: the commit, the paths, item 1 quoted, at most 10 lines a charter adds, and this checklist. It asks, in this order, for one verdict line, each checklist answer (yes or no, with file and line), then the findings, each tagged (a), (b) or non-blocking under item 6, with a fix of at most two sentences and no redesign. Checklist: (i) each pre-registration step is its own pushed commit, in order; (ii) the lock covers every operative file; (iii) no protected or unexposed data is read before its lock; (iv) every TestResult reports coverage, every PASS has evidence that it examined data, and zero coverage is INCONCLUSIVE, never PASS; (v) the verdict table is the charter's; (vi) each exit criterion names its evidence; (vii) every approval the step needs is recorded; (viii) the documented commands run offline from a clean clone.
```

## The three edits

Everything not listed here is v2's text, unchanged.

### Edit 1. Admit complete demonstrations even when synthetic reproduction is possible

- **Replaced:** It also qualifies under (a) only where a (b) test cannot be written without real, protected or unexposed data, if it cites the applicable rule
- **With:** It also qualifies under (a), whether or not a (b) test can be written, if it cites the applicable rule
- **Reason (the reviewer's):** A complete, checkable demonstration that establishes reachability and consequence should remain blocking even when executable reproduction is technically possible.

### Edit 2. Preserve the obligation to detect post-lock edits

- **Replaced:** The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start.
- **With:** The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect. A hand-made output, a planted link, an injected clock or a second independent fault is not such a start, except where the modification itself is the edit the lock must detect. No second independent fault is permitted.
- **Reason (the reviewer's):** A mandatory integrity check must be reviewable against the very modification it is required to detect, without permitting unrelated faults to manufacture a failure.

### Edit 3. Apply the same post-lock exception to documentary proof

- **Replaced:** from inputs the documented procedure accepts (a hand-made output, a planted link, an injected clock or a second independent fault is not such a start)
- **With:** from inputs the documented procedure accepts or from an edit after the lock that the lock must detect (the starting conditions and exclusions of (b) apply)
- **Reason (the reviewer's):** Both proof routes should recognize the same mandatory lock-integrity obligations and exclude the same artificial preconditions.
