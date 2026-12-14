DECISION: C

**One phase, v0.5.26, dedicated exclusively to C1. Reuse the established evidence, simplify the execution bundle, resolve G1 through G3, and leave `src/` unchanged.**

Defer general core repairs until after the C1 gate. Do not make them prerequisites for this attempt.

I reviewed commit `703914d340c690ba66461c66833ae37c1828f36b` locally, without modifying files, accessing the network, executing scientific code or rerunning tests.

## 1. Why C

1. **The strongest predictor of failure is the amount of new machinery introduced by fixes.** The historical diagnosis classified 50 of 101 blockers as enforcement machinery and 42 of 60 later-round findings as originating in earlier fixes. These are historical classifications, not independent failure probabilities. `docs/plans/consult-2026-12-11/A1-diagnosis.md:3-8` and `docs/plans/consult-2026-12-12/r1-answer.md:111-125`.

2. **v0.5.25 repeated that pattern.** The sole freeze correction added 1,134 lines and removed 153. All fourteen original blockers closed, yet three new blockers prevented the lock. `docs/validation/v0.5.25/freeze-review/delta-answer.md:110-134`.

3. **The scientific definition of C1 is already established.** The gate accepted criteria 1 and 2. E1b and E3b resolved all 54 rows, and the maintainer completed both reads. `docs/reports/v0.5.25-report.md:69-78` and `docs/gates/v0.5.25-review.md:224-230`.

4. **That evidence is reusable without repeating the scientific executions.** I confirmed that the manifest, evaluator, input checker and revalidation tools remain unchanged from `96f8ddf4`. The expected input list and E2b's result have the identical Git blob `a6aab1fc9687f18b415416f785f50feaa5c54178`. The evidence inventory already exists in `calibration/v0.5.25/evidence.json:29-43`.

5. **G3 can be eliminated by removing a capability.** Its mechanism is the certification of incomplete outputs. A complete-package-only dossier removes that mechanism. `docs/backlog/v0.5.25-freeze-review-findings.md:45-63`.

6. **G2 requires an independent correction.** Even a completed run can be misclassified when supplied with the historical log from the clean clone. Removing partial dossiers alone leaves that defect intact. `docs/validation/v0.5.25/freeze-review/delta-answer.md:55-71`.

7. **Option A unnecessarily reopens the shared core.** The pack and F10/F11 were accepted at closure. R11 and R12 are genuine defects, but their corrections are unnecessary for the C1 execution path specified below. `docs/validation/v0.5.25/close-v0525-body.md:19-21`.

8. **Option B adds a phase without removing a demonstrated C1 blocker.** A01 affects generic dossier comparison. A02 affects generic verdict aggregation. C1 has its own deterministic verdict and effective verification. `docs/backlog/audit-2026-12-12-findings.md:9-10`, `calibration/v0.5.25/compare/verdict.py:53-81` and `compare/effective.py:159-219`.

9. **The measured workload supports proportionate controls.** Six preliminary executions consumed 15.061 CPU-seconds in total. The actual C1 comparator remains unmeasured. Preserve accounting and admission checks without introducing another enforcement framework. `ROADMAP.md:156-165` and `CLAUDE.md:180-183`.

10. **A smaller operative artifact improves the prospects of the mandatory whole-commit review.** It does not restrict the reviewer's authority to identify blockers anywhere in that commit. `CLAUDE.md:156-186`.

### Ranking against the requested criteria

| Criterion | A | B | C |
|---|---|---|---|
| Probability of reaching lock and verdict | Lowest | Intermediate | **Highest** |
| Integrity of this C1 lock and verdict | Strong | Strong | **Strong with the controls below** |
| Operative code requiring review | Largest | Intermediate | **Smallest** |
| Time to verdict | Intermediate | Longest | **Shortest** |

These rankings are engineering judgments. The available history does not support numerical probabilities.

## 2. Exact phase scope

### v0.5.26, Replicate C1, complete packages only

**Objective:** obtain a locked, independently verifiable verdict for the existing 54 comparisons against `ipaulsmith/tyc7188-gaia-dr4-search` at `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`.

### In scope

| Work | Required implementation |
|---|---|
| Authority | New charter of at most 150 lines, new phase-specific direct-replication approval, all four previous attempts cited and their limits carried. |
| Scientific prerequisites | Incorporate the final E1b, E2b, E3b and human-read records by immutable reference. Verify their identities and applicability before the freeze. |
| Claim | New phase identity, unchanged scientific content, updated disclosures and limits, exact attachment inventory. |
| G1 | Establish one unambiguous checksum pathname identity before matching or duplicate detection. |
| G2 | Establish one authoritative execution record and fail closed on missing, contradictory or unverifiable start evidence. |
| G3 | Eliminate certification of partial packages. |
| Execution | Local, offline, one operator, one approved E4 and one approved C1 execution. |
| Verification | Preserve raw-byte binding, verified input snapshots, complete provenance, exact row inventory, coverage and deterministic verdict reconstruction. |
| Completion | Seal, independent read-only recount, author notification, independent gate, report and maintainer's close. |
| Evidence | Offline synthetic regressions, per-case JUnit evidence, historical finding dispositions and exact-commit CI evidence. |

