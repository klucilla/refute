# Amendment 1 (reproduced blockers): the final text

**Status:** final text, not adopted. It is the proposal's text with the six edits of the blind
review applied once, exactly as written, and nothing more. It takes effect only through the
guarded pull request, after the maintainer's approval citing its tree SHA (CLAUDE.md, Two lanes,
section 2.3), and then only for phases opened after its adoption is recorded.

- [`proposal.md`](proposal.md): SHA-256 `cf5a9f3aeab6002c1face51045f928daff697a399ddfbaaed5bf0ea34c478482`; its text block, SHA-256 `1c42bc84b38c4019cd64e3134ee6748f8974d68139feacc72bb76e1d55751df0`.
- [`blind-review-answer.md`](blind-review-answer.md): SHA-256 `e82b1bde210c93bb79dab5b4a396a280276305b806d87a9e45ecd18a440f6223`.

The final text is below; the next section lists each edit, with the reviewer's reason. The edit
strings were taken from the answer by a script, not retyped; each old phrase occurred exactly once.

## The final text

### CLAUDE.md: Convergent reviews (after item 6)

The block between the fences, as bytes with a final newline, has SHA-256 `c836700d236d31ee5f6a1377ceff9264138989b2de914e62bbd39a5011db180a`.

```
**Amendment 1 (reproduced blockers).** For phases opened after its adoption is recorded. It replaces item 1 and adds item 7; items 2 to 6 stay. It changes no safeguard, stop, approval, evidence requirement, verdict or record. The phase gate and pre-adoption blind reviews keep their own rules; a round's final review held before a freeze or a lock classifies its findings by item 1.
1. **Blocking findings.** A finding blocks only as (a) or (b).
   (a) **Established.** It cites the rule and the record (file and line, or the named absent record) showing that, at the reviewed commit, an applicable rule is breached, a required prerequisite is unmet, or required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force. It also qualifies under (a) if it cites the applicable rule and gives a complete, checkable trace from a concrete, plausibly reachable state through the reviewed artifact to a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
   (b) **Reproduced.** It gives a complete offline test on synthetic fixtures. The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start. Its failure shows a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, protected data read out of order, or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The builder runs it unchanged on the reviewed commit, and it blocks only if it fails for the stated reason (JUnit XML, stored with the review). This grants no execution on real data, data access, rerun or first run of third-party code.
   Every other finding is non-blocking (item 6) and is stored with its test, if any: a scenario with no test, a bound, a hardening, a slip of record-keeping (an erratum). If the reviewer and the builder disagree on (a) or on the result of a (b) test, or a qualifying test cannot run where authorized or yields no conclusive evidence, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.
7. **Prompt and checklist.** A review prompt has at most 40 lines: the commit, the paths, item 1 quoted, at most 10 lines a charter adds, and this checklist. It asks, in this order, for one verdict line, each checklist answer (yes or no, with file and line), then the findings, each tagged (a), (b) or non-blocking under item 6, with a fix of at most two sentences and no redesign. Checklist: (i) each pre-registration step is its own pushed commit, in order; (ii) the lock covers every operative file; (iii) no protected or unexposed data is read before its lock; (iv) every TestResult reports coverage, every PASS has evidence that it examined data, and zero coverage is INCONCLUSIVE, never PASS; (v) the verdict table is the charter's; (vi) each exit criterion names its evidence; (vii) every approval the step needs is recorded; (viii) the documented commands run offline from a clean clone.
```

## The six edits

Everything not listed here is the proposal's text, unchanged.

### Edit 1. Preserve categorical requirements

- **Replaced:** a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or approval, or a prerequisite the charter names is breached or unmet, or that evidence the charter names as the basis of a verdict, a PASS or an exit criterion is missing, invalid or unverifiable.
- **With:** an applicable rule is breached, a required prerequisite is unmet, or required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force.
- **Reason (the reviewer's):** The source of a binding requirement must not determine whether its established violation blocks.

### Edit 2. Preserve demonstrable prospective violations

- **Replaced:** It needs no reproduction.
- **With:** It also qualifies under (a) if it cites the applicable rule and gives a complete, checkable trace from a concrete, plausibly reachable state through the reviewed artifact to a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.
- **Reason (the reviewer's):** A demonstrated failure path must remain actionable before execution, particularly where execution itself could compromise protected data.

### Edit 3. Cover mandatory procedural violations

- **Replaced:** a registered execution lost, or protected data read out of order.
- **With:** a registered execution lost, protected data read out of order, or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement.
- **Reason (the reviewer's):** A reproduced procedural violation remains material even when its numerical outputs are unchanged.

### Edit 4. Preserve the existing release condition

- **Replaced:** If the reviewer and the builder disagree on (a), or a (b) test cannot run where authorized, the maintainer decides and the affected step stays stopped until then.
- **With:** If the reviewer and the builder disagree on (a) or on the result of a (b) test, or a qualifying test cannot run where authorized or yields no conclusive evidence, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.
- **Reason (the reviewer's):** A maintainer's decision resolves the dispute without dispensing with independent requirements.

### Edit 5. Restore the coverage rule verbatim in substance

- **Replaced:** every verdict and PASS reports coverage, and zero coverage is INCONCLUSIVE
- **With:** every TestResult reports coverage, every PASS has evidence that it examined data, and zero coverage is INCONCLUSIVE, never PASS
- **Reason (the reviewer's):** The checklist must cover every TestResult and require affirmative evidence of examination.

### Edit 6. Permit complete reporting

- **Replaced:** each tagged (a) or (b)
- **With:** each tagged (a), (b) or non-blocking under item 6
- **Reason (the reviewer's):** Reviewers need an explicit classification for findings that must be recorded without blocking.
