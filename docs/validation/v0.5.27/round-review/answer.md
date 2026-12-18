2 BLOCKING FINDINGS

Both are documentary. They affect the accuracy and completeness of the proposed close. Neither changes the maintainer's decision to pause C1 or requires a code change.

## Findings

### C1. Blocking, documentary. A mandatory declared limit is missing

**File:** `docs/reports/v0.5.27-report.md:105-120`

The report omits the fact that both v0.5.25 reading comments were edited before becoming final.

The charter explicitly carries this qualification forward in `docs/plans/v0.5.27-charter.md:22`. It is also documented in:

- `docs/validation/v0.5.25/reads/README.md:20-26`
- `docs/reports/v0.5.26-report.md:104`
- `calibration/v0.5.27/compare/verdict.py:67`

The omission matters because criteria 1 and 2 rely on those readings. Their final versions remain valid under the maintainer's recorded decision.

**Smallest fix:** Add the following bullet under Declared limits.

> **The two read comments of v0.5.25 were edited before they were final.** The maintainer decided that the final versions constitute the reads.

Link the v0.5.25 reading record.

### C2. Blocking, documentary. Eight build findings are represented as fixed

**Files:** `docs/reports/v0.5.27-report.md:3-4,35-37,76,128`, `docs/validation/v0.5.27/errata.md:15-23`

The report and proposed label say eight of the nine build blockers were fixed. The freeze review establishes otherwise.

| Build finding | Freeze assessment |
|---|---|
| B1 | Open, F1 |
| B2 | Closed |
| B3 | Open, F4 |
| B4 | Closed |
| B5 | Open, F2 |
| B6 | Approved precedence retained |
| B7 | Implementation closed, evidence qualified |
| B8 | Original defect closed, F6 introduced |
| B9 | Open, F5 and F7 |

Source: `docs/validation/v0.5.27/freeze-review/freeze-answer.md:359-371`.

The report also overstates the before-and-after evidence. The original build lacks a recorded identity. B9 failed on the absent `STARTED` attribute, and B7 and B8 stopped before exercising all their assertions. Additionally, the B5 token test failed on an absent `ROW_ERRORS` attribute (`build-review/junit-before.xml:297-313`). Its other four behavioral controls did demonstrate the original defects.

Consequently, the statement that each new test demonstrated its fix is unsupported. C-05 remains unmet.

**Smallest fix:** Replace “8 fixed” throughout the report and proposed label with “corrections attempted for 8, B6 retained as approved”. Explicitly identify the four build blockers that remained open and qualify the evidence for the entire untracked before-build. Append an erratum covering the B5 token-test limitation.

### C3. Non-blocking, documentary. The freeze checklist totals are incorrect

**File:** `docs/validation/v0.5.27/freeze-review/README.md:41`

The index accurately repeats the reviewer's summary, but that summary contains an arithmetic error. I independently counted the individual rows of `freeze-answer.md:320-355`.

| Status | Stated | Recounted |
|---|---:|---:|
| Met | 16 | **17** |
| Not met | 5 | **5** |
| Due later | 15 | **14** |
| Total | 36 | 36 |

The five unmet conditions are correctly identified. No individual status changes.

**Smallest fix:** Correct the index and record the discrepancy in the errata. Preserve the original answer unchanged.

### C4. Non-blocking, documentary. F1 and F4 rely on overly restrictive assumptions

**File:** `docs/backlog/v0.5.27-freeze-review-findings.md:16,19`

- **F1.** The rationale assumes a link deliberately planted by the operator. The evidence command also opens unexpected ordinary files. Neither deliberate intervention nor a link is necessary for that exposure. An imported module can execute before verification (`check_bundle.py:46-52,294-302`).
- **F4.** Missing approval fields, lost retained evidence and inconsistent records can arise accidentally. Forgery is unnecessary. The recount can incorrectly establish criterion 4 even when both numerical packages agree (`dossier.py:281-308,324-353`).

The low assessment of direct numerical-verdict risk is defensible under the stated operating assumptions. The explanations are too categorical.

**Smallest fix:** Remove the assertions that deliberate planting or forgery is necessary. Distinguish numerical-verdict risk from invalid acceptance and prohibited access.

### C5. Non-blocking, documentary. F5 understates the risk of losing the execution

**File:** `docs/backlog/v0.5.27-freeze-review-findings.md:9-11,20`

The backlog defines high risk as including a plausible path to no verdict. F5 explicitly supplies such a path.

At `logger.py:170-172,207-235`, elapsed time can consume the remaining allowance between the initial check and the durable before-entry. The execution is then consumed with a zero-timeout child. Section 5.3 can consequently leave C1 incomplete, without V1 or a verdict.

