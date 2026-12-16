DECISION: 1

## 1. Why

**Keep the convergence rule. Change what the freeze reviewer has to verify.**

- Five attempts have produced no C1 verdict. The latest gate accepted criteria 1 and 2 again. The remaining problem is establishing a trustworthy execution under lock. `ROADMAP.md:117-152`, `docs/reports/v0.5.26-report.md:73-84`.
- The historical diagnosis counted 42 of 101 blocking findings as introduced by fixes. That pattern continued through v0.5.26, where D1 arose in the correction of F7. `docs/plans/consult-2026-12-11/A1-diagnosis.md:149-161`, `docs/backlog/v0.5.26-freeze-review-findings.md:16-23`.
- Three of the five outstanding blockers, B2, B3 and B4, concern machinery that path 1 can eliminate. D1 and B1 require direct corrections. None of the five originates in the numerical comparison or dossier. `docs/reports/v0.5.26-report.md:59-71`.
- The comparison already provides the right foundation for exact reproduction. It evaluates verified buffers, serializes deterministically, records provenance and finalizes its outputs atomically. `calibration/v0.5.26/compare/run_c1.py:153-193,238-297,320-328`.
- The earlier reduction from 6,599 to 3,570 lines removed substantial historical and incomplete-run machinery. It retained the difficult problem of reconstructing execution history from multiple potentially contradictory records. `docs/reports/v0.5.26-report.md:28-40`, `calibration/v0.5.26/compare/effective.py:270-313`.
- The six preliminary executions consumed 15.061 recorded CPU-seconds. C1 itself remains unmeasured. An additional deterministic execution is a reasonable use of resources here. `docs/reports/v0.5.25-report.md:82-94`.
- The existing rules explicitly permit advance approval of named reruns and require proportionate checks. They provide enough authority for this design. `CLAUDE.md:83-90,119-130,180-183`.
- Path 2 retains the entire difficult implementation and adds a project-wide governance change. Its proposed extra rounds would still leave the four findings discovered outside the delta round to resolve. `ROADMAP.md:69-77,144-150`.
- Path 3 preserves integrity but delivers no progress toward the requested verdict. The settled evidence and deterministic comparator justify another attempt with a materially different design. `docs/backlog/v0.5.26-freeze-review-findings.md:78-81`.

## 2. What the next charter must establish

### Scope and authority

Open a new C1-only phase, with the maintainer explicitly choosing a change of approach under the advance rule.

The charter must:

