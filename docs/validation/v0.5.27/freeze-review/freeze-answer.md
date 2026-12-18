NOT APPROVABLE (8 blocking)

## Freeze review

**Reviewed commit V** `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`

The historical evidence is intact, the approved comparison algorithm is preserved, and the removal of the recorder and admission mechanisms is consistent with OPEN-V0527.

The remaining blockers concern pre-E4 access, package validation, execution evidence, resource accounting and review procedure.

**Do not make the lock at this commit.**

All bundle paths below are relative to `calibration/v0.5.27/` unless otherwise indicated.

## Blocking findings

### F1. D1 remains reachable during program startup

**Location:** `check_bundle.py:46-52,269-282,294-302`, `compare/bundle.py:35-41,235-242`, `tests/test_v0527_run.py:2071-2092`.

**State and step.** Before E4, replace `compare/` with a junction to a synthetic directory containing copies of the required modules. Alternatively, replace `compare/c1.py` with a link to a synthetic sentinel.

Starting `check_bundle.py` imports `bundle`, which imports `c1`, before `raw_bundle()` establishes that the directory is safe. Python can therefore open files behind the redirect before the check refuses it.

The B1 regression uses modules already imported from the original checkout. It enables its audit hook only after those imports and calls `main()` with another checkout as `top`. It misses startup through the affected checkout.

There is also a separate exposure in the evidence command. `check_evidence()` uses `on_disk()`, which opens every ordinary file discovered, including unexpected names.

**Consequence.** The eventual refusal cannot undo an unauthorized pre-E4 read. An unexpected Python module can also execute before its identity is established.

**Smallest fix.** Establish a trusted, link-safe preflight before importing modules from the checkout being examined. Reuse the existing inventory and expected-name checks. Restrict the evidence command to the files it actually requires.

**Regression.** Start the actual command in a fresh synthetic subprocess with an audit hook installed before bundle imports. Exercise a redirected `compare/`, a redirected imported module and an unexpected ordinary file. Require refusal without any sentinel read or execution.

**Affected step:** Evidence check and lock check, before E4.

### F2. The package checker still accepts contradictory observations and provenance

**Location:** `compare/package.py:60-85,98-114,124-133,168-199`, `compare/run_c1.py:201-222`, `compare/c1.py:311-370`.

The B5 fix closes its named examples but leaves other instances of the same consequence.

**State and step.** Start with the valid synthetic package used by `agreeing()` at `tests/test_v0527_run.py:2185-2200`. Update the dependent digests and packaged verdict after each mutation.

| Mutation | Why the checker accepts it | Why it is invalid |
|---|---|---|
| An `exact` numeric row has `status: fail`, `value: true` | The exact predicate returns false | The comparator never records a Boolean directly as an observation |
| A `round` row has `status: fail`, `value: null`, `value_type: dict` | Any type name except `int`, `float` or empty is accepted | A dictionary raises `not_a_number` before a completed comparison |
| A row reports `input_not_fixed`, while its input is verified, other rows use it and no input failure is recorded | The token is in `ROW_ERRORS` | The cached source cannot both refuse and verify that same input |
| `provenance.json` has `python: null` | Only the presence of the field is checked | The comparator always records its actual Python version |

An error row may also omit the `value` key entirely. `row.get("value")` then returns `None`, and the key-set check does not require all mandatory keys.

**Consequence.** An impossible package can be classified complete. The first two examples can support `NOT_REPRODUCED`. The missing-key example can pass package validation and subsequently fail in `dossier.verdict_record()`.

This violates §§5.3 and 5.6 and C-22/C-35.

**Smallest fix.** Require exact mandatory row keys, validate representable observations through the existing `_public_value()` semantics, restrict null-valued completed failures to applicable predicates and types, reconcile input-error tokens with verified and refused dependencies, and validate the provenance version.

**Regression.** Extend `CONTRADICTIONS` with the mutations above, including an omitted `value`. Require `problems_of()` to reject each package after all dependent hashes and verdict fields have been updated.

**Affected step:** C1 and V1 package validation, core construction and recount.

### F3. The comparator can emit an error row that its own package checker refuses

