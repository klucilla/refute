NOT APPROVABLE, 2 blocking findings

## Checklist

References below use `B/` for `calibration/v0.5.29/`, `D/` for `docs/validation/v0.5.29/`, and `Charter` for `docs/plans/v0.5.29-charter-final.md`.

| Item | Answer | Evidence |
|---|---|---|
| (i) Pre-registration order | **Yes** | `ROADMAP.md:94–106`, `D/open-v0529-body.md:35–40`. Git establishes the order `93ac53cf → 690d828d → 41621ad7 → 216c86cb`, with the reviewed commit at `origin/main`. |
| (ii) Lock coverage | **Not applicable at this step** | Charter:34, 99, 104. The lock follows the freeze review. All 16 current bundle files are listed in `B/claim.yaml:79–111`. The attachment comparison is in `B/compare/bundle.py:265–288`. |
| (iii) Protected data | **Yes** | Charter:24–25, 53. `D/build-record/README.md:29–34` and `D/build-record/evidence-receipt.json:9–17` record the permitted evidence check. No premature scientific access identified. |
| (iv) Coverage and PASS evidence | **Yes** | `B/compare/run_c1.py:169–190,201–222`, `B/compare/package.py:60–99,128–137`, `B/compare/verdict.py:102–128`, `B/dossier.py:88–102`. Zero examined evidence is `INCONCLUSIVE`. |
| (v) Verdict table | **Yes** | Charter:45, 86–96. `B/compare/verdict.py:98–128` is unchanged from V. B6 correctly distinguishes a verified checksum mismatch from zero examined evidence. Complete-package admission is enforced by `B/logger.py:266–308` and `B/dossier.py:167–189`. |
| (vi) Exit criteria and evidence | **Yes** | Charter:73–96 and `ROADMAP.md:125–133` identify the evidence for all five criteria and establish the failure dispositions. Their eventual satisfaction is outside this build review. |
| (vii) Required approvals | **Yes** | `D/open-v0529-body.md:3–33`, `ROADMAP.md:94–124`. The opening, exception, authority, named reruns and limits are recorded. Subsequent approvals are scheduled separately at Charter:98–104. |
| (viii) Offline commands | **Yes**, on static inspection | `B/README.md:72–90`, `B/compare/bundle.py:50–58`, `tests/test_v0529_run.py:1253–1317,2020–2040`. The commands use local dependencies and staged inputs. Actual locked execution is not applicable at this step, Charter:51–57, 104. The JUnit evidence defect is addressed below. |

## Findings

### A1 · (a) Established · The mandatory disclosure is not literal

**Rule.** Charter:26, 38 and `docs/plans/v0.5.29-eligibility/determination-final.md:16,24–29`. The adopted determination requires the literal disclosure in every verdict and report. `ROADMAP.md:110–116` additionally requires X-01.

**Record.** All seven historical `LIMITS` labels match the charter and ROADMAP literally. However, the mandatory disclosure differs.

| Required | Implemented |
|---|---|
| `The comparison rule was fixed` | `The comparison rule was itself fixed` |
| `after that reading; v0.5.28 (X1)` | `after that reading.` followed by a separate declared-limit entry |
| Explicit X-01 disclosure | C1-45's disagreement and the backlog path, without X-01's identifier or unresolved status |

The differences appear in `B/compare/verdict.py:24–31,82–97` and `B/claim.yaml:22–25,63–67`.

The consequence is deterministic. `c1_verdict` incorporates `LABELS` at `B/compare/verdict.py:120–128`. The comparator writes that record at `B/compare/run_c1.py:257–262`. The authoritative dossier incorporates the same labels at `B/dossier.py:88–102,127–132`, as does the recount at lines 366–370. No path supplies the required literal text.

The existing test at `tests/test_v0529_run.py:204–217` checks selected fragments and internal consistency. It misses this discrepancy.

**Fix.** Carry the complete literal disclosure and explicit X-01 status within the permitted label changes, regenerate the claim and assert the exact required text in the generated verdict. If this requires exceeding Charter section 5's enumerated changes, apply the determination's withdrawal conditions before proceeding.

