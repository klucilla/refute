10 documentary findings, 2 code findings. One documentary finding blocks the close.

## Findings

### R1. The exposure disclosure is incomplete

**Documentary · Blocking for the close**

**Location:** `docs/reports/v0.5.25-report.md:7,93–102`, `docs/plans/v0.5.25-charter-r2.md:28–35,64`.

The report preserves the required literal disclosure and the three historical limits labels. It omits the additional fact required by section 3, that the comparison rule itself was fixed after the earlier exposure. The C1-33 disclosure concerns a different rule.

**Scenario.** A reader understands that the files had already been read but assumes the general comparison rule preceded that reading.

**Smallest fix.** Add the sentence already present in `calibration/v0.5.25/compare/verdict.py:28–31`:

> The comparison rule was itself fixed on 2026-12-12, after that reading.

Also identify C1-49's `0.17` as “printed, not compared”, as section 4.3 specifies. Neither addition states a result about the paper.

### R2. The three predicate corrections have disappeared from the report

**Documentary · Non-blocking**

**Location:** `docs/reports/v0.5.25-report.md:26–31,113–121`, `docs/validation/v0.5.25/errata.md:19–24`.

The report mentions the four corrections after E1 and says E1b required no change. It omits the intervening changes to C1-08, C1-22 and C1-29. This was already finding 4 of the HP review, recorded as corrected in `round-review-hp/README.md:13`.

**Scenario.** A reader concludes that E1b verified the manifest produced immediately after E1. The recorded predicates establish otherwise.

**Smallest fix.** State that HM changed those three predicates from `exact` to `rel:0.0` before E1b, and that the replacement reading sheet incorporated the corrected manifest.

### R3. “No recorded outcome changed” is too broad

**Documentary · Non-blocking**

**Location:** `docs/reports/v0.5.25-report.md:114–121`, `docs/validation/v0.5.25/errata.md:60–66`.

The errata explicitly records that the assessment of criteria 1 and 2 changed when the maintainer completed the previously blank reads. The scientific execution records remained unchanged.

**Scenario.** Someone reconciling the HP records with the final draft finds two different criterion assessments and an apparently contradictory assurance.

**Smallest fix.** Write “No recorded execution output changed” and identify the superseded assessment. Include the edited-read decision and the unapproved HQ core changes in the deviation summary, with links to their existing disclosures.

### R4. The errata overcounts claims and understates the compatibility change

**Documentary · Non-blocking**

**Location:** `docs/validation/v0.5.25/errata.md:103–109`, `tests/test_claim_lock_faults.py:162–166`.

There are 21 tracked YAML files under `calibration/`. Fifteen are claim specifications and six are target inventories. The test's `*claim*.yaml` pattern also includes `claim-targets.yaml`.

F10 additionally changes acceptance of tagged duplicate keys and differently spelled merge keys. Its impact extends beyond refusing non-string keys.

**Scenario.** The maintainer interprets this as evidence that 21 previously accepted claim specifications were fully validated and that only non-string keys can encounter incompatibility.

**Smallest fix.** Append a dated correction distinguishing the 21 YAML files, 15 claims and 10 locks. Describe the additional refusal cases and distinguish an unchanged hashing algorithm from the changed hash of the source tree.

### R5. The caps table is incomplete

**Documentary · Non-blocking**

**Location:** `docs/reports/v0.5.25-report.md:77–85`, `docs/validation/v0.5.25/open-v0525-body.md:29,36`.

The table omits the download ceiling, the per-execution limits and the doubt allowance. The time-box extension is specifically RERUN-V0525 item (e).

**Scenario.** A reader cannot establish from the table which individual execution limits were checked.

**Smallest fix.** Add the applicable ceilings and recorded maxima.

| Measure | Recorded maximum or use | Cap |
|---|---:|---:|
| Downloads | 0 | 0.1 GB |
| Execution wall time | 2.435 s | 600 s |
| Output folder | 1,279,563 bytes | 100 MB |
| Individual output | 1,265,282 bytes | 4 MiB |
| Recorded doubts | One in HL, one in HM | Two per block |

Preserve the existing qualifications concerning CPU and disk measurement. Cite RERUN-V0525 item (e) for the extension.

### R6. The CI assertion needs attribution

**Documentary · Non-blocking**

**Location:** `docs/reports/v0.5.25-report.md:89–92`, `docs/validation/v0.5.25/freeze-review/delta-prompt.md:45`, `delta-answer.md:130–132`.

The full CI result is reported by the submitting agent. The delta reviewer explicitly did not independently verify it. The clone contains the assertion and the run reference.

**Scenario.** A reader treats the full matrix as independently established by the stored review and JUnit files.