**Location:** `compare/run_c1.py:209-220`, `compare/c1.py:339-370`, `compare/package.py:65-70`.

**State and step.** A synthetic `exact` comparison expects a list of integers and receives an equal list containing a floating-point integer, for example `[253.0, 2]` against `[253, 2]`.

1. `_exact()` accepts the numeric equality.
2. `_public_value()` returns `None` because the list contains a float.
3. `rows_of()` sets `value_type` to `list` and raises `EvalError("not_recordable")`.
4. Its exception handler adds `error_class` without removing `value_type`.
5. `row_problem()` rejects the resulting row because it has both additional keys.

**Consequence.** A deterministic comparator error that should support a complete `INCONCLUSIVE` package can instead make the execution incomplete. Criterion 4 becomes unmet and the seal is prevented.

The real manifest contains list-valued exact comparisons. Their actual input types remain unknown in this review.

**Smallest fix.** Set `value_type` only after the `not_recordable` branch, or remove that field when constructing an error row. Leave the carried evaluator unchanged.

**Regression.** Modify the synthetic `EVERY_KIND` fixture so its list-valued exact comparison contains an equal floating-point integer. Require an error row with `not_recordable`, a complete package and an `INCONCLUSIVE` verdict. Carry it through the seal, annex and recount.

**Affected step:** C1 and V1, followed by dossier construction.

### F4. The recount does not establish the required execution chronology or completion evidence

**Location:** `dossier.py:152-179,269-308,324-353`, `tests/test_v0527_run.py:2119-2138`.

**State and step.** `history_problems()` checks the order of the three **before** entries. It searches separately for the next entry of each execution.

The following ordering survives that logic when the commitments and inventories agree.

```text
E4 before
C1 before
E4 after
C1 after
V1 before
V1 after
```

C1 began before E4 passed.

Further independent cases survive the same checks.

- An after-entry says `complete: true` alongside `timed_out: true`, a nonzero exit code or an interruption.
- Both C1 and V1 lack their command or environment fields. The comparison of two missing values succeeds.
- A before-entry lacks its approval, or names an unrelated approval. The recount never checks that field.
- E4's private record lists the expected digest, but the retained `e4-out/inputs.json` is missing or different. The recount does not read that retained copy.

The private after-record is hashed and its output digests inspected, but its own execution ID and completion flag are not reconciled.

**Consequence.** The recount can issue `pass: true` with a verdict despite missing or contradictory evidence of prerequisites, chronology or completion. This is precisely the responsibility assigned to the recount by §5.2. Operator and gate checks remain additional safeguards.

**Smallest fix.** At recount only, verify the ordered execution pairs, allowing neutral operator notes between them. Require the essential before-entry fields, valid completion evidence, matching private-record identity and completion, the E4 retained output, and the applicable approval and push evidence. Keep this separate from admission and verdict computation.

**Regression.** Construct internally committed synthetic histories with each defect above. Rebuild the seal or annex as appropriate so that rejection depends on the contradictory evidence. Require a failed recount with no verdict. Preserve a valid history with operator notes.

**Affected step:** Recount, and consequently acceptance under criterion 4.

### F5. The timeout and remaining-cap calculation still have uncovered intervals

**Location:** `logger.py:52,139-173,197-235,242-268`, `compare/bundle.py:88-93,181-210`, `README.md:88-100`.

**State and step.** `prepared()` performs its remaining-time check at line 170. Environment construction, hashing the interpreter and Git executable, preparing the entry and durably appending it follow that check.

A sufficiently slow operation there can exhaust the allowance. The logger still writes the before-entry and invokes the child with a zero timeout at line 235.

Additional gaps remain.

- The prerequisite Git calls have individual 60-second timeouts, without a shared remaining deadline.
- `bundle.committed()` uses `inputs.Objects`, whose synchronous object reads have no corresponding deadline.
- `whole_seconds` is calculated before the final durable append.
- `judged()` equates a successful return without a timeout exception with completion within the bound. It does not reconcile the actual elapsed interval.

The written disk calculation also assigns 100 MB to each execution folder **and** each temporary folder, but includes only three 100 MB terms. The temporary directories remain after the executions. The freeze clone is also absent from the stated cleanup list.

