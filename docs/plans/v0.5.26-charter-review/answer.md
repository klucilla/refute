NOT APPROVABLE (8 blocking)

I reviewed all 132 lines of `docs/plans/v0.5.26-charter.md` against the consultation, the standing rules, the 36 inherited conditions and the historical implementation at `703914d3`.

**Option C remains viable.** The blockers concern the execution and evidence rules. None requires reopening the scientific comparison policy or repairing the shared core.

## Blocking findings

### B1. G2 does not distinguish admission from outcome verification

**Charter lines 51–54, 77–80, 110–112.**

The same rule governs admission, checking, verification and dossier construction. It requires the official log, private after-record and output folder, and classifies missing evidence as `unresolved`.

Before the first authorized C1 execution, the log legitimately contains E4 alone, with no C1 after-record or outputs. Applying that rule literally prevents admission. Conversely, permitting absence indiscriminately recreates G2 after an attempted execution.

The historical implementation distinguishes these operations in `execute.py:73–91` and `compare/effective.py:62–89`.

**Rule:** C-15, C-24, C-39 and consultation §4, lines 184–198.

**Smallest fix:** Distinguish prospective admission from retrospective classification. Require an intact prerequisite record and fresh destinations for admission. Once an attempt is initiated, require positive evidence for any non-start classification. Missing or contradictory evidence then means `unresolved`.

### B2. The failure table does not determine criterion 3 when lock verification fails

**Charter lines 76, 100, 109–110.**

Suppose K is pushed, but its parent differs from V or it contains an additional change. The lock check detects the violation. Line 110 assigns statuses to criteria 4 and 5 only, although criterion 3 requires a valid lock and proven order.

The opposite case also matters. A correctly established K followed by a corrupted local checkout can fail verification without invalidating the historical order proof.

These cases require different assessments of criterion 3. The existing checks identify the distinction in `check_bundle.py:40–54,97–118`.

**Rule:** `CLAUDE.md:98–101`, C-15 and C-33.

**Smallest fix:** Split lock-check failures into invalid lock/order, unverifiable lock/order, and subsequent execution-environment failures. Assign criterion 3 accordingly. Preserve a valid criterion 3 when only E4 or the execution environment fails.

### B3. A normally completed run can lose its mandatory seal

**Charter lines 55–60, 113–115.**

Suppose C1 finishes successfully, the recorder authenticates all four outputs, and an output is subsequently lost or replaced before dossier construction.

The package then fails line 56. Lines 57–59 classify it as an incomplete execution for which no seal is required. This converts a post-execution evidence failure into an interruption and removes the obligation attached to a finished locked run.

The consultation explicitly preserves that obligation at lines 256–258.

**Rule:** `docs/right-of-reply.md:17–21`, C-29 and consultation §5.

**Smallest fix:** Distinguish an execution that never produced a complete package from a completed execution whose evidence subsequently becomes unavailable or inconsistent. The latter is a sealing or verification failure, criterion 4 `UNVERIFIABLE`, with a stop and no publication. Preserve its original execution record.

### B4. Materially unknown resource consumption permits further work before the stop

**Charter lines 88, 95, 114.**

A comparator exits successfully and produces valid outputs, but the recorder cannot establish process-tree CPU consumption. Line 114 permits both sealing and recount before stopping.

C-26 retains an immediate stop for materially uncertain consumption. The consultation also expressly includes that state in its interruption table at lines 190–191. The draft changes the continuation without identifying or reconciling that change.

`ROADMAP.md:20–26` correctly prevents an accounting slip alone from invalidating scientific evidence. It does not remove the operational stop.

**Rule:** C-26, consultation §4 and `ROADMAP.md:20–26`.

**Smallest fix:** Separate the accounting stop from scientific classification. Preserve the mandatory immediate seal for an authenticated finished package, record the accounting erratum, and stop before discretionary continuation, including the recount, pending the maintainer's decision. Apply the incomplete-execution rule when the uncertainty also prevents establishing completion.

### B5. The recount does not expressly authenticate the entire dossier

**Charter lines 52–58, 101, 115, 129.**

