NOT APPROVABLE (14 blocking)

## Review scope and conclusion

Reviewed frozen commit `1bec8b497b264e9915a65c5420b7ca86769277cc` and the landed pack commit `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0`.

**Criteria 1 and 2 have supporting evidence.** The principal remaining problems concern execution boundaries, provenance, verification and the shared lock machinery.

The review was offline and read-only. I evaluated no real manifest expression, accessed neither the author's repository nor the PDF, and modified no files. The clone has no local `.venv`, and the sandbox prohibits writes, so I did not execute pytest. The regression cases below are proposed tests derived from the code. Existing test counts come from the stored JUnit-derived records.

Throughout this review, bundle-relative paths refer to `calibration/v0.5.25/`, and validation-relative paths refer to `docs/validation/v0.5.25/`.

## Blocking findings

### F1. A comparator that never starts can receive a verdict

**C-24, C-39. Affects the run and criterion 4.**

`compare/run_c1.py:10–12,227–238`, `execute.py:106–127,250–252,317`, `tests/test_v0525_run.py:1082–1103`.

The comparator defines its start as creation of `DIR`. The recorder instead uses successful creation of the interpreter process, except for exit code 3 with no output directory.

The existing test explicitly expects an absent comparator script to produce `started` and `INCONCLUSIVE`. The interpreter starts, but the comparator never executes. An import failure or failure creating `DIR` has the same problem.

This can authorize the seal and notification branch of charter section 9 for a run that never started.

**Smallest fix.** Establish one durable start marker at the comparator's defined boundary. Distinguish proven non-start, proven start and ambiguous state. Do not infer start from `Popen` alone.

**Regression.** Change the absent-script case to require no verdict. Add failures before and after creation of `DIR`, and an interruption where the marker cannot be established.

### F2. A torn E4 log can authorize the run

**C-15, C-24, C-29. Affects the check before (b2).**

`record.py:127–136`, `execute.py:63–81,136–137`, `check_bundle.py:68–73`, `compare/effective.py:58–69`.

Remove only the terminating newline of an otherwise complete E4 after-entry.

`record.entries()` accepts it through `splitlines()`. The E4 check and run admission can therefore pass. The next append concatenates the C1 before-entry directly onto E4's JSON object.

The comparator can execute once, but the effective verifier subsequently refuses the resulting log. The sole authorized run has been consumed with unusable order evidence.

**Smallest fix.** Use one strict log reader for admission, checking and verification. Refuse a missing terminal newline, duplicate JSON keys, malformed records and invalid execution pairs before appending or starting anything.

**Regression.** Remove the final newline from a successful synthetic E4 log. Both the second check and C1 admission must refuse it without starting or appending.

### F3. The supported run reads every scientific input twice

**C-19, C-39. Affects C1 execution.**

`execute.py:84–94,182–188,236–239`, `compare/run_c1.py:106–127,157–174`, `tests/test_v0525_run.py:357–375`.

The recorder reads all eleven blobs through `git cat-file` before writing the before-entry. The comparator then reads them again through `Source`.

The swapping-reader test instruments only `inputs.Objects.get` inside the comparator. It cannot observe the first eleven reads.

The comparator's second read is independently verified, which protects its evaluated bytes. Nevertheless, the complete supported execution violates the one-read requirement of charter section 5 and C-19. It also leaves a window in which an interrupted recorder has already read scientific inputs without an execution entry.

**Smallest fix.** Populate the C1 before-entry with the locked expected digests. Let `Source` perform the single actual read and report its verified digests. Record the distinction between expected and observed hashes.

**Regression.** Instrument both recorder Git reads and comparator object reads through `execute.py C1`. Require one blob read per scientific input across the complete execution, including `SHA256SUMS`.

### F4. The redirected repository finding remains open

**C-04, C-17, C-18. Affects E4 and C1.**

`inputs.py:51–55,74–87,161–171`, `record.py:120–124,203–215`, `execute.py:89–94`, `README.md:135`.

The disposition table closes v0.5.24 R3-B7. The current implementation still follows `.git` through `is_dir()` before establishing its locality. The recorder invokes `git -C` directly on the cached repository without checking its administrative paths.

A locally named repository with a redirected `.git` directory, linked object directory or redirected administrative file can reach another location before refusal. An alternate-store check and recomputed object hashes do not establish local-only access.

The existing test covers literal remote paths and `objects/info/alternates`. It does not cover the historical mechanism.

**Smallest fix.** Validate the fixed repository and its relevant administrative paths before any recorder or comparator Git operation. Refuse links, junctions, redirected Git directories and nonlocal object storage without following them.

