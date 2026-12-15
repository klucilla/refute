NOT APPROVABLE (8 blocking)

## 1. Scope and conclusion

**Reviewed commit V** `85fc99cba0e96aea79f380957a7db02a76e83b83`

The checkout is clean, and HEAD and the local `origin/main` reference agree. The protected source and dependency paths match `703914d340c690ba66461c66833ae37c1828f36b`.

**The reused evidence supports criteria 1 and 2.** I found no reason to repeat E1b, E2b, E3b or the maintainer's readings.

The remaining blockers concern execution admission, classification of starts, provenance, dossier verification, lock evidence and mandatory disclosures. Several are demonstrated by the existing synthetic fixtures themselves.

**Do not make the lock at V.** The charter permits one correction batch and one verification round in this conversation.

Throughout this review, bundle-relative paths refer to `calibration/v0.5.26/`.

## 2. Blocking findings

### F1. An incomplete or contradictory E4 record can authorize C1

**C-15, C-24, C-29, C-39. Affects the second lock check and C1 admission.**

**Location** `check_bundle.py:149-182`, `record.py:98-116`, `execute.py:191-194,211-229`, `tests/test_v0526_run.py:720-724,1942-1969`, `tests/test_v0525_c1.py:757-762`.

The recorder writes the SHA-256 of E4's actual `inputs.json`. Admission never compares that digest with the locked `expected_inputs.json`.

An E4 after-entry containing the following combination passes the relevant checks.

- The correct K and D.
- Exit code 0, no interruption and known consumption.
- `equals_locked: true`.
- A missing `outputs_sha256` field, or a digest for `inputs.json` different from the locked digest.

The existing positive admission fixture actually omits the output inventory entirely.

The first clone is subsequently deleted. The surviving log is therefore essential evidence of what E4 produced.

**Consequence:** The single authorized C1 execution can start with missing or contradictory evidence of its mandatory prerequisite.

**Smallest fix:** Validate the complete E4 pair against the locked snapshot. Require its actual output inventory to equal exactly `{"inputs.json": SHA256(expected_inputs.json)}`, in addition to the existing checks. Validate the relevant before-entry identities and reject contradictory execution records.

**Regression:** Replace the abbreviated successful fixture with a recorder-shaped pair. Remove the output inventory, change its digest, add an output, and contradict the before-entry's input or bundle identity. Both `check_bundle.py lock --e4 yes` and `execute.py C1` must refuse each case before the comparator starts. A genuine E4 must still pass.

### F2. Effective verification and recount accept a log with E4 under another lock

**C-22, C-29, C-35, C-37. Affects effective verification, dossier construction and recount.**

**Location** `compare/effective.py:68-117,253-264`, `dossier.py:137-169`, `tests/test_v0526_run.py:712-740,1212-1228,1432-1457,1988-2018`.

`state_of_run()` parses the log and then selects only C1 entries. It does not establish the preceding E4, its order, or its agreement with the locked execution.

There is direct evidence of this in the passing synthetic tests.

1. `logged()` constructs E4 using the default synthetic identities, 40 `a` characters and 64 `b` characters.
2. `recorded()` supplies the world's actual K and D to the C1 entries.
3. `ended()` creates that history without executing E4.
4. The dossier is built, sealed and successfully recounted.

The supplied JUnit confirms that `test_dossier_is_built_sealed_counted_again_and_reproduced` and `test_every_entry_point_runs_as_a_program_from_the_clone` passed with this fixture construction.

Deleting only the E4 pair from an otherwise complete log also leaves C1 verification unaffected. Changing C1's before-entry `bundle_sha256` or `inputs_expected_sha256` likewise goes undetected.

**Consequence:** A sealed record can establish criterion 4 while its own execution history contradicts the prerequisite and provenance it is supposed to establish. This directly breaches charter sections 5.2 and 5.5.

**Smallest fix:** Share the E4 validation from F1 with retrospective verification. Require an ordered, consistent E4 and C1 history for a started execution. Reconcile the C1 before-entry with the snapshot, private after-record and provenance. Preserve the legitimate refusal-before-E4 case.

