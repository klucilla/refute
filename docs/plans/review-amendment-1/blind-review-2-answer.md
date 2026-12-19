# Second blind review of Amendment 1, v2

**Finding:** The proposal preserves the substantive rules but weakens their enforcement during review in two circumstances. Both can be corrected without restoring the previous standard of merely plausible scenarios.

I verified the requested commit, the proposal's SHA-256 and the fenced block's SHA-256. I examined only the three specified files. No files were changed.

## (a) Safeguards affected

### 1. A demonstrable defect can become non-blocking because a synthetic test is possible

**Severity: High**

The existing rule in `CLAUDE.md:156-160` makes the following sufficient to block:

> a concrete, plausible scenario in which the artifact as written would produce a wrong verdict or criterion status or breach an applicable rule.

The proposed text, lines 19-21, introduces three restrictions:

> only where a (b) test cannot be written without real, protected or unexposed data

> it blocks only if it fails for the stated reason

> Every other finding is non-blocking (item 6)

Together, these exclude even a complete, checkable demonstration of a prospective defect when a synthetic test could be written but has not been supplied.

The affected safeguards are:

| Source | Existing rule |
|---|---|
| `CLAUDE.md:144-148`, Process diet 2, item 7 | “Preserve pre-registration order, locks, hidden data, rerun approval, deterministic verdicts and their vocabulary, evidence for every PASS, zero coverage as `INCONCLUSIVE`” |
| `CLAUDE.md:286-288`, non-negotiable rules | “No check may PASS without evidence that it examined data. Every TestResult reports its coverage; zero coverage is INCONCLUSIVE, never PASS.” |
| `CLAUDE.md:135-136` | “No holdout, hidden window or reserved confirmation set is read before its own lock reveals it” |
| `CLAUDE.md:174-179`, freeze review | “The first lock may use only that commit, with every known blocking finding resolved.” |

The last rule matters because `CLAUDE.md:184-186` explicitly says of non-blocking findings:

> They alone do not stop a charter approval, a freeze or a lock.

The amendment therefore changes which known defects must be resolved before locking.

**Important qualification:** An existing breach established by the record still qualifies under the first sentence of (a). The gap concerns prospective defects whose reachability and consequence can be demonstrated before an offending execution exists.

The escalation clause does not fully close this gap. Both parties can agree that the trace is correct, that a synthetic test is feasible and that none was supplied. There is then neither a disagreement nor a qualifying test that failed to run.

### 2. The exclusions can override an existing lock obligation

**Severity: High**

`CLAUDE.md:236-237` states:

> Any edit after locking = TAMPERED.

Process diet 2, item 7, additionally requires:

> Preserve pre-registration order, locks, hidden data

The proposed text, line 20, initially recognizes the obligation:

> or from an edit after the lock that the lock must detect

It immediately qualifies that permission:

> a hand-made output, a planted link, an injected clock or a second independent fault is not such a start.

The wording does not distinguish an artificial precondition used to manufacture a failure from a modification that **is itself the edit the lock must detect**.

Route (a) also excludes those starting conditions and does not expressly admit post-lock edits.

Consequently, a genuine lock-integrity failure can be excluded even when reproduced synthetically.

### Rules I found preserved

I found no direct removal of:

- Mandatory individual approvals and checkpoints (`CLAUDE.md:102-110`).
- Rerun authorization (`CLAUDE.md:119-128`).
- Exact-commit CI requirements (`CLAUDE.md:488-489`).
- The phase time box, advancement conditions, independent gate or mandatory blind reviews (`ROADMAP.md:12-77`).
- The requirement to block an established absence of required evidence.

The proposed classification of a round's final review changes its treatment of findings, but does not itself remove that review or its existing approval requirements.

## (b) Concrete failure scenarios

These are hypothetical counterexamples to the proposed rule, not findings about implementation files outside the supplied checkout.

### Scenario 1. Zero coverage produces a PASS and a wrong verdict

**State:** A frozen implementation evaluates a check using `all()` over observations remaining after filtering. Its documented inputs permit a dataset whose observations are all masked. The implementation has no empty-input guard.

**Step:** The reviewer supplies a complete trace showing that the filtering produces an empty collection, `all([])` evaluates to true, the check reports `PASS` with coverage zero, and the verdict table returns `SURVIVED` when every check passes. No execution has occurred, and the reviewer supplies no executable test.

