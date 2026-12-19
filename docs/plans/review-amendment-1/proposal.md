# Amendment 1 (reproduced blockers): the proposal

**Status:** a proposed rule change, not adopted. It binds nothing until its adoption is recorded, and
then only phases opened after that adoption. This record decides nothing.

**Where the text comes from:** the block below is copied byte for byte from
[`docs/plans/consult-2026-12-19/fable-answer.md`](../consult-2026-12-19/fable-answer.md) (SHA-256
`9397458fa5c217f6a910dffddabf19ec3edc1c19977646daeafe5fa9b0276be7`), section 3, the lines between its two fences (lines 23 to 28). The block alone, as the
bytes between the fences with a final newline, has SHA-256 `1c42bc84b38c4019cd64e3134ee6748f8974d68139feacc72bb76e1d55751df0`. It is meant for
`CLAUDE.md`, "Convergent reviews", after item 6. The lists under "What changes and what stays" and
the table under "F1 to F8" are copied from the same section in the same way.

## The text

```
**Amendment 1 (reproduced blockers).** For phases opened after its adoption is recorded. It replaces item 1 and adds item 7; items 2 to 6 stay. It changes no safeguard, stop, approval, evidence requirement, verdict or record. The phase gate and pre-adoption blind reviews keep their own rules; a round's final review held before a freeze or a lock classifies its findings by item 1.
1. **Blocking findings.** A finding blocks only as (a) or (b).
   (a) **Established.** It cites the rule and the record (file and line, or the named absent record) showing that, at the reviewed commit, a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or approval, or a prerequisite the charter names is breached or unmet, or that evidence the charter names as the basis of a verdict, a PASS or an exit criterion is missing, invalid or unverifiable. It needs no reproduction.
   (b) **Reproduced.** It gives a complete offline test on synthetic fixtures. The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start. Its failure shows a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, or protected data read out of order. The builder runs it unchanged on the reviewed commit, and it blocks only if it fails for the stated reason (JUnit XML, stored with the review). This grants no execution on real data, data access, rerun or first run of third-party code.
   Every other finding is non-blocking (item 6) and is stored with its test, if any: a scenario with no test, a bound, a hardening, a slip of record-keeping (an erratum). If the reviewer and the builder disagree on (a), or a (b) test cannot run where authorized, the maintainer decides and the affected step stays stopped until then.
7. **Prompt and checklist.** A review prompt has at most 40 lines: the commit, the paths, item 1 quoted, at most 10 lines a charter adds, and this checklist. It asks, in this order, for one verdict line, each checklist answer (yes or no, with file and line), then the findings, each tagged (a) or (b), with a fix of at most two sentences and no redesign. Checklist: (i) each pre-registration step is its own pushed commit, in order; (ii) the lock covers every operative file; (iii) no protected or unexposed data is read before its lock; (iv) every verdict and PASS reports coverage, and zero coverage is INCONCLUSIVE; (v) the verdict table is the charter's; (vi) each exit criterion names its evidence; (vii) every approval the step needs is recorded; (viii) the documented commands run offline from a clean clone.
```

## Why

- Six phases in a row (v0.5.22 to v0.5.27) ended without a lock on C1; each review found new
  blocking findings, most of them in machinery written to answer earlier reviews
  ([v0.5.27 report, "Six attempts"](../../reports/v0.5.27-report.md)).
- v0.5.28 then ran the unchanged comparison once: X1 took 0.22 s of wall time, evaluated 54 of 54
  rows with no comparator error, and its gate returned `SURVIVED`
  ([run log](../../validation/v0.5.28/run-log.jsonl), entry 4;
  [summary](../../reports/v0.5.28-exploratory-summary.md)).
- Under item 1 today, a concrete, plausible scenario blocks whatever its risk to a verdict. The
  amendment keeps the categorical limbs and asks a scenario to be shown by a test that fails on the
  reviewed commit, so the deterministic test, not the reviewer's prose, decides.

## What changes and what stays

These lists are the author's, as written in the consultation.