**Smallest fix.** Attribute the 32-of-32 result and `ci_evidence.py` exit status to the submitting agent, cite run `49195080797`, and retain the reviewer's qualification.

### R7. The evidence description gives the wrong provenance for one original digest

**Documentary · Non-blocking**

**Location:** `docs/validation/v0.5.25/freeze-review/README.md:25–33`, `evidence/README.md:3–6`.

The text attributes the original hashes collectively to the prompts and evidence README. Neither contains the reproduction XML's original digest. That reproduction occurred subsequently.

The CSV also contains abbreviated failure reasons. Forty-four are truncated to 160 characters. Every abbreviation agrees with the beginning of its corresponding JUnit message.

**Scenario.** An auditor searches the earlier evidence package for `f0d6ecca…` or assumes the CSV preserves every complete diagnostic.

**Smallest fix.** Distinguish the two original HQ digests from the HR reproduction digest and describe `reason_before` as a normalized excerpt.

### R8. The reproduction descriptions overstate what the fixtures establish

**Documentary · Non-blocking**

**Location:** `docs/validation/v0.5.25/freeze-review/reproduce_g1_g2_g3.py:45–57,60–80,83–106`, `freeze-review/README.md:70–75`, `tests/test_v0525_run.py:638–655,777–840`.

All seven cases establish their intended symptoms. Two descriptions require qualification.

- G2 supplies a constructed pre-C1 log containing an E4 pair. It does not retrieve the clone's actual historical log.
- G3 constructs the authenticated after-record using the fixture. It demonstrates successful dossier construction and `check-dossier` acceptance. It does not execute `refute seal` or the independent recount.

The shared fixture also copies the committed bundle, including the manifest, before substituting synthetic inputs. The evaluated rows are synthetic.

**Scenario.** The evidence is cited as an end-to-end reproduction through the actual recorder and archive-sealing command.

**Smallest fix.** Describe the constructed log and after-record explicitly, distinguish dossier certification from archive sealing, and state precisely that no real scientific input is evaluated.

### R9. The proposed charter change overstates the difference from today's interruption handling

**Documentary · Non-blocking**

**Location:** `docs/backlog/v0.5.25-freeze-review-findings.md:33–48`, `calibration/v0.5.25/compare/effective.py:147–156`, `dossier.py:162–176`, `execute.py:328–330,350–356`.

An explicitly interrupted run already triggers a stop. Building its dossier requires the maintainer's recorded approval. A started run with incomplete outputs can also arise without that interruption flag.

Furthermore, the public log holds the digest of the private after-record. Individual output digests reside inside that record and may be unavailable if output measurement failed.

**Scenario.** The next charter is drafted on the assumption that today's procedure automatically seals every interrupted run and that public per-file digests will always survive the proposed removal of the dossier.

**Smallest fix.** Separate interruption, incomplete output and ambiguous start. Explain that the proposal removes the partial-dossier path even after approval. State which evidence would remain private, which digest would be public and what happens when measurement fails.

The proposal appropriately remains undecided. Its qualifications concerning G1 and G2 should stay.

### R10. The inherited backlog is described too broadly as unapplied

**Documentary · Non-blocking**

**Location:** `docs/reports/v0.5.25-report.md:107–111`, `docs/backlog/v0.5.25-freeze-review-findings.md:30–31`, `calibration/v0.5.25/README.md:136–157`.

The report says “None is applied” across several linked lists. The bundle's disposition table records multiple earlier findings as resolved, addressed by the changed design or separately decided.

**Scenario.** A future attempt treats every v0.5.24 finding as an outstanding implementation defect, including launcher-specific findings rendered inapplicable.

**Smallest fix.** Refer to the remaining applicable findings and link the disposition table. Preserve the historical lists unchanged.

### R11. NFC-equivalent keys introduced through YAML merges can still lose a value during hashing

**Code · Non-blocking for this close, high priority for the next phase**

**Location:** `src/refute/core/claim.py:162–185`, `src/refute/core/canonical.py:37–43`, `tests/test_claim_lock_faults.py:151–159`.

F10 checks each authored mapping before merge expansion. Two distinct Python string keys can therefore survive construction and collapse during canonical NFC normalization.

I reproduced this with a synthetic, fully loaded `replicate` claim using the following definitions:

```yaml
definitions:
  <<: {"caf\u00e9": a}
  "cafe\u0301": b
```

Changing the inherited value from `a` to `z` changed the resolved mapping but retained the same claim hash, beginning `0193660920675d4d`.

**Scenario.** An inherited definition changes after locking, yet canonicalization discards that change because the explicitly authored, differently encoded key replaces it.

**Smallest fix.** Reject collisions between distinct surviving string keys after NFC normalization, preferably in canonicalization itself. Preserve ordinary exact-key merge overrides. Add a synthetic lock-and-verify regression.

