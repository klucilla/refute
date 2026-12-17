VERDICT: **NOT APPROVABLE**

I found nine blocking findings. The recorder, automatic admission and interrupted-run reconstruction have been removed. The comparison algorithm and its precedence are unchanged. The remaining problems concern execution evidence, verification, safeguards and resource accounting.

Paths below are relative to `calibration/v0.5.27/`, except where indicated.

## BLOCKING:

**B1. `check_bundle.py:230,268–279`, `compare/bundle.py:231–238,281`, `src/refute/core/lock.py:564–570` — D1 remains reachable through the full lock check.**

`raw_bundle()` correctly refuses redirected entries without reading their targets. However, `code_check()` reads the on-disk lock before that inventory, and `check_lock()` subsequently calls `bundle.load()` and generic claim verification regardless of the inventory result.

Replace an expected attachment such as `pins.json` with a symlink to a synthetic sentinel. The raw inventory rejects it, but generic verification follows it when hashing attachments. A redirected `claim.lock.json` is read even earlier. An unexpected ordinary file is also opened by `bundle.load()` after its presence has established the difference.

The eventual refusal cannot undo a prohibited pre-E4 read. The existing test at `tests/test_v0527_run.py:1709–1733` exercises only `raw_bundle()` and instruments only `bytes_of()`.

**Smallest fix:** Establish the safe inventory before reading on-disk bundle content. Skip subsequent bundle readers when that inventory is unsafe. Obtain the code inventory from the committed lock bytes. Preserve the independent root-file receipt. Test the complete lock-check entry point with instrumented synthetic sentinels behind both expected and unexpected links.

**B2. `tests/test_v0527_run.py:640–644,694–710,1533–1538,1776–1784` — The new tests still perform prohibited deletions.**

The corrected `World` fixture uses project-contained allocation. Other tests bypass that protection.

- The output-deletion cases call `unlink()` on copies beneath pytest's `tmp_path`.
- The reconstructed-annex test deletes `tmp_path/annex/ANNEX.json`.
- The source-tree fault fixtures call `shutil.rmtree()` directly, without the project's deletion guard.

CI invokes pytest without a project-contained temporary root (`.github/workflows/ci.yml:240–247`). The first two cases therefore recreate the exposure established by the charter review's B1. The third bypasses the required guard even inside the project.

**Smallest fix:** Allocate deletion-bearing fixtures with `cache_test_dir()` and use `remove_inside()` consistently. Where a test needs a missing file, construct the copy without that file. Extend the deletion regression beyond the two literal Git command strings.

**B3. `dossier.py:144–171,227–254,270–295`, `tests/test_v0527_run.py:1194–1211,1480–1488` — The recount can pass without evidence of E4 or the required execution order.**

`log_problem()` selects the last two entries of the requested execution. It checks the kinds, K, D and `complete`. The recount passes `None` for the private-record commitment and never examines E4.

The `annexed` fixture itself constructs a C1 core and V1 annex without executing E4. `through()` also supplies K as the supposed seal commit. The recount accepts this history as its valid baseline.

Consequently, a sealed history with no E4, an E4 under another lock, or missing essential completion evidence can receive `pass: true` and a verdict. Section 5.2 expressly assigns order verification to the recount as well as the operator and gate.

**Smallest fix:** At recount only, check the required execution evidence against the approved identities, E4 output and pushed commitments. Refuse missing or contradictory evidence without classifying interrupted executions or restoring admission. Make the successful synthetic baseline contain the actual required sequence.

**B4. `dossier.py:203–210,255–299` — The recount does not authenticate the complete equality receipt.**

The annex writer records a mapping from all four names to their SHA-256 digests. The recount checks only `equal` and `core_sha256` in that receipt.

A receipt with an empty `files` mapping, a substituted digest or a missing `files` field can be included in a correctly manifested annex. Given that annex's actual commitment, the recount accepts it if the output bytes agree.

The byte comparison itself is correct. What fails is section 5.6's separate requirement to reconcile the equality receipt with both packages.

**Smallest fix:** Generate the expected receipt from the already verified bytes and compare the entire receipt. Add digest-updated annex mutations, including a contradictory V1 `equal` entry.

**B5. `compare/package.py:43–60,73–86,96–105,164–171` — Contradictory row and input-error evidence can constitute a complete package.**

Two concrete examples survive the current checks when the dependent hashes and packaged verdict are updated.

- A completed row with `status: fail`, `value: null` and `value_type: int` is accepted. The comparator records integers directly. This representation cannot establish a failed numeric comparison. With the remaining rows passing, it can produce `NOT_REPRODUCED`.
- A package can report `tree_not_verified` while retaining verified input digests and completed observations from that tree. The verifier checks only whether *some* input is missing. The real comparator's `tree_not_verified` path supplies no verified repository bytes.

Likewise, a completed row may retain an `error_class`, and an arbitrary nonempty error token satisfies the error-row check.

These are failures of the reconciliation required by sections 5.3 and 5.6 and C-35. Repeating identical contradictory records does not repair the evidence.