**Regression:** Start with a genuine synthetic E4 and C1 history. Remove E4, put it after C1, change either E4 identity, and alter C1's recorded expected hashes. Require refusal of effective certification and dossier construction. Repeat each mutation inside a newly manifested and sealed dossier. Recount must fail, even with the new seal supplied as the pushed hash.

### F3. The recorder mistakes the final existence of a directory for evidence of its creation

**C-24, C-39. Affects C1 start classification and criterion 4.**

**Location** `compare/run_c1.py:293-312`, `execute.py:169-195`, `record.py:168-176,200-204`, `compare/effective.py:104-116`, `tests/test_v0526_run.py:2188-2241`.

The comparator defines its start as successful creation of `run/`. The recorder establishes `started` solely by examining that directory after the child exits.

Two concrete failure sequences remain.

- The comparator creates `run/`, then the directory is moved or lost during an interrupted execution. The comparator exits unsuccessfully. The recorder sees no directory and an empty inventory. The verifier accepts `not_run`.
- A directory appears after admission and before the comparator's existence check. The comparator explicitly refuses to start with exit code 3. The recorder finds the directory and records `started: true`. The verifier returns `incomplete` and assigns a private `INCONCLUSIVE`.

The latter can occur even though the captured comparator output explicitly states that it did not start. The verifier ignores that contradiction.

The existing tests distinguish process creation from directory creation, but they assume that the directory's final existence reliably establishes its history.

**Consequence:** The wrong row of charter section 10 applies. In the first case a started execution can be classified under the branch permitting a separately approved new start. In the second, an execution that never started receives a verdict.

**Smallest fix:** Capture an independent, explicit indication from the comparator at its defined start boundary. Preserve it in the authenticated after-record. Reconcile it with explicit pre-start refusal, process termination and the output inventory. Where the evidence cannot establish the boundary, return `unresolved`.

**Regression:** Through the recorder, create the directory and then move it away before a failing exit. Separately arrange an existing directory immediately before the comparator's pre-start check. Neither case may produce the incorrect classification above. Retain the positive missing-interpreter, absent-script and genuine interrupted-start controls.

### F4. One unrelated row error can excuse missing provenance for completed rows

**C-20, C-22, C-35. Affects the effective verdict and recount.**

**Location** `compare/effective.py:150-174,214-240`, `compare/verdict.py:73-81`, `compare/c1.py:373-395`, `tests/test_v0526_run.py:559-617,654-678`.

`inputs_problem()` admits an incomplete `asked` inventory whenever **any** row has status `error`.

The permission is unrelated to which expression failed or which files the completed rows require.

Consider the existing synthetic manifest in `tests/test_v0526_run.py:73-78`.

1. R1 has an evaluation error involving `s1_summary.json`.
2. R3 and R4 retain completed observations derived from `candidates_final.csv`.
3. Remove `candidates_final.csv` from both `c1.json.files_read` and `provenance.json.files_read`.
4. Adjust the integrity counters to cover only the remaining file, and recompute the packaged verdict and dependent hashes.

`missing` is computed from the shortened `asked` inventory. Consequently it does not contain the removed CSV. The unrelated R1 error satisfies the exception at line 174.

With a reported mismatch on the remaining input, the rebuilt verdict can even be `NOT_REPRODUCIBLE`, because checksum mismatch precedes partial row coverage.

The real frozen manifest has the same structural issue. For example, completed C1-34 through C1-37 require `candidates_final.csv` regardless of an error in a different JSON-based row.

**Consequence:** A package with observations unsupported by its own provenance can be certified as complete. The resulting verdict can attribute an artifact defect under invalid provenance.

**Smallest fix:** Establish input dependencies from the locked expression syntax without evaluating expressions. Require every completed row's dependencies to be in the verified inventory. Reconcile omitted or refused dependencies with the actual affected rows and failure counters.

For this fixed manifest, requiring the complete expected requested-path inventory is also viable if established for all its execution paths.