The historical 15.061 CPU-seconds do not establish a wall-time bound for these operations.

**Smallest fix:** Either raise F5's rating under the existing rubric or explain why this particular execution-loss scenario is considered sufficiently unlikely to retain low risk. Keep the qualification that no actual overrun was established.

### C6. Non-blocking, documentary. The origin of F3 could be more precise

**Files:** `docs/backlog/v0.5.27-freeze-review-findings.md:18,25-27`, `docs/reports/v0.5.27-report.md:58,65`

The attribution to `compare/run_c1.py` is correct, but the defective output construction predates v0.5.27.

- v0.5.25, `compare/run_c1.py:191-198`
- v0.5.26, `compare/run_c1.py:216-223`
- v0.5.27, `compare/run_c1.py:213-220`

The previous checker accepted the additional key (`v0.5.26/compare/effective.py:129-136`). The stricter v0.5.27 checker rejects it (`compare/package.py:65-70`).

The freeze blocker therefore results from an inherited output representation interacting with the tightened package checker. Neither carried file needs modification.

**Smallest fix:** Record both sides of that interaction. Also identify `logger.py` as the new replacement for the relevant v0.5.26 recording machinery when describing F5 and F6.

### C7. Non-blocking, documentary. The 60-line estimate is presented as established

**Files:** `docs/reports/v0.5.27-report.md:4,44,128`, `docs/backlog/v0.5.27-freeze-review-findings.md:4`, `docs/validation/v0.5.27/freeze-review/README.md:3-5`, `docs/validation/v0.5.27/run-log.jsonl:1`

The estimate is credible given F1 through F6. However, the stored evidence contains neither a proposed correction diff nor a reproducible line estimate establishing that more than 60 additions are necessary. The freeze reviewer did not establish this figure.

**Smallest fix:** Attribute the estimate to the agent. Preserve the maintainer's decision separately. For the append-only log, use a clarification entry if needed.

### C8. Non-blocking, documentary. Two earlier qualifications should be carried more explicitly

**File:** `docs/reports/v0.5.27-report.md:75,105-123,130-133`

The charter-review backlog retains N6, N9 and N12 at `docs/backlog/v0.5.27-charter-review-findings.md:13,16,19`.

The six-attempt comparison mentions v0.5.26's delta round without explaining that it occurred in the wrong conversation. The report also leaves the limits-only gate and the conditions of a subsequent execution mostly implicit.

**Smallest fix:** Add a short qualification about the v0.5.26 conversation discrepancy, state that the mandatory gate closes nothing by itself, and preserve the applicable approvals, caps and amendment requirements for any resumption. Record that the reply procedure is inapplicable here because no verdict exists.

### C9. Non-blocking, documentary. Local test provenance needs qualification

**Files:** `docs/reports/v0.5.27-report.md:36`, `docs/validation/v0.5.27/freeze-review/README.md:16-17,22-23`

The JUnit records establish the reported outcomes. Their timestamps precede the creation of `V`.

| Record | Local start, 2026-12-17 |
|---|---|
| Phase tests | 18:05:22 |
| Claim-lock and link tests | 18:08:32 |
| First candidate commit | 18:10:12 |
| `V` | 18:10:39 |

The second candidate changed only the build-review index. The local XML files establish testing of the implementation subsequently committed. The full CI receipt establishes successful CI on the exact `V`.

The two original XML files already contain no CR characters. Masking the hostname is their only actual byte change.

**Smallest fix:** Describe the local tests as executed on the build committed in `V`, and reserve exact-commit execution wording for the CI receipt.

## Independent verification

### Six attempts

All file, newline, byte, Python-line and test-line counts match the tracked Git blobs at `ef3b7af0`.

| Phase | Files | Lines | Bytes | Python lines | Test lines | Blocking counts verified |
|---|---:|---:|---:|---:|---:|---|
| v0.5.22 | 67 | 5,465 | 208,918 | 4,081 | 1,844 | 7/6/5/6/2, freeze 5 |
| v0.5.23 | 29 | 3,147 | 139,193 | 2,212 | 832 | 7/7/6 |
| v0.5.24 | 22 | 4,613 | 217,483 | 3,311 | 1,822 | 12/10/8 |
| v0.5.25 | 23 | 6,599 | 298,897 | 6,062 | 4,066 | 14, delta 3 |
| v0.5.26 | 17 | 3,570 | 168,478 | 3,023 | 3,046 | 8, delta 1, final 4 |
| v0.5.27 | 16 | 3,482 | 170,499 | 2,901 | 2,291 | Build 9, freeze 8 |

