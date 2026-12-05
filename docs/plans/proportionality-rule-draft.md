# Proportionality rule (DRAFT, not adopted)

**Mandate:** STRATEGY-2026-12-05, item 4 ([#218, comment 7442130282](https://github.com/klucilla/refute/issues/218#issuecomment-7442130282)):
"the cost of preparing a confirmatory measurement is bounded by a declared multiple of the
measurement's own cost; exposure declared from committed records as a limit; at most 5 Codex rounds
per lock, a missed cap being a stop and never a budget amendment; three maintainer stops per phase;
engineering releases are not phases". **Applies** to phases opened after the maintainer's adoption
in #218 is recorded. No earlier verdict, label or record changes; apart from what it states, it
relaxes no rule, and in doubt the existing rule applies.

## 1. Preparation is bounded by the measurement's cost

The approved charter commits, before preparation, the measurement's scope, a projection M of its
cost in CPU-h and in GB downloaded (only the registered measurement, with the evidence for M) and a
multiple k with the maintainer's reason. Per resource, preparation is capped at k × M; M = 0 allows
none. Preparation is every scientific execution of the phase before its lock commit, failed and
abandoned attempts included, each logged with its reserved maximum and actual use. Work starts only
if it fits both remaining caps. Reaching a cap, or losing the means to check it, is a stop under
section 6. M, k and the caps are never raised for the phase; existing budgets still apply.

## 2. Exposure is declared from committed records

Before selection, the record types, identifier aliases and deterministic search rules are
committed. The pre-registration records the lock's parent SHA, the search output and the source of
each documented exposure, every logged exploratory read included. A mere mention (such as the
selection output) is not exposure; known exposure or influence still disqualifies under Process
diet 2, item 4. If a newly recorded exposure invalidates the selection, the work stops and the
existing order and approval rules apply. Each result of the lock carries the limit 'exposure
declared from committed records only'.

## 3. At most five Codex rounds per lock

Every Codex request to design, assess or recheck the same intended lock counts from the first,
incomplete rounds and replacement drafts included, each committed with its ordinal, prompt, reviewed
SHA and outcome. A standing review is exempt only if it does no lock-design or lock-readiness work.
The lower of this cap and the charter's budget applies. Spent without `APPROVABLE`, it is a stop
under section 6; no further round or budget amendment resumes that attempt.

## 4. Three planned maintainer stops per phase

At most three routine stops: charter, lock (none without a lock) and closing. Only decisions ready
together share a comment, each with its own approval; a lock and its next step only under Process
diet 2, item 2. A phase closes only after its gate. Every other mandatory checkpoint, approval and
triggered stop stays; the phase report lists each stop with its trigger, decision and approval.

## 5. Engineering releases are not phases

A release that leaves rules, thresholds, locks, calibrations, frozen batteries, verdicts and
scientific records unchanged is engineering work outside a phase, also while the lanes are on hold.
It keeps Working mode (v0.3), one Codex round, `scripts/ci_evidence.py <sha> --level full` on the
exact commit, the dependency rules, and the public-text, tag and publication approvals and checks of
`docs/data-publication.md`. A release that would change any of those items is phase work.

## 6. The choice at a stop of sections 1 or 3

(a) The maintainer may lock the existing candidate only if committed evidence establishes every
mandatory prerequisite and no blocking finding remains; residual limitations go into the
pre-registration and the ROADMAP's limits-label rule applies as it stands. (b) Otherwise the
measurement is recorded as 'not run' and the maintainer records the closing decision under the gate
and advance rules. A stop gives no scientific verdict and no basis for advancing.

## 7. What adoption would change (not edited yet)

`CLAUDE.md`: "Phases", item 2 (releases), with "Two lanes" and Working mode aligned with section 5;
both lock-round limits ("Exploratory and confirmatory work" and "Process diet") replaced by section
3; Process diet 2, items 1, 2 and 4, amended for sections 1, 4 and 2; section 6 added, bound by
item 7. `ROADMAP.md`, "How phases work": the release exception of section 5. Unchanged: the gate,
the advance rule and its amendment, the limits-label rule, the non-negotiable rules, Process diet 2,
item 7, and every safety, privacy, machine, deletion and dependency rule.