**Smallest fix:** Restrict row representations to those the comparator can emit. Reject impossible combinations of error tokens, verified inputs and comparison counters. Extend the existing digest-updated package mutations.

**B6. `compare/verdict.py:84–94`, `tests/test_v0527_run.py:159–189` — Zero completed rows can yield `NOT_REPRODUCIBLE`.**

Supply all 54 expected IDs with `status: error`, valid checksum coverage, one genuine checksum mismatch and no comparator error.

`completed` is zero, but the mismatch branch precedes the coverage branch. The result is `NOT_REPRODUCIBLE`.

The existing zero-coverage fixture has no mismatch. The mixed fixture has only one error row.

This conflicts with the charter's explicit zero-coverage rule and `CLAUDE.md:144–146,286–288`. The approved precedence for **partial** coverage need not change.

**Smallest fix:** Handle zero completed observations explicitly before the mismatch branch, preserving the other precedence cases. Add the mixed zero-coverage regression. Because the charter also requires the historical algorithm unchanged, record this conflict for the maintainer before changing that algorithm.

**B7. `logger.py:101–124,184–209,216–223`, `dossier.py:291–294` — The effective environment cannot be established as equal across C1 and V1.**

The logger records interpreter identities, flags, affinity, priority and environment variable **names**. It passes inherited values such as `PATH` to the child. The Git executable used by the comparator is selected through that environment.

Two executions can use different Git installations or different effective search paths while producing identical recorded environments and identical scientific outputs. The recount does not even compare `environment_names`.

The recorded command also hardcodes `.venv/Scripts/python.exe`, while the actual command uses `sys.executable`.

Section 7 and OPEN-V0527 item 5 require the same interpreter and environment. These records cannot establish that requirement.

**Smallest fix:** Record the actual interpreter command and a privacy-preserving identity of the effective child environment, accounting explicitly for the separate temporary directories. Bind the Git executable used. Compare those identities during recount. Test a changed executable search path with unchanged variable names.

**B8. `logger.py:278–295`, `compare/verdict.py:70–76` — The private result omits the mandatory disclosures and historical labels, and V1 receives a separate outcome.**

The normal C1 after-record contains a scientific `outcome` and coverage without the five historical labels, disclosure, comparison-rule qualification or declared limits. The incomplete C1 record also receives an unlabeled `INCONCLUSIVE`.

The same branch assigns a scientific `outcome` to V1, including when V1 differs from C1. Section 7 specifies that V1 yields no result of its own.

This recreates the substance of historical F8 in a newly introduced result-bearing record.

**Smallest fix:** Include `verdict.LABELS` wherever the private C1 outcome is recorded. Remove the separate V1 outcome and retain its completion, equality, inventory and provenance evidence. Test complete and incomplete C1 and unequal V1.

**B9. `README.md:80–90`, `logger.py:158,170–172,208–248`, `dossier.py:209–216` — The written resource bounds do not establish the approved caps.**

The CPU arithmetic is correct for three complete intervals of 120 seconds on 24 CPUs. The implementation does not establish those intervals.

- Logger initialization precedes `began`. Prerequisite subprocesses have no timeout. The five-second reserve does not bound process termination, inventory, hashing or durable writes. `whole_seconds` is calculated before the final append.
- A sufficiently long prerequisite check can exhaust the allowance before the child is launched. The code still calls `subprocess.run()` with a zero timeout.
- The disk calculation omits the retained E4 temporary directory and copied output, the separate `annex-v1` staging copy and explicit temporary-space allowances. The stated 563 MB clone size is an estimate.

The last point does not establish an actual 2 GB overrun. It establishes that the published 1,580 MB calculation is incomplete. A readable log alone also cannot establish the remaining allowance after an unbounded or uncertain interval.

**Smallest fix:** Supply a conservative written bound covering startup through cleanup and all simultaneously retained disk allocations. Record the remaining-cap check before each start, and stop when the allowance is unknown or exhausted. Preserve the charter's decision against process-tree measurement and automatic admission.

## NON-BLOCKING:

**N1. `README.md:108–135`, `tests/test_v0527_run.py:513–532,1122–1147,1227–1289,1575–1603,1956–1974` — Several C-04 test references overstate their coverage.**

| Historical finding | Gap in the new regression evidence |
|---|---|
| v0.5.25 F3 | The swapping reader covers `compare()` alone. The earlier whole-execution counting test is absent. |
| v0.5.25 F4 | Comparator locality is tested. The logger's E4 repository and PDF checks lack equivalent fault cases. |
| v0.5.26 F4 | The expression-syntax test does not remove a completed row's dependency alongside an unrelated error. |
| v0.5.26 F5 | The end-to-end test never changes checkout environment files before build or after sealing. |
| v0.5.26 F6 | The source-tree tests do not simulate a damaged running installation or failed root discovery. |
| v0.5.26 F7 | The cited CRLF test checks bundle refusal without asserting the lock receipt's `TAMPERED` classification. |
| v0.5.26 F8 | The successful receipt checks limits, but does not assert every disclosure field or the suppression of all result fields on failure. |
| v0.5.26 B2 | The cited after-record prerequisite case covers C1 only. |
| Removed mechanisms | The AST test rejects historical identifiers and options. Equivalent history-dependent logic under new names could pass it. |

