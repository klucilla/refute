NOT APPROVABLE (11 blocking)

**Path 1 is viable under the existing rules.** The charter can dispense with the recorder, automatic admission and reconstruction of interrupted executions. It must preserve sufficient evidence of conduct, authorization, order and completion.

V1 is defensible as a named scientific rerun. Its reason, trigger and single-use restriction are substantially correct. Sealing C1 first and prohibiting substitution preserve one authoritative measurement. The remaining problems concern the execution procedure, evidence and failure handling.

I reviewed all 148 lines of the draft at `54dbcbdbd4f01fe6ee9e066e1e48d128915f13ea`, against both consultation answers, the governing rules, all 36 conditions and the historical implementation.

## Blocking findings

### B1. The historical B1 correction still permits deletion outside the project

**Charter lines 57–58, 83, 112–113.**

The correction at `54dbcbdb` removes `git clean -ffdx`, but `remove_inside()` establishes containment only within the supplied temporary directory.

`tests/test_v0526_run.py:869–887,1042–1056,1067–1071` still uses pytest temporary directories. The regression test itself creates and deletes files there. CI invokes pytest without establishing a project-contained temporary root (`.github/workflows/ci.yml:240–247`).

The previous review explicitly established this distinction in `docs/validation/v0.5.26/round-review-2/answer.md:7–12` and `errata.md:37–39`.

**Consequence.** A test-bearing opening push can execute prohibited deletion again. The charter incorrectly declares the entire finding resolved.

**Rule.** `CLAUDE.md:312–315,477–480,530–534`, C-04 and C-05.

**Smallest fix.** Declare B1 partially corrected. Require project-contained allocation and guarded deletion before any subsequent operation that executes these fixtures. The existing `cache_test_dir()` in `tests/conftest.py:95–105` provides a solution without changing CI.

### B2. Keeping `compare/verdict.py` unchanged omits the fifth mandatory label

**Charter lines 14–20, 43, 83.**

`calibration/v0.5.26/compare/verdict.py:32–69` defines `LIMITS` and `LABELS` with exactly four earlier attempts. `c1_verdict()` emits those labels at lines 92–100.

The generator, dossier and recount also consume those constants (`gen_claim.py:83–88`, `dossier.py:75–89,180–185`).

**Consequence.** The prescribed unchanged file produces a result without v0.5.26's mandatory limits label. This recreates the substance of historical F8.

**Rule.** `ROADMAP.md:37–43,129–131`, `CLAUDE.md:134–135`, C-03.

**Smallest fix.** Preserve the verdict algorithm and precedence unchanged. Permit the metadata constants to be updated with the fifth literal label. Require all five labels, disclosures and declared qualifications in every result-bearing artifact, including successful recount receipts.

### B3. The new log does not guarantee the required execution record

**Charter lines 47–52, 93–95, 144.**

The charter requires before-entries and after-entries, but its specification of their contents is insufficient. C-28 permits a public after-entry containing only exit status, elapsed time, completion and equality flags.

Consider a C1 child that exits successfully after producing observations, followed by an interruption before the logger writes its after-entry. Alternatively, consider an interrupted invocation with partial outputs and no final coverage.

Neither case has a specified procedure that preserves the mandatory outcome and provenance record. The successful case also conflicts with the requirement that the immediate seal include C1's after-entry.

**Consequence.** An execution can be consumed without a compliant record, or a finished execution can be treated as incomplete because its logging failed.

**Rule.** `CLAUDE.md:128–130`, `docs/right-of-reply.md:17–21`, C-24, C-25, C-29 and C-39. The Codex consultation explicitly identifies the required fields at `codex-answer.md:113`.

**Smallest fix.** Require:

- A durable, machine-timestamped before-entry containing the question, command, choices, approval, K, D, input identities and effective environment.
- A corresponding outcome with provenance, coverage, failures, interruption information and output identities, using a private record referenced by a public commitment where embargo requires it.
- An explicit stop for missing or torn entries, with append-only incident recording, no inferred non-start and no automatic retry.
- A phase report linking the log.

A logging failure after demonstrated completion remains a sealing/evidence failure. No reconstruction state machine is necessary.

### B4. The prohibition on using the log as evidence contradicts the order requirement

**Charter lines 47–48, 55–56, 67–71, 89, 118–119.**

The charter says that the log is never evidence for a criterion. It also says V1's before-entry proves the order.

Consider a valid K, complete C1 and identical V1 packages, but a recorded E4 under another lock, or a C1 execution timestamp preceding the lock's publication. Git ancestry and byte equality can still pass.