**Regression:** Add the digest-updated mutation above, with both zero and one reported checksum mismatch. Require `problems_of()` to reject both. Preserve the genuine missing-object case where every dependent row is in error and the complete package correctly yields `INCONCLUSIVE`.

### F5. The dossier and recount use mutable environment files as their own reference

**C-11, C-22, C-29, C-37. Affects dossier construction, reproduction and recount.**

**Location** `dossier.py:93-123,137-169,191-209`, `compare/bundle.py:241-260`, `tests/test_v0526_run.py:1483-1518`.

The environment files copied into the core come from:

```python
(top / n).read_bytes()
```

The recount calls `core()` again with that same mutable checkout. `bundle.load()` independently authenticates the calibration folder, but it does not authenticate the two root environment files.

Two opposite errors follow.

| State | Current consequence |
|---|---|
| `uv.lock` changes after the execution and before dossier construction, and stays changed | Build copies the wrong file. Recount reconstructs the same wrong file and can pass. |
| The sealed dossier contains the correct `uv.lock`, but the checkout copy changes before recount | A valid sealed dossier fails the comparison against the changed checkout. |

The existing substitution test changes the dossier's copy alone. It does not exercise the faulty reference.

**Consequence:** The sealed environment can disagree with the locked code identity, or a genuine sealed run can be wrongly classified as unverifiable.

**Smallest fix:** Obtain the raw environment files from the authenticated Git tree of K or V, verify their relationship to the lock's code inventory, and use those immutable bytes for construction and recount. Report a damaged local environment separately where it prevents verification.

**Regression:** Change each root file before build, then separately after a correct seal. Require that changed bytes never enter an accepted dossier and that the intact sealed environment remains verifiable against its frozen reference. Include LF/CRLF changes.

### F6. R12 still loses the root-file receipt when the running installation cannot be located

**Charter section 6, charter-review N5. Affects the lock check.**

**Location** `check_bundle.py:54-63,224-230,253-272`, `src/refute/core/codehash.py:86-110`, `tests/test_v0526_run.py:1762-1844`.

The clone-specific tests cover the requested missing, malformed and unreadable `src/` cases. The running installation has an additional failure path.

Before recording either set of root-file comparisons, `code_check()` calls `codehash.project_root()`. That function requires the running installation's `pyproject.toml` and `src/refute` to exist in the expected form.

If root discovery raises `CodeHashError`, the exception is outside `FAILURES`. The check can terminate without a receipt. An unavailable running source tree can also prevent the earlier import of `verify_claim`.

For example, a readable, modified clone `uv.lock` is independently examinable even when the editable installation has lost its `pyproject.toml`. The current ordering loses that evidence.

**Consequence:** The operation stops, but the required independent evidence of tampering disappears. This is the consequence R12 and N5 expressly require the phase-local protection to prevent.

**Smallest fix:** Compute and retain the clone's raw root-file comparisons before importing or locating the running Refute implementation. Establish the expected running root independently of a successful source scan where possible. Convert discovery or import failure into a managed failed receipt, preserving all available root evidence.

**Regression:** Inject `CodeHashError` from running-root discovery, and separately simulate an unavailable running source installation, with each clone root file changed. Require a failed receipt containing the readable file's two digests and `TAMPERED` classification. Exercise faults in the running root as well as the clone.

### F7. A raw attachment change can leave the receipt reporting `refute_verify: PASS` without a tampering classification

**C-11. Affects the lock check before E4 or C1.**

**Location** `compare/bundle.py:241-260`, `check_bundle.py:274-300`, `src/refute/core/lock.py:564-580`, `tests/test_v0526_run.py:1009-1031,1046-1056`.

The generic verifier normalizes text line endings. The phase correctly performs an additional raw-byte comparison.

Change only the line endings of a locked manifest from LF to CRLF.

- The generic attachment hash can remain unchanged.
- The raw bundle comparison detects `disk:c1_manifest.csv`.
- The receipt can therefore contain `refute_verify: PASS`, an overall failed check and a generic bundle problem, without recording the established attachment edit as `TAMPERED`.

