VERDICT: NOT_APPROVABLE
INPUTS: DEFECT
BUILD: NOT_READY

**Q1: NO.** The output schemas are compatible with the runner. The runner checks the inventory’s provenance, required records, disposition hashes and TIC types. It cannot detect TICs the build silently omits. I reproduced silent omissions in the format readers, a filename that bypasses the RECORD check, a duplicate TOI column that drops an identifier, and acceptance of a substitute EB URL. The reported zero unbound residuals does not establish coverage on these paths. [Runner exclusion checks](/C:/Projetos/refute/docs/validation/v0.5.19/tools/runner19.py:1077)

**Q2.**

| Edge | Ruling | Reason |
|---|---|---|
| **E10** | **MAINTAINER_DECISION** | The Git-backed inputs are technically usable. Before committing them, record whether the derived exclusion artifacts fall outside CLAUDE.md’s 5 MB raw-output rule or receive an explicit exception. Name `exposed.json` and the large Drive disposition. A normal lock approval should not imply that exception. |
| **E11** | **NOT_ACCEPTABLE** | The synthetic, plasmode and demo bounds have plausible producer evidence when tied to the exact outputs. The software, disk-image, image/font, VM reproduction and Git metadata bounds need the narrower evidence in finding 5. The installed-package check also needs to authenticate the wheel or RECORD and carry the match as structured evidence. |
| **E12** | **NOT_ACCEPTABLE as implemented** | Keep the no-open rule. Apply it before every content read and substantiate the 74 exclusions with an inventory of their known origins that can be checked without opening them. Finding 4 gives the change. |
| **E13** | **NOT_ACCEPTABLE as implemented** | The recorded MAST `lcf-ffi` link is the right artifact to pin. The current matcher accepts other filenames and hosts. Finding 6 gives the change. |
| **E14** | **ACCEPTABLE** | Scanning the old DN scratch folder can conservatively add exposures. Confirm the approved coverage survived the rebuild, and exempt only state created by the current build. Findings 1 and 7 cover those checks. |

**Q3: Partly.** The label correctly names API visibility and bracket resolution, and points to all six limits. As a standalone label, it omits the assumptions about valid zeros and filter matching, the possibility of earlier file access, and the supporting date’s ability to exclude a genuine post-lock release. See the wording change below. [Adopted limits](/C:/Projetos/refute/docs/plans/v0.5.19-pool-rule-amendment-1.md:152) · [Draft label](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:264)

**Q4: YES.** Resolve the input and build blockers below before seeking lock approval. The maintainer must also resolve E10 and have full CI evidence for the **exact** pushed implementation commit proposed for approval. PREPLOCK’s CI record names the earlier commit `740fb15d`. Both amendment checks passed, and the frozen runner and adopted amendments are unchanged. [PREPLOCK-V0519](/C:/Projetos/refute/docs/validation/v0.5.19/lock/sources/preplock-v0519.json:11) · [Charter §6.4](/C:/Projetos/refute/docs/plans/v0.5.19-charter.md:95)

## Blocking findings

1. **Class (a), blocks. A resumed shard can silently omit newly exposed TICs.** `build_lock.scan` reuses an existing plan, and `scan_shards.run` skips every shard with a result file. `merge` checks the shard descriptor, not the current directory membership or file content. A new directory under a previously split root is absent from the old plan. A changed file in a completed shard retains its old result. The optional digest can still match that stale result. `draft_inputs` also accepts a supplied superset without checking that it covers that scan’s unread manifest. [Build scan](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:151) · [Resume and merge](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/scan_shards.py:178) · [Draft inputs](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/draft_inputs.py:75)

   **Old:** Reuse existing `plan.json` and finished shards and accept the supplied supersets by position.

   **New:** “Bind every shard and superset to the canonical root, excluded paths, a complete file-membership manifest and the content identities it covered. Re-enumerate at lock build. Rescan changed or added inputs, or stop on a difference. Refuse a superset whose root or unread manifest differs. Reconcile the rebuilt coverage and dispositions with the approved baseline before fetching lock-time tables, with the declared DN scratch additions accounted for explicitly.”

2. **Class (a), blocks. Format readers can report success after dropping identifiers.** I reproduced a quoted multiline CSV containing TIC `123456789` that the frozen extractor reads and the fallback misses, a UTF-16 CSV with the same omission, a malformed JSON member returning no TICs and no residual, and an uncompressed PDF hex string whose decoded digits were omitted. The malformed-file fallback also drops 13-digit positive integers that the frozen JSON rule accepts. `scan_shards` skips FITS content whenever `tokens(rel)` finds a TIC, even if that token came from a parent directory. [Text reader](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:198) · [Format dispatch](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:357) · [PDF reader](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:409) · [FITS skip](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/scan_shards.py:153)

   **Old:** Parse CSV a physical line at a time, classify text by suffix before checking its BOM, discard JSON parse failures in the fallback, and infer complete FITS coverage from a path token.

   **New:** “Decode supported BOMs before parsing, feed complete logical records to one CSV reader, and preserve every parse error as a residual unless a conservative fallback covers the canonical TIC domain, including escaped digits. Read FITS identifier metadata even when its path names a TIC. Decode PDF hex strings in plain and supported decoded streams. Propagate unsupported filters, value types, encodings and depth limits as residuals. A parser that skipped applicable content cannot return a complete disposition.” Rerun the scans with regression cases for these paths.