The historical freeze demonstrated the analogous problem in `docs/validation/v0.5.26/freeze-review/freeze-answer.md:19–68`.

**Consequence.** The packages can satisfy the scientific checks while the evidence contradicts a mandatory prerequisite. Git establishes commit ancestry and publication history, but cannot establish local execution chronology by itself.

**Rule.** `ROADMAP.md:20–26`, `CLAUDE.md:102–110,128–130,144–148`, C-15 and C-33.

**Smallest fix.** Restrict the prohibition to automatic admission, interrupted-run classification and scientific verdict calculation. Require the operator and independent gate to verify the ordered execution records against approvals, the K push receipt, E4's actual output identity and the pushed seal.

Missing essential order evidence makes the affected criterion unverifiable. An established order or approval breach invalidates the affected result.

### B5. E4 leaves the prescribed C1 checkout inconsistent with its own lock

**Charter lines 34, 67–71, 87, 89.**

The unchanged `inputs.py:247–265` writes `inputs.json` into its working directory. The stated command uses bundle-relative names, so that directory is the bundle.

The historical lock check rejects any additional file in that directory (`compare/bundle.py:273–278,293–315`). The previous procedure therefore recreated the clean clone after E4 (`calibration/v0.5.26/README.md:54–61`).

The new charter specifies C1 in the same clone without establishing how the E4 output leaves the locked inventory.

There is a second path ambiguity. Executing the stated C1 command from the bundle makes `--out run` create another directory inside the locked bundle. `run_c1.py:268–269,320–326` then detects its own output as a bundle change.

**Consequence.** A correct E4 can prevent C1 from starting. Alternatively, both comparisons can produce matching, artificial `INCONCLUSIVE` results because their own output directories changed the bundle.

**Rule.** C-11, C-15, C-22, C-36 and `CLAUDE.md:86–87,119–123`.

**Smallest fix.** Specify exact working directories. Preserve E4's output outside the execution checkout and restore or recreate the clean K checkout before (b2). Run C1 and V1 from their respective clone roots with `calibration/v0.5.27/compare/run_c1.py --commit K --lock-sha256 D --repo R --out run`.

Require the effective interpreter and environment to match across both comparisons.

### B6. Removing admission also removes E4's effective locality protection

**Charter lines 41–43, 57, 65–68, 90.**

The historical `_admission()` performs two distinct jobs. It interprets execution history and checks input locality.

`check_bundle.py:166–170` calls `bundle.local_repository()` and `bundle.local_path()` before E4. These functions refuse redirected paths, remote drives and repositories that redirect Git elsewhere (`compare/bundle.py:106–161`).

The unchanged `inputs.py:51–54,74–87,165–174,219–220` does not independently provide all those guarantees.

A cached PDF path redirected through a junction, for example, can reach another location despite its apparently local spelling.

**Consequence.** Removing admission wholesale can permit E4 to access a source outside the approved local cache or violate offline operation. The D1 fix concerns bundle inventory and does not replace this protection.

**Rule.** C-18, the charter's offline and cached-input restrictions, and `CLAUDE.md:144–148`.

**Smallest fix.** Explicitly retain the stateless locality checks for R and F before E4 and for R before each comparison, including redirected components, repository indirections and remote drives. Remove only the execution-history decision.

### B7. Criteria 1 and 2 lost their required zero-tolerance justification

**Charter lines 116–119.**

Both criteria require 54 of 54. The draft omits the reason for requiring zero unresolved rows.

The previous charter supplied it expressly at `docs/plans/v0.5.26-charter.md:115`.

**Consequence.** The proposed charter contains zero-tolerance scientific targets without the justification the governing charter rule requires.

**Rule.** `CLAUDE.md:98–100`, C-02.

**Smallest fix.** Restore the sentence explaining that one incorrectly established number or predicate would place a wrong comparison under the lock.

### B8. The failure table leaves lock and pre-execution failures ambiguous

**Charter lines 49–50, 118, 124–128.**

Three materially different states are insufficiently separated:

| State | Required treatment |
|---|---|
| K demonstrably has the wrong parent or additional changes | Criterion 3 unmet |
| K or its publication order cannot be established | Criterion 3 unverifiable |
| K and its order are established, but the clone, environment or subsequent check fails before E4 or C1 | Criterion 3 stands, subsequent unexecuted steps recorded accordingly |

Line 126 combines the first two outcomes without assigning them. Line 127 omits the third state's failures outside E4 itself.