### A2 · (a) Established · Required JUnit evidence is invalid XML

**Rule.** `CLAUDE.md:161–167,190–191,349–351`, Charter:40, 60. The blocking fixes require before-and-after evidence with JUnit XML.

**Record.** All four stored JUnit documents fail XML parsing.

| File | Location | Defect |
|---|---:|---|
| `D/build-record/junit-b-tests-at-V.xml` | 1:210 | Invalid attribute character |
| `D/build-record/junit-test_v0529_run-build.xml` | 1:214 | Invalid attribute character |
| `docs/plans/v0.5.29-findings-under-amendment-1/junit-f1-on-v.xml` | 1:210 | Invalid attribute character |
| `docs/plans/v0.5.29-findings-under-amendment-1/junit-f3-on-v.xml` | 1:210 | Invalid attribute character |

The redaction inserted `hostname="<host>"`. An unescaped `<` is illegal inside an XML attribute. The combined V record also contains unescaped redaction markers within failure text.

The stored build-record hashes agree with `D/build-record/README.md:24–34`. After escaping the redaction markers **in memory only**, I recovered the following evidence.

| Case | V | Build |
|---|---|---|
| F1, junction at `compare/` | Failed as expected | Passed |
| F1, junction at bundle root | Failed as expected | Passed |
| F3, integer-valued float inside an exact list | Failed as expected | Passed |
| Entire build test file | Not applicable | 356 passed, zero failures, errors or skips |

The V failures are identifiable at `D/build-record/junit-b-tests-at-V.xml:23,48,62`. The corresponding build tests are at `tests/test_v0529_run.py:2308–2348`.

The corrections themselves are supported by the recovered records. The required XML artifacts are invalid as committed, which qualifies under (a).

**Fix.** Store separately dated, correctly escaped XML copies with their hashes and a correction record, preserving the originals under `CLAUDE.md:138–142`. Validate parsing, per-case identities, counts and failure reasons without rerunning the tests.

### N1 · Non-blocking under item 6 · A3 tests only part of the printed command

`B/dossier.py:72–76` correctly names `calibration/v0.5.29/dossier.py`. A3 is fixed.

However, `tests/test_v0529_run.py:1311–1316` extracts the script path from the generated README while independently constructing the remaining arguments. The test would miss a subsequent error in a printed option or argument.

**Fix.** Parse the complete generated command, substitute only its placeholders and execute that argument list against the synthetic fixture.

### N2 · Non-blocking under item 6 · Byte-comparison test normalizes line endings

Charter:34 requires byte-for-byte preservation. `tests/test_v0529_run.py:2051–2054` compares the verdict docstring and table using `read_text`, which normalizes line endings.

The direct Git comparison confirms that both regions are identical at this commit. The separate LF test at lines 2014–2017 also reduces the risk.

**Fix.** Compare the protected verdict regions using `read_bytes()` and byte delimiters.

### N3 · Non-blocking under item 6 · Build-size erratum

`D/build-record/README.md:38–40` reports 2,364 test-file lines. The committed file has 2,365 lines, consistent with V's 2,291 lines and the verified `+100/−26` diff.

**Fix.** Record the corrected count in the phase errata.

## Scope verification

The direct Git comparison against `6d48396f` established the following.

- **Protected files:** all six required files are byte-identical, as is `evidence.json`. The original v0.5.27 tree remains unchanged.
- **F1:** the one-line change at `B/check_bundle.py:313` restores inspection of the invoked clone. The existing inventory rejects the junction at lines 178–201.
- **F3:** `B/compare/package.py:66–74` admits the comparator's `not_recordable` error representation while preserving its error status.
- **Computation and verdict token:** neither correction changes either. The verdict docstring and everything from `COUNTERS =` onward remain V's.
- **Eligibility scope:** no additional computational change or change outside section 5's permitted categories was identified. The disclosure defect in A1 remains independently applicable.

**Review boundary.** One read-only pass. No files written, tests executed, author files opened, scientific data evaluated or private X1 outputs accessed. The test counts above were recovered from the supplied records only.

The freeze remains stopped pending resolution of A1 and A2.