APPROVABLE, 0 blocking findings

## Checklist

Reviewed commit `ad9e3e7fd5f84c9215f81b457a437f6c11df6de4` (V2).

References use `B/` for `calibration/v0.5.29/`, `D/` for `docs/validation/v0.5.29/`, and `Charter` for `docs/plans/v0.5.29-charter-final.md`.

| Item | Answer | Evidence |
|---|---|---|
| (i) Pre-registration order | **Yes** | `ROADMAP.md:94-113`, `D/open-v0529-body.md:35-40`, `D/amend-v0529-1-body.md:9-16`. Git establishes the ordered commits for the charter, opening, build, review, amendment, blind review, correction and V2. V2 equals `origin/main`. |
| (ii) Lock coverage | **Not applicable at this step** | Charter:34,99,104. The lock follows this review. All 16 bundle files appear in `B/claim.yaml:82-114`. The attachment and raw-byte checks are in `B/compare/bundle.py:253-288` and `B/check_bundle.py:178-201`. |
| (iii) Protected data | **Yes** | Charter:24-25,33,53 and `D/build-record/README.md:29-34`. The permitted evidence check is recorded. No premature access to protected data or private X1 outputs was identified. |
| (iv) Coverage and PASS evidence | **Yes** | `B/compare/run_c1.py:135-147,169-190,201-222`, `B/compare/package.py:60-99,128-137,179-206`, `B/compare/verdict.py:106-132`, `B/dossier.py:88-102`. Zero examined evidence yields `INCONCLUSIVE`. |
| (v) Verdict table | **Yes** | Charter:7-8,45,86-96. `B/compare/verdict.py:102-132` preserves V's table and precedence. Complete-package admission is enforced by `B/logger.py:266-311` and `B/dossier.py:167-189,210-222`. |
| (vi) Exit criteria and evidence | **Yes** | Charter:73-96 and `ROADMAP.md:132-140` identify the evidence for all five criteria and specify the failure dispositions. Their eventual satisfaction remains unassessed. |
| (vii) Required approvals | **Yes** | `D/open-v0529-body.md:3-33`, `D/amend-v0529-1-body.md:3-16`, `ROADMAP.md:94-131`. Both approvals, the eligibility exception and the amendment's blind review are recorded. Subsequent approvals are scheduled separately at Charter:98-104. |
| (viii) Offline commands | **Yes**, on static inspection and stored synthetic evidence | `B/README.md:73-91`, `B/inputs.py:37-44`, `B/compare/bundle.py:50-58,127-164`, `tests/test_v0529_run.py:1279-1346,2086-2094`. The procedures use local dependencies and staged inputs. Actual locked execution is not applicable at this step, Charter:51-57,104. |

## Findings

### N1 · Non-blocking under item 6 · SHA-256 boundary erratum

`D/a1-fix/README.md:10-11` describes the recorded digest as covering everything from `COUNTERS =` to the end.

The recorded digest includes the preceding LF byte. Independent extraction produced the following identical results at V and V2.

| Region | SHA-256 |
|---|---|
| Verdict docstring | `4dac777d2b599c48a0d985d93046bfd5c956628a2644a00a5b3c277cbfb524c9` |
| Starting at `COUNTERS =` | `8faef3d68d953f176873378d3ad490c0b1be716c2e772a66a9241e27f959e0e3` |
| Starting at the preceding LF | `c553c855a068096191f43d18c91573f01ed41969b2ace0d02dc8f2b5f7b79684` |

The protected bytes are identical. Charter:34 is satisfied, and the discrepancy affects only the description of the extraction boundary.

**Fix.** Record a dated erratum specifying that the stored digest includes the preceding LF, or supply the digest beginning exactly at `COUNTERS =`.

### N2 · Non-blocking under item 6 · Ambiguous seal identifier

`B/dossier.py:6,21-26` uses `S` for both the core digest and the pushed seal commit. `B/README.md:83-88` distinguishes the core SHA-256 `X` from the seal commit `S`.

The implementation distinguishes them correctly at `B/dossier.py:241-249,269-278,338-341`. Following the wrong notation would cause verification to stop.

**Fix.** Record the distinction in the operator's instructions, using `X` for `--core` and `S` for `--seal-commit`.

## Verification of the charter additions

| Requirement | Result |
|---|---|
| Section 5, permitted changes only | **Satisfied.** Nine bundle files differ from V, all within the permitted categories. The original v0.5.27 tree is unchanged. |
| Protected bytes | **Satisfied.** All six required files, `evidence.json`, the verdict docstring and the complete verdict table are byte-identical to V. |
| A1 | **Fixed.** `B/compare/verdict.py:88-101`, `B/claim.yaml:63-70`, `B/dossier.py:116-134,366-370`. Both mandatory texts are present literally. |
| A2 | **Fixed.** All four originals fail XML parsing. All four corrected copies parse, match their recorded hashes and differ only by escaping the redaction markers. `D/build-record/correction-2026-12-19-junit-xml.md:10-22`. |
| F1 | **Fixed.** `B/check_bundle.py:178-201,313`. Both junction cases fail at V and pass after correction. |
| F3 | **Fixed.** `B/compare/package.py:65-74`. The comparator's `not_recordable` representation is admitted while preserving the error status and comparator token. |
| Eligibility withdrawal | **None established at V2.** `docs/plans/v0.5.29-eligibility/determination-final.md:24-29`. The approved amendment precedes implementation and preserves the comparison path. |
| Reused evidence | **Satisfied by the recorded check.** `D/build-record/evidence-receipt.json:9-16` records 13 records, 12 tools and one private transcription checked, with no problems. The receipt and anchor hashes agree. |
| B6 and failure table | **Satisfied.** A verified checksum mismatch precedes incomplete row coverage. Refute-side failures take precedence over that mismatch. `tests/test_v0529_run.py:159-201`. |

### Independently parsed JUnit evidence

| Stored evidence | Tests | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|
| F1 at V | 2 | 2 | 0 | 0 |
| F3 at V | 1 | 1 | 0 | 0 |
| Combined blocking tests at V | 3 | 3 | 0 | 0 |
| Corrected build record | 356 | 0 | 0 | 0 |
| A1 tests against `216c86cb` | 3 | 3 | 0 | 0 |
| After A1 correction | 357 | 0 | 0 | 0 |

The failing cases establish the stated reasons. Their corresponding corrected cases pass. The A1 correction commit `e63f75e1` and V2 differ only in `ROADMAP.md`.

### Review scope and remaining stops

The frozen bundle contains **2,933 Python lines**, with **2,394 lines** in `tests/test_v0529_run.py`. Against V, the bundle's Python changes total 53 additions and 21 deletions.

One read-only pass. No files written, tests executed, scientific inputs evaluated, author files opened or private X1 outputs accessed. The private transcription was intentionally absent, so its verification relies on the stored receipt.

**The freeze is approvable at V2.** The repeated evidence check, exact-commit full CI evidence and separate (b1) approval remain prerequisites for the lock under Charter:33,99,104. This review grants no lock or execution authorization.