In addition, section 5.3 includes a non-start in the incomplete-C1 rule. Applied literally after a failed E4, that conflicts with line 127's “not run” and “no verdict”.

**Consequence.** A valid historical lock can be incorrectly marked failed, or an unattempted C1 can receive a private scientific classification.

**Rule.** `CLAUDE.md:98–101`, `ROADMAP.md:20–26`, C-15 and C-33.

**Smallest fix.** Restore the distinctions in `v0.5.26-charter.md:121–124`. Apply section 5.3 only once the designated C1 attempt has been consumed under section 5.2. Give prerequisite failures precedence over downstream failure rows.

### B9. V1's failure states and annex verification are incomplete

**Charter lines 49–56, 70–74, 92–95, 119, 130–131.**

Section 5.3 defines completion for C1 only. V1's equality predicate requires valid files but does not explicitly require an uninterrupted, self-terminated execution with exit code zero.

Consider these cases:

- V1 finalizes the four matching files and subsequently times out or exits unsuccessfully.
- V1 succeeds and equality is established, but creating or pushing its annex manifest fails.
- V1 produces no package, so the expected successful equality receipt cannot be produced.

The second case satisfies neither failure row 130 nor row 131. The third leaves the instruction to retain V1's annex underspecified.

The recount also checks an equality receipt without expressly requiring reconciliation of both authenticated packages against their respective pushed hashes.

**Consequence.** Criterion 4 can receive inconsistent treatment, or the procedure can reach a state with no registered continuation.

**Rule.** `CLAUDE.md:98–101,285–288`, `docs/right-of-reply.md:22–40`, C-23, C-29, C-33 and C-38.

**Smallest fix.** Apply the same positive completion predicate to both executions. Compare V1 against the sealed original. Require the recount to verify the pushed annex commitment, its inventory and its correspondence to the sealed core and equality receipt.

Any incomplete V1, mismatch, missing verification evidence, annex failure or failed annex push makes criterion 4 unverifiable, criterion 5 not run, with no replacement result and no automatic third execution. Preserve whatever evidence exists.

### B10. The draft grants criterion 4 to an `INCONCLUSIVE` package even when the recount fails

**Charter lines 55–56, 113, 119, 131, 136.**

Line 119 requires a successful recount. Line 131 makes a failed recount unverifiable. Line 136 independently states that a complete, sealed, V1-equal `INCONCLUSIVE` package meets criterion 4.

A sealed pair with matching outputs and a contradictory authoritative `verdict.json` satisfies the latter description while failing the mandatory recount.

There is also a legitimate incomplete-observation case. The historical verifier permits a complete `INCONCLUSIVE` package containing properly accounted error rows (`compare/effective.py:129–146,182–191`). Such rows may have no observation or verified input. Line 55 currently requires both for every row.

**Consequence.** The charter can accept an unauthenticated inconclusive verdict or reject a properly established one.

**Rule.** C-20, C-21, C-35, `CLAUDE.md:39–41,98–101` and the historical F4 correction.

**Smallest fix.** Require every *completed* row to have its verified dependencies and consistent observation. Require errors, missing inputs and counters to reconcile. State that an `INCONCLUSIVE` verdict meets criterion 4 only when **all** of criterion 4's requirements, including the successful recount, hold.

### B11. A late archive failure incorrectly invalidates criterion 5

**Charter lines 120, 132–133.**

Suppose both approved communications were sent and recorded correctly, and the complete reply annex independently establishes their dates, deadline, draft digest and original sealed-core hash.

The close-time archive recheck subsequently fails.

Line 133 assigns criterion 5 unverifiable automatically, together with criterion 4. The notification evidence may remain intact and independently sufficient.

The same combined row permits a new annex in response to a core failure, although replacing an annex cannot repair a damaged sealed core.

**Consequence.** A completed notification criterion is incorrectly invalidated, and a remedy intended for annex defects is offered for immutable-core failure.

**Rule.** `CLAUDE.md:98–101`, `ROADMAP.md:20–26`, `docs/right-of-reply.md:17–26,90–95`, C-29, C-31 and C-33.

**Smallest fix.** Restore the separate cases from `v0.5.26-charter.md:130–131`. A reply-annex defect affects criterion 5. A failed core recheck affects criterion 4, with criterion 5 assessed from its own evidence. Both stop publication.

## Non-blocking findings

**N1. Opening approvals, lines 67, 105, 139–141.** Explicitly include E4, the interruption treatment, C-13 and Claude advisory authorization with purpose, number and cost in OPEN-V0527. The previous opening's items 1, 3 and 5 provide suitable precedents.

