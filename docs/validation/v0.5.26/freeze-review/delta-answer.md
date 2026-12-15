NOT APPROVABLE (1 blocking)

All eight original blocking findings are closed. One new blocking finding arises from the interaction between F7's raw-byte inventory and the pre-E4 data-access restriction.

I found no path in the reviewed changes that wrongly refuses an otherwise valid E4, completed C1 run, dossier or recount.

## 1. Verification of F1 through F8

Paths below are relative to `calibration/v0.5.26/`. The `test_f*` cases are in `tests/test_v0526_freeze_findings.py`.

| ID | Status | Reason | Regression evidence |
|---|---|---|---|
| F1 | **Closed** | `compare/bundle.py:178-217` checks E4's locked identity, paired records, successful completion and exact output digest before admission. | `test_f1_the_lock_check_refuses_an_e4_that_contradicts_the_lock`, `test_f1_the_run_does_not_start_after_such_an_e4` (16 cases) |
| F2 | **Closed** | `compare/effective.py:103-109` validates the run's identity and requires a valid E4 in the preceding history. The recount uses the same verifier. | `test_f2_a_run_whose_history_does_not_hold_has_no_verdict`, `test_f2_the_recount_refuses_a_sealed_history_that_does_not_hold` (18 cases) |
| F3 | **Closed** | `compare/run_c1.py:228-235,320-322` establishes the start through flushed messages around directory creation. `execute.py:162,185` records it. The verifier checks the recorded evidence again. | `test_f3_the_folder_alone_does_not_say_whether_it_started`, `test_f3_a_record_that_contradicts_the_comparator` (5 cases) |
| F4 | **Closed** | `compare/effective.py:175-191,234-246` requires the complete requested-file inventory and verified dependencies for every completed row. | `test_f4_a_completed_row_needs_its_file` (4 cases), plus `tests/test_v0526_run.py:2477-2496` |
| F5 | **Closed** | `compare/bundle.py:220-230,293-316` obtains environment files from verified Git objects and checks their locked digests. `dossier.py:114-123` uses those bytes. | `test_f5_a_root_file_changed_before_the_dossier_never_enters_it`, `test_f5_a_root_file_changed_after_the_seal_spoils_no_recount` (8 cases) |
| F6 | **Closed** | `check_bundle.py:236-274,277-314` records the clone's root-file comparisons before importing Refute and preserves the receipt across the tested installation failures. | Both `test_f6_*` functions (10 cases) |
| F7 | **Closed** | `check_bundle.py:205-233,304-309` reports raw-byte differences explicitly, including CRLF changes invisible to normalized verification. The new access defect is separate. | Both `test_f7_*` functions (4 cases) |
| F8 | **Closed** | `compare/verdict.py:54-69` centralizes the disclosures. `dossier.py:180-185` includes them in the recount receipt and suppresses verdict, coverage and input counts upon failure. | `test_f8_the_recount_has_the_labels_and_a_failed_one_has_no_verdict` (1 case) |

**Total: 66 cases.** All 66 failed on V1 and passed on V2 in the supplied JUnit evidence.

## 2. New blocking finding

### G1. The new raw-bundle inventory opens unexpected link targets before rejecting the bundle

**Conditions:** C-03's exposure restriction, C-11, C-18 and the charter's sections 3 and 7.

**Location:**

- `check_bundle.py:72-76,205-233,302-323`
- `record.py:183-197`
- `compare/bundle.py:252-269`
- `docs/plans/v0.5.26-charter.md:31,84-90`
- `docs/validation/v0.5.26/open-v0526-body.md:20-22`

**Affected step:** The lock check before E4.

**State and mechanism:**

Consider a checkout containing an unexpected file symlink in the bundle folder, pointing to a cached author input. The checkout is consequently invalid and must be refused.

The new implementation performs these operations in order:

1. `record.files_under()` uses `os.lstat()` and includes the link's name in its inventory.
2. `raw_bundle()` adds that name to `names`, even though it appears in neither the lock nor the committed bundle.
3. `compared()` calls `bytes_of()` unconditionally.
4. `bytes_of()` calls `Path.read_bytes()`, following the file symlink and opening its target.
5. Only afterwards does `bundle.load()` reach `on_disk()`, which rejects symlinks and junctions.
6. The clean-checkout admission check also comes later.

The new inventory therefore defeats the earlier refusal-before-reading behavior for an added file symlink.

The same unconditional read is unnecessary for any unexpected file. Its unexpected presence already establishes the difference.

**Consequence:** The lock check can open an author's file before E4, despite its eventual refusal. This breaches an explicit exposure restriction. The maintainer approved that restriction separately in OPEN-V0526, item 4.

The refusal prevents an invalid run, but it cannot undo the prohibited read.

This is a static finding. I did not create a link or open any author input.

**Why it blocks:** `CLAUDE.md:156-160` includes a concrete, plausible scenario that breaches an applicable rule. A wrong scientific verdict is not required for that classification.

**Smallest fix:** Establish the plain-file inventory without following links before reading bundle content. Classify unexpected names from their presence alone. Refuse redirected paths before any subsequent operation can open them, including generic claim verification. Preserve the independent root-file comparisons and the reporting of other readable differences.

**Regression test:** In the synthetic lock world, add an unexpected file symlink to a synthetic sentinel outside the bundle. Instrument access to the sentinel. Require the public lock-check entry point to refuse the bundle, report the unexpected path, and perform zero reads of the sentinel. Include an ordinary unexpected file and a redirected expected path as companion cases.