**Regression.** Use synthetic local redirects and a mocked remote destination. Assert rejection before Git starts or the destination is inspected. Include the recorder's pre-read path.

### F5. Malformed checksum filenames can manufacture an author defect

**C-20. Affects the verdict.**

`compare/run_c1.py:50–69,174–183`, `tests/test_v0525_run.py:294–308`.

The checksum parser uses `parts[1].strip().lstrip("*")`.

A checksum line containing a valid digest followed by `**candidates_final.csv` becomes a checksum for `candidates_final.csv`. Multiple leading asterisks are removed without validating the checksum format. Leading or trailing filename whitespace is also discarded.

If that digest differs, the comparator can assign `NOT_REPRODUCIBLE` without an unambiguous checksum entry for the actual input.

**Smallest fix.** Parse a precisely defined checksum-line grammar, retaining the filename exactly and consuming at most the one permitted format marker. Treat malformed or ambiguous entries as a Refute-side integrity failure.

**Regression.** Supply verified synthetic checksum blobs containing repeated markers, malformed separators and significant filename whitespace. Require `INCONCLUSIVE` without attribution of a mismatch to the author. Retain a genuine mismatch control.

### F6. Boolean operands can contribute to a passing numeric observation

**C-09, C-21. Affects numeric evaluation.**

`compare/c1.py:139–145,155–166,230–243,285–289`, `c1_manifest.csv:16,26–28`.

`_number()` excludes Boolean values, but `_sum_key()` and `_sum_lt()` pass operands directly to Python's `sum`. Python treats Boolean operands numerically. The conversion functions also accept Boolean inputs.

For a synthetic aggregation containing an integer and `true`, the resulting integer can satisfy the expected predicate. The recorded result no longer reveals that an invalid numeric operand contributed to it.

The existing Boolean controls exercise direct arithmetic and final predicates, leaving these paths uncovered.

**Smallest fix.** Validate numeric aggregation operands and explicitly reject Boolean numeric conversions before Python performs coercion. Preserve the author's intended legitimate string conversions.

**Regression.** Add synthetic Boolean cases for both aggregations and the numeric conversion functions, including a case where coercion would otherwise produce exactly the expected value. Require an error and no passing observation.

This fix touches a tool cited by Part 1 evidence. Preserve the original execution records and address the resulting tool identity change explicitly during the delta review.

### F7. The effective verifier accepts contradictory integrity evidence

**C-20, C-21, C-35. Affects the effective verdict and recount.**

`compare/effective.py:108–115,151–175`, `compare/verdict.py:53–69`.

The verifier checks counter arithmetic but does not require the error information to agree with the counters.

For example, a package can contain ten inputs, nine checked, one `not_compared`, zero mismatches, and an empty error mapping. With every row passing and the packaged verdict updated consistently, the verifier rebuilds `REPRODUCED`.

With one reported mismatch, it can instead rebuild `NOT_REPRODUCIBLE`, despite the unresolved comparison.

Both contradict the first row of the frozen verdict table.

**Smallest fix.** Enforce `not_compared > 0` as an overriding Refute-side failure in the verdict function itself. Validate the consistency of counters and error tokens in the effective verifier.

**Regression.** Extend the existing digest-updated package mutations with arithmetically valid but contradictory counter/error combinations, including a simultaneous mismatch. Neither may produce a definitive outcome.

### F8. The finalized inventory is checked in only one direction

**C-22, C-23. Affects effective verification.**

`execute.py:250–256,295–303`, `compare/effective.py:118–132,200–207`.

The recorder captures the complete inventory under `run/`. The verifier projects that inventory onto the four expected filenames before comparing hashes.

Suppose an extra output exists during final measurement and disappears before verification. The after-record still proves that the finalized inventory was wrong. The verifier discards that evidence and can accept the remaining four files.

The same applies to a stale additional output outside `results/` but inside the recorded run directory.

**Smallest fix.** Require the recorded inventory's key set to equal the four expected `run/results/...` names exactly, followed by digest equality.

**Regression.** Add an extra entry to the authenticated after-record while leaving precisely four files on disk. Require `INCONCLUSIVE` and criterion 4 unmet. Keep the existing reverse-direction test.

### F9. The lock check can verify the wrong Refute source tree

**C-11, C-15, C-22. Affects the lock and check before (b2).**

`check_bundle.py:76–94`, `src/refute/core/codehash.py:75–90`, `src/refute/core/lock.py:406–422,583–605`, `tests/test_v0525_run.py:669–678,843–849`.

`verify_claim()` receives no `code_root`. Its default comes from the imported Refute package's editable installation, which can be in a different checkout from `top`.