**Consequence.** The documented upper bound does not establish every interval or simultaneous allocation it claims to cover. The logger can consume an execution after its usable allowance has expired.

No actual scientific overrun is established.

**Smallest fix.** Recheck the remaining allowance immediately before the durable start and child launch, refuse any zero-budget launch, and use a conservative accounting rule for intervals that cannot be established. Correct the simultaneous disk calculation using V's actual size and specify the disposition or exclusion of review clones.

This requires neither process-tree measurement nor an admission state machine.

**Regression.** Advance a synthetic monotonic clock during environment construction and during the before-entry append. Assert that an exhausted allowance never launches a child. Simulate a late successful return and require the applicable timeout treatment. Reconsolidate the disk bound with every retained allocation.

**Affected step:** Before each execution and when establishing its completion.

### F6. The private after-record does not retain the required coverage for V1

**Location:** `logger.py:266-318`, `tests/test_v0527_run.py:2270-2280`, charter §5.2, lines 43-46.

**State and step.** V1 completes successfully. `judged()` has a rebuilt package with coverage, but only the C1 branch copies coverage into the private after-record. The V1 branch stores equality alone.

The B8 regression expressly requires `coverage` to be absent from V1's record.

For E4, `provenance_of()` looks exclusively for `results/provenance.json`, so the corresponding field is always null even when `inputs.json` contains the available verification evidence.

**Consequence.** The private execution record omits evidence §5.2 requires it to hold. V1 can retain coverage and provenance without receiving an independent scientific outcome.

**Smallest fix.** Retain the available coverage for both comparison executions, while keeping `outcome` exclusive to C1. Record the applicable E4 verification provenance and coverage from `inputs.json`, or explicitly distinguish unavailable fields.

**Regression.** Check complete and incomplete comparison records and a successful synthetic E4. Require the available coverage and provenance, no independent V1 outcome, and unchanged neutral public fields.

**Affected step:** E4, C1 and V1 record production.

### F7. C-05 is not established by the supplied before-and-after evidence

**Location:** `docs/validation/v0.5.27/freeze/README.md:20`, `docs/validation/v0.5.27/build-review/README.md:8-9,18-33,35-41`, `build-review/junit-before.xml:356-369`, `tests/test_v0527_run.py:2283-2291`.

**State and step.** The before-build was untracked on top of `c29513ad`. That commit contains neither the reviewed bundle nor its phase test file. The supplied records do not identify the complete before-build bytes by a commit or a recoverable, hashed snapshot.

There is also direct evidence that B9's test failed for the wrong reason.

The before JUnit records the test attempting:

```python
logger.STARTED -= logger.BOUND
```

It fails with:

```text
AttributeError: module 'logger' has no attribute 'STARTED'
```

The test never exercises the deficient timeout behavior. V's test uses `logger.LOADED` instead.

B7's before-test stops on the hardcoded interpreter command before reaching its environment-comparison assertion. B8's stops on the missing C1 labels before testing V1's independent outcome. Their demonstrated failures cover only part of their respective findings.

**Consequence.** The assertion that every blocking fix has evidence failing for the stated reason on the reviewed build and passing after the correction is unsupported. Hashing the JUnit files authenticates those files but cannot establish the missing build identity or repair the B9 failure reason.

**Smallest fix.** Supply the exact recoverable before-build identity and retain the corresponding per-case records. Use behavioral controls independent of newly introduced names, particularly for B9. Split the independent B7 and B8 assertions into separately reported cases.

If the original build cannot be recovered exactly, apply `CLAUDE.md:161-166`. The maintainer must decide the evidence deficiency under the existing rules. A reconstructed approximation must be identified as such.

**Regression or documentary check.** Verify both source identities and test identities, then inspect each before-failure's actual assertion and the corresponding passing JUnit case. A missing implementation-specific attribute must not count as proof of the timeout defect.

**Affected step:** Freeze prerequisite, before the lock.

### F8. The freeze prompt omits the charter's required quotations

**Location:** `docs/plans/v0.5.27-charter.md:95-99`, particularly line 98.

