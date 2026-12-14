NOT APPROVABLE (3 blocking)

The fixes address the original fourteen findings. Three additional blocking scenarios remain within the delta review’s scope. Under `CLAUDE.md`, Convergent reviews, item 4, **the lock must not be made**.

## 1. Verification of F1 to F14

Paths are relative to `calibration/v0.5.25/` unless otherwise indicated.

| ID | Status | Reason and location |
|---|---|---|
| F1 | Closed | The recorder uses the comparator’s directory-creation boundary and preserves an unknown start. `execute.py:120–128,194–195,272–275,350`; `compare/run_c1.py:281–289`. |
| F2 | Closed | Admission, the E4 check and effective verification share the strict log reader. `compare/bundle.py:68–85`; `execute.py:170–175`; `check_bundle.py:71–79`; `compare/effective.py:62–67`. |
| F3 | Closed | The recorder obtains expected hashes from the snapshot. The comparator alone reads the scientific inputs. `execute.py:94–98,131–137,237–240,290–298`; `compare/run_c1.py:152–173`. |
| F4 | Closed | Locality checks precede access through Git and cover administrative redirects, links, junctions and alternates. `compare/bundle.py:88–143`; `execute.py:101–109,196`; `compare/run_c1.py:136–142,281–286`. |
| F5 | Closed | The reported malformed separators, markers and whitespace are refused. `compare/run_c1.py:48–49,94–115`. A separate pathname ambiguity remains in G1. |
| F6 | Closed | The affected sums and conversions reject Boolean operands before Python can convert them into numbers. `compare/run_c1.py:57–91`. The evidence-producing `c1.py` is unchanged. |
| F7 | Closed | Uncompared inputs independently prevent a definitive verdict. Contradictory counters and error tokens are checked. `compare/verdict.py:56–64`; `compare/effective.py:112–131,202–205`. |
| F8 | Closed | The complete recorded output inventory must equal the current inventory in both directions. `compare/effective.py:163–173`. |
| F9 | Closed | Both the clone’s code and the running installation are compared with the lock. Verification explicitly uses the clone root. `check_bundle.py:82–94,105–116`. |
| F10 | Closed | YAML `!!value` keys are compared as strings, and other unsupported key types are refused. `src/refute/core/claim.py:149–185`. |
| F11 | Closed | A denied examination of `src/` preserves the independent root-file comparisons and the resulting tampering evidence. `src/refute/core/codehash.py:76–108,121–162`. |
| F12 | Closed | Admission refuses unmeasurable or excessive disk use. Unknown consumption and interruptions trigger the stop and require recorded approval before dossier construction. `execute.py:197–208`; `compare/effective.py:147–156,239–242,279–280`; `dossier.py:171–176`. |
| F13 | Closed | The reported double reading, omitted partial directory, misleading expected-input inventory and equality of incomplete reproductions are corrected. `dossier.py:78–149,162–199`. G3 concerns an additional integrity gap. |
| F14 | Closed | Both XML hashes and all case-level outcomes reconcile with the supplied evidence. External `evidence/README.md:3–30` and `evidence/cases.csv:2–732`. |

## 2. New blocking findings

### G1. Equivalent checksum paths can conceal a mismatch or produce a false author defect

**Conditions:** C-20, C-21.

**Location:** `compare/run_c1.py:94–129,219–229`; `compare/verdict.py:7–19`.

**Affected step:** The C1 run and its effective verdict.

`author_sums` detects duplicate filenames using literal string equality. Its new grammar accepts both of these synthetic entries, where `H1` and `H2` represent different valid hexadecimal digests.

```text
H1  candidates_final.csv
H2  ./candidates_final.csv
```

Both paths identify the same repository file. The parser records two distinct keys and reports no repetition.

If `H1` is wrong and `H2` is correct, `integrity_of` counts a mismatch against the first entry. With otherwise valid provenance, the result is `NOT_REPRODUCIBLE`, despite contradictory checksum evidence.

The reverse problem also occurs. A sole entry using `./candidates_final.csv` is classified as unlisted, even when its digest disagrees with the file.

A leading `./` is a conventional spelling in checksum lists, so this is a plausible input form. The actual list remains unknown.

**Smallest fix:** Normalize unambiguous repository-relative path components before matching and duplicate detection, or conservatively reject noncanonical paths as malformed. Never silently classify an equivalent path as another file.

**Regression test:** Extend the synthetic checksum fixtures with conflicting plain and `./` entries, both digest orders, and a sole `./` entry. The conflicting pair must give `INCONCLUSIVE` without attributing a mismatch to the author.

### G2. A stale log can turn an actual run into a known non-start

**Conditions:** C-24, C-26, C-29, C-39.

**Location:** `compare/effective.py:62–89,222–242,272–280`; `execute.py:350–357`; `README.md:85–104`.

**Affected step:** Effective verification after C1.