The execution is prevented. The missing classification is still significant because C-11 explicitly requires an edit after locking to be classified as `TAMPERED`.

The current tests establish refusal, but do not assert the required classification of the raw discrepancy.

**Smallest fix:** Add a phase-local raw-bundle result to the receipt. Classify established byte changes as `TAMPERED`, retaining the generic verifier's separate result and distinguishing unreadable evidence from proven changes.

**Regression:** Through the complete lock-check entry point, change only LF/CRLF in an attachment whose normalized hash stays constant. Require an overall refusal, the affected path, and an explicit phase-local `TAMPERED` result.

### F8. The recount emits a verdict without the mandatory disclosures and limits

**C-03, charter sections 2 and 3, OPEN-V0526 item 4. Affects the recount record.**

**Location** `dossier.py:172-184`, `compare/verdict.py:24-62`, `docs/plans/v0.5.26-charter.md:15-30`, `docs/validation/v0.5.26/open-v0526-body.md`, item 4.

The ordinary verdict, effective record and authoritative dossier verdict include the disclosure, comparison-rule qualification, historical labels and declared limits.

The recount receipt retains only the core digest, problems, pass flag, verdict, coverage and checksum coverage.

It is a separately written result containing the C1 verdict. It lacks all four historical labels, the mandatory literal disclosure, the statement about the timing of the comparison rule and the declared limits, including the F10/F11 disclosure.

This happens on the normal successful path. A failed recount can also retain the reconstructed verdict when other core disagreements exist.

**Consequence:** A required phase result is produced without the conditions attached to the authority for direct replication.

**Smallest fix:** Include the same disclosure and limits fields whenever the receipt contains a reconstructed verdict. On failure, suppress the verdict or identify it explicitly as an unauthenticated reconstruction.

**Regression:** Extend the successful recount test to require literal equality with the disclosure and all limits in the authoritative verdict. Include an unsuccessful recount with a contradictory authoritative file and verify that its receipt cannot be mistaken for an accepted verdict.

## 3. Non-blocking findings

**N1. Checksum blank lines.** `compare/run_c1.py:108-125` deliberately ignores empty lines, while `README.md:25-26` describes any other line form as malformed. State the blank-line convention explicitly and add a control before examining the real list.

**N2. Recount reads the core more than once.** `dossier.py:153-159` captures the files and then invokes `seal.verify_seal()`, which reads them again. The documented single-reading description is inaccurate. Computing the archive digest directly from the captured inventory would simplify the evidence chain.

**N3. Unknown-use stop wording.** `README.md:57-59` says exit code 4 is a stop before describing the mandatory seal. Explicitly identify the complete-package exception at step 7 so an operator does not stop before sealing.

**N4. Prospective execution flag.** `execute.py:165` records `manifest_expressions_evaluated: true` before a C1 child has started. Label this as intended evaluation and leave actual start evidence to the after-record.

**N5. CI receipt identity.** The supplied `ci-evidence-full.txt` reports successful run `49405162342`, but contains no SHA or invocation. Store the exact command, commit and exit status with the eventual lock evidence.

**N6. Reproduction tolerance.** `README.md:63-65` and `dossier.py:63` describe the relative tolerance. `src/refute/core/dossier.py:139-146` also applies an absolute tolerance of `1e-12`. Document both.

**N7. Local push reference.** `record.py:65-71` establishes ancestry of the locally stored `origin/main`. Preserve the independent GitHub push-run evidence required by C-15. The local reference alone cannot establish publication time.

## 4. Evidence independently verified

### 4.1. Historical evidence and applicability

I independently recomputed the hashes of the approved historical Git objects and the carried files. I also checked the private transcription's actual bytes.