The four comparator outputs can be correct while the dossier's authoritative `verdict.json` or `data/manifest.json` contradicts them. A fresh internally consistent manifest and seal can authenticate those contradictory bytes.

The inherited `compare/effective.py:159–219` verifies comparator outputs. It does not itself reconcile the dossier's separately generated authoritative files. Generic manifest verification also does not establish their semantic consistency (`src/refute/core/dossier.py:110–136`).

The draft requires the recount to reproduce the verdict but does not require the complete dossier reconciliation expressly selected by option C.

**Rule:** Consultation lines 163, 169 and 228–234, C-29, C-35 and C-37.

**Smallest fix:** Require a separate, independent, read-only recount against the published seal, checking the exact core inventory and reconciling the authenticated log, after-record, outputs, provenance, input manifest, effective record, authoritative verdict and coverage. Generic `check-dossier --against` cannot substitute for it.

### B6. The incomplete-run publication route contradicts its own prerequisites

**Charter lines 57–60, 113, 118–119, 129–130.**

An incomplete started execution receives `INCONCLUSIVE`, no dossier, no seal and criterion 5 not run. Line 119 nevertheless provides for publicly stating `INCONCLUSIVE` after a courtesy notice and gate.

There is no sealed core for the required notification record. Furthermore, criterion 4 is unmet, so the gate protocol requires `REFUTED`. C-32 prohibits publishing a result after that gate.

**Rule:** `docs/right-of-reply.md:57–59,88–102`, C-31, C-32 and `.claude/commands/gate-review.md:75–80`.

**Smallest fix:** Keep the incomplete execution's `INCONCLUSIVE` classification in the private record. Permit a factual limits report and fresh gate without a published C1 verdict. Delete the proposed courtesy-notice publication route for incomplete executions.

### B7. Criterion 5 has uncovered failure states

**Charter lines 102, 115–116, 129–130.**

Two concrete cases escape the table:

- The maintainer posts the neutral issue notice but cannot send the email because no address is available.
- Both messages are sent, but the required reply annex is incomplete, or its hash fails reconciliation.

Neither is necessarily “nothing is sent” or an email bounce. Criterion 5 cannot be established, yet the table does not determine its status or the permitted continuation.

The same problem arises if the sealed archive fails its mandatory close-time recheck after notification. Line 115 incorrectly assigns criterion 5 “not run” to that already completed step.

**Rule:** `CLAUDE.md:98–101`, C-29, C-31, C-33, C-38 and `docs/right-of-reply.md:88–102`.

**Smallest fix:** Cover partial delivery, unavailable address, incomplete or unverifiable annex and late seal failure. Preserve independently evidenced earlier steps, withhold publication and allow a limits-only gate and close where delivery cannot be completed.

### B8. The inherited reply command cannot produce this paper's draft

**Charter lines 102, 123, 129–132.**

The applicable reply procedure names `refute reply-draft`. Its current implementation requires:

- An arXiv identifier and version.
- Top-level claim fields including `key`, `statement` and `source`.
- Root-level `claim.yaml` and `REPRODUCE.md`.

See `src/refute/core/reply.py:43–52,157–170,200–230`.

This is a Zenodo preprint. The replicate claim uses a different schema (`calibration/v0.5.25/claim.yaml:2–36`), and the inherited dossier places the claim under `claim/` (`dossier.py:135–159`). The generic command also describes `NOT_REPRODUCIBLE` in terms of an unsuccessful procedure, which does not accurately describe C1's verified checksum mismatch.

Using it unchanged cannot satisfy the intended notice. Changing the shared implementation is excluded.

**Rule:** `docs/right-of-reply.md:46–59`, C-31 and option C's exclusion of `src/` changes.

**Smallest fix:** Specify a phase-local, privately prepared English draft using the sealed C1 dossier and actual Zenodo identity, satisfying every substantive requirement of item 4. Require the maintainer's explicit approval of this procedure and preserve the two separate sending approvals. No invented arXiv metadata.

## Non-blocking findings