The existing F7 tests at `tests/test_v0526_freeze_findings.py:262-290` establish classification of ordinary changes, additions and unreadable files. They do not establish refusal before following a link.

**This finding is within the delta scope.** The unconditional reading of newly enumerated names was introduced by F7's correction in V2.

I identified no additional blocker outside the diff.

## 3. New non-blocking findings

- **N1.** `compare/bundle.py:195-198` compares `attempt` and `approval` using `.get()` on both records. Simultaneous absence passes that particular comparison. The actual recorder supplies both fields, and the individual approval records remain independently required.
- **N2.** `README.md:64` abbreviates the build command to `dossier.py build`. The executable requires `--commit K --lock-sha256 D`, correctly documented in `dossier.py:4`. Include those arguments in the operational sequence.

## 4. Reassessment of the requested conditions

These assessments distinguish the named condition's substantive requirement from the separate access defect above.

| Condition | Status | Basis |
|---|---|---|
| C-03 | **Not met** | The phase-specific authority, four earlier attempts, disclosures and labels are established. The pre-E4 access restriction accompanying that authority remains vulnerable to G1. |
| C-20 | **Met** | Checksum ambiguity, missing inputs and invalid provenance are kept separate from genuine author mismatches. F4 closes the completed-row dependency gap. |
| C-22 | **Met** | The effective verifier binds the execution history, lock, package, inventory, rows and provenance. F1 through F4 close the identified gaps. |
| C-35 | **Met** | The verdict and coverage are reconstructed from the recorded rows and integrity counters. The recount verifies the reconstructed core against the sealed evidence. |
| C-39 | **Met** | E4 and C1 are the only registered scientific executions. The start boundary and treatment of ambiguous starts are established. The recount evaluates no scientific input. |
| Historical G2 | **Closed here** | Missing or stale execution history produces `unresolved`. A completed run cannot become a known non-start solely because the historical log was supplied. |
| R12 | **Closed here** | The C1-specific root-file receipt survives the tested source-tree and installation failures. The generic core defect remains open. |

## 5. Would a good execution be wrongly refused?

**I found no such regression in the delta.**

The following supplied passing cases are particularly relevant:

| Valid path | Evidence in `tests/test_v0526_run.py` |
|---|---|
| E4 followed by the actual recorder, comparator, dossier, seal and recount, with opposite scientific outcomes | `2104-2156` |
| Complete package legitimately yielding `INCONCLUSIVE` | `1303-1316` |
| Dossier construction, sealing, recount and reproduction | `1473-1497` |
| Source-root failures distinguished from independently readable root changes | `1846-1883` |
| Fixed input inventory corresponds to the real manifest's syntax | `2425-2435` |
| Expression dependency assumptions used by F4 | `2477-2496` |

The positive execution evidence is synthetic. It establishes the tested execution behavior, without establishing the real C1 outcome or the actual format of the author's checksum list.

## 6. Independent evidence verification

I verified the supplied evidence against the local Git objects and JUnit XML.

| Check | Result |
|---|---:|
| V2 has V1 as its sole parent | Yes |
| Supplied diff identical to `git diff V1 V2` | Yes, byte for byte |
| Changed files | 12 |
| Additions / deletions | 704 / 196 |
| `git diff --check` | Clean |
| F1 through F8 before | 66 failures |
| F1 through F8 after | 66 passes |
| F1 through F8 CSV/XML outcome discrepancies | 0 |
| Recorded before-failure reason discrepancies | 0 |
| Historical G1 through G3 | 7 expected failures before, 7 passes after |
| Run tests, part 1 | 181 passed |
| Run tests, part 2 | 272 passed |
| Distinct run-test cases | 453 |
| Historical record hashes | 13/13 agree |
| Historical tool hashes | 12/12 agree |
| Carried file hashes | 5/5 agree |
| Evidence inventory SHA-256 | Agrees with receipt |

The supplied diff has SHA-256:

```text
12c847b73708e8e452dc4073afd0064c524904d6ac694697db8638a98c5ae591
```

The CI receipt identifies V2, `scripts/ci_evidence.py` with `--level full`, exit code 0 and 32 successful jobs in run `49422983286`. I verified the supplied receipt locally, without querying hosted CI.

The evidence receipt reports the private transcription as checked. I did not independently reopen it.

The Python launcher reported no installed interpreter in this review environment. I therefore independently reconciled the stored test evidence and inspected the code, without executing pytest.

No files were modified, no network was used, no author file was opened, and no real manifest expression was evaluated.

One procedural limitation remains. The conversation history available to me contains the earlier planning consultation rather than the original V1 freeze-review answer. I assessed F1 through F8 from the supplied descriptions, committed dispositions, full diff and regression evidence. I cannot independently certify the original review thread's continuity.

## 7. Final disposition

**Verified commit:** `6160b5c8ff2d010aa067cd4d356dfa5dba8b32f0`

**Sole parent:** `85fc99cba0e96aea79f380957a7db02a76e83b83`

**Original blockers closed:** 8 of 8.

**New blockers within the delta:** 1.

Under `CLAUDE.md:174-179` and `docs/plans/v0.5.26-charter.md:100,120`, the single verification round is exhausted.

**The lock must not be made.** Criterion 3 is unmet. Criteria 4 and 5 are not run. No C1 verdict exists.