**State and step.** Section 9 explicitly requires the freeze prompt to quote §§5.2, 5.3 and 11. The supplied prompt instructs the reviewer to read those sections and quotes Convergent reviews item 1, but does not reproduce the required charter sections.

I read and applied all three sections in this review.

**Consequence.** The prescribed review procedure was not followed literally. Under the supplied classification rule, this is an established procedural discrepancy.

**Smallest fix.** Preserve the actual prompt unchanged. Record the discrepancy and obtain the maintainer's explicit disposition under the existing review rules, with the exact approved sections included in the corrective record and any authorized delta prompt.

**Documentary check.** Compare the actual stored prompt with the charter's line 98 requirement and retain the dated disposition. Do not retrospectively describe the original prompt as containing quotations it omitted.

**Affected step:** Freeze procedure, before the lock.

## Non-blocking findings

**N1.** `README.md:96-100`. The checkout contains 474,946,758 tracked bytes at V. The README gives the opening commit's measurement and says it was measured again at V without giving that new measurement.

**N2.** `dossier.py:78`. The generated dossier README still omits the absolute tolerance of `1e-12` used by `check-dossier --against`. The bundle README was corrected.

**N3.** `tests/test_v0527_run.py:1317-1334`. The embargo regression compares opposite successful outcomes. Add failure, exception and result-bearing error-path controls against an independently specified public-field allowlist.

**N4.** `logger.py:300-301`. Error output is truncated without a truncation indicator. Preserve the original length and digest when retaining only its tail.

**N5.** `dossier.py:311-353`. The recount verifies the V1 annex individually. The complete two-way comparison with the public list of all annexes remains a separate close-time obligation under C-38.

**N6.** `tests/test_v0527_run.py:1612-1636`. The removed-mechanism test checks historical identifiers and options. The present implementation also passes static review, but the test alone cannot exclude equivalent logic introduced under different names.

**N7.** `docs/backlog/v0.5.27-charter-review-findings.md` and the bundle README retain inconsistent descriptions of which charter-review items are settled. Consolidate their dispositions, including the earlier wrong-conversation qualification.

## Evidence independently verified

### Historical evidence

| Check | Result |
|---|---|
| Frozen HEAD | Exact requested V |
| Working tree | No changes reported |
| Approved charter | 142 lines, SHA-256 matches OPEN-V0527 |
| Conditions document | SHA-256 matches the charter |
| Historical records | 13/13 match their source commits and SHA-256 |
| Historical tools | 12/12 match their source commits and SHA-256 |
| Private transcription | SHA-256 matches `evidence.json` and E3b |
| Five carried files | Identical Git blobs across v0.5.25, v0.5.26 and V |
| New evidence index | Identical to v0.5.26 |
| E1b | 54 rows, 8 equivalent, 46 justified translations, none unresolved |
| E3b | 54 matched, none unresolved |
| Human reads | 54 affirmative PDF entries, 58 affirmative script entries |
| E2b | 11 fixed input identities, none missing |
| Protected baseline | No differences against `55caa92e` |
| Current scientific log | Empty |
| Full CI receipt | Run `50158536073`, 32 successful jobs, exact V, exit 0 |

The historical README differs in the present checkout from the version that ran. Its bytes at `96f8ddf4` independently match the expected digest. This is the intended source-commit behavior.

The E1b, E2b and E3b before-entries each identify the twelve expected tools at the approved historical commit. Their after-entries record exit code zero.

The E3b event record establishes that the transcription was fixed before matching began.

### JUnit evidence

The external before and after XML files are byte-identical to their stored counterparts.

| Evidence | Cases | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Reviewed build, selected cases | 38 | 20 | 18 | 0 | 0 |
| V, phase tests | 347 | 347 | 0 | 0 | 0 |
| V, claim lock faults and Markdown links | 43 | 43 | 0 | 0 | 0 |

All 38 before-case names occur in the after XML.

The B2 AST records report 17 deletion calls outside the guard before the correction and zero afterward.

**Evidence limitation.** These are counts and failure reasons read from the supplied XML and records. I did not independently execute pytest or the bundle. The sandbox is read-only, and the tests create temporary repositories and other files.

### Reviewed size