3. **Class (a), blocks. Git object presence is treated as proof of identifier coverage.** `zenodo_superset` drops a ZIP residual when its blob exists in `--batch-all-objects`. The frozen inventory reads reachable named blobs and can skip binary objects without a recognized token. `same_repository` uses the same assumption to skip Git stores shared with the main repository. Membership in either object store therefore proves neither that the blob was read under the applicable format nor that its TICs reached the union. Temporary Git paths are also derived from the member name alone, so workers processing identically named nested bundles can share a scratch path. [Zenodo deduplication](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/zenodo_superset.py:72) · [Residual removal](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/zenodo_superset.py:128) · [Shared-store skip](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:798) · [Frozen history scan](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/exposed_tics.py:263)

   **Old:** Drop residuals based on blob existence or a shared object store.

   **New:** “Deduplicate only against an identifier extraction receipt for the exact blob and applicable format, whose TICs are included in the union. Otherwise read it through the supplemental scanner or retain the residual. Use a private scratch directory for each bundle or pack operation.” Keep the frozen extractor unchanged and add the supplemental evidence to the dispositions.

4. **Class (b), blocks. The no-open rule is enforced after some readers have already opened files.** `scan_shard` reads small text files before applying any secret predicate. `git_repo_tics` batch-reads blob bodies before checking their paths for secret content. The Zenodo loop fetches or opens top-level files before this check. The test of `one_file` does not cover those paths. [Shard reads](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/scan_shards.py:134) · [Batch blob reads](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:594) · [Zenodo file reads](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/zenodo_superset.py:112)

   **Old:** Apply `secret(...)` in `one_file` and selected archive-member readers.

   **New:** “Apply one no-open policy before any filesystem read, hash, member extraction, Git body request or Zenodo file download. Check path aliases before dereferencing them. Use metadata only for excluded secrets. Leave unknown-origin or unclassifiable items unresolved until a documented disposition is approved.” Test every entry path with a reader that fails if a protected item is opened. Do not open the 74 files to justify this bound.

5. **Class (a), blocks. Residual bounds accept unverified provenance.** I reproduced `bound_of` accepting a filename containing `[record sha256 ok: …]` with no RECORD lookup. Separately, a matching local RECORD can describe locally supplied bytes. Broad suffix and subtree matches then turn other unread bytes into exclusions with no file-specific evidence. The image bound claims embedded text was read even though the fallback does not decode compressed metadata. [Declared bounds](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:83) · [Bound matcher](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/gap_superset.py:745) · [Draft bounds](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:247)

   **Old:** Infer provenance from suffixes, path fragments or a marker embedded in a residual filename.

   **New:** “Pass structured, verified evidence to the bound matcher. Bind generator outputs to their producer and immutable manifest. Bind package files to an authenticated distribution artifact and its RECORD. Bind VM and ML members to the named archive or clone inventory. Apply the Git metadata bound only when the referenced objects are covered. Inspect supported image metadata or bind the file to its covered producer record. Treat a VM disk image as potentially containing project data until a verified inventory or a conservative TIC superset covers it. Leave unmatched members unbound.”

6. **Class (b), blocks. The builder can accept the wrong catalogue or a malformed table.** `eb_link` accepts an arbitrary host and any `lcf…` variant that matches the filename pattern. I reproduced an off-site substitute. `column_tics` also accepts duplicate TIC headers. For `TIC ID,TIC ID` with values `111,222`, it returns only `222`. Two identical downloads do not resolve either problem. [EB selector](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:281) · [Catalogue parser](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:266) · [Recorded MAST link](/C:/Projetos/refute/docs/validation/v0.5.19/lock/sources/eb-page-2026-12-04.json:18)

   **Old:** Accept the sole regex match and canonicalize `DictReader`’s value for the named column.

   **New:** “Require the exact recorded MAST HTTPS `lcf-ffi` v1.0 URL, including the authorized host and path. Stop if it changes or redirects outside the approved destination. Parse each catalogue as strict CSV with exactly one identifier header and the declared width on every data row. Reject incomplete or ambiguous inputs before writing any lock file. Then canonicalize every identifier.”

7. **Class (b), blocks. The output set is not bound to a final verified lock parent.** `preflight` checks the local tracking ref once, before a potentially long scan and retrieval. The script writes dispositions into their final locations before the remaining captures and checks, and never rechecks the parent before reporting success. The freely chosen state path is also exempted by name, without proof that it contains only this build’s products. [Preflight](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:126) · [State exclusion](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:304) · [Final write](/C:/Projetos/refute/docs/validation/v0.5.19/lock/tools/build_lock.py:371)

   **Old:** Check the parent once, exempt `--state`, and write dispositions and captures directly to final paths.

   **New:** “After approval, use a new, canonical, build-owned state directory under the approved cache. Exempt it only when its ownership and contents are accounted for. Stage all inputs there and run the runner-compatible checks on those exact bytes. Before installing the verified set, refresh `origin/main` and recheck the approved parent and clean tracked state. Verify that the eventual lock commit has that parent and contains exactly the verified bytes.”

## Non-blocking findings

- **Class (d), hardening.** Replace the §5a label with “Pool rule amendment 1 §4, limits 1–6: anonymous API visibility only, assuming monotonic listings, valid zeros and stable filters. Timing is bounded by the witnessed count bracket. Earlier visibility or file access can escape detection, and the nominal TAP date can exclude a post-lock release. The pre-lock zero is corroboration only.” [Draft §5a](/C:/Projetos/refute/docs/validation/v0.5.19/lock/protocol-draft.md:264)

I reviewed the diff and ran the two amendment checks and targeted in-memory parser tests. I did not run the build, open credentials, fetch data or rerun the full suite.