The v0.5.26 test total correctly includes its post-close test corrections. The historical blocking counts agree with the phase records and adopted labels.

### Stored freeze evidence

I recomputed every indexed SHA-256 in full. The prefixes below identify the verified digests.

| File | Bytes | SHA-256 prefix | Comparison with original |
|---|---:|---|---|
| `freeze-prompt.md` | 5,435 | `fe81bdc4afdf` | Identical |
| `freeze-answer.md` | 28,343 | `ccb776421d29` | Identical |
| `evidence-receipt-V.json` | 641 | `d0dc3c44f3ec` | Identical |
| `junit-V-test_v0527_run.xml` | 47,432 | `3d7df64a6205` | Hostname masked only |
| `junit-V-claim_lock_faults-md_links.xml` | 5,836 | `1e84792e65ba` | Hostname masked only |
| `ci-evidence-full-V.txt` | 138 | `e5496fef6994` | Two CRLF endings normalized |

All original digests listed in the index match. The before-build XML matches its original after exactly eleven temporary-path prefix replacements and LF normalization. The previous build-review evidence digests and the three corrected CRLF digests also reconcile.

Both conversation IDs match their respective local events records. The memory guard records confirm the two morning stops at 19.8 and 19.4 GB and the subsequent evening execution.

### JUnit recount

| Evidence | Cases | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| Reviewed build | 38 | 20 | 18 | 0 | 0 |
| Phase tests | 347 | 347 | 0 | 0 | 0 |
| Claim-lock faults | 39 | 39 | 0 | 0 | 0 |
| Markdown links | 4 | 4 | 0 | 0 | 0 |

All 38 before-case names occur in the after XML. B2's separate AST records show 17 deletion calls outside the guard before and zero afterward. The evidence limitations in C2 remain.

### Exit criteria

| Criterion | Correct status | Basis |
|---|---|---|
| 1. Printed numbers | **MET** | E3b 54/54, 54 affirmative page-read answers |
| 2. Author's checks | **MET** | E1b 54/54, zero unresolved, 58 affirmative script-read answers |
| 3. Locked before running | **NOT MET** | Eight open freeze blockers and no lock |
| 4. Run with verdict | **NOT RUN** | Lock prerequisite failed |
| 5. Author first | **NOT RUN** | No result to communicate |

I independently verified the 13 historical record hashes, 12 tool hashes, private transcription digest, five carried files, evidence index, E2b identity and unchanged protected baseline. The two satisfied criteria concern the readings alone.

## Proposed label

**The form and pause wording are appropriate.** Correct the build-finding disposition before approval. A suitable draft is:

> 'closed with declared limits (lock not reached: build review 9 blocking findings, corrections attempted for 8 and B6 retained as approved, 4 remaining open at freeze; freeze review NOT APPROVABLE with 8 blocking findings (F1 to F8), no correction or delta round after the maintainer's decision; gate \<GATE\>: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached, 4 and 5: not run); no scientific execution; no verdict for C1; C1 paused (OPEN-V0527, item 6); findings tracked in docs/backlog/v0.5.27-freeze-review-findings.md)'

The gate placeholder must remain pending until the independent gate supplies its verdict.

## Eight requested checks

1. **Partial.** Commits, IDs, hashes, sizes and exit statuses reconcile. C2, C3 and C9 qualify the evidence statements.
2. **Pass.** All six numerical rows and historical blocking counts independently reproduced.
3. **Pass.** All indexed bytes and original transformations reconcile, subject to C9's wording clarification.
4. **Blocking.** All five earlier labels are literally present. The disclosure, comparison-rule date, PACK-V0525 acceptance and pause are correct. The edited-read qualification is missing. No paper result is asserted.
5. **Blocking as drafted.** The label has the right structure and pause language, but overstates the eight build corrections.
6. **Partial.** F2 medium, F3 high and F6 through F8 low are reasonable. F1, F4 and F5 need the qualifications above. The risk attribution is explicit. The maintainer's question is fairly recorded and remains undecided.
7. **Pass.** No confirmed discovery, author-directed verdict, personal email, exposed Windows username or local user-profile path found in the additions. Public repository URLs and project-relative working paths remain.
8. **Pass within scope.** The round changes eleven documentation and evidence files only. No protected implementation change, scientific execution, lock or premature gate verdict was introduced.

**Review boundary:** One offline, read-only pass. No file was modified, no bundle tool or test was executed, no author's file was opened, and no real manifest expression was evaluated. The stored CI receipt was verified locally without contacting GitHub.