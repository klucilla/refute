4 BLOCKING FINDINGS

These are additional findings from the round review at `6160b5c8`. The previously reported file-link blocker is excluded from the count. **The lock remains stopped.**

## Blocking findings

**B1. The synthetic test fixture uses a prohibited cleanup command.**

- **Location:** `tests/test_v0526_run.py:989-1004,1016-1020`, `CLAUDE.md:312-315,477-480,530-534`.
- **State and step:** `World.clone()` executes `git clean -q -ffdx` whenever it prepares the synthetic clone. The fixture also performs recursive deletion under a pytest temporary directory without establishing that it is inside the project.
- **Consequence:** The `-x` option is explicitly forbidden. The synthetic nature of the repository does not establish an exemption from the deletion rules. No loss of real files was established.
- **Smallest fix:** Allocate the reusable world through `cache_test_dir` in `tests/conftest.py:95-105` and recreate its disposable clone using guarded, literal-path cleanup. Remove the `git clean -ffdx` call.

**B2. E4 admission ignores an existing private C1 after-record.**

- **Location:** `calibration/v0.5.26/check_bundle.py:151-181`, `tests/test_v0526_run.py:2024-2027`, charter §5.2.
- **State and step:** The official log has reverted to its empty version, the execution clone is fresh, and a previous C1 private after-record remains in `.cache/v0526/run-record/after.json`. The after-record check is inside the C1 branch exclusively.
- **Consequence:** Both the preliminary check and the recorder can admit E4 despite evidence of an earlier execution. This permits an unauthorized repeat of the input check and disregards the fresh-destination prerequisite.
- **Smallest fix:** Move the after-record absence check into the common admission path. Parameterize the existing test for E4 and C1, including an unreadable destination.

**B3. An incomplete refusal record can establish a known non-start.**

- **Location:** `calibration/v0.5.26/compare/bundle.py:85-104`, `compare/effective.py:82-90`, `execute.py:102-118`, `tests/test_v0526_run.py:773-775,835-836`.
- **State and step:** A syntactically valid C1 refusal entry contains the lock identifiers but lacks the attempt number, approval and machine timestamp. No after-record or output folder exists. The current synthetic refusal fixture demonstrates precisely this reduced record.
- **Consequence:** The verifier returns `not_run`, assigning criterion 4 `not run`. Charter §5.2 requires a whole entry to establish that state. Missing evidence requires `unresolved`, making criterion 4 unverifiable.
- **Smallest fix:** Validate the required refusal fields and their types before accepting a non-start. Make the positive fixture match the recorder's actual output and add missing-field cases.

**B4. An identifiable recorder call can escape the attempt log.**

- **Location:** `calibration/v0.5.26/execute.py:9-11,231-237`, `tests/test_v0526_run.py:1651-1669`, charter §5.2 and §7.
- **State and step:** An operator calls `execute.py C1` from the correct clone with valid approval and lock identifiers, but supplies the named options in a different order. The log is whole and writable. Argument validation returns exit code 2 before reaching the recorder.
- **Consequence:** The call leaves no refusal entry. A corrected invocation can subsequently start C1 without encountering the previous attempt. This conflicts with the approved boundary that an attempt begins when the recorder is called.
- **Smallest fix:** For identifiable E4 and C1 calls, record invalid invocations as refusals whenever the official log can safely be written. Test the refusal and subsequent denial through the CLI. Keep unrelated usage requests separate.

## Non-blocking findings

**M1.** `docs/validation/v0.5.26/freeze/README.md:3-6,19-20` and `calibration/v0.5.26/README.md:95` need a subsequent disposition record. The statement that no blocker remains is stale following the delta review, and the proposed post-lock storage step will never occur.

**M2.** `docs/validation/v0.5.26/freeze/README.md:20` postpones storing the per-case evidence. Preserve both reviews, the before/after JUnit outcomes and hashes against their exact commits in the no-lock record. Their absence from this clone does not establish that the freeze reviewer lacked them.

**M3.** `docs/validation/v0.5.26/freeze/README.md:43` overstates the embargo test. `tests/test_v0526_run.py:2142-2156` compares public field names, after-entry length and captured output, and searches for selected markers. It does not compare identical public log lines.

**M4.** `tests/test_v0526_run.py:2176` calls `made.clone()` before checking that `run/` is absent. That helper removes untracked outputs, making this particular assertion ineffective. Inspect the existing clone directly.

**M5.** `tests/test_v0526_run.py:2504-2523` checks selected imports syntactically. Its name promises broader protection against network access and author-code execution than that inspection establishes.

**M6.** `tests/test_v0525_run.py:1504,1528-1536` and `tests/test_v0526_run.py:2239,2279-2287` should assert the recorded timeout explicitly. An unrelated early child-process failure can otherwise satisfy the expected non-start state.

**M7.** `calibration/v0.5.26/README.md:20-21,99` overstates what `evidence.json` binds. The historical audit and page-check tools are listed. The historical pack tests and removed incomplete-run machinery are not among those twelve tools.

**M8.** `calibration/v0.5.26/execute.py:192-217` copies the last stderr line into E4's public record. An operating-system exception can include an absolute local path. Sanitize that field before any future public logging.

## Seven requested checks

| # | Assessment |
|---|---|
| **1. Opening** | **Consistent.** Exactly five approved files. The stored approval is 6,342 bytes with the stated digest. The 150-line charter hash matches. The deadline, authority, caps, interruption rule and five unticked criteria agree. The previous phase record is unchanged. |
| **2. Scope and order** | **Exception B1.** The four commits form the stated parent chain. Both trailers occupy the final paragraph of every message. All protected paths and the earlier bundle are unchanged. The phase log is zero bytes, with no lock or recorded scientific execution. |
| **3. Records** | **Qualifications M1–M3 and M7.** Every cited test name or wildcard resolves in both candidate versions. The five carried blobs, 13 record hashes and 12 historical tool hashes match. The seven regression cases and 66 freeze-finding cases reconcile structurally. |
| **4. Earlier-phase test** | **No material weakening of its intended classification.** The sleeping substitute removes the scheduling race while preserving the pre-start timeout scenario, expected state, absence of a verdict and refusal of another call. M6 would strengthen its evidence. |
| **5. New tests** | **Synthetic and offline by inspection.** The fixtures construct their own repositories, preprints, manifests and locks. Real manifest access is limited to syntax and metadata checks. B1, B3, B4 and M3–M6 qualify the test coverage. |
| **6. Wording and privacy** | **Acceptable in the committed round.** No confirmed discovery, personal verdict, private personal information or local user path found in the additions. M8 concerns future generated records. |
| **7. Other verdict or rule risks** | **B2–B4.** The prospective admission, retrospective non-start classification and attempt-recording boundaries remain incomplete. The known delta blocker remains separate. |

**Verification limits.** This was a read-only, offline review. I did not run pytest, evaluate real manifest expressions, open the author's files or execute the bundle against scientific inputs. The checkout is detached at `6160b5c8`, while its local `origin/main` reference points to `85fc99cb`. Live branch state, push history, GitHub approval contents, CI results, private transcription bytes and uncommitted JUnit evidence could not be independently verified. No files were changed.