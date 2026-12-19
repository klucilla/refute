DECISION: 1, 2, 4, 5

**Change the review rule, give C1 one final, tightly bounded confirmatory attempt, then harden the core and publish a release.** Keep the existing comparison rule unchanged, including C1-45.

I reject the proposal that *every* blocking finding must demonstrate a changed scientific result. I recommend a narrower change that requires demonstrable consequences while protecting the integrity of the evidence.

## 1. Why

1. **The main obstacle is the verification machinery.** Six attempts failed before the lock. The latest bundle contained 2,901 lines of Python and 2,291 lines of tests. None of its eight freeze findings was in `compare/c1.py` or `inputs.py`. `docs/reports/v0.5.27-report.md:29–34,72–84`, `docs/backlog/v0.5.27-freeze-review-findings.md:25–29`.

2. **C1 is the strongest available route to a real verdict.** The printed-number audit, transcription, input identities and historical evidence have already been independently checked. Starting another scientific target would discard much of that advantage. `docs/validation/v0.5.27/freeze-review/freeze-answer.md:237–256`.

3. **The exploratory run establishes feasibility.** All 54 rows were evaluated, all ten integrity comparisons succeeded, and there were zero comparator errors. The locked execution and its acceptance machinery remain untested on those real inputs. `docs/reports/v0.5.28-exploratory-summary.md:17–38`.

4. **A result-changing-only rule would jeopardize integrity.** The first blind review of Convergent reviews already identified this exact problem. A missing approval, broken order proof or missing evidence can invalidate a perfectly computed number. `docs/plans/convergent-reviews/README.md:37–53`.

5. **The evidence favors shorter review instructions.** The studies summarized in the backlog support separating judgment from requests for explanations and fixes. They do not establish that Refute's specific findings are false positives. `docs/backlog/v0.5.27-freeze-review-findings.md:58–71`.

6. **C1-45 must remain untouched.** Its manifest expression, printed value and predicate were fixed before X1. Changing the rounding treatment now would create a post-result methodological decision. `calibration/v0.5.27/c1_manifest.csv:46`, `docs/backlog/v0.5.28-exploratory-findings.md:8–19`.

7. **Contacting the author now would introduce information unnecessary to the registered question.** Unrounded masses could explain the discrepancy later. The original comparison concerns the published artifacts at their pin. `docs/plans/v0.5.27-charter.md:6–11`, `ROADMAP.md:608–615`.

8. **Core hardening is important, but it can follow C1.** R11 and R12 already have bundle-specific protections. The external audit identified serious general defects, particularly A01 and A02, without identifying an affected historical verdict. `docs/validation/v0.5.27/freeze-review/freeze-answer.md:372–373`, `docs/backlog/audit-2026-12-12-findings.md:3–13`.

9. **Visibility has greater value after a completed replication.** A reproducible negative result is a legitimate demonstration of Refute's purpose. Publication remains subject to the embargo and right of reply. `CLAUDE.md:35–45,281–282`, `docs/right-of-reply.md:15–62`.

## 2. Step 1. The review rule

### Exact proposed text

Replace item 1 of **Convergent reviews** with the following 14 lines, following its blind review and explicit adoption.

```text
1. Blocking findings. For charter, lock-spec and freeze reviews:
   Block an affected step for an established safeguard breach, missing prerequisite,
   or missing, invalid or unverifiable evidence required to authorize or accept it.
   For a behavioral defect, require a deterministic offline synthetic reproduction,
   or a complete checkable trace when execution is unauthorized or unnecessary.
   Show the applicable rule, reachable state, actual behavior and required behavior.
   The difference must change a verdict, coverage, criterion, admissibility,
   required completion, or compliance with a binding safeguard.
   A hypothetical state outside the declared execution model does not suffice.
   A documentary discrepancy alone is an erratum when compliance and all required
   evidence remain independently established and no mandatory stop was breached.
   Review only authority and order, input identity, computation and coverage,
   acceptance evidence, and applicable safeguards. Cite the evidence for each block.
   Use a short prompt. Request classification and evidence, without proposed fixes.
```

### What changes

