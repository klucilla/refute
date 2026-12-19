# Blind review of Amendment 1

**Recommendation: adopt with edits.** The proposal preserves the substantive rules by declaration, but weakens their enforcement during review. A finding can become non-blocking even when it identifies a concrete path to a prohibited outcome.

I reviewed only the three specified files, in read-only mode. Both the proposal SHA-256 and the fenced text SHA-256 match their stated values. No files were changed.

## (a) Safeguards affected

### 1. Established breaches and required evidence

**Severity: High**

The existing rule, `CLAUDE.md:156-159`, makes the following blocking:

> an established breach, a missing prerequisite, missing, invalid or unverifiable required evidence

The proposed item 1(a), `proposal.md:18`, narrows this to:

> a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or approval, or a prerequisite the charter names

And:

> evidence the charter names as the basis of a verdict, a PASS or an exit criterion

The charter is not the exclusive source of mandatory prerequisites or evidence.

`CLAUDE.md:100-101` explicitly states:

> Assessment is not execution: a precondition that a charter or an earlier decision registered (#224 before Part B) stays.

`CLAUDE.md:161-166` independently requires evidence of blocking fixes:

> Each blocking finding's fix comes with a deterministic test or check, where authorized and feasible, that fails for the stated reason before the fix and passes after it

A requirement established by an earlier decision or a standing procedural rule can fall outside the proposed enumeration.

**Consequence:** A documented omission can lose its blocking classification even though the underlying requirement remains mandatory.

### 2. Protection against foreseeable scientific failures

**Severity: Critical**

`CLAUDE.md:144-148`, Process diet 2, item 7, requires:

> Preserve pre-registration order, locks, hidden data, rerun approval, deterministic verdicts and their vocabulary, evidence for every PASS, zero coverage as `INCONCLUSIVE`

The current blocking rule, `CLAUDE.md:157-159`, includes:

> a concrete, plausible scenario in which the artifact as written would produce a wrong verdict or criterion status or breach an applicable rule.

The proposal replaces this protection with:

> A finding blocks only as (a) or (b).

And:

> It gives a complete offline test on synthetic fixtures.

And:

> it blocks only if it fails for the stated reason

Finally:

> Every other finding is non-blocking

This creates a gap between an established breach and a demonstrated prospective failure. A reviewer can establish a concrete execution path before the execution occurs without possessing a qualifying executable reproduction.

The gap affects the following specific rules.

| Existing rule | Wording affected |
|---|---|
| `CLAUDE.md:39-41` | “Verdicts come only from deterministic, versioned, reproducible code.” |
| `CLAUDE.md:286-288` | “No check may PASS without evidence that it examined data. Every TestResult reports its coverage; zero coverage is INCONCLUSIVE, never PASS.” |
| `CLAUDE.md:135-136` | “No holdout, hidden window or reserved confirmation set is read before its own lock reveals it, whether its phase is open, paused or closed.” |
| `CLAUDE.md:122-123` | “Every rerun needs issue approval of its reason and exact procedure before it runs, in the charter or later.” |

The problem is particularly serious for protected data. Once read prematurely, its confidentiality for confirmation cannot be restored by a subsequent review.

### 3. Excluded starting conditions and failure consequences

**Severity: High**

Proposed item 1(b), `proposal.md:19`, excludes:

> a hand-made output, a planted link, an injected clock or a second independent fault

It also limits qualifying consequences to:

> a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, or protected data read out of order.

These restrictions can exclude realistic states and breaches whose scientific output happens to remain unchanged.

For example, an unauthorized rerun that produces identical results is still prohibited.

`CLAUDE.md:295-296` requires:

> Every rerun needs its approval recorded in a GitHub issue, with the reason and the exact procedure, before it runs.

`ROADMAP.md:24-26` makes the distinction explicit:

> A breach of a stop, of rerun approval, of pre-registration order or of a hidden-data rule is never a slip: it is reported as a breach, and the result it touches is not evidence.

The amendment's reproduction criteria do not capture every prospective violation of these rules.

### 4. Escalation and mandatory stops

**Severity: High**

Existing item 2, `CLAUDE.md:164-166`, states:

> the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.

Proposed item 1 states:

> the maintainer decides and the affected step stays stopped until then.

The proposed wording ends the express hold at the decision. The existing wording ends it when the requirements are satisfied.

The proposal also provides escalation only for disagreement on (a) or a test that cannot run where authorized. It does not expressly cover a disputed reproduction, an inconclusive execution or missing reproduction evidence.

**No mandatory approval is expressly repealed.** The concern is an ambiguous release condition for the review hold.

### 5. Checklist coverage

**Severity: Medium**

The non-negotiable rule, `CLAUDE.md:286-287`, requires:

> Every TestResult reports its coverage

Proposed checklist item (iv) requires:

> every verdict and PASS reports coverage, and zero coverage is INCONCLUSIVE

A failed, skipped or inconclusive TestResult can be outside that checklist wording.

Additionally, the instruction:

> each tagged (a) or (b)

provides no valid tag for the non-blocking findings that item 6 requires reviewers to preserve.

## (b) Concrete counterexamples

These are constructed counterexamples to the proposed classification rule. They are not findings about an implementation or claims about historical executions.

They assume the reviewer and builder agree that a prospective failure has not yet become an established breach under (a). That assumption matters because disagreement on (a) would trigger escalation.

| Scenario | State | Step | Consequence |
|---|---|---|---|
| **B1. Wrong verdict** | A registered threshold is 0.950. A lock specification instructs the implementation to round scores to three decimals before comparison. An admissible score is 0.9496. | The reviewer traces the rounding to 0.950 during specification review. No executable implementation exists yet, and no qualifying test is supplied. | The specification can advance with a demonstrated false acceptance path. No actual verdict has yet been issued. |
| **B2. Zero coverage accepted** | A procedure initializes an empty collection of successful checks. Its deadline can expire before the first observation. | The aggregation returns `all([])`, yielding true. The deterministic reproduction requires an injected clock, expressly excluded by (b). | The prospective zero-coverage PASS can be classified as non-blocking despite the non-negotiable rule. |
| **B3. Protected data read prematurely** | A documented pre-lock discovery command follows directory links. An existing shared cache contains a link to a reserved confirmation directory. | The reviewer traces the traversal. Reproducing that state on synthetic fixtures requires creating the link. | The finding can be excluded as involving a planted link. The real pre-lock command could expose reserved data before its lock. |
| **B4. Missing evidence** | An earlier approved decision requires a feasibility record before a measurement. The current charter does not repeat that prerequisite. The record is absent. | The reviewer identifies the earlier decision and the absent record. No behavioral test is applicable. | The omission can fall outside (a)'s charter limitation and outside (b), allowing review to advance despite an outstanding prerequisite. |
| **B5. Unauthorized rerun** | A recovery procedure retries a completed scientific execution following an acknowledgement failure. Its outputs are deterministic. | The retry produces identical values and statuses without obtaining rerun approval. | A synthetic reproduction can demonstrate the unauthorized second execution without demonstrating any consequence enumerated in (b). |

**Important boundary:** These scenarios establish a path through the amended review classification. They do not establish permission to perform the prohibited action. Independent stops, approvals and gate requirements remain applicable.

That distinction does not eliminate the defect. Existing item 6, `CLAUDE.md:184-186`, expressly says non-blocking findings:

> alone do not stop a charter approval, a freeze or a lock.

## (c) Minimal edits

The following replacements preserve the proposal's reproduction requirement for ordinary behavioral findings while retaining a narrow route for demonstrable violations of existing rules.

### Edit 1. Preserve categorical requirements

Addresses A1 and B4.

**Replace**

> a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or approval, or a prerequisite the charter names is breached or unmet, or that evidence the charter names as the basis of a verdict, a PASS or an exit criterion is missing, invalid or unverifiable.

**With**

> an applicable rule is breached, a required prerequisite is unmet, or required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force.

**Reason:** The source of a binding requirement must not determine whether its established violation blocks.

### Edit 2. Preserve demonstrable prospective violations

Addresses A2, A3 and B1 through B3.

**Replace**

> It needs no reproduction.

**With**

> It also qualifies under (a) if it cites the applicable rule and gives a complete, checkable trace from a concrete, plausibly reachable state through the reviewed artifact to a wrong verdict, a wrong criterion status or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement. The trace must establish reachability and consequence without assuming the defect it alleges. Neither case needs executable reproduction.

**Reason:** A demonstrated failure path must remain actionable before execution, particularly where execution itself could compromise protected data.

### Edit 3. Cover mandatory procedural violations

Addresses A3 and B5.

**Replace**

> a registered execution lost, or protected data read out of order.

**With**

> a registered execution lost, protected data read out of order, or a breach of a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or an approval requirement.

**Reason:** A reproduced procedural violation remains material even when its numerical outputs are unchanged.

### Edit 4. Preserve the existing release condition

Addresses A4.

**Replace**

> If the reviewer and the builder disagree on (a), or a (b) test cannot run where authorized, the maintainer decides and the affected step stays stopped until then.

**With**

> If the reviewer and the builder disagree on (a) or on the result of a (b) test, or a qualifying test cannot run where authorized or yields no conclusive evidence, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied.

**Reason:** A maintainer's decision resolves the dispute without dispensing with independent requirements.

### Edit 5. Restore the coverage rule verbatim in substance

Addresses A5 and B2.

**Replace**

> every verdict and PASS reports coverage, and zero coverage is INCONCLUSIVE

**With**

> every TestResult reports coverage, every PASS has evidence that it examined data, and zero coverage is INCONCLUSIVE, never PASS

**Reason:** The checklist must cover every TestResult and require affirmative evidence of examination.

### Edit 6. Permit complete reporting

Addresses A5.

**Replace**

> each tagged (a) or (b)

**With**

> each tagged (a), (b) or non-blocking under item 6

**Reason:** Reviewers need an explicit classification for findings that must be recorded without blocking.

## Overall judgment

The amendment has a legitimate objective. Requiring reproducible behavioral findings can reduce speculative objections and unnecessary review cycles.

Its central defect is making executable reproduction the exclusive route for prospective failures, including failures whose consequences are irreversible or whose implementation does not yet exist.

The six edits retain the bounded review process, synthetic testing, builder verification, single freeze correction round and existing approval structure. They also preserve a checkable evidentiary standard for exceptional cases.

I cannot independently validate the proposed F1 through F8 classifications from the three supplied files. Their underlying findings and implementations are outside the authorized review scope.

ADOPT WITH THESE EDITS