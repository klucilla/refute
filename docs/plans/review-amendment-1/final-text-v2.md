# Amendment 1 (reproduced blockers): the final text, v2

**Status:** final text v2, not adopted. [`final-text.md`](final-text.md) is unchanged. The
maintainer did not post ADOPT-RA1 and asked on 2026-12-19 (#218, in the session) to narrow edit 2
of the blind review and to hold a second blind review, as in ADOPT-CR. v2 is `final-text.md`'s
text with two changes and nothing more; it goes to that second review.

- [`final-text.md`](final-text.md): SHA-256 `82945b2826291ad55972dc8fd4f482bea988a900610abe6292e825581d0f4cdf`; its block, `c836700d236d31ee5f6a1377ceff9264138989b2de914e62bbd39a5011db180a`.

## The final text, v2

### CLAUDE.md: Convergent reviews (after item 6)

The block between the fences, as bytes with a final newline, has SHA-256 `0b6fb93fb176d32ca5c776f911bf26a203c13148104f5b5b35e4eead14910d85`.

```
**Amendment 1 (reproduced blockers).** For phases opened after its adoption is recorded. It replaces item 1 and adds item 7; items 2 to 6 stay. It changes no safeguard, stop, approval, evidence requirement, verdict or record. The phase gate and pre-adoption blind reviews keep their own rules; a round's final review held before a freeze or a lock classifies its findings by item 1.
1. **Blocking findings.** A finding blocks only as (a) or (b).
   (a) **Established.** It cites the rule and the record (file and line, or the named absent record) showing that, at the reviewed commit, an applicable rule is breached, a required prerequisite is unmet, or required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force. It also qualifies under (a) only where a (b) test cannot be written without real, protected or unexposed data, if it cites the applicable rule and gives a complete, checkable trace that starts from the reviewed commit and from inputs the documented procedure accepts (a hand-made output, a planted link, an injected clock or a second independent fault is not such a start) and reaches a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
   (b) **Reproduced.** It gives a complete offline test on synthetic fixtures. The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start. Its failure shows a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, protected data read out of order, or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The builder runs it unchanged on the reviewed commit, and it blocks only if it fails for the stated reason (JUnit XML, stored with the review). This grants no execution on real data, data access, rerun or first run of third-party code.
   Every other finding is non-blocking (item 6) and is stored with its test, if any: a scenario with no test, a bound, a hardening, a slip of record-keeping (an erratum). If the reviewer and the builder disagree on (a) or on the result of a (b) test, or a qualifying test cannot run where authorized or yields no conclusive evidence, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.

7\. **Prompt and checklist.** A review prompt has at most 40 lines: the commit, the paths, item 1 quoted, at most 10 lines a charter adds, and this checklist. It asks, in this order, for one verdict line, each checklist answer (yes or no, with file and line), then the findings, each tagged (a), (b) or non-blocking under item 6, with a fix of at most two sentences and no redesign. Checklist: (i) each pre-registration step is its own pushed commit, in order; (ii) the lock covers every operative file; (iii) no protected or unexposed data is read before its lock; (iv) every TestResult reports coverage, every PASS has evidence that it examined data, and zero coverage is INCONCLUSIVE, never PASS; (v) the verdict table is the charter's; (vi) each exit criterion names its evidence; (vii) every approval the step needs is recorded; (viii) the documented commands run offline from a clean clone.
```

## The two changes

### Change 1: edit 2 narrowed (the maintainer's text, word for word)

- **Replaced** (the text that edit 2 of the blind review put in): It also qualifies under (a) if it cites the applicable rule and gives a complete, checkable trace from a concrete, plausibly reachable state through the reviewed artifact to a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
- **With:** It also qualifies under (a) only where a (b) test cannot be written without real, protected or unexposed data, if it cites the applicable rule and gives a complete, checkable trace that starts from the reviewed commit and from inputs the documented procedure accepts (a hand-made output, a planted link, an injected clock or a second independent fault is not such a start) and reaches a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
- **Reason (the maintainer's):** edit 2 reopened, without the exclusions of route (b), the same
  limb that stopped the earlier phases. The trace route now applies only where a (b) test cannot
  be written without real, protected or unexposed data, and it starts from the same starts as (b).

### Change 2: formatting only, item 7's marker

- **Replaced:** the line start `7. **Prompt and checklist.**`, directly after item 1.
- **With:** a blank line, then `7\. **Prompt and checklist.**`. No word changes.
- **Reason:** in Markdown, `1.` and `7.` in one list render as 1 and 2 (the note of the diff
  review, [`pr-diff-review-answer.md`](pr-diff-review-answer.md)). GitHub's renderer, checked on
  2026-12-19, shows `7\.` without a blank line as part of item 1's text, and with the blank line
  as its own paragraph that begins "7.".