- Retain all 54 IDs, the author commit `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, the PDF pin, the comparison predicates and the verdict table.
- Cite all five previous attempts and carry their literal limits labels, disclosures and applicable qualifications.
- Renew the phase-specific authority for direct replication on previously exposed files. Preserve the disclosure that the comparison rule was fixed after the original exposure.
- Reuse E1b, E2b, E3b and both maintainer reads by hash. Verify the 13 records, 12 historical tools, private transcription and five byte-identical carried files.
- Preserve the prohibition on opening the author's files before E4.
- Keep `src/`, dependencies, CI rules and the scientific comparison rule unchanged.

The previous authority expired with v0.5.26. Its basis and evidence are reusable. `docs/validation/v0.5.26/open-v0526-body.md:15-24`, `docs/plans/v0.5.26-charter.md:24-42`, `docs/reports/v0.5.26-report.md:28-36`.

### Execution order

Define `V` as the exact frozen commit verified by review, `K` as the lock commit and `D` as the SHA-256 of its lock file.

| Step | Required evidence and condition |
|---|---|
| 1. Freeze | Fresh whole-commit review, at most one correction and one same-thread delta. Every known blocker resolved. Full CI evidence on V. |
| 2. Lock | Separate approval. K has V as its sole parent and adds exactly the two lock files. Preserve the GitHub push-run receipt. |
| 3. E4 | One approved rerun of E2b. Require `refute verify` PASS, raw-byte lock checks and an `inputs.json` identical to the locked one. |
| 4. C1-A | Separate run approval after E4. Execute once from a clean clone of K. |
| 5. Seal A | Immediately seal the complete original dossier and push its hash, including when its verdict is `INCONCLUSIVE`. |
| 6. C1-B | One named, advance-approved verification rerun from a fresh clean clone of K, independent of A's output directory. |
| 7. Verify | Preserve B's evidence, compare the four output files byte for byte and perform the separate read-only recount. |
| 8. Finish | Maintainer's notice and email, reply annex, independent gate, applicable waiting period and publication approvals. |

**The original run remains authoritative.** B corroborates it. B cannot replace A, rescue an incomplete A or become an alternative result.

### Exact rerun authorization

The charter should specify the following commands, with the new phase folder and fixed cache paths substituted explicitly.

E4, from the bundle folder:

```text
.venv\Scripts\python.exe -I -B inputs.py --pins pins.json --repo R --pdf F --manifest c1_manifest.csv
```

C1-A and C1-B, from their respective clean lock checkouts, using the same project interpreter:

```text
.venv\Scripts\python.exe -I -B calibration/<phase>/compare/run_c1.py --commit K --lock-sha256 D --repo R --out run
```

For B, register:

| Field | Decision |
|---|---|
| Reason | Establish that the locked comparison reproduces the original scientific outputs exactly. |
| Trigger | A completed, its package passed structural and provenance checks, its seal was pushed, and the remaining caps permit B. |
| Procedure | Same K, D, inputs, interpreter version, effective environment and command. Fresh isolated working and output directories. |
| Maximum | Once, including failed or abandoned attempts. |
| Acceptance | Exact equality of the four scientific output files. |
| Failure | Stop. Preserve both records. No replacement, majority vote or automatic retry. |

No second E4 is needed. Each comparison independently verifies its actual input buffers against the locked identities.

Keep the seven-day time box, offline operation, one operator, CPU affinity and priority requirements. Start with the previous aggregate resource caps of 0.5 CPU-h, zero downloads and 2 GB peak disk, subject to a demonstrated conservative disk bound covering both executions and their retained evidence. Count E4, A and B separately.

`CLAUDE.md:83-109,119-130`, `docs/plans/v0.5.25-conditions-r2.md:69-79`, `docs/plans/v0.5.26-charter.md:84-106`.

## 3. Implementation and review size

### Remove from the new bundle

Leave the historical bundles and approved records intact.

| Component | Change |
|---|---|
| `execute.py` | Remove the existing 241-line recorder and its refusal protocol. |
| `record.py` | Remove the independent after-record, history classification and recovery machinery. Retain only necessary measurement and append-only logging primitives. |
| `check_bundle.py` | Remove `admission()` and `_admission()` as execution-history interpreters. |
| `compare/effective.py` | Remove `state_of_run()`, the after-record interpretation and reconstruction of start states. |
| `compare/bundle.py` | Remove unused recorder-specific identity and history machinery. |
| `compare/run_c1.py` | Remove the start-message inference protocol. Preserve the comparison and atomic finalization. |
| `dossier.py` | Remove dependence on `after.json` and reconstructed execution states. |

The key simplification is to **accept only positively demonstrated completion**. Every other case stops without requiring software to establish exactly which intermediate execution state occurred.

### Keep

- The five carried files byte for byte. I confirmed their Git blob identities match between v0.5.25 and v0.5.26.
- Historical evidence verification and the generated claim, updated for the new execution procedure and limits.
- Raw lock attachment checks, code identity, locality protections, R11 and R12 protections.
- The evaluator's Boolean protections, checksum normalization, verified single-read buffers and atomic output publication.
- The deterministic verdict table and the existing useful package validation, especially `compare/effective.py:129-260`.
- The one-command reproduction capability and sealed-core verification.

### Add

1. **A small execution logger.** One append-only phase log with machine-timestamped before and after entries, including command, approvals, K, D, input identities, environment, resource consumption, coverage, outcome and output hashes. Keep embargoed material private, with a salted commitment publicly recorded. A missing completion entry stops the procedure.
2. **An exact output comparator.** Check complete inventories in both directions, then compare raw bytes. No tolerance, normalization or ignored scientific fields.
3. **A simplified dossier and recount.** Rebuild the effective verdict directly from the verified records and compare it with the sealed result.
4. **The D1 and B1 fixes**, with regression evidence.

For D1, inventory without following links, reject unexpected names by presence alone, and validate every path component before reading. Preserve the ability to report raw-byte changes independently.

For B1, correct the existing reachable fixture as well as the new tests. Use fresh project-contained temporary directories and guarded cleanup. Never execute the prohibited command to demonstrate the regression. A non-executing check or intercepted command provides the necessary evidence.

`calibration/v0.5.26/check_bundle.py:140-190,205-233`, `tests/test_v0526_run.py:989-1020`, `CLAUDE.md:161-167,530-534`.

### Estimated review surface

I counted the files at the requested commit. The estimates below include carried code.

| Material | v0.5.26 actual | Proposed estimate |
|---|---:|---:|
| Bundle Python | 3,023 | 2,200–2,450 |
| Bundle documentation and data | 547 | 500–600 |
| Phase-specific tests | 2,976 | 1,200–1,600 |
| **Total** | **6,546** | **3,900–4,650** |

That is approximately **29% to 40% less phase-specific material**.

The estimate excludes standing rules and historical evidence referenced by hash. The freeze reviewer retains access to all of them and still reviews the whole frozen commit. Do not turn the estimate into a line-count acceptance criterion.

## 4. What verification, the recount and the gate check

### Exact recomputation

Require byte identity for all four files:

- `c1.json`
- `integrity.json`
- `verdicts.json`
- `provenance.json`

The current serializer already sorts keys, rejects non-finite JSON output and records the Python version in provenance. Pin the effective interpreter version accordingly. Keep timestamps, resource measurements, execution identifiers and random embargo commitments outside these four files.

`calibration/v0.5.26/compare/run_c1.py:270-297`.

Do not use `refute check-dossier --against` as the equality decision. Its numerical tolerances permit differences that this verification must reject. `calibration/v0.5.26/README.md:69-71`.

Preserve B's outputs and execution log as separately sealed verification evidence linked to A. Push the required hashes immediately. Never add files to A's sealed core afterward. `docs/right-of-reply.md:15-42`.

### Read-only recount

The recount is a separate process that evaluates no author's input and performs no third comparison.

It must establish:

- The original seal matches the pushed hash, with the exact core inventory.
- K, D, the author pin, bundle hashes, environment and execution records agree.
- E4 established the approved input inventory.
- Exactly 54 unique expected IDs are present.
- Every completed row has the required verified inputs and a recorded observation consistent with its predicate and status.
- The ten scientific data files and `SHA256SUMS` are accounted for.
- Checksum comparisons, mismatches, unlisted files and unchecked files reconcile.
- The locked verdict table reconstructs the same verdict and coverage.
- A and B agree exactly, and the recorded verification evidence identifies both packages.

A useful distinction already exists in the code. `c1.Context.read` records requested paths, while `Source.verified` records successful verified reads. Preserve both. A requested path alone cannot substantiate a PASS.

`calibration/v0.5.26/compare/c1.py:91-132`, `compare/run_c1.py:181-193`, `compare/effective.py:175-191,225-260`.

### Independent gate

The gate independently assesses each criterion.

| Criterion | Evidence required |
|---|---|
| 1. Printed numbers | Historical E3b and maintainer page read, verified by hash, 54/54. |
| 2. Author's checks | Historical E1b correspondence and maintainer script read, verified by hash, 54/54. |
| 3. Locked before running | Review evidence, exact V, full CI, clean lock, K ancestry, pushed-lock receipt and execution chronology. |
| 4. Run under lock with a verdict | Complete original package, verified provenance, immediate seal, exact approved recomputation and successful recount. |
| 5. Author first | Both communications, approvals, dates, complete reply annex and public hash reconciliation. |

Give the independent reviewer read-only access to the private evidence under embargo. The gate inspects the recorded verification. It cannot launch another comparison.

Retain the existing gate vocabulary and publication order. A `REFUTED` gate closes nothing. The stricter C1 waiting period for every verdict other than `REPRODUCED` can remain.

`.claude/commands/gate-review.md:20-31,39-65,75-80`, `docs/plans/v0.5.26-charter.md:137-148`.

## 5. Does path 1 fit the current rules?

**Yes. No standing rule change is required.**

| Requirement | Assessment |
|---|---|
| Rerun approval | B is a scientific rerun. The approved charter may authorize it in advance with its reason, exact procedure and checkable trigger. |
| Evidence for every PASS | Exact reproduction supplements the row-level observations, verified input hashes and coverage. Equality alone cannot justify a PASS. |
| Deterministic verdict | The locked comparison and verdict table decide. Neither the operator nor a reviewer chooses between results. |
| Earlier criterion 4 | Preserve complete outputs, provenance bound to K, verdict, coverage and recount. Add exact recomputation as corroboration in the new charter. |
| Proportionate checks | A smaller implementation is permissible provided it still satisfies all applicable safeguards and resource accounting. |

Sources: `CLAUDE.md:35-41,83-90,119-130,144-148,180-183,284-296`, `docs/plans/v0.5.25-charter-r2.md:112-116`, `docs/plans/v0.5.26-charter.md:108-134`.

The earlier charters authorized only their own procedures. Neither authorizes B today. A new, approved charter is essential.

### What is lost

The former recorder tried to establish whether a process started, whether it was interrupted, what existed when it ended and whether evidence subsequently disappeared.

Removing that machinery loses:

- Some automated protection against repeated or out-of-order operator actions.
- Fine-grained reconstruction of interrupted executions.
- Some ability to distinguish a process that never started from one whose evidence disappeared.
- An independent end-of-process inventory separate from the sealed result.

Recomputation also cannot establish that no unrecorded earlier execution took place. Git proves commit and publication order. It cannot establish every local process invocation.

**That loss matters for procedural integrity, but it is acceptable for C1.** The files are already exposed, the 54 checks are fixed, and there is no hidden sample whose premature examination would destroy its scientific value.

The remaining protections must therefore be explicit. Record before execution, preserve every outcome, seal A before B, prohibit discretionary retries and stop on ambiguous evidence. The operator's compliance remains part of the trust model.

The existing recorder itself explicitly disclaims confinement and hard enforcement. `calibration/v0.5.26/execute.py:16-27`, `docs/backlog/v0.5.26-freeze-review-findings.md:64-70`.

This reasoning is specific to C1. I would not carry the same trade-off automatically into a hidden-data experiment.

## 6. The three most likely failure modes

### 1. An interrupted or duplicate execution recreates the recorder problem

**Risk:** The implementation gradually grows another state machine to decide whether an uncertain attempt can be repeated.

**Prevent it in the charter.** Define the authorized attempt as consumed when the designated execution is initiated, including a failed invocation. Require a durable before-entry before scientific access. No automatic recovery, retry or resume.

| Outcome | Treatment |
|---|---|
| Demonstrably no scientific start | No verdict. Further start requires approval. |
| Start uncertain or evidence contradictory | Criterion 4 unverifiable. Stop. |
| A started but incomplete | Private `INCONCLUSIVE`, criterion 4 unmet. No B. |
| B incomplete or different | Preserve A and B. Criterion 4 unmet or unverifiable according to the evidence. Stop. |
| Complete A and B, identical, recount successful | Criterion 4 met, including a properly supported `INCONCLUSIVE`. |

An absent record must never become evidence of a non-start.

### 2. Two identical executions produce the same wrong answer

**Risk:** Deterministic repetition reproduces a common implementation error perfectly.

**Prevent it in the charter.** Retain the historical semantic audit, the independent maintainer reads, the exact predicate precedence and the synthetic adversarial controls. Require tests for Boolean operands, rounding boundaries, duplicate checksum aliases, malformed evidence, wrong input hashes, contradictory row statuses, zero coverage and genuine checksum discrepancies.

Preserve the existing verdict precedence. In particular, only a verified, unambiguous author checksum mismatch can establish `NOT_REPRODUCIBLE`.

`calibration/v0.5.26/compare/verdict.py:5-19,74-100`, `docs/reports/v0.5.25-report.md:59-67`.

### 3. Simplification breaks a lock, evidence or embargo obligation

**Risk:** Removing recorder code accidentally removes a necessary check, introduces another D1, leaves B1 reachable or delays the original seal until after recomputation.

**Prevent it in the charter.** Require a disposition for every historical blocking finding before freeze, including proof that removed mechanisms are unreachable. Require sentinel tests for redirected paths, guarded fixture tests, altered-lock and altered-output tests, seal-order evidence and embargo tests.

Prepare deterministic before/after evidence for each applicable correction. Verify the actual freeze conversation identifier before resuming the delta review.

The v0.5.26 correction passed all 66 targeted cases and full CI, yet D1 remained. That is the clearest reason to test the interaction of fixes with surrounding code. `docs/reports/v0.5.26-report.md:42-54`.

## 7. Current blockers and prerequisites

There is **no standing-rule prohibition against this approach**. There are immediate prerequisites.

1. **B1 is live technical debt.** Correct the existing fixture before any subsequent operation that would execute it, including CI. The project-wide deletion restrictions remain binding. A normal opening commit containing a new JSONL log could trigger those tests. `docs/validation/v0.5.26/round-review-2/answer.md:7-12`, `scripts/ci_plan.py:61-78,175-179`.
2. **No phase is open.** A new committed charter, linked from ROADMAP and approved by the maintainer in the issue, is required. The engineering lanes remain on hold. `ROADMAP.md:92-115`.
3. **Previous authorization has expired.** The new opening must establish the change of approach, exposed-file authority, named reruns and interruption treatment explicitly. `docs/validation/v0.5.26/open-v0526-body.md:15-42`.
4. **The five findings remain historically open.** Resolve D1 and B1 directly. Demonstrate why B2, B3 and B4 cannot recur under the new procedure. Preserve R11 and R12 protections locally.
5. **The freeze budget remains unchanged.** One fresh whole-commit review, one correction, one same-thread delta. A remaining blocker means no lock. `CLAUDE.md:156-183`.

**Final recommendation:** authorize a sixth C1 attempt under path 1. Keep one authoritative scientific run, one mandatory approved verification rerun, one immutable original seal, one independent recount and the existing gate. Preserve every standing safeguard.

This assessment is based on a read-only inspection of commit `55caa92e7d43849b7ed8e71ff233e94e96662bec`. No files were modified, no network was used, and no tests or scientific executions were launched. The proposed implementation size is an estimate.