**N1. Historical hash references, lines 36–40.** The old `evidence.json` contains neither the run-log digest nor RERUN-V0525's digest. Identify their baseline explicitly, using `docs/validation/v0.5.25/gate/prompt.md:13–15`, and identify `96f8ddf4` as the commit of the historical execution tools.

**N2. C-11, lines 40–46 and 85–88.** Explicitly state that the historical audit, matcher and private transcription satisfy C-11 through the locked evidence index and verified immutable references. This avoids an unnecessary demand for direct copies.

**N3. C-09, line 86.** Historical correspondence evidence is reusable, but the retained numeric evaluator protections still need their applicable synthetic regressions. F6 was corrected in `compare/run_c1.py:57–91`, outside the unchanged `c1.py`.

**N4. R11, lines 67–68.** The proposed protection is implementable. Add deterministic generation, a fresh phase claim ID and an exact approved attachment inventory, as consultation lines 54 and 139 require.

**N5. R12, lines 69–70.** Require the receipt to retain both root-file identities and individual comparison results, including when the source scan fails. Preserve the separate checkout and running-installation checks accepted under F9.

**N6. Approval inventory, lines 89–90 and 121–124.** Explicitly retain C-13's opening decision, Claude review authorization with purpose, number and cost, and separate publication approval. Approval of public wording alone does not authorize publication.

**N7. Inherited deadlines, lines 85–88.** Map the old conditions' `(c)` close to the new `(d)` close, and retire `(P1)` wherever the prerequisite is historical. Otherwise the inherited checklist uses ambiguous checkpoint names.

**N8. Prior disclosure, lines 21–22.** Retain the historical fact that F10 and F11 changed `src/` beyond PACK-V0525, together with their subsequent acceptance in CLOSE-V0525 item 6. The four literal limits labels themselves are correct.

**N9. Reproduction, line 58.** Replace “writes nothing” with “writes no dossier or certification.” The inherited reproduction command runs the comparator into a fresh working directory before discovering whether its outputs are complete.

**N10. E4 admission, lines 77–79 and 127.** Explicitly replace the old E3b log prerequisite in `execute.py:80–88` with verification of the locked historical reference. Remove its dependencies on the obsolete E2b dispatcher while retaining the E4 argument list and output comparison.

## Evidence independently checked

| Check | Result |
|---|---|
| HEAD and `origin/main` | Both `c685c6fe943d4b23e6851bfdc7c82867bbd571c4` |
| Draft SHA-256 | `a52cf8acfa7dac87422ba73f52ed6ac59cb1d0007cde76e1b56e556d21e850fa` |
| Charter length | 132 of 150 lines |
| Inherited conditions | 36, cited SHA-256 correct |
| Historical limits labels | All four literal matches |
| Historical evidence index | Cited SHA-256 correct, 10 of 10 public records matched |
| E1b | 54 IDs, 8 equivalent and 46 justified translations |
| E3b | 54 matching IDs, no recorded unresolved row |
| Final human reads | 54 PDF and 58 script affirmatives |
| Manifest correspondence | No differences in the compared recorded expressions, predicates, scales or printed values |
| E2b inventory | All 11 historical paths and digests matched |
| Freeze-review evidence | All 11 indexed file hashes matched |
| Historical G1–G3 reproductions | Seven cases present in JUnit XML, all demonstrating the historical defects |

**E4 can pass as defined at the input-checking level.** E2b's output and `expected_inputs.json` share Git blob `a6aab1fc9687f18b415416f785f50feaa5c54178`. The unchanged `inputs.py:177–224,255–263` uses the supplied manifest path and records the pins' raw digest. Keeping the old path label inside `pins.json` is therefore correct.

G1's normalization rule and the proposed local R11/R12 protections are buildable without changing `src/`. Historical evidence reuse is defensible subject to the required private verification.

## What I could not check

- The private transcription's actual bytes, the author's repository, preprint or real checksum-file format.
- Execution of E4, C1, synthetic regressions, lock verification or dossier reproduction.
- Live GitHub approvals, hosted CI or delivery information.
- The implementation of v0.5.26, which does not yet exist.

I made no file changes, executed no scientific code and evaluated no manifest expression. The phase remains unopened.