The synthetic `World` demonstrates this separation. Its checkout has synthetic root dependency files and no matching Refute source tree, yet its lock and check are expected to pass using the installed project's code.

With a stale or different editable installation at both locking and verification, the receipt can report PASS for code that is not the reviewed tree of V and K.

**Smallest fix.** Bind the lock and verification operations to the intended checkout. Independently compare the lock's code inventory and digest with those computed using the verified checkout as `code_root`. Establish the provenance of the imported pack and core.

**Regression.** Create two synthetic source roots with different code or root dependency files. Lock using one and check a claim in the other. The receipt must refuse the mismatch.

### F10. The duplicate-key loader still compares some keys before their final YAML interpretation

**C-10. Pack v4, B1.**

`src/refute/core/claim.py:149–170`, `tests/test_claim_lock_faults.py:99–131`.

The duplicate check uses `(key_node.tag, normalized_text)` during composition, before PyYAML's safe constructor processes mapping keys.

PyYAML's special `!!value` mapping-key tag is subsequently converted to the ordinary string tag. Thus an explicitly tagged `!!value author_commit` and an ordinary `author_commit` can evade the composed-node duplicate check and resolve to the same mapping key.

A malformed first value followed by the valid original value can consequently disappear before pack validation and canonical hashing in a claim without self-attachment.

This is a static finding. I could not execute the installed PyYAML version in this sandbox.

**Smallest fix.** Compare the final string identities of explicitly authored mapping keys, or prohibit unsupported key tags in claims. Preserve the deliberately supported merge behavior.

**Regression.** Extend `test_a_key_written_twice_is_refused` with a tagged duplicate of a plan field and a target field. Require managed refusal and no PASS against an existing synthetic lock.

### F11. A failure examining the source root can still hide a readable code change

**C-10. Pack v4, B5.**

`src/refute/core/codehash.py:75–90,101–107,137–144`, `src/refute/core/lock.py:583–600`.

The partial scan works once traversal begins. However, `_list_code_files()` first calls `src.is_dir()` outside the partial-scan error handling. `project_root()` also performs preliminary filesystem checks.

With a modified `pyproject.toml` and a permission error examining `src/` itself, verification can exit the code scan before comparing the readable root file. It returns `FAIL` without the established code modification.

That contradicts the newly documented precedence rule in `docs/lock-format.md:144–147`.

**Smallest fix.** Establish the intended root independently of successful source enumeration. Record an inaccessible `src/` as an unknown subtree and continue comparing independently readable root files.

**Regression.** After locking a synthetic root, modify `pyproject.toml` and deny `stat` on `src/`. Require `TAMPERED`, the recorded root-file modification, a retained read failure, an unset aggregate hash and no code-only note.

### F12. The disk admission and uncertainty stop are incomplete

**C-25, C-26. Affects E4 and C1.**

`execute.py:173–185,211–239,266–279,301–325`, `record.py:175–196`, `README.md:79–95`.

The recorder calculates `within_bound` but launches the child even when the measured admission sum exceeds the actual 2 GB cap. The documented procedure supplies no intervening operator decision between that measurement and launch.

Also, a C1 measurement failure can leave `not_measured` populated and CPU or disk unknown, while `effective.py:199–209` still reports criterion 4 met and the documented sequence proceeds to the dossier.

The charter permits measured overruns to be recorded afterward. It separately requires admission against remaining caps and a stop on materially uncertain use.

**Smallest fix.** Refuse the scientific start when the measured admission exceeds the applicable cap. Make an unknown or interrupted resource record an explicit stop before further work, independently of the scientific verdict.

**Regression.** Inject an over-cap pre-start measurement and assert that the comparator is never launched. Inject a failed C1 CPU measurement after a successful comparator and assert that the subsequent workflow is stopped.

### F13. The dossier can certify different bytes from those verified

**C-23, C-29, C-37. Affects dossier construction and sealing.**

`dossier.py:85–106,119–134`, `compare/effective.py:118–134`, `src/refute/core/dossier.py:149–181`.

`build()` verifies the results, then `write()` reads them again. It copies the second set of bytes and derives the authoritative row statuses and values from that second reading, while retaining the first effective outcome.

A replacement between those readings can produce a sealed dossier with inconsistent authoritative results.

There is a related incomplete-run problem. If writing stops in `results.partial`, the build path copies none of those partial outputs. Its data manifest nevertheless lists every expected input digest, even when the original execution did not establish those inputs. Two unrelated incomplete reproductions can therefore compare equal through the generic dossier comparison.