The procedure uses a clean clone of K. That clone contains the historical run log, while the recorder appends C1’s entries to the working checkout’s log.

Consider a completed C1 execution with its genuine private `after.json` and results. The operator supplies the clone’s historical log instead of the current working checkout’s log.

The log parses successfully. Since it contains no C1 entries, `state_of_run` returns `not_run` at lines 70–71, without examining the supplied after-record.

The effective verifier consequently reports a known non-start, no verdict, no stop and exit code 0. The correct status is unresolved until the conflicting evidence is reconciled. The charter assigns different subsequent actions to those states.

**Smallest fix:** When no C1 log entry exists, check for a supplied private after-record or existing execution outputs before declaring `not_run`. Conflicting evidence must produce `unresolved` and exit code 4.

**Regression test:** Extend `tests/test_v0525_run.py:661–688` with a valid pre-C1 log and `GOOD` after-record, then exercise the effective CLI with genuine synthetic outputs. Require `unresolved`, no verdict and exit code 4. Retain the existing genuinely absent-run control.

### G3. Partial outputs can disappear or change before sealing without detection

**Conditions:** C-29, C-37, charter sections 6 and 9.

**Location:** `dossier.py:103–149,162–176`; `compare/effective.py:134–144,163–173,243–253`; `tests/test_v0525_run.py:1266–1302`.

**Affected step:** Dossier construction, sealing and recount after an incomplete run.

The new interrupted-write test establishes a useful starting state. The recorder has authenticated two files under `run/results.partial/` in `after.json`.

Suppose one of those files is subsequently lost or changed before `dossier.py build`.

The current implementation:

1. Reads whatever remains in `results.partial/`.
2. Sends only the finalized results to `effective.effective`.
3. Returns the incomplete-output problem before comparing recorded digests.
4. Copies the surviving partial files and creates a fresh dossier manifest.

The recount can reproduce the same `INCONCLUSIVE` record because it likewise ignores the partial inventory. The dossier can therefore pass its internal integrity check while omitting or substituting an output whose original digest is available in the authenticated after-record.

A substituted `provenance.json` can also supply the dossier’s purported verified input list through `verified_inputs`.

This breaches the requirement to preserve and seal the experimental outputs. The inconclusive verdict itself does not cure the missing evidence.

**Smallest fix:** Before writing the dossier, compare the complete captured inventory of finalized and partial files with the authenticated `outputs_sha256` map, using their original relative names. Refuse certification when recorded bytes are missing, substituted or unexplained. Populate verified inputs only from authenticated provenance.

**Regression test:** Extend the interrupted-write fixture by deleting one recorded partial file, changing another, and substituting partial provenance in separate cases. Each must prevent successful dossier certification. The intact interrupted-run fixture must continue to pass.

## 3. Non-blocking findings

- **N1.** `compare/bundle.py:79`. A JSON array or object supplied as `kind` raises `TypeError` during set membership. Validate that it is a string first, so malformed logs receive the documented managed refusal.
- **N2.** `README.md:155–158`. The disposition table still omits explicit references to the second pack round’s B1 and B2. Their actual dispositions are available in `docs/validation/v0.5.25/round-review-hp-2/README.md:12–13`.
- **N3.** The unknown real `SHA256SUMS` format and the two post-pack core corrections are appropriately disclosed. Preserve both disclosures in the permanent phase record.

## 4. Evidence verification and limits

**Verified commit:** `f47373c06b466c8fe839b2e9f5f25860096da830`

**Sole parent:** `1bec8b497b264e9915a65c5420b7ca86769277cc`

The 15-file diff contains 1,134 additions and 153 deletions. `git diff --check` reported no problems.

| Evidence | Verified result |
|---|---:|
| Before JUnit | 277 cases, 181 passed, 96 failed |
| After JUnit | 731 cases, 731 passed |
| Skipped cases | 0 |
| Before failures assigned to F1–F13 | 93 |
| Explicitly excluded before failures | 3 |
| CSV/XML outcome discrepancies | 0 |
| Recorded failure-reason discrepancies | 0 |
| JUnit SHA-256 discrepancies | 0 |
| Committed evidence-record hash discrepancies | 0 of 10 |

I independently checked the supplied XML files, their hashes, case identities, outcomes and recorded failure reasons. The Python launcher reported no installed interpreter in this sandbox, so I did not rerun pytest. The new findings are based on code inspection and read-only synthetic checks of the relevant data shapes and matching rules.

I did not independently verify the hosted CI matrix or `ci_evidence.py` exit status. I did not reopen the author’s repository, the preprint or the private transcription, evaluate any real manifest expression, execute E4 or C1, or modify any file.

**Final disposition:** The single verification round is exhausted. G1–G3 prevent the lock under Convergent reviews, item 4. Charter section 9 therefore leaves criterion 3 unmet, criteria 4 and 5 not run, and C1 without a verdict.