- Bundle Python, 2,901 lines across ten files.
- Unchanged evaluator and input check, 688 lines.
- Phase tests, 2,291 lines.

Both totals exceed the charter's estimates. The charter expressly treats those estimates as informational.

## Charter assessment

| Section | Assessment | Reason |
|---|---|---|
| 5.1 | Met | POSIX names, leading `./`, aliases, malformed entries and mismatch precedence are handled consistently. |
| 5.2 | Not met | Completion history and private coverage deficiencies, F4 and F6. |
| 5.3 | Not met | Impossible packages accepted, comparator-generated package rejected, and timeout evidence incomplete, F2, F3 and F5. |
| 5.4 | Prepared, conditional | Core construction, deterministic seal and separate annex exist. Correct completion evidence remains necessary. |
| 5.5 | Met in implementation | Exact inventory and raw-byte equality are checked. The tolerance-based generic comparison does not decide V1. |
| 5.6 | Not met | The recount rebuilds the verdict and authenticates the equality receipt, but insufficient reconciliation remains, F2 and F4. |
| 5.7 | Not met | The inventory itself is improved. Startup still permits redirected reads, F1. |
| 6 | Met locally | Both required R11 and R12 protections are implemented and tested. |
| 7 | Prepared, conditional | Named commands and separate clones are correct. Required execution chronology and completion checks remain deficient. |
| 10 | Not met | F5. The approved caps are stated, but their supporting bound is incomplete. |
| 11 | Met as written | Failure priorities, private incomplete runs, seal failures, V1 failures, recount failures and independent criterion 5 treatment are specified. Implementation defects can still produce the wrong status. |

### B6 interpretation

**Keeping the comparison precedence is consistent with the approved implementation.**

Section 5.3 defines package completeness. It does not introduce a different verdict algorithm. Section 5 explicitly preserves the algorithm and precedence, and OPEN-V0527 item 2 approves that preservation.

A genuine checksum mismatch requires verified bytes and an actual checksum comparison. Therefore zero completed numerical rows in this particular mixed case does not mean zero examination of evidence. The mismatch is a separately evidenced artifact defect and never produces a `PASS`.

The general zero-coverage wording in §1 remains potentially confusing. The README's explicit mixed-case explanation and the new pinning test are appropriate. I would retain the algorithm and record this interpretation in the lock approval.

## The 36 conditions

“Due later” identifies an obligation whose final evidence cannot exist at V. It does not imply readiness where a blocking finding is cited.

| ID | Status | Reason |
|---|---|---|
| C-01 | Met | OPEN-V0527 item 2 records the sixth attempt and change of approach. |
| C-02 | Met | Approved charter hash, commit, opening record and ROADMAP agree. |
| C-03 | Met | Renewed authority, five labels and disclosure are present. |
| C-04 | Not met | Historical table exists, but D1's resolved disposition is incorrect, F1. |
| C-05 | Not met | Before-build identity and behavioral fix evidence are deficient, F7. |
| C-06 | Met | Historical executions verified by reference. E4 and V1 are explicitly named and approved. |
| C-07 | Met | E3b and the page read are intact under the adapted condition. |
| C-08 | Met | Per-row evidence, human reading and private transcription are available and match. |
| C-09 | Met | E1b, script read, carried evaluator and numeric controls are present. |
| C-10 | Met | Retired condition's replacement baseline comparison passes. |
| C-11 | Due later | Sixteen operative attachments prepared. Actual lock pending, F1 affects checking. |
| C-12 | Met | Protected dependency and workflow paths match `55caa92e`. |
| C-13 | Met | Opening adopts the earlier CI decision. Synthetic tests and offline design are present. |
| C-14 | Due later | Full CI receipt exists for V. Freeze approval remains withheld, including F8. |
| C-15 | Due later | Parent, two-file diff and ancestry checks exist. Actual K, push evidence and E4 remain pending. |
| C-17 | Due later | Interpreter and environment recording improved. Pre-import exposure remains, F1. |
| C-18 | Due later | Locality checks, object verification and locked identities are present. E4 remains pending. |
| C-19 | Met | Eleven fixed paths, cached verified buffers and swapping-reader control. |
| C-20 | Met | Actual comparator gives Refute-side integrity failures precedence over an author's mismatch. |
| C-21 | Met | Approved verdict table and mixed precedence are tested, including B6. |
| C-22 | Not met | Package completeness accepts contradictory or incomplete evidence, F2. |
| C-23 | Met | Fresh directory, exclusive writes, durable files, final rename and inventory checks. |
| C-24 | Due later | Before-entry boundary is defined. Completion evidence still requires F4-F6. |
| C-25 | Due later | Three executions named, one approved verification rerun, no execution yet recorded. |
| C-26 | Not met | Required pre-freeze resource bound is incomplete, F5. |
| C-28 | Due later | Neutral public fields and private outputs prepared. Failure-path coverage could improve. |
| C-29 | Due later | Deterministic sealing exists. Historical and completion reconciliation needs F4. |
| C-31 | Due later | Maintainer notice, email, period and reply annex remain future obligations. |
| C-32 | Due later | Notification, gate and publication order is prescribed. |
| C-33 | Due later | Failure table is fixed. Actual criterion assessments await the phase outcomes. |
| C-34 | Met | E1b records the source of each expression and predicate and the transformations. |
| C-35 | Not met | Verdict rebuilding exists, but contradictory rows and errors survive, F2. |
| C-36 | Met | Configuration snapshot and changed-during-run controls are present. |
| C-37 | Due later | Synthetic one-command reproduction is evidenced. F3 affects valid inconclusive packages. |
| C-38 | Due later | V1 commitment checked individually. Complete public annex-list comparison remains due at close. |
| C-39 | Met | E4, C1 and V1 boundaries are defined. Recount performs no scientific input evaluation. |