- **The reviewer must establish a consequence.** A possibility alone carries insufficient weight.
- Counterexamples may concern missing evidence, wrongful acceptance or loss of a required execution, alongside incorrect scientific results.
- Clearly bounded execution assumptions become relevant to classification.
- Documentary discrepancies with independently established compliance become errata.
- Diagnosis and proposed remediation are separated from the initial review.

### What stays

Items 2–6 of Convergent reviews remain unchanged, including deterministic evidence of fixes, the fresh freeze review, the single corrective batch and its same-thread delta review.

All standing safeguards remain. The rule grants no data access, rerun, execution or approval. It does not alter the independent gate or the blind-review protocol.

For reference, the current requirements are in `CLAUDE.md:144–186`.

### Short reviewer prompt

> Review the frozen commit under Convergent reviews item 1. Check authority and order, input identity, computation and coverage, acceptance evidence, and applicable safeguards. For each blocker cite the requirement, reachable state, actual behavior, required behavior and consequence. Return APPROVABLE or NOT APPROVABLE, followed by blockers and backlog items. Do not propose fixes.

Include any quotations independently required by the applicable charter.

### Classification of F1 through F8

These are retrospective classifications under my proposed rule, using the evidence available at the v0.5.27 freeze. They change no historical finding or decision.

| Finding | Classification | Reason |
|---|---|---|
| F1 | **Blocking** | The ordinary-file inventory and startup imports can violate an explicit pre-E4 access restriction before refusal. |
| F2 | **Blocking** | Concrete contradictory observations can pass validation and support an unjustified negative verdict. |
| F3 | **Blocking** | The supplied equal-list counterexample produces an error row rejected by its own checker, losing the required execution. |
| F4 | **Blocking** | An explicitly invalid execution chronology or missing approval can receive a successful recount. |
| F5 | **Blocking** | The demonstrated control flow permits a zero-budget launch and lacks reliable completion evidence. The disk arithmetic alone is an erratum. |
| F6 | **Blocking** | The approved charter explicitly requires evidence absent from the private records. The omission is established by code and tests. |
| F7 | **Blocking** | The missing before-build identity and tests failing for unrelated reasons leave mandatory correction evidence unestablished. |
| F8 | **Non-blocking** | The required quotations were omitted, but the reviewer explicitly confirmed reading and applying all three sections. Record the deviation. |

Evidence by finding, respectively, in `docs/validation/v0.5.27/freeze-review/freeze-answer.md:17–35,37–62,64–84,86–120,122–149,151–167,169–201,203–217`.

**Seven blockers survive.** This is an important conclusion. Changing the review standard alone would have failed to unlock v0.5.27.

The project's larger opportunity is to reduce unnecessary obligations in the next charter, before approval, and simplify how the remaining obligations are satisfied.

## 3. First two steps

### Step 1. Adopt evidence-based review

**Expected maintainer stops — 1.**

One adoption decision in #218, covering the exact reviewed text and its implementation, with separate explicit approvals where applicable. The earlier ADOPT-CR decision provides a precedent for grouping them. `docs/plans/convergent-reviews/adopt-cr-body.md:1–16`.

**Scope**

- Fresh, independent, blind review of the proposed rule.
- Compare its treatment of historical findings, including genuine wrong-result cases from v0.5.22 and v0.5.25.
- Require the blind reviewer to test specifically for missing approvals, zero coverage, hidden-data access, false acceptance and unverifiable evidence.
- Adopt prospectively, retaining the proposal, review and precise final text.
- Use exclusively resources guaranteed to incur zero charges.

**Out**

- C1 implementation, scientific execution or reruns.
- Changes to thresholds, verdict algorithms or vocabulary.
- Extra freeze rounds.
- Changes to the gate protocol or standing approval requirements.
- Paid reviewers, paid API calls and potentially billable infrastructure.

**Three most likely failures**

| Failure | Response |
|---|---|
| The blind review discovers a safeguard that the new wording weakens. | Correct the text before adoption and obtain the required review of the revision. |
| Reviewers interpret “reachable” too narrowly and dismiss meaningful evidence failures. | Retain the unconditional first clause covering prerequisites, safeguards and required evidence. |
| Shorter prompts reproduce the same rejection pattern. | Keep the evidence requirement and address mechanism complexity in step 2. Do not negotiate the blocker count. |