**Smallest fix.** Build from the verified output snapshot. Preserve partial experimental evidence separately, distinguish expected inputs from actually verified inputs, and prevent incomplete runs from being certified as equivalent reproductions solely through identical empty result summaries.

**Regression.** Swap `c1.json` between verification and copying. Interrupt a synthetic write after two files. Compare incomplete dossiers with different observed input inventories. Require consistent sealed bytes, retention of available evidence and refusal of unsupported reproduction equivalence.

### F14. Required freeze-time test evidence for the new run bundle is missing

**C-19 through C-23, C-35 through C-37. Due at this freeze.**

`docs/plans/v0.5.25-conditions-r2.md:11–16,55–64,89–91`, `freeze/README.md:25–31,45,49–52`.

The conditions define proof T as offline synthetic testing counted from JUnit XML. The freeze index identifies the new tests and states that the chain was rehearsed, but the frozen checkout contains no corresponding JUnit-derived outcomes for `tests/test_v0525_run.py`.

The available pack suite records precede that file. They document the earlier C1 and page tests, not the newly introduced execution, verification and dossier machinery.

The Windows-only recorder cases are particularly important. Their presence in source does not establish successful execution.

**Smallest fix.** Supply the exact-commit JUnit-derived per-case results and XML hashes for the new test file, including Windows execution, skips and failures. The record may accompany the delta review without inserting a separate commit between the verified freeze commit and K.

**Deterministic check.** Match the collected cases to the test source, verify their outcomes and hashes, and establish that the relevant Windows cases actually ran. The present evidence inventory fails that check.

## Non-blocking findings

**N1. Historical CPU accounting.** `run-log.jsonl:10,14,16,18` and `record.py:192–196`. The reported 15.061 seconds is the sum of recorded job-object times. Keep the unrecoverable first-attempt gaps and separately recorded startup CPU explicit in the final accounting.

**N2. Disk wording.** `README.md:80–81`. Two simultaneous ordinary clones would exceed the declared 1 GB bound using the recorded clone measurements. Specify sequential clone retention or a separately established bound.

**N3. Embargo test strength.** `tests/test_v0525_run.py:1064–1072`. The test compares public field names and serialized after-entry length. Extend it to inspect allowed public values and search captured output for synthetic result markers.

**N4. Dossier comparison tolerance.** `src/refute/core/dossier.py:29,140–145`. Document that generic `check-dossier --against` uses numeric tolerances. It does not establish byte-for-byte equality of numerical observations.

**N5. Historical disposition precision.** `README.md:141–143`. The pack's earlier reviews had different numbers of blocking findings. Link each version's actual finding identifiers and retain the separate HM, HN and HO disposition references.

**N6. Claim roles.** The previously tracked whitespace-only role issue remains. All 23 attachments of the actual frozen claim have named roles.

## Independent evidence checks

| Check | Result |
|---|---|
| Frozen HEAD | Exact requested SHA |
| Charter and conditions SHA-256 | Both matched OPEN-V0525 |
| Pack v4 patch | Exact landed diff, eight files |
| Dependency baseline | Only the approved entry-point addition |
| Bundle attachments | 23 files, 23 declared attachments |
| E1b correspondence | 54 unique script lines, 54 manifest rows |
| E1b classifications | 8 equivalent, 46 justified translations |
| E2b inventory | All 11 paths and digests match v0.5.24 |
| E3b transcription | Requested SHA-256 matched |
| E3b row evidence | All 54 glyph excerpts and recorded locations matched |
| Maintainer reads | 54 PDF and 58 script affirmatives |
| Evidence inventory | All ten public record hashes matched |
| Pack regression evidence | 26 failures on v3, all 99 focused cases passing on v4, from stored JUnit-derived records |

### C1-33

The private transcription independently supports the recorded reading.

- Page 6, text line 27 contains the base `8 × 10`, followed by superscript minus and five.
- The following full stop is at baseline level.
- The next line starts with `3.3.` and is a separate italic heading.
- The vertical separation is 23.7 points. The median of the 48 eligible page steps is 12.5 points.

The two occurrences of “one” for C1-09 and C1-10 also occupy distinct positions within each row's passage.

The E3b layout rule was developed with the earlier reading known. That limitation is adequately disclosed. The recorded human reading independently agrees with the transcription.

These checks establish transcription and correspondence evidence only. They establish no scientific outcome.

## The 36 conditions

For conditions scheduled later, **due later** identifies their contractual deadline. An associated blocking finding means the prepared implementation requires correction before that step.