| Check | Result |
|---|---|
| Frozen HEAD and local `origin/main` | Both V |
| Charter SHA-256 | Matches `7b14b4ee…fb5f0` |
| Conditions SHA-256 | Matches `d002f0a2…a92f8` |
| Old evidence index SHA-256 | Matches `2baa3dbf…cfa4c` |
| New evidence index SHA-256 | Matches `1b0797d3…ccee2` |
| Historical record objects | 13/13 verified at their named commits |
| Historical tool objects | 12/12 verified at their named commits |
| Historical records in checkout | 13/13 verified |
| Historical before-entry tool inventories | 12/12 for each of E1b, E2b and E3b |
| Carried files | 5/5 byte-identical to the approved baseline |
| Private transcription | SHA-256 verified |
| Historical audit | 54 unique check lines, 54 equivalent expressions |
| Audit classifications | 8 equivalent, 46 justified translations |
| Page evidence | 54 matched, zero unresolved |
| Transcription correspondence | 54/54 recorded glyph excerpts present on their stated pages |
| Final human readings | 54 PDF and 58 script affirmatives |
| Manifest correspondence | No differences in compared IDs, expressions, scales, predicates, printed values or pages |
| E2b inventory | 11 expected paths, matching the historical inventory |
| Protected paths | No difference from `703914d3` |

The private transcription's verified SHA-256 is:

```text
d164281ff6f05ca1de898625b52bd30537b2ddabe087605be6478c3bb2ecede5
```

The evidence receipt's quantities and carried hashes reconcile with the independent checks.

I also confirmed the four specially retained decisions.

- **C1-08:** The author's relative comparison with zero tolerance and the recorded C1-06 dependency.
- **C1-23:** Fraction scaled by 100 and rounded to one decimal.
- **C1-33:** Negative superscript exponent, followed by the separately identified numbered heading. The known-layout qualification remains necessary.
- **C1-49:** Inclusive range comparison. The printed `0.17` remains outside the comparison.

These are checks of existing records and expression text. No expression of the real manifest was evaluated.

### 4.2. JUnit evidence

Counts below come from the supplied XML files.

| JUnit file | Tests | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| `test_v0526_run.xml` | 443 | 443 | 0 | 0 | 0 |
| `g1-g3-before-and-after.xml` | 14 | 7 | 7 | 0 | 0 |
| `regressions-links-claim-lock.xml` | 57 | 50 | 0 | 0 | 7 |
| `replicate-pack.xml` | 70 | 70 | 0 | 0 | 0 |
| `v0525-c1-pages.xml` | 379 | 379 | 0 | 0 | 0 |
| `v0525-run.xml` | 238 | 238 | 0 | 0 | 0 |

The seven failures in the before-and-after XML are intentional. The seven skipped cases in the combined regression XML are the strict expected failures of the historical implementation.

The 443-case run evidence includes the Windows recorder cases.

### 4.3. The seven historical regressions

I reconciled the individual XML outcomes and failure messages with `g1-g3-cases.csv`.

| Case | Before, `703914d3` | After, V |
|---|---|---|
| G1 false author defect | `NOT_REPRODUCIBLE` | `INCONCLUSIVE` |
| G1 hidden contradiction | `REPRODUCED` | `INCONCLUSIVE` |
| G1 hidden mismatch | `REPRODUCED` | `NOT_REPRODUCIBLE` |
| G2 older log | `not_run`, exit 0 | `unresolved`, exit 4 |
| G3 partial file deleted | Dossier created | Refused |
| G3 partial file changed | Dossier created | Refused |
| G3 provenance substituted | Dossier created | Refused |

**All seven historical reproductions have the required before-and-after evidence.**

The additional findings above concern states outside those seven assertions.

## 5. The 36 conditions

The deadlines below follow charter section 8. A condition marked **due later** still has to be satisfied at its applicable checkpoint. Findings against its prepared implementation remain blocking where identified.

