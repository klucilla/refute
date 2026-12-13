**NOT APPROVABLE.** Two blocking verification defects remain in v2. The reads support criteria 1 and 2 as the agent’s assessment, subject to the gate.

## Blocking findings

**B1. An unreadable self-attached claim hides a changed attachment.** `replicate-pack-v2.diff:19–28,60–62,457–465`, `src/refute/core/lock.py:522–527,558–574`, `docs/lock-format.md:137–139,152`.

I reproduced this in memory with v2.

1. Lock the proposed `_self_attached` fixture.
2. Change `inputs.py` and deny `stat` or reading of `claim.yaml`.
3. Verification returns `FAIL`, with an empty tampered list. Restore access to the claim and verification returns `TAMPERED` for `inputs.py`.

The new exception handler closes the original B3, but the immediate return prevents examination of the remaining locked attachments. This contradicts the documented precedence and the patch’s own assurance.

**Smallest edit:** Retain the claim-loading failure and continue the independent attachment scan using the structurally validated lock. Preserve `TAMPERED` precedence. Add both mixed-fault regression cases.

**B2. An unreadable attachment covered by the code hash still raises an unmanaged exception.** `replicate-pack-v2.diff:33–45`, `src/refute/core/lock.py:558–581`, `src/refute/core/codehash.py:77–94`.

I reproduced this in memory with a valid repository-root replicate claim that additionally attaches `uv.lock` as its environment record.

1. Lock and verify successfully.
2. Deny `stat` or reading of `uv.lock`.
3. The attachment scan records the failure, but `compute_code_hash()` examines the same file again and raises `PermissionError`. Verification catches only `CodeHashError`.

This is an existing core defect exposed through a valid pack configuration. It breaches C-10’s managed-failure requirement. The planned calibration-directory layout does not ordinarily encounter this overlap.

**Smallest edit:** Catch `OSError` alongside `CodeHashError` around code-hash computation in verification, retaining the reason and existing tamper precedence. Add regression cases for both faults. Cover the corresponding lock-creation handler as well.

## Non-blocking findings

**N1.** `reads/README.md:20–30`, `errata.md:61–65`. The blank and final bodies establish the substantive edits. The intermediate PDF body is absent. Replacing only the final C1-33 answer with its original placeholder gives 2,663 bytes but SHA-256 `7916f38f…`, different from `2b67c4ef…` recorded at `7e6687d6`. Attribute the intermediate details explicitly to the agent’s observation.

**N2.** `pack/README.md:42–57`, draft **Evidence**. The JUnit XML files and the 236-hash inventory are absent from this clone. The reported suite counts and offline `uv` results remain supplied evidence. Preserve retrievable per-case before-and-after evidence for C-05 before freeze.

**N3.** `pack/README.md:56–57`. The stated clone baseline already contains the launcher test fix. Distinguish the pre-fix checkout or reverted fixture from the post-fix checkout and identify the separate repetition samples.

**N4.** `tests/test_v0524_c1.py:552–562`. The polling loop silently exhausts its attempts. Add an explicit timeout assertion for clearer diagnostics. The original contention and subsequent successful-launch assertions remain intact. I found no evidence that the change conceals a launcher defect.

**N5.** `reads/README.md:37–41`. The assessment is supported. All 54 PDF and 58 script answers match the CSV and reading sheet, C1-33 is completed, the final hashes match, and E1b/E2b/E3b agree with the manifest and run log. GitHub edit history and authorship cannot be independently verified offline.

**N6.** `replicate-pack-v2.diff:1–545`. The digest, line count, five-file statistics and `git apply --check --whitespace=error` all match. Dependencies and `uv.lock` are unchanged. In-memory probes confirmed all five original fixes. I found no new false `PASS`, improper lock creation or successful-path regression for `tess` or `ml`. The shared permission-error handling intentionally changes their failure paths.

No files were modified. No network was used.
