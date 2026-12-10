# Convergent reviews: the final text

**Status:** final text, not yet adopted. The maintainer decided on 2026-12-10 (#218) to adopt
[`proposal-v2.md`](proposal-v2.md) with the five edits of
[`blind-review-2-answer.md`](blind-review-2-answer.md) ("Safeguards affected and minimal edits")
applied exactly as written, and nothing more, with no third blind review. It takes effect only
through the guarded pull request, after the maintainer's approval citing its tree SHA (CLAUDE.md,
Two lanes, section 2.3).

- `proposal-v2.md`: SHA-256 `b18cd32b5232f3d510587a2bd3cb091c7964d26f54d78b5b25a1357676a3c9a7`.
- `blind-review-2-answer.md`: SHA-256
  `391332aa14633fe330729755a1fd1e48f93051a4069732255efb195c1b3b8a06`.

The final text is below; the next section lists each edit. The last section names the only words
that come from neither proposal v2 nor the second blind review.

## The final text

### CLAUDE.md: Convergent reviews (after Process diet 2, item 7)

Applies to charter reviews, lock-spec reviews (amendments included) and the freeze review, for phases opened after the maintainer records its adoption following its blind review. It changes no safeguard, individual approval, stop, review budget, budget stop or evidence requirement, and no earlier verdict or record. The phase gate (its protocol and vocabulary), pre-adoption blind reviews and the round's final review keep their own rules.