**N2. Publication approval, lines 140–146.** List each publication as a separate stop from approval of its wording, as `open-v0526-body.md:42` did. The standing requirement remains applicable.

**N3. Seal terminology, lines 51–52.** Specify the deterministic archive, per-paper and combined commitments, and the immediate push of each `ANNEX.json` digest. The existing `src/refute/core/seal.py:5–21,237–246` supports these operations.

**N4. Caps, lines 94, 107–110.** The arithmetic for 2.4 CPU-hours is correct for three intervals of 120 seconds across 24 CPUs. Document how the bound covers the logger, subprocesses, initialization and timeout cleanup, and require a stop if the remaining resource allowance cannot be established.

**N5. Disk accounting, lines 109–110.** Include the fixed cached inputs, temporary files, retained outputs, dossier, archives and verification annex in the conservative peak bound, alongside both clones. The historical accounting included fixed inputs explicitly.

**N6. Disclosure, lines 23–26.** State expressly that the claim also carries the disclosure and that CLOSE-V0525 item 6 accepted F10 and F11. Preserve the subsequent v0.5.25 readings and the historical wrong-thread qualification where relevant.

**N7. Historical evidence, lines 30–38.** Name `96f8ddf4` as the source commit of the twelve historical tools and clarify that the transcription and retired tools satisfy C-11 through the locked evidence index. The current historical `evidence.json` already provides these identities.

**N8. C-37, line 98.** V1 executes the comparator, whereas the historical one-command reproduction also constructs a dossier. Specify that the synthetic suite tests the full reproduction command and that V1 supplies the independently reproduced scientific outputs without authorizing an additional execution.

**N9. Reply handling, lines 145–146.** Preserve the procedure for an author-demonstrated Refute error, including the unchanged original verdict, separately approved new claim and neutral sealed rerun authorization (`docs/right-of-reply.md:63–70`).

**N10. Freeze review, lines 102–104.** Explicitly distinguish the initial frozen commit from the final verified correction commit. The 60-line stop must not grant another correction or delta round, and full CI and the lock must use the exact final verified commit.

**N11. Embargo, lines 94 and 144.** Define an allowlist of neutral public fields and test that opposite scientific outcomes do not expose result-dependent content through logs, errors or paths. Keep the required seal commitments distinct from private output digests.

**N12. Failure continuations, lines 124–136.** Clarify that a limits-only gate remains mandatory, that the gate itself closes nothing, and that a later approved execution also requires sufficient caps and any applicable charter amendment. Preserve the pause rule when the lock is not reached.

## Evidence independently checked

| Check | Result |
|---|---|
| HEAD and local `origin/main` | Both `54dbcbdb` |
| Draft SHA-256 | `b8adc505a939b6b74f5d1e40c8c7accd5165db1fa5539f915fa57b44a2483eaa` |
| Charter length | 148 of 150 lines |
| Conditions | All 36 present exactly once, cited SHA-256 correct |
| Earlier attempts | All five literal labels and closing comment identifiers match ROADMAP |
| Historical records | 13 of 13 hashes matched |
| Historical tools | 12 of 12 matched at their recorded source commit |
| Historical tool inventories | 36 of 36 entries matched across E1b, E2b and E3b |
| Carried files | Five matching Git blobs |
| E2b and `expected_inputs.json` | Identical Git blob |
| Historical IDs | 54 distinct matching IDs in the manifest, E1b and E3b |
| Human reads | 54 PDF and 58 script affirmative records |
| Protected trees | No differences from `703914d3` in `src/`, dependencies, workflows or hook configuration |

The historical evidence reuse is justified, subject to the required private verification. C-10's retirement is sound with the replacement baseline check. The local R11 and R12 protections remain implementable.

**I found no inherent need to change `src/`, dependencies, CI or lane rules to implement path 1.** The existing replicate pack supports locked external scripts, and the existing sealing machinery supports a separately committed verification annex. The outstanding fixture correction can be made within the tests.

## What I could not check

- The private transcription, author's repository, preprint, actual checksum format or cached scientific inputs.
- Live GitHub approvals, remote branch state, hosted CI execution or delivery of author communications.
- The future logger, comparator integration, V1 equality check, resource bounds, seal and recount implementation.
- Actual scientific outcomes or runtime behavior.

This was one independent, read-only pass. I changed no files, ran no scientific code, evaluated no manifest expression and opened none of the prohibited material. No phase is open.