### Step 2. One final confirmatory C1 attempt

**Expected maintainer stops — 5 through closure, assuming success and no exceptional events.**

| Stop | Decisions |
|---|---|
| 1. Opening | Explicit resumption, changed approach, fresh exposure authority, charter, caps and named rerun approvals. |
| 2. Lock | Exact verified commit, applicable full CI evidence, lock authorization. |
| 3. Execution | Successful deterministic lock and input verification, explicit authorization of the C1 execution. |
| 4. Author | Separate approval of the notice and email, grouped when ready. The maintainer sends both. |
| 5. Closure | Independent gate, report, label and closure. Public text and publication retain their individual approvals. |

A fourth rather than fifth visit may be possible through the deterministic intermediate-check provision in `CLAUDE.md:102–110`. I would budget five. Publication after the reply period may require an additional visit.

#### Scope

**A. Preserve the scientific question exactly**

- Same author repository pin, preprint and 54 manifest rows.
- Same predicates, expressions, printed values and precedence.
- Same input identities and evaluator.
- Same deterministic verdict table.
- Reuse E1b, E2b, E3b and the two human reads by verified hash.
- Cite all six earlier attempts and X1, carrying every applicable limits label and disclosure.

**B. Change the implementation strategy**

Use the smallest reviewed implementation that satisfies each mandatory obligation. Retain the v0.5.27 evaluator and lock protections as the starting point.

| Area | Recommended treatment |
|---|---|
| F1 | Establish trusted file identity before importing examined modules. Restrict evidence reads to named files. |
| F2 and F3 | Share the representation rules between producer and validator. Test contradictory observations and the exact list case. |
| F4 | Require a finite sequence of ordered before-and-after records and explicit approval evidence. |
| F5 | Use a conservative, documented resource bound and refuse uncertain starts. |
| F6 | Record coverage and provenance where required, with no separate scientific outcome from V1. |
| F7 | Commit the before-build snapshot before review. Retain behavioral failure evidence tied to exact immutable versions. |
| F8 | Use a mechanically checked review prompt containing every mandatory quotation. |

Do not recreate the v0.5.24 launcher, interruption recovery, retry machinery or a general-purpose execution framework.

**C. Make the seventh attempt final for this claim**

- One build review.
- One fresh freeze review.
- One corrective batch and one same-thread delta, as currently required.
- One locked measurement followed by one explicitly approved verification rerun.
- Immediate sealing, independent recount and independent gate.
- Seven-day execution time box, preserving any required reply period.
- If the lock fails again, close with documented limits and pause C1 indefinitely.

The next activity after such a failure is step 4. No eighth attempt.

#### The scientific outcome to accept

The existing decision table is explicit.

| Condition | Registered outcome |
|---|---|
| All 54 completed and agreeing, integrity established | `REPRODUCED` |
| All 54 completed, at least one disagreement, integrity established | `NOT_REPRODUCED` |
| Established author checksum mismatch under the registered precedence | `NOT_REPRODUCIBLE` |
| Insufficient evidence or applicable Refute-side uncertainty | `INCONCLUSIVE` |

Source `calibration/v0.5.27/compare/verdict.py:81–107`.

If the authorized locked execution independently produces 53 agreements and one disagreement, with all other acceptance conditions satisfied, **accept `NOT_REPRODUCED` for the precise 54-number claim**.

That conclusion would concern numerical agreement under the registered comparison. It would establish neither the cause of C1-45 nor the physical correctness of the astronomical system.

X1 remains exploratory regardless of the future outcome.

#### Out

- Adjusting C1-45's rounding tolerance.
- Introducing unrounded masses.
- Executing the author's code or waiting for `check1/`.
- Gaia recomputation, escape speed or binding-energy analysis.
- New dependencies, general core repairs, release work or site changes.
- Automatic retries, replacement executions or an additional freeze cycle.

#### Three most likely failures