**What it changes**
- The fourth limb of item 1, "a concrete, plausible scenario" (`CLAUDE.md:157-159`), becomes a test that must fail on the reviewed commit.
- The builder runs that test, since reviewers are read-only.
- Fault-injection states no longer block.
- The pre-freeze round review uses the same classification; in v0.5.26 it added four blockers after the freeze (`ROADMAP.md:257-259`).
- The prompt is capped at 40 lines and carries an eight-point checklist.

**What it keeps**
- The three categorical limbs: established breach, missing prerequisite, missing or invalid evidence.
- Items 2 to 6, including the fail-before, pass-after evidence of a fix and the one fix plus one delta round of the freeze.
- The gate, the blind reviews, every stop and approval, and all earlier records and labels. F1 to F8 stay recorded as they were.

## F1 to F8 under this text (the author's reading)

The findings of the v0.5.27 freeze review
([backlog](../../backlog/v0.5.27-freeze-review-findings.md)), classified by the author of the text,
as of v0.5.27 (X1's result is not used). This is that author's reading, not a decision: no finding,
label or record changes.

| # | Class | Reason |
|---|---|---|
| F1 | not blocking | It needs a planted link, and the refusal still happens; no wrong status results. |
| F2 | not blocking | It needs a hand-made package the comparator never writes. |
| F3 | **blocking (b)** | A synthetic input the procedure accepts makes the one run incomplete: a registered execution lost. |
| F4 | not blocking | The logger cannot produce the out-of-order log, and a missing approval is a second independent fault. It moves to checklist (vii) and the gate. |
| F5 | not blocking | The zero-time start needs an injected clock, and the disk figure is a bound. |
| F6 | not blocking | The private record is not the evidence a verdict or criterion rests on; it is an erratum. |
| F7 | not blocking | It qualifies the evidence of fixes for findings that no longer block; it is an erratum. |
| F8 | not blocking | A slip in the prompt; it is an erratum. |

## The other text of the same consultation

The same consultation of 2026-12-19 also asked Codex. Its answer,
[`codex-answer.md`](../consult-2026-12-19/codex-answer.md), section 2, proposed another text for
item 1: block an established breach, a missing prerequisite or missing evidence, and a behavioural
defect shown by an offline synthetic reproduction or "a complete checkable trace". By its own
classification, 7 of the 8 findings (F1 to F7) would still block under it; only F8 would not.

The maintainer chose this text on 2026-12-19. It keeps the same three categorical limbs, but a scenario blocks only
through a test that the builder runs on the reviewed commit and that fails for the stated reason,
and the starts such a test may use are named. Under it, by its author's reading, one finding of
eight (F3) blocks. The other text would leave the pattern that stopped six phases largely in place.

## Sources

Each read on 2026-12-19.

- H. Jin and H. Chen, "Are LLMs Reliable Code Reviewers? Systematic Overcorrection in Requirement
  Conformance Judgement", arXiv:2603.00539 (2026), <https://arxiv.org/abs/2603.00539>. Its abstract
  reports that LLMs often classify correct code as non-compliant, that prompts asking for
  explanations and proposed corrections raise the misjudgment rate, and proposes treating the
  model's proposed fix as "executable counterfactual evidence".
- S. E. Farrag, "What Do Explanations and Fixes Add to LLM Code Review? A Replication on Audited
  Benchmarks", arXiv:2611.39209 (2026), <https://arxiv.org/abs/2611.39209>. Its abstract: asking for
  an explanation and a fix raised false rejection by 5.4 percentage points over a verdict alone,
  less than in the original study; with adjudicated labels, 3.7% for verdicts alone and 5.9% for
  explain-and-fix review.
- American Economic Association, "Policy and Protocol on Third-Party Verifications",
  <https://www.aeaweb.org/journals/data/policy-third-party>. The third-party replicator follows a
  checklist, "relying exclusively on the README", and writes a report to the AEA Data Editor.
- ACM, "New Changes to Badging Terminology" (document last revised August 24, 2020),
  <https://www.acm.org/publications/badging-terms>. "Results Reproduced": for computational
  experiments, "an independent group can obtain the same result using the author's own artifacts".