**Preserve the existing comparison policy**, including the treatment of C1-08, C1-23, C1-33 and C1-49. No additional interpretation of the author's numbers is authorized by this recommendation.

Reference: `docs/plans/v0.5.25-charter-r2.md:37-70`.

### Explicitly out of scope

- Every modification to `src/`, including the replicate pack.
- R11, R12, generic A01/A02 corrections and unrelated external audit findings.
- Changes to `pyproject.toml`, `uv.lock`, dependencies, CI infrastructure or lane rules.
- Repeating E1b, E2b or E3b, or repeating the maintainer's reads.
- New PDF parsing, AST auditing, comparison predicates or manifest expressions.
- Automatic retries, recovery, resume, partial dossiers or alternate execution modes.
- Hosted execution, containers, launchers, concurrency infrastructure and new resource enforcement systems.
- C2 through C5, Gaia recomputation, the census, Part B, #224, v0.6 and releases.

The core findings remain tracked. **I recommend no second phase as a prerequisite for C1.** The maintainer can select the next phase after this one closes, under the ordinary advance rule.

### What to remove instead of fixing

Make a new, smaller bundle under `calibration/v0.5.26/`. Preserve the entire historical v0.5.25 tree and its records unchanged.

| Existing component | Decision for the new bundle |
|---|---|
| `audit/audit_checks.py` | Omit. It is already obsolete. |
| `audit_b/audit_checks.py` | Reference its immutable historical source and evidence. No executable copy in the new run bundle. |
| `revalidation/grammar.py`, `page_check.py`, `pdf_pages.py`, `tokens.csv` | Preserve through the historical evidence chain. Omit from the new execution path. |
| `record.py` | Retain only the helpers needed by E4 and C1. Remove the E1b/E2b/E3b execution dispatcher and obsolete admission branches. |
| `execute.py` | Retain measurement, admission, provenance, E4 and C1. Replace the requirement for a new E3b log entry with verification of the locked historical prerequisite. |
| `compare/effective.py` | Retain the start decision, complete-package verification and deterministic recount. Remove incomplete-package certification behavior. |
| `dossier.py` | Remove partial copying, partial provenance extraction, incomplete verdict serialization, `--stop-approval` and `stop.json` recovery. |
| `compare/c1.py` | Preserve the established evaluator. Do not refactor it for line-count savings. |
| `compare/run_c1.py` | Correct G1. Preserve the verified buffers and atomic finalization. |
| `compare/bundle.py`, `check_bundle.py` | Preserve raw-byte binding, locality, code identity and lock-order checks. Correct the malformed `kind` handling locally. |
| `compare/verdict.py` | Preserve precedence and coverage semantics. Update historical disclosures. |

The five historical audit and page-processing Python files alone contain **3,065 lines** in the inspected commit. They remain available for scrutiny through the old commits.

That figure is a reduction in duplicated executable material. It is **not** a claim that 3,065 lines can be removed from the approximately 3,000-line execution subsystem itself.

Two details are essential:

- `execute.py:80-88` currently expects E3b in the execution log before E4. The new phase must have its own append-only log. Do not fabricate an E3b entry or append to the old phase's log.
- `compare/run_c1.py:286-290` uses a temporary directory followed by an atomic rename. **Keep that mechanism.** Removing the ability to certify partial outputs does not justify removing atomic finalization.

The historical tools and records must remain bound by their hashes and source commits in the new claim's evidence inventory. The freeze reviewer must retain access to them, including the private transcription.

### Execution order

1. Approve the new charter, direct-replication basis, historical evidence reuse and exact named execution procedures.
2. Verify the historical prerequisites without evaluating real manifest expressions.
3. Complete the smaller bundle and its synthetic regression evidence.
4. Conduct the fresh whole-commit freeze review. Use the single permitted correction and delta round only if needed.
5. Obtain full CI evidence for the exact verified commit `V`.
6. Obtain individual lock and run approvals. Create `K` with `V` as its sole parent and only the two lock files added.
7. Establish the lock digest, verify the clean checkout and running installation, perform the approved E4, and require equality with the locked input inventory.
8. Execute C1 once.
9. Verify the effective outcome, seal the complete experimental core immediately, perform the separate recount, notify the author and conduct the gate.
10. Preserve the embargo and applicable reply period. Obtain the separate report, publication and closure decisions.