**Consequence:** The prospective failure can be classified as non-blocking because synthetic reproduction is possible. The freeze can proceed despite a demonstrated path to a wrong verdict and a PASS without evidence of examined data.

A reviewer who establishes the code itself as a present breach could invoke the first sentence of (a). The text does not guarantee that interpretation for a prospective execution.

### Scenario 2. Protected data is read before its lock

**State:** A proposed procedure permits a manifest containing both exposed files and reserved confirmation files. Its validation step opens every listed file to inspect its contents before checking which entries belong to the locked confirmation set.

**Step:** The reviewer traces an accepted manifest through the specified sequence and demonstrates that the first reserved file is opened before its lock reveals it. Synthetic files could reproduce the sequence, but no executable test accompanies the finding.

**Consequence:** Under the restrictive reading of (a), the finding can enter the backlog. The freeze can proceed. Executing that procedure would expose protected data prematurely.

`ROADMAP.md:24-26` makes the eventual consequence explicit:

> A breach of a stop, of rerun approval, of pre-registration order or of a hidden-data rule is never a slip: it is reported as a breach, and the result it touches is not evidence.

The later exclusion of the result cannot undo the exposure.

### Scenario 3. A post-lock substitution escapes verification

**State:** A lock covers an operative test-plan file. Its verifier skips symbolic links during verification instead of rejecting them. The original locked file is an ordinary file.

**Step:** An offline synthetic test creates the lock normally, then replaces that file with a symbolic link to different contents. This substitution is the sole post-lock modification. The verifier returns success because it skips the link.

**Consequence:** The test demonstrates an incorrect verification status, but its starting modification can be excluded as “a planted link.” The lock-integrity finding can therefore become non-blocking despite executable evidence.

### Missing evidence

I found **no independent bypass for required evidence already missing at the reviewed commit**.

Proposed item 1(a) expressly covers:

> required evidence is missing, invalid or unverifiable, whether required by a standing rule, a charter or a decision in force.

The erratum provision applies to “Every other finding,” so it cannot legitimately downgrade an established absence covered by (a).

Scenario 1 nevertheless demonstrates how a future execution could produce a PASS without the required evidence and escape preventive review.

## (c) Minimal edits

### Edit 1. Admit complete demonstrations even when synthetic reproduction is possible

**Location:** Proposed item 1(a), line 19.

**Replace:**

> It also qualifies under (a) only where a (b) test cannot be written without real, protected or unexposed data, if it cites the applicable rule

**With:**

> It also qualifies under (a), whether or not a (b) test can be written, if it cites the applicable rule

**Reason:** A complete, checkable demonstration that establishes reachability and consequence should remain blocking even when executable reproduction is technically possible.

All subsequent requirements concerning accepted inputs, excluded starting conditions and proof of consequence remain intact. A merely plausible scenario remains insufficient.

### Edit 2. Preserve the obligation to detect post-lock edits

**Location:** Proposed item 1(b), line 20.

**Replace:**

> The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start.

**With:**

> The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect. A hand-made output, a planted link, an injected clock or a second independent fault is not such a start, except where the modification itself is the edit the lock must detect. No second independent fault is permitted.

**Reason:** A mandatory integrity check must be reviewable against the very modification it is required to detect, without permitting unrelated faults to manufacture a failure.

### Edit 3. Apply the same post-lock exception to documentary proof

**Location:** Proposed item 1(a), line 19.

**Replace:**

> from inputs the documented procedure accepts (a hand-made output, a planted link, an injected clock or a second independent fault is not such a start)

**With:**

> from inputs the documented procedure accepts or from an edit after the lock that the lock must detect (the starting conditions and exclusions of (b) apply)

**Reason:** Both proof routes should recognize the same mandatory lock-integrity obligations and exclude the same artificial preconditions.

## Final assessment

The amendment's objective is defensible. Requiring evidence of reachability and consequence provides a meaningful distinction between demonstrated defects and speculative hardening.

The three edits retain that distinction, preserve the offline reproduction route, and prevent the review procedure from downgrading demonstrated violations of existing safeguards.

ADOPT WITH THESE EDITS