| ID | Status | Reason |
|---|---|---|
| C-01 | Met | OPEN-V0526 item 2 records the decision after four attempts. |
| C-02 | Met | Approved charter commit, digest, opening record and ROADMAP agree. |
| C-03 | Not met | Authority is established, but the recount omits mandatory disclosures. F8. |
| C-04 | Met | Historical dispositions and backlog are present, including the later pack decisions. |
| C-05 | Met | Seven historical failures and their corrections reconcile by case and commit. |
| C-06 | Met | Approved reruns, ordered entries, identities and transcription-before-matching evidence verified. |
| C-07 | Met | Historical paired controls, 54 matched rows and fixed transcription support the condition. |
| C-08 | Met | All 54 glyph excerpts and dated PDF readings are available and consistent. |
| C-09 | Met | Complete static correspondence, human review and numeric synthetic controls. |
| C-10 | Met | Protected source tree equals the approved historical baseline. |
| C-11 | Due later | Seventeen attachments prepared. Raw tampering classification and environment binding need F5 and F7. |
| C-12 | Met | No differences in dependency, cooldown, hook or workflow paths. |
| C-13 | Met | Opening decision retained. Synthetic tests require no real scientific inputs. |
| C-14 | Due later | Full success reported. The exact verified correction commit needs its own full CI evidence. |
| C-15 | Due later | K and approvals do not yet exist. E4 admission and lock receipt need F1 and F6. |
| C-17 | Due later | Interpreter isolation and subprocess paths prepared. Actual execution evidence outstanding. |
| C-18 | Due later | Carried input checker and historical inventory verified. Actual E4 remains outstanding. |
| C-19 | Met | Verified buffers feed evaluation, checksum parsing and provenance. Whole-execution reader test present. |
| C-20 | Not met | G1 parsing corrected, but incomplete provenance can still support an author-defect verdict. F4. |
| C-21 | Met | Frozen table, precedence, coverage and mixed-state test cases are present. |
| C-22 | Not met | Contradictory execution history and incomplete input dependencies can be accepted. F2, F4. |
| C-23 | Met | Fresh output directory, partial writes, final rename and bidirectional file inventory are tested. |
| C-24 | Due later | Actual attempt outstanding. Classification and admission defects remain. F1, F3. |
| C-25 | Due later | Time box, block cap and empty initial log established. Actual accounting remains outstanding. |
| C-26 | Due later | Measurement and admission machinery exists. Actual consumption must be established. |
| C-28 | Due later | Private C1 after-record, randomized digest and synthetic public-output tests present. |
| C-29 | Due later | Seal machinery exists. Execution-history and environment reconciliation need F2 and F5. |
| C-31 | Due later | Private manual draft, separate sending approvals and reply requirements registered. |
| C-32 | Due later | Notification, gate, publication and waiting-period order registered. |
| C-33 | Due later | Failure table is registered. Correct application depends particularly on F3. |
| C-34 | Met | All 54 audit rows contain expression and predicate sources, with recorded transformations. |
| C-35 | Not met | Rebuilt verdict can accept contradictory provenance and execution evidence. F2, F4. |
| C-36 | Met | Configuration snapshot and mid-run mutation tests support the requirement. |
| C-37 | Due later | One-command synthetic reproduction exists. Certification and recount require F2, F4, F5. |
| C-38 | Due later | Two-way public annex reconciliation remains a close-time obligation. |
| C-39 | Not met | Execution boundaries are defined, but final directory presence can misclassify the actual boundary. F3. |

**Total:** 16 met, 5 not met, 15 due later.

## 6. Charter sections 5 and 6

| Section | Assessment | Reason |
|---|---|---|
| 5.1 | Met | Leading `./` normalization precedes duplicate detection and comparison. Malformed paths and conflicting aliases are covered. |
| 5.2 | Not met | Fixed locations and strict JSON parsing improve G2. Admission and retrospective reconciliation remain incomplete. F1 to F3. |
| 5.3 | Met for the historical G3 mechanism | Partial dossier construction is removed. Recorded complete outputs are compared in both directions. F4 still affects the determination of completeness. |
| 5.4 | Met | The historical index, tools, records, transcription and carried files reconcile through the shared evidence check. |
| 5.5 | Not met | The recount accepts contradictory execution histories and uses mutable environment files. F2, F4, F5. |
| 5.6 | Met for the prescribed regressions | All seven historical cases have the required results. The named consultation controls and removal tests are present. Additional cases follow from this review. |
| 6, R11 | Met | Generated claim, fixed attachment inventory, raw self-attachment and same-canonical-hash mutations are covered. |
| 6, R12 | Not met | Clone-specific protections work. Running-root discovery can still prevent the independent receipt. F6. |