The existing historical evidence remains useful. Port the relevant behavioral controls from `tests/test_v0526_freeze_findings.py:146–309` and `tests/test_v0526_run.py:2398–2443`.

**N2. `tests/test_v0527_run.py:1387–1405,1460–1477` — Completion and equality need stronger boundary tests.**

The incomplete cases do not cover four valid finalized outputs followed by timeout or unsuccessful exit. The V1 mismatch changes substantial output content. Add a one-byte whitespace difference with valid JSON, a complete `INCONCLUSIVE` C1 through seal and recount, and an interrupted V1 with otherwise matching outputs.

**N3. `logger.py:225–230,278–294` — The private record can lose available evidence.**

The logger truncates stderr to its last 16,000 characters. Coverage is discarded whenever package validation returns no rebuilt verdict, even when readable coverage exists in the outputs. Distinguish unavailable evidence from intentionally truncated evidence.

**N4. `README.md:76–78`, `dossier.py:68–74` — The third-party comparison description omits the absolute tolerance.**

`src/refute/core/dossier.py:139–145` also allows `abs_tol=1e-12`. The V1 raw-byte comparison remains unaffected.

**N5. `README.md:26–27`, `compare/run_c1.py:117–120` — The checksum blank-line convention remains implicit.**

Empty lines are ignored. State this explicitly and add the missing control from v0.5.26's non-blocking backlog.

**N6. `README.md:52–74` — The execution instructions mix checkout roots.**

The core is built from the C1 clone, but the relative `refute seal .cache/v0527/dossier` command resolves correctly from the working checkout. Name that directory change explicitly. Also specify that the recount receipt stays private under the phase cache.

**N7. `README.md:103,119,140` — The disposition and evidence statements are premature.**

The table declares no blocking findings outstanding and refers to future per-case JUnit evidence. Retain the historical dispositions, identify the current findings separately and mark freeze evidence as pending until available.

## N1-N12 OF THE CHARTER REVIEW:

| ID | Assessment | Evidence |
|---|---|---|
| N1 | **Resolved** | `docs/validation/v0.5.27/open-v0527-body.md:7–20` explicitly approves E4, interruption treatment, C-13 and the advisers. Documentary evidence applies. |
| N2 | **Resolved** | Charter §12(d) and `open-v0527-body.md:44` separate publication approval from wording approval. |
| N3 | **Resolved** | `README.md:62–74` names the deterministic archive, individual and combined commitments, and immediate pushes. `src/refute/core/seal.py:112–127,237–246,282–320` supplies the mechanisms. |
| N4 | **Not resolved** | `README.md:81–85`, `logger.py:170–248`. See B9. The constants test at `tests/test_v0527_run.py:2013–2020` cannot establish the bound. |
| N5 | **Not resolved** | `README.md:86–90`, `dossier.py:209–216`. See B9. The peak calculation lacks retained temporary and staging allocations. |
| N6 | **Not resolved** | `claim.yaml:22–53` and tests `196–208,1942–1949` cover the claim and F10/F11. B8 remains. The historical wrong-conversation qualification is also absent from the build's account. |
| N7 | **Resolved** | `evidence.json:2–143`, `README.md:20–22`, `check_bundle.py:98–148`, tests `1619–1671,1923–1939`. The private transcription still requires its authorized hash check. |
| N8 | **Resolved** | `README.md:76–78`, `dossier.py:323–337`, tests `1227–1289`. The synthetic path includes full dossier reproduction and `check-dossier --against`. |
| N9 | **Resolved** | `README.md:98–99` incorporates `docs/right-of-reply.md:63–70`. The actual draft and report remain later documentary obligations. |
| N10 | **Resolved** | `README.md:52–58` distinguishes the first frozen commit from verified V. Charter §§8–9 bind CI, lock and review limits. The actual freeze prompt remains to be verified. |
| N11 | **Not resolved** | `logger.py:61–62,236–249` has the neutral allowlist. Tests `1292–1309` compare opposite successful outcomes, but do not exercise result-bearing error paths, path selection or an independently fixed allowlist. |
| N12 | **Resolved** | `README.md:98–99`, charter §11 and `open-v0527-body.md:34–36` preserve the limits-only gate, pause rule and prerequisites for subsequent approval. |

## Review boundaries

- Confirmed HEAD `c29513ad`.
- The five carried files match v0.5.25 and v0.5.26. `evidence.json` matches v0.5.26, and `expected_inputs.json` matches the recorded E2b output.
- The protected source, dependency and workflow paths have no committed differences against `55caa92e`. The comparison algorithm remains unchanged.
- I did not independently recompute the historical SHA-256 inventory, inspect the private transcription, execute tests or establish runtime behavior. Those are separate evidence requirements.

This was one read-only pass. No files were changed, no bundle program was executed, no manifest expression was evaluated and no author data was sought or opened.