NOT APPROVABLE

## Round 1 findings

- **B1 resolved.** §4 puts the separate approval and Codex diff review before the first `src/` commit, then sends the exact commit on `main` to freeze review.
- **B2 resolved.** §5 gates the fast-forward on full CI for the exact dependency candidate, retains the seven-day cooldown, and sends any companion package change back to the maintainer.
- **B3 open.** Keep G-6 assigned to engineering as CLOSE-V0523 directs, and have the maintainer resolve the affected CI gates under Convergent reviews item 2 because the close record defers the repair and `CLAUDE.md:284` still prohibits network-dependent CI.
- **B4 resolved.** §5 identifies the extraction and comparison pipeline, pinned inputs, output record, prerequisites, opening approval and single check allowance.
- **B5 resolved.** §7 requires the exact 54 IDs with verified outcomes and keeps (b1) stopped if any row is unresolved.
- **B6 open.** In §3 line 34, freeze input hashes and expected output names before the lock, then record and verify output hashes at runtime because the outputs do not yet exist at freeze.
- **B7 resolved.** The three-read fixture now specifies the old substitution and checks both the evaluated value and the provenance digest against the verified buffer.
- **B8 resolved.** §4 stops on invalid cache inputs and preserves a verified discrepancy with the author’s checksum for the locked verdict table.
- **B9 resolved.** §3 distinguishes refusal from launch and requires a torn tail to be preserved and checked before any append or launch.
- **B10 open.** In §4 lines 61–69, require a conservative bound on total user-plus-kernel CPU even if the watchdog stalls or its end record is lost, and test that bound because the user-time limit leaves kernel time unbounded and the baseline already supports Job Object termination.
- **B11 open.** In §4 lines 66–69, enforce the reservation across all writes, including §5’s CSV outside `.cache/v0524/`, temporary files, launcher records and sealing copies, and retain the reservation until those writes finish.
- **B12 open.** In §4 lines 60–66, block scientific egress or verify that all resolved input and object-store paths are local, since a UNC Git alternate bypasses both proxy and Git transport settings, and treat the baseline’s already-passing missing-object test as a retained control.
- **B13 open.** In §3 line 40, use the exact corrected invocation as documentary evidence for R3-8 and test the new launcher separately, since `0c3dadea` accepts caller-supplied arguments and has no corresponding argument builder.
- **B14 resolved.** §§7 and 9 require a pushed lock commit, record its SHA and check its ancestry before (b2).
- **B15 resolved.** §§7, 10 and 11 require recorded delivery, start the reply period from delivery, give the gate read-only access to sealed evidence and reserve the close decision for the maintainer.

## New blocking findings

**C1. The exact freeze SHA is checked too late (§9, lines 124–129).** If `main` advances after the review and approval, (b1) can create a lock against the new checkout. The parent check at (b2) catches the drift after the lock has already been made, breaching Convergent reviews item 4. **Smallest edit.** Immediately before (b1), require a clean checkout at the approved freeze SHA. Before pushing, verify the lock’s recorded `git_commit` and the lock commit’s parent both equal that SHA.

**C2. The close path depends on a delivery that may never occur (§7, lines 107–114; §§9–10, lines 130–141).** If the lock is never reached, there is no verdict or email. If delivery fails, the release condition also stays false. In either case, §9 ties report and gate-record approval to §10, which now supplies only a delivery-dependent publication path. **Smallest edit.** Restore the separately approved limits report and gate record that cite available sealed evidence by hash, without releasing the verdict or sealed contents.

**C3. The locked rerun lacks its own explicit issue approval (§8, lines 116–119; §9, lines 122–129).** Opening explicitly approves the §5 revalidation rerun. If the first locked run is killed after launch, §8 directs another execution even though the issue can contain only the two approvals named in §9, for the lock and the run. **Smallest edit.** Name the conditional §8 rerun as a separate issue approval and bind it to the same lock, inputs and recorded trigger.

**C4. Failed input checks can fall outside the execution accounting (§4, lines 51–60; §§6 and 9, lines 97–99 and 127–129).** A check that reads Git objects and discovers a missing blob has already launched a counted scientific execution. The instruction to stop “before any execution” can misclassify that failed check as a pre-launch refusal. **Smallest edit.** Say that the failed check consumes its allowance and prevents the next scientific step.

## Non-blocking findings

**N5. §5, lines 85–91.** Record the upload timestamp per selected artifact, including the wheel and source distribution where applicable, so the existing cooldown check is directly auditable.

**N6. §§8 and 10, lines 117–119 and 135–141.** Carry forward v0.5.23’s convention that the public rerun before-entry cites the first attempt by SHA-256 and keeps the trigger details sealed.

I verified the pinned commit, the local diff and the 150-line limit. This was a static review. I ran no tests and used no network.