## 7. Charter-review backlog N1 to N10

These identifiers refer to the earlier charter review, independently of this review's non-blocking findings.

| ID | Disposition | Evidence |
|---|---|---|
| N1 | Settled | `evidence.json` names the historical log, RERUN-V0525 and tool commit `96f8ddf4`. |
| N2 | Settled | Bundle README lines 20-21 and 80 explain indirect lock binding. |
| N3 | Settled | `tests/test_v0526_run.py:425-455` retains the Boolean operand controls. |
| N4 | Settled | `gen_claim.py:27-64,130-166` and the generated-claim tests establish the new ID and exact attachments. |
| N5 | Partially settled | Separate source checks exist. F6 identifies the remaining receipt failure. |
| N6 | Settled | OPEN-V0526 item 3 and the separate approval inventory retain the decisions. |
| N7 | Settled | Bundle README line 73 maps the inherited checkpoints. |
| N8 | Settled for the freeze | OPEN-V0526, ROADMAP and `verdict.DECLARED` preserve the historical core-change disclosure. The future report remains due. |
| N9 | Settled | README lines 63-65 and the incomplete reproduction test accurately describe the working directory and absence of a dossier. |
| N10 | Settled | `check_bundle.py:164-170` checks historical evidence for E4. `execute.py` dispatches only E4 and C1. |

## 8. Lock order and review storage

The proposed order is correct.

`docs/validation/v0.5.26/freeze/README.md:3-5` and `check_bundle.py:197-206` preserve the necessary parent relationship and two-file addition.

Because blockers remain, the applicable sequence is now:

1. Make the single permitted correction batch, producing a new frozen commit V′.
2. Supply the complete diff and per-finding before-and-after evidence for the one verification round in this conversation.
3. Obtain full CI evidence for that exact V′ before the lock stop.
4. If the verification succeeds, obtain the separate lock approval identifying V′ and the review evidence hashes.
5. Make K with **V′ as its sole parent**, adding only `claim.lock.json` and `LOCK_HISTORY.md`.
6. Store the reviews and supporting records in the first commit after K.

No review-storage commit may intervene between the finally verified frozen commit and K.

The subsequent lock check, E4 and separately approved C1 remain outside this review's authorization.

## 9. Final disposition of G1, G2, G3, R11 and R12

| Finding | Disposition |
|---|---|
| **G1** | **Closed here.** Equivalent leading-dot paths are normalized and duplicate identities are refused. All three historical cases pass. |
| **G2** | **Not fully closed.** The original stale-log reproduction is fixed. Contradictory execution evidence and directory-history inference still permit incorrect classifications. F2, F3. |
| **G3** | **Closed for the reported mechanism.** No incomplete-run dossier path remains, and all three historical substitutions are refused. F4 is a separate completeness defect. |
| **R11** | **Closed here.** Raw claim attachment and deterministic generation protect this claim. The generic core finding remains open. |
| **R12** | **Not fully closed.** The clone-specific cases pass, but running-installation discovery can erase required independent root evidence. F6. |

## 10. Verification limits

This was a fresh, offline, read-only review. I modified no files, used no network, opened no author's file or preprint, and evaluated no real manifest expression.

The clone has no local `.venv`, and the sandbox prohibits writes. I therefore inspected the supplied JUnit XML directly and derived the additional regression cases from the frozen source. I did not execute pytest or the bundle programs.

The supplied CI output reports 32 successful jobs in workflow-dispatch run `49405162342`. Its association with the exact SHA could not be independently established offline from that text alone.

**Final decision: NOT APPROVABLE. Eight blocking findings. One correction batch and one delta verification round remain available under the approved charter.**