# Proportionality rule (DRAFT, not adopted)

**Status:** a draft for one blind review; it changes nothing until the maintainer adopts it in #218.
**Mandate:** STRATEGY-2026-12-05, item 4
([#218, comment 7442130282](https://github.com/klucilla/refute/issues/218#issuecomment-7442130282)):
"A one-page proportionality rule is drafted (the cost of preparing a confirmatory measurement is
bounded by a declared multiple of the measurement's own cost; exposure declared from committed
records as a limit; at most 5 Codex rounds per lock, a missed cap being a stop and never a budget
amendment; three maintainer stops per phase; engineering releases are not phases)."
**Applies** to phases opened after its adoption is recorded. No earlier verdict, label or record
changes. Apart from what it states, it relaxes no rule; in doubt, the existing rule applies.

## 1. Preparation is bounded by the measurement's cost

- **Declared in the charter, before work:** the measurement's projected cost M (CPU-h and GB
  downloaded by the runs the lock will authorize, with how M was projected) and a multiple k (a
  whole number from 1 to 50).
- **Preparation** is every scientific execution of the phase before its lock commit (pilots,
  development runs, probes, inventories, failed and abandoned attempts included), counted as the
  phase log already counts them. Its CPU-h and its downloads are each bounded by k × M, with a floor
  of 1 CPU-h and 1 GB.
- **Reaching a bound is a stop.** No further preparation runs. k, M and the bounds are never raised
  for that phase, by amendment or by a cap line. The maintainer chooses (a) or (b) of section 6.
- **Not covered:** language-model work (Codex rounds, reviewer tokens) is bounded by section 3 and
  by the charter's existing token caps, not converted into CPU-h.

## 2. Exposure is declared from committed records

- **What counts as exposed:** the pre-registration lists as exposed every target that a committed
  file names at the lock's parent commit, found by a deterministic search of the committed tree
  that the pre-registration fixes (its patterns and identifiers). No scan of `.cache/`, the Drive,
  Zenodo or any uncommitted file is required or made for this purpose.
- **The limit:** every result of that lock carries the label 'exposure declared from committed
  records only'.
- Item 4's logging rule stands: a target looked at in exploration is logged, so it is committed and
  counts as exposed.

## 3. At most five Codex rounds per lock

- Every Codex round whose subject includes the pre-registration or a file the lock will hash counts,
  from the first one. The fifth round without `APPROVABLE` is a stop: no sixth round, no budget
  amendment. The maintainer chooses (a) or (b) of section 6.
- The round's final review, the gate and reviews a standing rule requires stay outside this count,
  as today.

## 4. Three maintainer stops per phase

- **The planned stops:** (1) the charter; (2) the lock, with everything ready at that point,
  including the approval to run under Process diet 2, item 2 (the deterministic check that must
  pass in between is named); (3) the closing: report, gate and close decision in one comment. A
  phase without a lock plans stops (1) and (3) only. A charter plans no other stop.
- **Unplanned stops stay:** a reached bound, a failed check, a breach, and the ask-first actions of
  Working mode, item 3 (third-party code run for the first time, a deletion outside `.cache/`,
  public text, a dependency change, steps as Administrator). Each is counted in the phase report.

## 5. Engineering releases are not phases

A release that changes no rule, threshold, lock, calibration, frozen battery, verdict or recorded
result (version, packaging, documentation, the CLI, a fix of a tracked finding with its test) has no
charter, gate, verdict label or phase number. It keeps Working mode (v0.3), one Codex round, the
reply-period check of `docs/data-publication.md`, `scripts/ci_evidence.py <sha> --level full` on
the tag's exact commit, the dependency rules, and the maintainer's approval of its public text and
tag. A release that would change any of the excluded items is phase work.

## 6. The choice at a stop of sections 1 or 3

- **(a) Lock as it stands.** Every open finding and unfinished item is written into the
  pre-registration as a limit and into the limits label. This option is allowed only if no open
  finding concerns a safeguard of Process diet 2, item 7 (order, locks, hidden data, rerun approval,
  deterministic verdicts, evidence for every PASS, zero coverage as `INCONCLUSIVE`).
- **(b) Do not run.** The measurement is recorded as 'not run' and the phase closes under the
  advance rule.

## 7. What adoption would change (not edited yet)

- **`CLAUDE.md`, "Process diet":** the Codex line ("up to three for a lock", "a charter states a
  budget of rounds (default 20)") gains section 3 for locks.
- **`CLAUDE.md`, Process diet 2:**
  - item 1 (charter) adds M and k, and excepts section 1's bounds from "a resource cap is raised by
    one line";
  - item 2 (stops) adds section 4;
  - item 4 (exploration) adds section 2 for the pre-registration's exposure list;
  - section 6 is added after item 7 and is bound by it.
- **`CLAUDE.md`, "Two lanes" and Working mode:** section 5 states that an engineering release is
  not a phase, with the lanes still on hold.
- **`ROADMAP.md`, "How phases work":** the first bullet adds "An engineering release is not a phase
  (CLAUDE.md)"; "Every phase ends with a gate" does not apply to releases. Items 3 (time box) and 6
  (gate), the advance rule and its amendment are unchanged.
- **Unchanged:** the non-negotiable rules, Process diet 2, item 7, and every safety, privacy,
  machine, deletion and dependency rule.