1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible scenario in which the artifact as written would produce a wrong verdict or criterion status or breach an applicable rule. Identify the relevant state, step and consequence where needed to establish the finding. Charter and lock-spec review prompts quote this item.
2. **Evidence of a fix.** Each blocking finding's fix comes with a deterministic test or check, where authorized and feasible, that fails for the stated reason before the fix and passes after it (offline synthetic fixtures; counts from JUnit XML), or, for a documentary or procedural finding, the exact records that show the correction. If neither suffices, the maintainer decides under the existing rules, and the affected step stays stopped until all applicable approvals, prerequisites and evidence requirements are satisfied. This grants no execution, data access, rerun or first run of third-party code.
3. **Delta rounds.** Round 1 reviews the whole artifact. Each later round resumes the same thread with the reviewed and current commits, the full diff, the open blocking findings and the fix evidence, and reviews only the fixes, the diff and the unchanged text the diff interacts with. A newly identified blocker must be resolved before any approval or step it affects, even if it is outside the diff. Record blockers that affect only a later step and bring them to the review for that step. The rules that send a fix back still apply.
4. **The freeze review** stays a fresh, read-only review of the whole frozen commit under item 1. Its blocking findings may be fixed once, each under item 2, and verified by one delta round in the same freeze conversation; a blocking finding that remains, or a new one within that round's scope, means the lock is not made. The one verification round is subject to applicable review limits and stops. Record the exact verified commit. The first lock may use only that commit, with every known blocking finding resolved.
5. **Proportionate checks.** Machinery is sized to what runs: the simplest check that satisfies the applicable sandbox, data-access, confidentiality, machine, dependency, approval and cap rules. External measurement may supply resource evidence only where the applicable rules permit it and it covers every applicable cap.
6. **Non-blocking findings** are recorded in the phase backlog and follow any applicable issue-tracking rule (a `WEAKENED` gate's findings still become issues). They alone do not stop a charter approval, a freeze or a lock.

### CLAUDE.md: cross-reference in the Process diet's Codex bullet (after "A fix that touches order, hidden-data access, coverage or evidence also goes back.")

For charter, lock-spec and freeze reviews, see also **Convergent reviews** below.

### ROADMAP.md: addition to Process diet 2, item 6 (after "That freeze review precedes the first lock that uses it.")

For phases covered by **Convergent reviews** (`CLAUDE.md`), that freeze review applies its finding criteria and its one fix-and-verify round. The phase gate and pre-adoption blind reviews keep their own requirements.

## The five edits

Everything not listed here is proposal v2's text, unchanged. That includes the ROADMAP.md sentence
and item 6.

### Edit 1: item 1, "make the blocking test cover every applicable rule"

- **v2 text replaced** ("the exclusive test and its enumerated grounds"; the edit keeps "the prompt
  instruction"): "A finding blocks only if it states a concrete scenario (the input or state, the
  step and the consequence), reachable from the pinned inputs, the registered procedure or a failure
  the procedure must handle (a crash, a timeout, a full disk, an interrupted run), under which, as
  written: (a) a verdict or a criterion's status would come out wrong; (b) evidence required for a
  PASS, an approval or a lock would be missing, invalid or unverifiable; or (c) a safeguard of
  Process diet 2, item 7, a mandatory approval or stop, the pre-registration order, a cap, or a rule
  on safety, privacy, embargo, the machine, deletion, dependencies or third-party code would be
  breached. A missing approval, prerequisite or required evidence is itself such a scenario. Any
  other finding is non-blocking, whatever severity it carries."
- **Text that enters:** "A finding blocks if it identifies an established breach, a missing
  prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible scenario
  in which the artifact as written would produce a wrong verdict or criterion status or breach an
  applicable rule. Identify the relevant state, step and consequence where needed to establish the
  finding."
- **Kept:** "Charter and lock-spec review prompts quote this item."
- **How the span was read:** the replaced span runs from "A finding blocks only if" to "whatever
  severity it carries". After the replacement, "A missing approval ... is itself such a scenario"
  would point at a scenario test that no longer exists, and its content is in the new text ("a
  missing prerequisite, missing, invalid or unverifiable required evidence"). The edit's reason names
  "Any other finding is non-blocking" as part of what goes.

### Edit 2: item 2, "condition the test on authorization and feasibility"

- **v2 text completed:** "Each blocking finding's fix comes with a deterministic test or check that
  fails for the stated reason before the fix and passes after it".
- **Text that enters:** "where authorized and feasible", placed on the test or check: "a
  deterministic test or check, where authorized and feasible, that fails ...". It does not qualify
  the alternative of records for a documentary or procedural finding.
- **v2 text replaced:** "the affected step stays stopped meanwhile".
- **Text that enters:** "the affected step stays stopped until all applicable approvals,
  prerequisites and evidence requirements are satisfied".

### Edit 3: item 3, "make known blockers follow the decision they affect"

- **v2 text replaced** ("the deferral sentence"): "A blocking finding outside that scope is recorded
  and passed to the freeze review; it does not by itself fail the round."
- **Text that enters:** "A newly identified blocker must be resolved before any approval or step it
  affects, even if it is outside the diff. Record blockers that affect only a later step and bring
  them to the review for that step."

### Edit 4: item 4, "bind freeze verification to the commit the lock will use"

- **v2 text completed:** item 4, at its end, after "means the lock is not made."
- **Text that enters:** "The one verification round is subject to applicable review limits and
  stops. Record the exact verified commit. The first lock may use only that commit, with every known
  blocking finding resolved."

### Edit 5: item 5, "remove the categorical exception"

- **v2 text deleted:** "A check that runs no third-party code and reads only public files that no
  lock, holdout, hidden window or reservation protects needs no container and no encryption of its
  outputs."
- **v2 text completed:** "External measurement may supply resource evidence only where it covers
  every applicable cap."
- **Text that enters:** "the applicable rules permit it and", before "it covers every applicable
  cap".

## Words from neither proposal v2 nor the second blind review

- **The bold label** `**Convergent reviews.**` that opens the block in `CLAUDE.md`, in place of v2's
  heading line.
- **The cross-reference sentence** in the Process diet's Codex bullet: "For charter, lock-spec and
  freeze reviews, see also **Convergent reviews** below." The first blind review suggested a
  cross-reference at that place but gave no wording. This sentence only points to the block and adds
  no rule. No blind review has seen it.