| ID | Status | Reason |
|---|---|---|
| C-01 | met | Recorded change of approach, earlier closes and fixed target. |
| C-02 | met | Opening record, charter hashes, ROADMAP link and approved changes agree. |
| C-03 | met | Phase-specific authority, exposure disclosure and historical limits recorded. |
| C-04 | not met | R3-B7 and the earlier start-state mechanism remain incorrectly closed. |
| C-05 | met | Earlier corrections have identifiable controls or documentary records. New findings require delta evidence. |
| C-06 | met | Approved second attempt, ordered execution pairs, input hashes and transcription event precede matching. |
| C-07 | met | Paired controls and independent transcription comparison support the 54 readings. |
| C-08 | met | All 54 excerpts verified, private hash matched, dated PDF read confirmed. |
| C-09 | not met | E1b correspondence is supported, but invalid Boolean aggregation remains uncovered. F6. |
| C-10 | not met | Approved diff landed exactly. Shared loader and mixed-fault handling retain gaps. F10–F11. |
| C-11 | due later | All 23 operative files attached. Actual lock and source-root binding remain outstanding. F9. |
| C-12 | met | Dependency files and pins unchanged apart from the approved entry point. |
| C-13 | met | Opening decision recorded. Synthetic tests and offline design accounted for. |
| C-14 | due later | Requires successful freeze verification and exact-commit full CI before lock. |
| C-15 | due later | Parent and two-file checks are prepared. E4 log and code-root gaps remain. F2, F9. |
| C-17 | due later | Interpreter flags prepared. Redirected Git administration remains unresolved. F4. |
| C-18 | due later | Object and PDF digest checks exist. Local-only access remains insufficiently established. F4. |
| C-19 | not met | Recorder and comparator independently read the eleven inputs. F3. |
| C-20 | not met | Malformed checksum filenames can be attributed to the author. F5, F7. |
| C-21 | not met | Numeric coercion and contradictory integrity states can produce definitive outcomes. F6–F7. |
| C-22 | not met | Recorded output inventory and running source identity are insufficiently bound. F8–F9. |
| C-23 | not met | Atomic rename exists, but recorded extras and subsequent rereads remain unsafe. F8, F13. |
| C-24 | due later | The recorder incorrectly treats interpreter startup as comparator startup. F1. |
| C-25 | due later | Six attempts recorded and cap increase documented. Execution accounting must cover the corrected boundary. |
| C-26 | due later | Measurements exist. Admission and uncertainty stops remain incomplete. F12. |
| C-28 | due later | Private after-record, nonce and neutral prints are prepared. No direct leak identified. |
| C-29 | due later | Deterministic sealing exists. Torn-log admission and partial-output preservation need correction. F2, F13. |
| C-31 | due later | Notice, separate approvals, bounce handling and reply annex remain future records. |
| C-32 | due later | Notification, gate and publication order is specified correctly. |
| C-33 | due later | Failure table exists. Its application depends on correcting start classification. F1. |
| C-34 | met | Each row has expression and predicate sources. Special readings are explicit. |
| C-35 | not met | Counter arithmetic alone permits contradictory integrity packages. F7. |
| C-36 | not met | The comparator uses one configuration snapshot, but required freeze-time execution evidence is unavailable. F14. |
| C-37 | due later | Its freeze-time prerequisite is unmet. Dossier consistency and test evidence need correction. F13–F14. |
| C-38 | due later | Bidirectional public annex comparison remains a separate close-time obligation. |
| C-39 | not met | The declared start and actual recorder classification differ. Pre-entry input reads remain. F1–F3. |

## Pack v4, B1 to B5

| Finding | Disposition | Reason |
|---|---|---|
| B1 | **Not closed** | Ordinary duplicates are refused. The tagged-key construction case remains. F10. |
| B2 | **Closed** | Invalid dates, constructor failures and canonical encoding failures are handled, retaining independent verification. |
| B3 | **Closed** | Pack validation converts the tested TESS attachment failures into managed claim errors. |
| B4 | **Closed** | Explicit directory traversal propagates enumeration failures and prevents incomplete successful locks in the reported cases. |
| B5 | **Not closed** | Partial scans preserve readable changes within traversal, but source-root examination can still bypass them. F11. |

## Lock order and disposition

The proposed Git order is correct. `check_bundle.py:37–51` checks that K has exactly one parent, the verified V, and adds only `claim.lock.json` and `LOCK_HISTORY.md`.

Storing this review in the first commit after K, with its hash recorded in the preceding approval, preserves that order.

**Do not lock the reviewed commit.** The permitted next review is the single delta verification in this conversation, with the corrected commit, complete diff, and deterministic before-and-after evidence for the blocking findings. The corrected, verified commit would become the only eligible parent of K.

No lock, E4, scientific run, notification or publication is authorized by this review.