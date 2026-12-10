# Block GA: lock-spec of v0.5.22, round 2 of at most 5

Read only. Do not edit files. Do not run the author's code, Docker or anything that reaches the
network. You may run the repository's own tests with its virtual environment if you wish.

The working directory is a clean clone at `c71e0af42faa4dc86135d17ccc4234b83fccc673`, main's tip (not yet pushed). It is round 1's
commit `d3eb875323f418a5a5293c10992efb3479e16654` plus one commit that answers your round 1
(`git diff d3eb8753 HEAD`). The context, the files set at the lock stop and the six questions of
round 1 are unchanged.

## What changed, per round 1 finding

1. **Lock gate.**
   - `claim.yaml` is now an attachment of itself (role `claim`; `gen_claim.py`), and
     `package/bundle_check.py` requires every frozen top-level file, `claim.yaml`, `gen_claim.py`
     and `replicate-pack.diff` included.
   - `bundle_check.py` validates `lock["code"]` and recomputes `refute-code-1` with the standard
     library on the fetched commit (`code_hash`; reasons and exit codes 21 to 29).
     Tests: `test_bundle_check_requires_the_claim_and_the_locked_code`,
     `test_bundle_check_code_hash_is_refutes` (equal to `refute.core.codehash.compute_code_hash`).
   - The workflow's identity: the in-run checks are now declared defence in depth. The anchor is
     `package/run_identity.py`, run by the agent outside the run before each dispatch and after
     each run (the run repository holds exactly one file, the locked workflow, blob equal), and
     `b3_check.py` requires every run's `head_sha` to equal that `run_repo_head`, path
     `.github/workflows/replicate.yml`, event `workflow_dispatch`. Lock-spec section 7, "Run
     identity". Test: `test_run_identity`.
2. **Containment.** `package/host.py`: `safe_parent`, `remove_leaf`, `install_file` (`O_EXCL` and
   `O_NOFOLLOW`), `snapshot`, `regular_tree`. Standard output is captured in the host's `meta/` and
   installed into the scratch only after its command exits. `c4_patch.py` opens with `O_NOFOLLOW`
   and checks `fstat`. The comparator reads author-written paths only through `common.under`
   (component-wise `lstat`). Lock-spec section 7, "The scratch boundary". Tests:
   `test_host_paths_refuse_links_and_special_files`, `test_c4_patch_refuses_a_link` (both skip on a
   Windows account without symlink rights; they run on CI's Linux jobs).
3. **Synthetic evidence.**
   - Every rejection writes its own code: `gate-refused <code>` (table in section 7, "Gate codes"),
     `planted-refused <count>` (`host.py plant` keeps the printer's stdout), `taint-done` before
     the scan, `scan-refused <code>` (`scan.py` as a command returns 10 + the reason's index).
   - `synthetic/expected.json` gains `steps` (the 10 step names) and `evidence` per negative case.
   - `b3_check.py`: the full step list; conclusions success before `fail_step`, failure at it,
     skipped after; every evidence line present; no `upload-ready`, and no `scan-step-done` for a
     scan case; non-empty log, collected job summary (`summary_lines`), planted strings searched
     in both; positive integer artifact sizes.
     Tests: `test_b3_check_requires_the_evidence` (14 cases), `test_expected_steps_and_evidence_match_the_workflow`,
     `test_scan_cli_codes_are_the_evidence_of_the_synthetic_cases`.
4. **Claim independence and scan.** `host.complete_results(results, expected)` no longer deletes
   extra files (the scan sees them), stubs only a missing or unreadable file, and marks only the
   claims that depend on it `INCONCLUSIVE` with the frozen expected coverage (`DEPENDS`; table in
   section 7, "Partial output"). `compare/verdict.py` takes the frozen expected counts
   (`run.expected_units`: 54, 56, 6) and treats a status count different from them as a Refute-side
   failure. Test: `test_partial_output_affects_only_its_claims`.
5. **C2 regeneration and tolerances.** Each command's paths of E are recorded at its own exit
   (`outputs` in `meta/run.json`: `regular`, `absent`, `not_regular`) and copied then into the
   host-owned `regen/`; C2 and C3 read only `regen/` (`--regen`). Integers are exact (an int token
   equals only an int token; in JSON an int equals only an int, a float only a float); every file
   adds one structural unit (row count, line count, key set, list length), so two empty files
   agree. Section 4, rules 3 and 5. Tests: `test_c2_integers_are_exact_and_empty_files_agree`, the
   C2 regenerated test.
6. **Integrity and attribution.** A Zenodo file that fails size or MD5 is deleted and never used;
   archive v1 is extracted only if verified (`archive_v1.verified`); the SHA-256 of each downloaded
   Zenodo file is recorded (`zenodo.sha256`). Inputs read but not in `SHA256SUMS` are counted
   (`integrity.unlisted`). An install failure is never a defect: `sandbox` for a download,
   `unknown` for an offline install (Refute wrote the hashed list); section 6. Test:
   `test_claim_verdicts_report_frozen_coverage_and_never_blame_the_install`.
7. **Pack schema.** `replicate-pack.diff` (regenerated): `test_plan` closed and typed,
   `author_commit` 40-hex, `job_timeout_minutes` a positive int; target fields closed, `source`,
   `units`, `verdicts` typed when present; `pass_criteria` must be empty. 14 malformed cases through
   `load_claim`. Checked here: the patch applies on a fresh clone (`git apply --check`), its tests
   pass (28), `uv lock --check` passes, and the real `claim.yaml` loads and locks with it
   (`refute lock` then `verify` PASS, 67 attachments).
8. **C1.** C1-36 now cites page 2; C1-08 quotes one sentence whole. The other rows you may have
   seen as splices differ from the PDF only by rendering (a superscript written after `^`); the
   rule is in section 3. No value column changed.
9. **Operations.** `pack.py verify OUTER COMMITMENT`; a caps ledger in section 7 (CPU-h = wall time
   × 4, at most 22 per attempt, the rerun only if charged + 22 ≤ 30; downloads and disk from the
   provenance's `bytes` and `disk_peak`).

Also found and fixed while answering: two raw control bytes (a NUL and a CR) inside the workflow's
inline Python; `test_bundle_text_has_no_control_bytes_and_the_gate_code_compiles` now guards it.

## Question

Do these changes close round 1's findings without opening new ones? Answer the six questions of
round 1 again for the changed parts, and the verdict for the whole.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`.
- **Findings,** numbered. Each gives its severity (BLOCKING, SHOULD or NOTE), the file and line,
  and the smallest fix. BLOCKING only for what would make the lock wrong, unsafe or untestable.

Keep it short.