**Totals:** 16 met, 5 not met, 15 due later.

## Build-review findings and inherited protections

| Finding | Disposition | Reason |
|---|---|---|
| B1 | **Open** | Raw inventory improved, but redirected imports remain reachable before it, F1. |
| B2 | Closed here | Direct deletion calls are guarded, deletion-bearing test fixtures are project-contained, and the AST evidence agrees. |
| B3 | **Open** | Missing E4 and substituted records are detected. Invalid chronology and contradictory completion still survive, F4. |
| B4 | Closed here | The recount compares the complete regenerated receipt and both packages. |
| B5 | **Open** | The named examples are fixed. Other impossible observations and input-error combinations remain, F2. |
| B6 | Closed here, retained as approved | The approved precedence is unchanged and explicitly tested. A genuine checksum comparison supplies evidence. |
| B7 | Closed in implementation | The actual interpreter, Git identity and effective environment values are recorded and compared. Before-test evidence is qualified by F7. |
| B8 | Closed for the original defect | C1 carries the labels and V1 has no separate outcome. Removing its coverage introduces F6. |
| B9 | **Open** | The earlier timer start improves accounting, but uncovered intervals remain and the before-test failed incorrectly, F5 and F7. |
| R11 | Closed locally | Generated plain YAML, raw claim attachment and same-meaning mutation controls. Core defect remains outside scope. |
| R12 | Closed locally | Independent root-file comparison and source-tree fault controls. Core defect remains outside scope. |

## Lock order and next permitted step

The prescribed Git order is correct.

```text
Verified V
    |
    K   Adds only claim.lock.json and LOCK_HISTORY.md
    |
    First post-lock commit
        Freeze review, evidence and approval records
```

`check_bundle.py:152-165` checks the single parent, exact additions and ancestry on `origin/main`. The independent GitHub push-run evidence remains necessary.

The freeze review belongs after the lock in Git. Its hash can be cited in the maintainer's approval beforehand. No intervening record commit on `main` is permissible.

If corrections produce a new verified commit, that commit becomes V. The original frozen SHA must remain separately identified, and full CI must be established again on the corrected commit.

**The next permitted step is the single corrective batch**, subject to the charter's 60-new-non-test-line stop and the maintainer dispositions required above. Verification must resume this same conversation with the full diff and deterministic fix evidence.

No file was modified, no network was used, no author's file was opened, and no real manifest expression was evaluated. No scientific execution, lock or paper verdict is authorized by this review.