A failed prerequisite stops the affected step. No automatic rerun.

## 3. R11 and R12

### R11: OUT of the C1 lock's critical path

**Priority for the core remains high.**

R11 requires a YAML merge combined with distinct keys that collapse under Unicode NFC normalization. The inherited value can change without changing the canonical claim hash.

The inspected C1 claim has no such merge. Furthermore, the generated claim includes itself as a raw-byte attachment.

- `src/refute/core/claim.py:162-185`
- `src/refute/core/canonical.py:37-43`
- `calibration/v0.5.25/gen_claim.py:19-31,47-64`
- `calibration/v0.5.25/compare/bundle.py:229-248`

**Charter requirement:** the new claim must be generated deterministically, contain no YAML merges or aliases, use the fixed attachment names, and remain a raw-byte attachment of its own lock. A synthetic post-lock change must be detected even if canonicalization would otherwise retain the same hash.

This prevents R11 from hiding a change in this claim without modifying the shared canonicalizer.

### R12: OUT of the C1 lock's critical path

R12 is a real classification defect. With a missing or non-directory `src/` and a changed root dependency file, verification can report `FAIL` while omitting the independent evidence that warrants `TAMPERED`.

The affected mechanism is documented in `docs/validation/v0.5.25/round-review-hr/answer.md:176-196`. It conflicts with the intended treatment in `docs/lock-format.md:144-148`.

However, R12 cannot turn that state into a successful C1 verification. The existing bundle check already independently computes the code identities of both the checkout and the running installation, and requires a verification `PASS`.

Reference: `calibration/v0.5.25/check_bundle.py:82-94,97-128`.

**Charter requirement:** record the independent raw identities of `pyproject.toml` and `uv.lock` against the approved frozen tree, even when the source tree cannot be scanned. A readable difference is recorded as tampering. An absent, malformed or unreadable source tree always stops the operation.

Test absence, wrong type and permission denial, each with an independently changed root file.

This preserves the evidence and prevents a hidden change on C1's path. It does not claim that the generic verifier's R12 defect has been repaired.

### Disposition of the other audit findings

| Finding | Decision |
|---|---|
| A01 | Defer generic repair. Generic `check-dossier --against` must never establish the C1 verdict or substitute for the exact recount. |
| A02 | Defer. C1 computes its own coverage from the recorded rows and validates integer integrity counters. |
| A04 | Preserve the existing single-snapshot C1 implementation. Do not route execution through the generic runner. |
| A06 | Retain the explicitly serialized, single-operator procedure and fresh output locations. |
| M02 | Preserve F10's duplicate-key protections and the additional merge-free C1 constraint. |
| M03 | Defer generic ledger work. Require positive execution evidence from the phase log. |
| M04 | Require exact C1 dossier inventory and reconciliation with the authenticated records and public seal. Generic manifest success alone is insufficient. |
| M09 | Defer. The TESS promotion path is absent from C1. |

Source: `docs/backlog/audit-2026-12-12-findings.md:9-22`.

## 4. The three most likely freeze failures

### 1. Contradictory execution evidence produces the wrong criterion status

**Likelihood: highest.**

The present verifier derives `not_run` from the absence of a log entry. The recorder and verifier can also receive evidence from different checkouts.

Reference: `calibration/v0.5.25/compare/effective.py:62-89,222-253`.

**Put this decision table in the charter before implementation.**

| Established state | Outcome | Permitted continuation |
|---|---|---|
| Positively established non-start, no contradictory evidence | No verdict, criterion 4 not run | Stop. Another attempt requires approval. |
| Missing, stale, torn or contradictory start evidence | Unresolved, no verdict, criterion 4 unverifiable | Stop. No dossier or new execution. |
| Established start followed by interruption, incomplete outputs or materially unknown resource consumption | `INCONCLUSIVE`, criterion 4 unmet | Stop. Preserve private evidence. No partial dossier. |
| Established start with a complete, authenticated package | Deterministic verdict, including a legitimate `INCONCLUSIVE` where the table requires it | Seal and recount. |
| Recount or seal verification fails | Criterion 4 unverifiable | Stop. No notification or publication. |

A complete package yielding `INCONCLUSIVE` and an incomplete execution yielding `INCONCLUSIVE` have different evidentiary consequences.

The verifier must use the authoritative phase log, the authenticated private after-record, the approved lock identity and the complete output inventory. Absence from a log never establishes non-start.

**Required tests:** stale clone log, missing log, orphaned after-record, before-only entry, contradictory `started` flag, interrupted rename, unknown consumption and all four outputs present after an interruption.

### 2. A checksum ambiguity creates a false result about the author

**Likelihood: high.**

The existing parser compares path strings literally. The actual format of the author's checksum file has not been established in the committed evidence.