**This defect exists both before and after F10.** F10 does not introduce it.

### R12. An absent or non-directory source root still hides independently readable code changes

**Code · Non-blocking for this close, next-phase backlog**

**Location:** `src/refute/core/codehash.py:76–84,97–108,121–131`, `src/refute/core/lock.py:583–600`, `tests/test_claim_lock_faults.py:298–333`.

F11 correctly preserves partial comparison upon `PermissionError`. However, `_is_kind()` converts `FileNotFoundError` and `NotADirectoryError` to `False`. The subsequent `CodeHashError` carries no partial scan.

**Scenario.** With an explicit code root, `src/` disappears or becomes a regular file while `pyproject.toml` changes.

I reproduced the distinction using injected filesystem errors and an existing lock:

| Examination of `src/` | Verification | Readable root changes reported |
|---|---|---|
| Permission denied | `TAMPERED` | Both |
| File absent | `FAIL` | None |
| Not a directory | `FAIL` | None |

**Smallest fix.** Preserve the source-root failure while completing the independent root-file comparison. Cover absence, wrong type and permission failure separately, including automatic root discovery.

This is a residual limitation of the earlier implementation. F11 improves the permission-error case.

## Recommendation on F10 and F11

**Safe to keep both changes on `main`, subject to the maintainer's explicit decision.**

F10 closes real ambiguities and intentionally rejects some previously accepted YAML. F11 improves failure handling without changing the hashing algorithm for a readable tree. Neither change altered the resolved hash or verification classification of any of the ten existing locked claims.

The source tree's code hash necessarily changes because the two modified source files are themselves covered by it.

| Tree | `refute-code-1` SHA-256 |
|---|---|
| Approved pack, `0f8a3c4a` | `83f0b3a7ecdd0bae7a3c4e515d2e1ae7750f40563f02c1ada955703e8ade7817` |
| F10/F11, `f47373c0`, also HEAD | `b6ecfb35ff3cc147e2aad39cdc6582028a66e96c7c6dd084b4c58595e0c06438` |

All ten historical locks already reported `TAMPERED` for code alone against the approved-pack tree. They retained that classification, the same changed-file lists and the same historical projection behavior after F10/F11.

The tests adequately establish the original F10 and F11 corrections. They do not establish comprehensive YAML collision handling or every source-root failure mode. R11 and R12 belong in the next phase's backlog. I would retain the improvements without reopening v0.5.25.

## What I checked

- **Repository.** Confirmed detached HEAD `ff9be9e5aeccb24fd9f9a8502225661a997ea247`, clean working tree and all six requested commits.
- **Approved scope.** Both the approved eight-file patch and the stored 5,221-byte post-pack diff match their Git diffs byte for byte. Only `f47373c0` touches the protected paths after the pack. `uv.lock` is unchanged.
- **Compatibility.** Compared both loaders on all 21 calibration YAML files. Compared the resolved claims and verification results of all ten locks using the checkout's pack implementations and in-memory reconstruction of the earlier code hash.
- **Portability.** Exercised the changed loader and code-scanning logic on Windows with Python 3.12.15 and 3.13.16. The tested behaviors and the 133-file code hash agreed.
- **Evidence.** All 11 stored SHA-256 values match. Reversing the declared hostname masking and newline conversion in memory reproduced all three original XML digests exactly.

| Evidence | Cases | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| Before | 277 | 181 | 96 | 0 |
| After | 731 | 731 | 0 | 0 |
| Reproduction | 7 | 7 | 0 | 0 |

All case identities and outcomes reconcile. The F1–F13 groups account for 150 cases and 93 before-failures. The other three failures are correctly excluded. F14 concerns the evidence itself.

- **Phase records.** Verified the six execution pairs, their public output digests, the 11 E2/E2b input digests, the 54-row correspondence records, 112 affirmative reads, three literal historical labels, charter and condition hashes, and the append-only addition of line 19.
- **Errata.** Confirmed the two misplaced approval trailers, the documented environment synchronization, the recorded post-pack changes and the HR correction concerning storage after a lock that never occurred. I found no additional unrecorded operational deviation established by the available Git evidence.

## What I could not check

I did not independently verify hosted CI, GitHub comment histories, original private session records, Linux runtime behavior or the historical machine's resource measurements. I did not rerun pytest or the reproduction script, which create files. The compatibility and fault probes were performed in memory.

I used no network, changed no files, opened none of the excluded material, evaluated no real manifest expression and did not reopen G1–G3.

**The draft correctly states no result about the paper.** The available records support criteria 1 and 2 as the agent's assessment, criterion 3 unmet, criteria 4 and 5 not run, and no C1 verdict. The gate remains pending.

