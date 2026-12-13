NOT APPROVABLE

## Blocking findings

**B1. A missing attachment can produce `PASS`.** `src/refute/packs/replicate/__init__.py:102-108`, `src/refute/core/canonical.py:26-28`, `src/refute/core/lock.py:529-530,558-564`.

I reproduced this in memory with the proposed pack and current core.

1. Lock a valid claim without self-attachment, with `pins` pointing to `café.json` (U+00E9).
2. Change both the attachment declaration and `test_plan.pins` to `cafe\u0301.json` (U+0065 U+0301). Leave only the original file present on a filesystem that distinguishes these names.
3. The canonical claim hash remains identical because it normalizes Unicode to NFC. Verification examines the original locked path and returns `PASS`, although the newly declared file is missing.

The removed v0.5.24 file check would have refused this claim. This breaches C-10.

**Smallest edit:** Reject attachment paths that are not already NFC-normalized in `validate_claim()`, without accessing the filesystem. Add a regression test covering the two spellings.

**B2. Attachment permission errors escape lock creation.** `src/refute/core/lock.py:75-81,403-407`, `src/refute/cli.py:71-75`.

I reproduced both denied `stat` and denied file reads during `create_lock()`. Both raise an unmanaged `PermissionError`. Neither writes a lock, but C-10 explicitly requires managed failure for unreadable attachments. The proposed permission test exercises verification only.

**Smallest edit:** Catch `OSError` around the attachment examination and hashing in `hash_attachments()`, raising `LockError` with the attachment path and original reason. Test both faults and assert that neither lock nor history is created.

**B3. A denied `stat` on a self-attached claim escapes verification.** `src/refute/core/claim.py:148-155`, `src/refute/core/lock.py:522-527`, `tests/test_replicate_pack.py:196-201,230-239`.

The proposed integration fixture explicitly attaches `claim.yaml` to itself. I reproduced a `PermissionError` on that file's `stat` after locking. `read_claim_file()` calls `is_file()` outside its exception handler, so verification raises instead of returning managed `FAIL`. This is another C-10 failure in unchanged core code.

**Smallest edit:** Move the claim-file existence check inside the existing `OSError` handler. Add a self-attached regression case denying `stat` on `claim.yaml`.

## Non-blocking findings

**N1.** `tests/test_replicate_pack.py:144,157-159`. The missing-role fixture also omits two required attachments. Restore those attachments and assert the specific role error so removing role validation makes the test fail.

**N2.** `tests/test_replicate_pack.py:261-270`. The mixed-fault test checks `TAMPERED` but could pass if verification silently discarded the missing attachment. Also assert `attachment missing: pins.json` in `result.failures`.

## Checks completed

| Check | Result |
|---|---|
| Diff SHA-256 and 437 lines | Matched |
| `git apply --check --whitespace=error` | Passed |
| Entry point and dependency declarations | Exactly one entry point added, dependencies unchanged |
| `uv.lock` SHA-256 | Matched |
| Previous B1, B2 and B3 | Original mechanisms closed |
| Five required plan fields, attachment membership and paper verdicts | Passed |
| Runtime components | All 13 tested method combinations refused execution |
| Missing attachment plus changed attachment | `TAMPERED`, with both problems recorded |
| Ordinary missing attachment during locking | Managed refusal, no lock or history created |

I found no claim-controlled execution, download or verdict-rule path in the proposed pack.

The reviewed checkout is `0654d8cc`, differing from the supplied test baseline only by the stored review diff. I independently exercised the relevant paths in memory. The reported 747-test JUnit result and offline dependency checks remain supplied evidence, not independently rerun.

No files were modified and no network was used.