References: `calibration/v0.5.25/compare/run_c1.py:94-130,218-229` and `calibration/v0.5.25/README.md:81-83`.

**Charter provision:**

> Checksum names are repository-relative POSIX paths. Normalize unambiguous leading `./` components before duplicate detection and matching. Reject ambiguous or unsafe path spellings. Any repeated normalized identity, whether its digests agree or disagree, makes the checksum evidence malformed and yields `INCONCLUSIVE`. Only a unique, unambiguous mismatch against verified input bytes can establish `NOT_REPRODUCIBLE`.

Keep genuinely unlisted files separate from malformed or uncompared entries. Preserve the existing verdict precedence.

**Required tests:** both orders of conflicting aliases, equal-digest aliases, a sole `./x` with a mismatch, traversal components, absolute paths, malformed separators and a genuine unique mismatch.

Do not inspect the real checksum file to tailor the parser unless that examination is separately authorized under the applicable execution rules.

### 3. The smaller bundle silently loses a required evidence link

**Likelihood: high.**

Removing historical execution code creates a risk that the new claim will refer to evidence without establishing that it still applies. Removing partial dossier handling creates a second risk that an incomplete package will pass through another supported entry point.

References: `docs/plans/v0.5.25-conditions-r2.md:43-47,62-65,78-93` and `calibration/v0.5.25/dossier.py:103-199`.

**Charter provision:**

> Historical evidence is accepted only for the unchanged source, manifest, predicates, pins, input inventory, transcription and final human reads identified by their approved commits and hashes. Every operative file and evidence index is bound to the new lock. A scientific discrepancy stops the lock. The only certifiable dossier is constructed from the exact authenticated snapshot of a complete run. The independent recount reconstructs the verdict from sealed records without evaluating scientific inputs.

Require equality of the complete inventory in both directions, including digests. Use the same verified output bytes for checking, dossier construction and provenance.

The ordinary reproduction command must also refuse incomplete packages. Removing the `build` recovery path while leaving a second certification path in `reproduce` would recreate the defect.

**Required tests:** substituted historical evidence, changed manifest, wrong parent commit, wrong lock digest, changed or extra output, missing provenance, altered private after-record, incomplete reproduction and a superficially valid dossier containing an inconsistent verdict.

### Regression evidence before the freeze

The seven existing G1 through G3 reproductions are the starting point. Their current green status demonstrates the defects.

`docs/validation/v0.5.25/freeze-review/README.md:57-77`.

Convert them into assertions of the required behavior. Demonstrate failure on the defective implementation and success on the new implementation, with per-case JUnit evidence and the corresponding commits.

Also retain the applicable F1 through F14 regressions. The removal of a mechanism needs evidence that the supported entry points can no longer reach it.

## 5. What currently blocks this plan

There is **no standing rule requiring a preliminary core-repair phase**. There are five actual constraints on proceeding.

| Constraint | Consequence |
|---|---|
| **No phase is open.** `ROADMAP.md:92-95`, `CLAUDE.md:83-101` | Implementation requires a new committed, linked and approved charter. |
| **The exposed-data authority expired with v0.5.25.** `docs/validation/v0.5.25/open-v0525-body.md:5-7` | The maintainer must explicitly establish the direct-replication basis again, with all four prior attempts and the exposure disclosure. |
| **G1 through G3 remain blocking.** `docs/validation/v0.5.25/close-v0525-body.md:15-17` | Their mechanisms must be corrected or demonstrably removed before the new lock. The exhausted v0.5.25 review cannot be resumed to authorize it. |
| **The interruption proposal is undecided.** `docs/backlog/v0.5.25-freeze-review-findings.md:45-63` | Its consequences must be registered prospectively in the new charter, including the changes corresponding to C-29, C-37 and the failure table. |
| **A finished locked run requires a seal.** `docs/right-of-reply.md:15-26` | An after-record digest cannot replace a required experimental-core seal. A finished run with a complete package must be sealed, including when its verdict is `INCONCLUSIVE`. An interruption that prevents the required evidence leaves the criterion unmet and stops the work. |

The last distinction is important. **Adopt the interruption proposal for incomplete execution, while preserving every existing obligation for a finished locked run.** Never use the proposal to discard evidence, waive a required seal or authorize an unrecorded retry.

The existing seven-day time box, review budgets, exact-commit full CI, individual approvals, rerun rules, embargo and independent gate remain in force.

If the next freeze review leaves a blocker after its one permitted delta round, **do not lock**.

## Final recommendation

Open **v0.5.26 as a C1-only completion phase**.

The most valuable work is to remove unsupported recovery states, bind the already established evidence to the new lock, and make the remaining execution path unambiguous.

The project has enough scientific preparation to attempt that completion. It does not yet have a C1 verdict.