| Failure | Response |
|---|---|
| The previous exposure now prevents legitimate confirmatory authority. | Resolve eligibility explicitly before opening. Obtain a blind-reviewed narrow exception if required. Otherwise leave C1 paused. |
| Fixes generate fresh blocking defects. | Use exact before-build identities, synthetic behavioral controls and the existing single delta. A remaining blocker ends the attempt. |
| Execution succeeds numerically but evidence, seal, order or verification fails. | Preserve the private artifacts, mark the affected criterion appropriately and issue no unsupported verdict. |

## 4. Current rules that block immediate execution

### A. C1 is expressly paused

CLOSE-V0528 item (b) requires a new maintainer decision in #218. It also prohibits publication and communication with the author under the current authority.

`docs/validation/v0.5.28/close-v0528-body.md:9–10`.

**Required action:** separately authorize resumption when opening the new phase.

### B. Exposure is now a more serious problem

Previous attempts relied on phase-specific authority for direct replication of files already read.

X1 has since established the actual outcomes of all 54 comparisons. The previous argument that the comparison had never been evaluated no longer holds.

`CLAUDE.md:114–137`, `docs/plans/v0.5.27-charter.md:24–28`, `docs/plans/v0.5.28-charter.md:13–19`.

**My decision:** require an explicit, independently blind-reviewed determination of eligibility before opening. If the standing direct-replication interpretation does not cover X1, adopt a narrow exception for deterministic replication of author-fixed, already-exposed public artifacts. Preserve the full disclosure and prohibit any result-informed change of question or predicate.

The repository already records this authorization-versus-exception distinction in `docs/plans/v0.5.23-charter-review/README.md:33–36`.

### C. The next C1 execution is a rerun

This is a material change from the position immediately before X1.

The new execution would produce values for cases already on record. A different driver, lock or command does not exempt it.

**Required action:** authorize the input check, locked C1 comparison and V1 separately by name, with reasons, exact procedures and triggers. Group those decisions where permitted.

`CLAUDE.md:83–90,119–128,295–296`.

### D. B6 needs explicit resolution

The existing algorithm gives a genuine checksum mismatch precedence over zero completed numerical rows. The previous review accepted the distinction between zero completed rows and zero examined evidence.

`docs/backlog/v0.5.27-freeze-review-findings.md:33–37`.

Retain that precedence only with explicit confirmation that the integrity comparison has positive, verified coverage. **Zero examined evidence must remain `INCONCLUSIVE`.**

### E. Zero cost is an absolute execution prerequisite

The existing workflow requires independent reviews and CI evidence. The earlier authorization for Claude plan usage cannot establish compliance with the present zero-cost constraint.

`docs/validation/v0.5.27/open-v0527-body.md:19–20`, `docs/plans/v0.5.27-charter.md:95–104`.

Use only demonstrably non-billable resources. If a mandatory review or CI operation could generate a charge, stop before undertaking it. Preserve the requirement.

### F. No phase is open, and the lanes remain suspended

`ROADMAP.md:92–95,112–115`.

This recommendation supplies a decision sequence and scope boundaries. It grants no authority to begin phase implementation, run comparisons, change rules or publish anything.

## 5. What follows C1

**Step 4. Core hardening**, prioritized by integrity.

1. R11, A02 and A01. Claim identity, invalid coverage and false dossier equality.
2. R12, A04 and A06. Tamper detection, consistency of verified inputs and concurrent operations.
3. Remaining audit findings in descending consequence and implementation cost.

**Step 5. Visibility.** Publish the site update and an engineering release after the hardening work. Include the replication result only when its publication conditions have been satisfied. Preserve all methodological limitations.

**Step 3 is deferred** to the author's right of reply or a separately registered follow-up. Do not make the first verdict dependent on receiving additional materials.

**Step 6 is rejected.** Pause C1 if the final attempt fails. Continue Refute.

---

**Bottom line:** Spend one rule decision and one bounded scientific phase on obtaining an honest, reproducible verdict. Accept disagreement if that is what the locked evidence establishes. Do not spend another six phases trying to perfect the machinery around a 0.22-second comparison.

This assessment used commit `5cb4c19326bcd42bf4be5571e7e59a109c4796dd`, read locally and offline. I made no changes, executed no scientific comparison and contacted nobody. The external studies were assessed through their repository summaries, without independent network verification.

