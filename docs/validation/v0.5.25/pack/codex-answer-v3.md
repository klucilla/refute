NOT READY

## Blocking findings

**B1. Duplicate YAML fields bypass the closed test plan.**  
`src/refute/core/claim.py:153`, `src/refute/packs/replicate/__init__.py:38–56`

I reproduced three cases against v3 in memory. Each returned `PASS` against an existing synthetic lock without self-attachment.

- An additional `test_plan` containing `launcher: launch.py`, followed by the original plan.
- An invalid `author_commit` followed by the original commit.
- `pins: missing.json` followed by the original pins declaration.

`yaml.safe_load()` silently retains the last occurrence. The pack receives an apparently valid mapping, and the canonical hash remains unchanged. This circumvents C-10’s refusal of unknown fields and malformed SHAs.

**Smallest edit:** Reject duplicate mapping keys during YAML construction, before resolution. Add regression cases for duplicate top-level sections, plan fields and target fields. Check compatibility with existing claims.

**B2. Some invalid claims still escape verification and hide tampering.**  
`src/refute/core/claim.py:148–155`, `src/refute/core/lock.py:420,528–540` (proposed lines)

I reproduced both paths using the proposed self-attached fixture.

1. Change `inputs.py` after locking and replace the creation date with the unquoted `2026-02-30`. PyYAML raises `ValueError`, which escapes before the attachment scan.
2. Supply a target statement containing a JSON-style escaped Unicode surrogate pair. Resolution succeeds, but canonical hashing raises `UnicodeEncodeError` during locking and verification.

Neither produces the managed result promised by v3. The first also hides confirmed attachment tampering. The existing invalid-YAML test exercises only `yaml.YAMLError`.

**Smallest edit:** Convert YAML construction failures, including `ValueError`, `OverflowError` and `RecursionError`, into `ClaimError`. Validate canonical encodability before accepting the resolved claim, or handle canonicalization failures at both lock boundaries. Continue verification with the independent scans.

**B3. TESS attachment failures still escape the shared verification path.**  
`src/refute/packs/tess/schema.py:17–20,53–56,108–111`, `src/refute/core/claim.py:196–202`, `src/refute/core/lock.py:358–361,528–533` (proposed lines)

I reproduced denied `stat` and denied opening of the targets attachment on the repository’s v0.1 calibration and v0.4 discovery claims. Both `create_lock()` and `verify_claim()` raised `PermissionError`. A malformed targets YAML also raised `ParserError` during verification.

TESS reads its targets during `validate_claim()`, before the protected attachment scan. Consequently, verification never reaches the existing code mismatch or returns a managed result. This is an inherited defect that remains relevant to the shared behavior under review and contradicts `docs/lock-format.md:137–139,152–153`.

**Smallest edit:** Translate attachment `OSError` and `yaml.YAMLError` during pack validation into `ClaimError`, retaining the path and reason. Add calibration and discovery regression cases covering both locking and verification.

**B4. An unreadable source directory can produce an incomplete lock that verifies `PASS`.**  
`src/refute/core/codehash.py:71–94`, `src/refute/core/lock.py:406–412,583–590` (proposed lines)

I injected a directory-enumeration `PermissionError` on `src/refute/core/` under Python 3.13.16. `Path.rglob()` suppressed the error.

| Scenario | Observed result |
|---|---|
| Normal source enumeration | 132 files |
| Enumeration denied | 108 files |
| Create and verify with the same denial | `PASS` |
| Create normally, then deny enumeration | `TAMPERED`, 24 apparent removals, code-only note |

The proposed `OSError` handlers cannot catch an exception suppressed inside traversal. This violates the code coverage requirement in `docs/lock-format.md:21–31` and can produce a false integrity verdict.

**Smallest edit:** Enumerate source directories with an error-propagating traversal, preserving existing exclusions and symlink semantics. Convert enumeration failures into `CodeHashError`. Test both initial locking and subsequent verification.

**B5. An unreadable code-hash attachment can still hide a confirmed code change.**  
`src/refute/core/codehash.py:86–94`, `src/refute/core/lock.py:583–595` (proposed lines)

Using v3’s `_root_claim` fixture, I changed `pyproject.toml` after locking and denied reading the attached `uv.lock`.

Verification returned `FAIL`, with empty `tampered` and `changed_files` lists. Restoring access to `uv.lock` returned `TAMPERED` with `modified: pyproject.toml`.

The aggregate hash computation discards the readable file comparisons when another file raises. The locked per-file hashes already provide sufficient evidence of the modification. This leaves a mixed-fault precedence gap under `docs/lock-format.md:137–139,150–153`.

**Smallest edit:** On an incomplete code scan, retain independently established per-file mismatches against the lock. Report `TAMPERED` when a readable file demonstrably differs, retain the read failures, and leave the aggregate current hash unset.

## Non-blocking findings

**N1.** `src/refute/packs/replicate/__init__.py:103–106`. A whitespace-only attachment role is accepted. Reuse `_text(a.role)` to enforce a meaningful role.

**N2.** `src/refute/core/run.py:346–415`, `src/refute/packs/replicate/__init__.py:122–133`. The generic `replicate` command can create directories and partial dossier files before the pack refuses execution. An early managed refusal would improve behavior.

**N3.** `tests/test_replicate_pack.py:346–370`. Add an explicit unreadable-claim plus changed-code test asserting `TAMPERED`, an unset current claim hash, retained failures and `code_only_note(result) is None`. I confirmed this combination already behaves correctly.

**N4.** `docs/validation/v0.5.25/pack/README.md:48–71`. The CSV counts reconcile, including the four repeated files. The underlying JUnit XML and offline `uv` executions remain supplied evidence.

## Checks completed

| Check | Result |
|---|---|
| Checkout, diff SHA-256 and 659 lines | Matched |
| `git apply --check --whitespace=error` | Passed |
| Proposed Git blob identities | All five matched |
| Entry point and dependency declarations | Correct |
| `uv.lock` SHA-256 | Matched |
| Proposed synthetic cases, independently exercised in memory | 70/70 passed |
| Ten existing locks with v3 loaded in memory | All `TAMPERED`, code only |
| Historical projections | Both preserved |
| ML inventory permission fault with changed code | Managed `TAMPERED`, no code-only note |
| Previously reported v1 and v2 mechanisms | Closed for the tested configurations |

The CLI, run orchestration and TESS calibration caller correctly reject returned non-`PASS` results. The remaining problems concern exceptions escaping those boundaries or incomplete comparisons producing incorrect statuses.

**Recommendation:** Withhold approval of this exact diff until the blocking cases have deterministic regression evidence. The absent v0.5.25 claim and run script are outside this decision.

No files were modified, no patch was applied to disk, and no network was used.
