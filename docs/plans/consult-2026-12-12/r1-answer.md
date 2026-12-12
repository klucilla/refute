# C1 consultation, round 1

**Recommendation: change the approach.** Keep the scientific scope of C1, retire the Windows launcher, and retain the genuinely necessary safeguards. I would prefer a simplified local, offline execution over option B as presently designed. A corrected option B remains a viable alternative.

The immediate priority is establishing that the 54 comparisons represent the published claim faithfully. Moving the comparator to another machine does not establish that.

## Review basis

I verified the following locally.

- HEAD is `966d03d3a7233a5fce2096c0806bad2ad18e6bbd`.
- All 14 supplied SHA-256 values match.
- The bundled lock-spec matches the document in `docs/plans/`.
- The two revalidation CSVs are byte-identical, with 54 distinct expected IDs, 54 distinct cited script lines and 54 `unchanged` records.
- No phase is open, as recorded in `ROADMAP.md:92-95`. The consultation erratum resolves the earlier discrepancy.

I read the requested documents, the calibration bundle and relevant cited records. I made no changes, ran no repository code and used no network.

**Evidence limitation:** the pinned PDF, extracted page text, author's commit and author's script blob are unavailable in this clone. I can adjudicate the recorded findings, inspect the implementation and propose verification methods. I cannot certify the actual printed exponent or the semantic fidelity of all 54 expressions.

For brevity, the following references use these abbreviations.

| Reference | File |
|---|---|
| Rules | `CLAUDE.md` |
| Roadmap | `ROADMAP.md` |
| Reply | `docs/right-of-reply.md` |
| A1, A2, R0 | Corresponding files in `docs/plans/consult-2026-12-11/` |
| Charter | `docs/plans/v0.5.24-charter.md` |
| Spec | `docs/plans/v0.5.24-lock-spec.md` |
| R3 | `docs/plans/v0.5.24-lock-spec-review/r3-answer.md` |
| Open, Decide, Close | Respective decision records in `docs/validation/v0.5.24/` |
| Bundle paths | Relative to `calibration/v0.5.24/` |

---

# 1. Diagnosis

## 1.1 Where the three phases stopped

| Phase | Review history | Actual stopping point | Principal cause |
|---|---|---|---|
| v0.5.22 | Lock-spec 7/6/5/6/2 blockers, then five freeze blockers | **Freeze review** | A combined execution architecture covering additional claims, author-code containment, attribution and synthetic admission. |
| v0.5.23 | Lock-spec 7/7/6 blockers | **Lock-spec budget** | C1 isolated successfully, but provenance, interrupted execution, resource accounting and printed-number matching remained defective. |
| v0.5.24 | Lock-spec 12/10/8 blockers | **Lock-spec budget** | The replacement launcher accumulated new enforcement and recovery obligations. The first execution's lock binding remained incomplete. |

Sources: `ROADMAP.md:141-162,218-234,302-325` and `docs/plans/v0.5.22-charter-review/README.md:182-205`.

### v0.5.22

The original phase attempted substantially more than the read-only C1 comparison.

Of the five final freeze blockers, four concerned C2, C3 or C4. The remaining finding concerned the synthetic gate preceding execution of author code.

Removing these claims and their execution machinery was therefore a sound intervention. The v0.5.23 charter correctly explains why all five freeze findings ceased to apply to the narrower scope.

Evidence: `docs/backlog/v0.5.22-freeze-review-findings.md:18-65`, `docs/plans/v0.5.23-charter.md:33-35`.

### v0.5.23

The narrower design exposed two independent problems.

- **Scientific correctness:** incomplete provenance, potentially different bytes checked and evaluated, and loss of the exponent sign.
- **Execution administration:** premature verdict assignment, torn ledger records and unsupported resource bounds.

The final six blockers divide evenly between these two groups.

Evidence: `docs/backlog/v0.5.23-lock-spec-findings.md:14-23`.

### v0.5.24

The project replaced the previous budget implementation with an externally controlling Windows launcher. It also adopted Convergent reviews.

The opening nevertheless carried four unresolved charter findings into the lock-spec as explicit requirements, including the CPU and disk guarantees. The subsequent decision required bounded writes by construction.

This made the implementation responsible for proving properties involving operating-system scheduling, process termination, interrupted recovery and archival consistency.

Evidence: `Open:9`, `Decide:5-19`, `Charter:57-71`, `Spec:209-305`.

The recorded stop was correct under the approved procedure. There was no remaining lock-spec round, no freeze review and no lock.

## 1.2 Where I agree with A1

I independently recounted A1's classification table. Its arithmetic holds.

| A1 measurement | My recount |
|---|---:|
| Findings in the selected reviews | 101 |
| Enforcement machinery | 50, 49.5% |
| C1 verdict risks | 21, 20.8% |
| Findings after first rounds | 60 |
| Classified as introduced by earlier fixes | 42, 70% |
| v0.5.24 later findings classified that way | 16 of 18, 88.9% |

Evidence: `A1:14-20,149-184`.

I also independently checked the historical Git blobs.

| File | `72e6b547` | `e3f63d7d` | `d89fceab` |
|---|---:|---:|---:|
| `launch.py` | 620 | 1,161 | 1,431 |
| `compare/c1.py` | 362 | 362 | 362 |
| `compare/verdict.py` | 62 | 62 | 62 |

The comparator and verdict files have identical Git blob identities across those three revisions.

This strongly supports `A1:186-194`. The implementation effort was moving away from the comparison itself.

I also agree with the principal conclusion at `A1:222-232`. Repeating the same launcher design with another three-round budget has poor prospects.

## 1.3 Where I disagree or qualify A1

| A1 reference | My assessment |
|---|---|
| `A1:4-5,14-20` | The counts are correct within the selected sample. They are classifications of review findings, with recurring issues and subjective categories. They do not establish 101 independent root causes. |
| `A1:7,210` | An approved charter promise can bind a phase. However, “any crash or stall scenario” is too broad. The blocking rule explicitly requires a **concrete, plausible** scenario or missing required evidence. |
| `A1:211` | I disagree that the external-measurement clause defeats proportionality. It prevents incomplete accounting from being presented as complete evidence. It does not prescribe a watchdog, reservation ledger or mathematically absolute bound against every failure combination. |
| `A1:212` | Delta rounds narrow what the reviewer actively examines. They cannot guarantee a shrinking number of blockers when a revision introduces substantial new behavior. |
| `A1:218` | The gate's treatment of an accounting slip does not license knowingly exceeding an approved cap. The distinction is between an accounting error and a breach of authorized scope. |
| `A1:219` | The unconditional Drive-copy mechanism is removable. However, four outputs individually bounded at 4 MiB do not prove that every potentially relevant archive is below 5 MB. The actual archival unit must be identified. |
| `A1:227` | The recorded Windows limitations establish that the chosen mechanisms do not prove the promised guarantees. They do not establish general infeasibility of C1 or of every local approach. |
| `A1:228` | The reported 1.202 seconds is the combined CPU consumption of three preliminary checks. The real C1 comparator never ran. Its actual cost remains unmeasured. |
| `A1:8,236` | I disagree that the remaining verdict risks can be reduced to two. G-3 remains a provenance defect, and the independent expression audit is still missing. A2 correctly identifies the latter at lines 191-196. |

There is another important qualification. Convergent reviews first applied to v0.5.24 (`Charter:3-5`). They cannot be the historical cause of the earlier two failures, although they provide an appropriate framework for interpreting the pattern.

## 1.4 Root cause

The recurring mechanism is:

1. A charter makes a stronger operational promise than the scientific question requires.
2. A review correctly identifies where the implementation falls short of that promise.
3. The fix adds state, processes, files or exceptional paths.
4. Those additions create further reviewable failure states.
5. The finite review budget expires before the complete artifact becomes approvable.

A separate pattern exists in the scientific verification. Successive corrections to substring matching handle individual counterexamples without establishing a reliable definition of a complete printed number.

**Both patterns must be addressed.** Removing the launcher alone will leave the second one intact.

---

# 2. Adjudication of R3-B1 through R3-B8 and G-2

## 2.1 Applicable standard

The central rule is `CLAUDE.md:156-160`:

> A finding blocks if it identifies an established breach, a missing prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible scenario in which the artifact as written would produce a wrong verdict or criterion status or breach an applicable rule.

The proportionality rule at `CLAUDE.md:180-183` says:

> Machinery is sized to what runs: the simplest check that satisfies the applicable sandbox, data-access, confidentiality, machine, dependency, approval and cap rules.

And `ROADMAP.md:21-23` says:

> Resource accounting and record-keeping are never an exit criterion: a slip is an erratum, listed in the report.

These rules must be applied together.

I distinguish findings that genuinely blocked **the approved v0.5.24 design** from requirements that should survive into a simpler design.

## 2.2 Individual adjudication

| Finding | Judgment | Binding basis and assessment | Does B remove it? |
|---|---|---|---|
| **R3-B1** | Genuine historical blocker. Disproportionate as a standing requirement. | Charter:65-68 promises limits that “end a job at **5 minutes** per check, **15** per run.” Open:9 explicitly carries B10. `launch.py:600-604,937-987` leaves the launcher holding a handle after resume. The termination trials establish observed behavior, not the promised upper bound. | **Partly.** Removes the Windows guard. B still has to substantiate its hosted timeout and CPU cap. |
| **R3-B2** | Genuine historical blocker. | Spec:245 states that `not_gone` is “a stop.” Rules:122-123 requires approval before every rerun. `launch.py:621-639,1326-1369` permits a nonterminal accounting snapshot to become a recoverable, potentially eligible run. | **Yes**, for that recovery mechanism. A failed or ambiguous hosted attempt must still stop further execution. |
| **R3-B3** | Genuine evidence-integrity blocker. | Rules:129-130 requires “provenance, coverage and every outcome”. Reply:17-21 requires an immutable experimental core. `launch.py:980-983,1056` can inventory files while the drain threads remain active. | **Partly.** Removes those threads. Finalized output and log integrity remain necessary before sealing. |
| **R3-B4** | Genuine against the adopted disk decision. Its broader interpretation is excessive. | Decide:15 states “the frozen entry points write only named files of bounded size, which a static test checks”. `launch.py:77-81,1407-1427` still admits revalidation. The proof omits it. An unapproved invocation is already forbidden by procedure, so a universal authorization-enforcement subsystem is unnecessary. | **Partly.** Removes this launcher entry point. B retains a local revalidation whose resource scope must be addressed. |
| **R3-B5** | Genuine historical blocker. Disproportionate to retain. | Spec:159-166 promises checking every copy and maintaining the same destination across retries. `launch.py:1137-1163,1188-1204` does not establish this on every resume. Exposure to stale files is plausible. | **Yes**, if the special resumable Drive-close procedure is dropped and the standing archive rule remains satisfied. |
| **R3-B6** | Genuine charter-record defect. Disproportionate to retain as designed. | Charter:137-138 requires the remaining records to stay in the cache “and on the Drive (checked manifest).” `launch.py:1219-1229` excludes the plan and precedes creation of the close receipt. The effective outcome itself is archived, so the finding overstates that part. The receipt gap is real. | **Yes**, for the duplicate Drive record. The experimental core and verifiable public seal remain mandatory. |
| **R3-B7** | Genuine historical data-access blocker. | Charter:51-52 says “nothing is downloaded”. Charter:63-64 requires refusal of nonlocal input and object paths before starting. `launch.py:316-333,743-754` can inspect redirected Git metadata first. | **Partly.** B removes the zero-download promise for the hosted run. Its offline local check and authorized input scope still need protection. |
| **R3-B8** | **Genuine, fundamental blocker.** | Rules:236-237 states “Any edit after locking = TAMPERED.” Charter:105-108 requires a run under the pushed lock. `launch.py:880-922` records current bytes and compares them only on a rerun. `compare/effective.py:102-118,150-166` trusts the current configuration again. | **No, as drafted.** A clean checkout helps. Independent binding to the pushed lock, workflow and actual attempt remains necessary. |
| **G-2** | **Genuine, fundamental blocker for criterion 1.** | Charter:103-104 requires all expected IDs to be validated, with unresolved rows keeping the lock stopped. Rules:156-159 covers “unverifiable required evidence”. `revalidation/check_rows.py:107-132` checks the immediate neighbor only, while `pdf_pages.py:152-161` can insert line breaks. | **No.** A2's proposed whitespace correction is insufficient by itself. A complete-token method and accessible page evidence are required. |

The original findings are at `R3:5-19`. The gate's independent observation is at `docs/gates/v0.5.24-review-translation-en.md:25,36-38`.

### Important distinction

I would not retrospectively overturn the eight recorded blocking findings or the gate verdict.

The charter and subsequent decisions made the relevant promises applicable. Reviewers were entitled to check them. A different future design can eliminate those obligations where no standing rule requires them.

**G-2 establishes a false-acceptance path. It does not establish that C1-33 is actually printed incorrectly.** Its historical status must remain `UNVERIFIABLE`.

---

# 3. Adjudication of R0's 33 conditions

## 3.1 Classification standard

- **Necessary:** retain the substantive requirement, with proportionate evidence.
- **Excessive:** R0 prescribes additional machinery or proof beyond what the applicable rule and plausible failure require.
- **Unclear:** approval depends on a decision or factual distinction that the present record does not settle.

Some necessary conditions are specific to option B. They disappear if the hosted design is dropped.

These classifications concern R0 as prospective advice. R0 has no authority to amend the standing rules.

## 3.2 Phase authority and review

| ID | Classification | Reason |
|---|---|---|
| C-01 | **Necessary** | The historical close is now recorded. The remaining requirement is a new maintainer decision and authorization. Do not assume that three attempts automatically equal three formally designated correction rounds. |
| C-02 | **Necessary** | Approved charter, exact identity, scope, stops, caps and dated amendments. Rules:83-101. |
| C-03 | **Necessary** | The earlier exposure authority was phase-specific. Establish the direct-replication basis afresh, cite earlier attempts and carry applicable disclosures and limits. |
| C-04 | **Necessary** | Preserve the review scope, budgets and outstanding blockers. A short applicability table suffices for removed components. |
| C-05 | **Necessary** | The stated defect must actually be demonstrated before and after a fix where feasible. Documentary evidence remains valid for procedural issues. Rules:161-167 does not demand a synthetic test for every requirement. |

## 3.3 Preregistration and the 54 checks

| ID | Classification | Reason |
|---|---|---|
| C-06 | **Necessary** | Revalidation yields previously recorded row outcomes. Approve the named rerun explicitly, including its procedure and trigger. Fix G-3 prospectively. |
| C-07 | **Necessary** | Complete numeric-token verification is essential. Unrestricted whitespace removal is inadequate. |
| C-08 | **Necessary** | The evidence must permit independent inspection of each claimed match. Retaining authorized private evidence is sufficient where redistribution is uncertain. |
| C-09 | **Necessary** | The implementation can faithfully calculate the wrong expression. The authority to use exposed material also depends on demonstrating that Refute did not select or alter the checks. |

## 3.4 Pack, bundle and lock order

| ID | Classification | Reason |
|---|---|---|
| C-10 | **Necessary** | The proposed pack is required for the chosen lock mechanism. The present patch accepts only a local runner and requires a launcher. Its schema must match the selected design. |
| C-11 | **Necessary** | Every operative input, script and definition must be bound to the lock. Raw-byte equality is appropriate where generic verification normalizes text. |
| C-12 | **Necessary** | Verify the dependency baseline and apply the prescribed cooldown and full-CI gates to actual changes. No repeated approval of unchanged dependencies is required. |
| C-13 | **Unclear** | Offline scientific tests are mandatory. The status of network-dependent CI setup remains a standing conflict between the literal rule, gate protocol and prior phase-specific decision. |
| C-14 | **Necessary** | Fresh freeze review, exact verified commit and exact-SHA full CI are explicit requirements. |
| C-15 | **Necessary** | Separate lock and execution decisions, a pushed receipt and a deterministic intervening verification preserve preregistration order. No artificial selection procedure is needed for a fixed target. |

The outstanding C-13 issue deserves explicit attention. Rules:284 says:

> Unit tests and CI must NOT depend on the network.

The gate protocol, `.claude/commands/gate-review.md:54-56`, also says:

> CI has no network-dependent step

Open:23 supplied a decision for v0.5.24. Close:28 retained the project-wide finding. A new phase should settle the applicable interpretation before relying on that CI evidence. It cannot silently redefine the standing rule.

## 3.5 Hosted workflow and input integrity

| ID | Classification | Reason |
|---|---|---|
| C-16 | **Necessary** | A private workflow can execute different instructions while making the expected assertions. Independent workflow and attempt identity are required for B. |
| C-17 | **Necessary** | Establish approved execution software, actions, permissions and the absence of author-code execution. Record the effective environment. An immutable operating-system image is unnecessary unless specifically promised. |
| C-18 | **Necessary** | Define the exact authorized execution order and input source. Separate local revalidation from hosted evaluation. Verifying unrelated author-repository objects need not be added as a standing obligation. |
| C-19 | **Necessary** | The actual evaluated bytes must be the bytes that passed verification. The existing single-buffer approach is proportionate. |
| C-20 | **Necessary** | Prevent Refute failures and ambiguous checksums from becoming evidence against the author's artifact. |

A practical incompatibility already exists in B. The inherited `inputs.py:226-245` requires `--pdf` and writes `inputs.json` into its working directory. A2:125-130 specifies neither the hosted PDF source nor the separation of that generated file from the locked input inventory.

This needs a deliberate design decision.

## 3.6 Verdict, coverage and execution evidence

| ID | Classification | Reason |
|---|---|---|
| C-21 | **Necessary** | Freeze complete coverage and verdict semantics, including mixed failures and numerical validity. |
| C-22 | **Necessary** | A definitive verdict requires verified input and output provenance and binding to the authorized execution. |
| C-23 | **Necessary** | Finalization and publication of incomplete packages must be impossible through the supported path. Existing fresh-directory and rename techniques are sufficient building blocks. |
| C-24 | **Necessary** | A known non-start, a started incomplete comparison and an uncertain start have materially different consequences. An unresolved attempt cannot authorize another execution. |

## 3.7 Caps and stops

| ID | Classification | Reason |
|---|---|---|
| C-25 | **Necessary** | Count actual attempts, including failures, and retain the time box and approval stops. A hosted attempt history or one local execution record can establish this without a new reservation service. |
| C-26 | **Necessary** | State defensible caps, their scope and how each is checked. A2's disk capacity does not establish cumulative downloads. Do not turn this into an unconditional requirement for crash-proof enforcement. |
| C-27 | **Necessary** | B explicitly requires a zero-cost account configuration. Confirm the relevant controls and available allowance before relying on that condition. It is specific to B. |

## 3.8 Records, embargo and independent verification

| ID | Classification | Reason |
|---|---|---|
| C-28 | **Necessary** | Prevent disclosure through public metadata, error handling and artifacts. A small set of representative synthetic outcomes and inspection of actual publication paths is sufficient. |
| C-29 | **Necessary** | Preserve the append-only record, deterministic experimental core, immediate hash publication, annexes and retrieval evidence. |
| C-30 | **Excessive** | An independent gate and reproducibility evidence are necessary. Requiring a second complete, byte-identical cross-platform scientific execution is an additional charter ambition. It is unnecessary for the gate and cannot be assumed permitted there. |
| C-31 | **Necessary** | Retain the controlling reply procedure, human transmission and evidence. Distinguish sending from confirmed delivery, with delivery an additional requirement if the new charter adopts it. |
| C-32 | **Necessary** | Notification, independent gate and publication order apply to every outcome. Negative claims require the applicable waiting period. |
| C-33 | **Necessary** | Define consequences of failed criteria, preserve the historical record and prevent a missing prerequisite from being dismissed as bookkeeping. |

**Total: 31 necessary, one excessive, one unclear.**

That does not mean 31 separate software components or 31 separate test suites. Several conditions can be demonstrated by the same execution record, synthetic fixture, locked manifest or approval.

## 3.9 Missing or insufficiently explicit conditions

I would add six substantive conditions.

### C-34. Separate the author's checks from Refute's comparison policy

Record, for every row, whether the expression, predicate, precision and transformation originate in the author's script, the printed paper or Refute's interpretation.

A choice such as interpreting `6450` as three significant figures is consequential. It must be justified independently of the known outputs.

Evidence: `c1_manifest.csv:40,47,49`, `revalidation/check_rows.py:65-67`.

### C-35. Verify actual row semantics and the aggregate verdict

The effective verifier should validate allowed statuses, coverage arithmetic and consistency between row outcomes, integrity findings and the packaged verdict.

Currently `compare/effective.py:102-121,164-180` checks that statuses are strings and accepts a verdict dictionary containing a `verdict` field. It does not independently reconstruct the disposition from the recorded rows and integrity counters.

A valid hash proves the identity of that package. It does not prove that the package is internally correct.

### C-36. Preserve configuration identity through evaluation

C-19 covers author-file buffers. Extend the same principle to the manifest, pins and fixed input inventory.

`compare/run_c1.py:144-149,160,193` reads the manifest at multiple stages, including hashing configuration files after evaluation. A configuration change between these stages could undermine the evidence chain.

The simplest solution is an immutable execution snapshot or reading and validating each configuration buffer once.

### C-37. Establish a genuinely usable dossier

Rules:248-249 requires:

> Evidence dossier: verdict, scripts, data hashes, plots, environment lockfile. Reproducible with one command.

Define how the four comparator outputs become a dossier, how the authoritative verdict is represented and how `refute check-dossier` applies. Inapplicable material, such as plots for a numerical comparison, should be identified explicitly.

### C-38. Verify annex completeness against the public record

Reply:28-40 explicitly explains that an internally valid dossier can still omit or replace an annex.

Require comparison in both directions between the published annex hashes and the dossier's annex inventory. Ordinary internal verification alone is insufficient.

### C-39. Define the scientific execution boundary

A2 authorizes one local revalidation and one hosted run, but the latter contains scientific fetching, input checking and comparison.

Define whether those are stages of a single authorized execution, how failures before comparator start are recorded, and whether a subsequent input check would constitute a rerun.

The absence of a paper verdict does not mean that no scientific resources were consumed. Rules:64-68 applies.

---

# 4. The two verdict-level problems

## 4.1 C-07. Robust verification of printed numbers

### Why the existing matcher fails

There are three distinct weaknesses.

1. `check_rows.py:86-104` normalizes character sequences in ways that lose typography and numeric structure.
2. `check_rows.py:107-132` allows whitespace between matched characters but examines only immediate neighbors at the boundary.
3. `pdf_pages.py:135-161` creates line breaks based on PDF text operations. These breaks need not correspond to genuine separation of printed numbers.

Consequently, a line break can conceal an extra exponent digit.

The existing checker also uses membership tests for lists of printed tokens. For C1-09 and C1-10, both occurrences of `1` can be satisfied by the same recorded phrase, `"one with six"` (`check_rows.py:37-40,206-213`). The separate `"one with seven"` occurrence needs its own evidence.

### Proposed method

**Use a fixed, page-specific numeric transcription with deterministic token verification.** There is no need to solve arbitrary PDF interpretation.

#### Step 1. Establish the authoritative inputs

Before the authorized check, record the hashes of:

- The preprint and manifest.
- The author's script.
- The extractor, matcher and interpretation specification.
- The extracted representation, if already available.

The existing recorded script SHA-256 is available at `revalidation/revalidate-check3.json:11`. The earlier extraction digest is at line 14.

If the extraction format changes, generate the representation as the first stage of the approved procedure and record its identity before matching.

#### Step 2. Preserve the information needed for interpretation

For each relevant page, retain a deterministic representation containing:

- Original Unicode characters.
- Page and text-run identifiers.
- Glyph positions or bounding boxes where available.
- Baseline and superscript relationships.
- Whitespace and line-break information.

The current plain-text extractor is a useful locator. Its output alone cannot establish every typographical relationship.

Unknown glyphs, incomplete decoding and ambiguous reading order must produce `unresolved` for affected rows.

#### Step 3. Identify the actual occurrence

Each manifest row should reference a specific occurrence through the page, nearby prose, units, table location where applicable and a bounded window containing both neighboring contexts.

Find the occurrence independently of the expected numerical value.

Require one unambiguous occurrence. Shared passages are legitimate, provided each row identifies its own token or ordered token group.

#### Step 4. Parse complete numeric tokens

Represent a printed number structurally.

```text
sign
integer digits
fractional digits
multiplication or exponent notation
exponent sign
exponent digits
unit or percentage
source span
```

Apply a small, documented grammar.

- Preserve mantissa and exponent signs separately.
- Accept equivalent representations of a minus sign only in valid numeric positions.
- Recognize superscripts before compatibility normalization destroys their distinction.
- Preserve printed precision, including significant trailing zeros.
- Recognize approved thousands grouping.
- Check both ends of the numeric span.
- Treat ranges as two ordered signed numbers with an explicit separator.
- Give word-based numbers individual occurrence mappings.

A sign from a unit such as `s−1`, or a hyphen inside `7188-1606-1`, must not be treated as the sign of an unrelated value.

#### Step 5. Resolve whitespace using layout

Whitespace is evidence to interpret, not a universal delimiter.

A digit separated by a newline that belongs to the same exponent continues that exponent. An independently situated number in another table cell or sentence does not.

If both interpretations remain possible, return `unresolved`.

This handles G-2 without introducing the opposite error of joining every adjacent number.

#### Step 6. Require paired synthetic controls

These are proposed acceptance cases, not tests performed in this consultation.

| Page representation | Expected result for C1-33 |
|---|---|
| `8 × 10⁻⁵` | Match |
| `8 × 10⁵` | Unresolved |
| `8 × 10⁺⁵` | Unresolved |
| `−8 × 10⁻⁵` | Unresolved |
| `8 × 10⁻⁵⁰` | Unresolved |
| `8 × 10⁻⁵` followed by `⁰` on the next line, same exponent | Unresolved |
| `8 × 10⁻` followed by `⁵`, same exponent | Match |
| Correct number followed by a genuinely separate number | Match |
| Extra leading digit or decimal continuation belonging to the token | Unresolved |
| Ambiguous continuation | Unresolved |

Add equivalent paired cases for C1-43, percentage scaling, signed range bounds, grouped integers, repeated words and unrelated hyphens.

#### Step 7. Produce inspectable evidence

Each row's evidence should contain the source region, original glyph sequence, interpreted tokens, boundaries, expected tokens, applicable exception, outcome and reason.

The frozen evidence must be available to the independent reviewers. Merely committing its digest recreates the problem encountered by the previous gate.

### What a human must still read

At this scale, I recommend a **human visual inspection of all 54 rows** against the rendered pinned PDF.

There are only five referenced pages in the manifest: 1, 2, 3, 6 and 7.

Particular attention should go to:

- C1-33 and C1-43, both exponent representations.
- The eleven excerpt-boundary cases identified in `revalidation/README.md:50-51`.
- Word-based quantities, repeated quantities, percentages and ranges.
- Significant-digit interpretations for C1-39, C1-46 and C1-48.

The human certifies the source transcription and any documented interpretation. Deterministic code still decides the comparison outcome.

A2:149-150 proposes a narrower human read. Given the small scope, reading all 54 provides a better cost-to-evidence tradeoff.

---

## 4.2 C-09. Establishing that the expressions represent the author's checks

### What the present evidence establishes

The existing revalidation checks the cited script literal through a regular expression over up to three lines.

See `revalidation/check_rows.py:173-194`.

Its own documentation explicitly says that the expression column is never read (`check_rows.py:5-6`).

I classified the 54 manifest expressions by their visible dependencies.

| Expression source | Rows |
|---|---:|
| JSON output files | 33 |
| `candidates_final.csv` | 4 |
| Arithmetic using literals | 17 |
| **Total** | **54** |

The predicate distribution is:

| Predicate | Rows |
|---|---:|
| Exact | 30 |
| Rounded decimal places | 17 |
| Significant digits | 6 |
| Inclusive range | 1 |

This is a manageable static audit. It also shows why the description “54 printed numbers compared with published files” needs qualification. Seventeen expressions use literal arithmetic, and some rows represent collections, words or ranges.

### Proposed method

#### Step 1. Parse the author's script without executing it

Read the pinned script as source text and parse its abstract syntax tree.

Do not import it, execute it, invoke its helpers, evaluate its expressions or run its top-level statements.

Inventory all relevant `check(...)` calls and establish:

- Source positions and call identities.
- Expected literals and their types.
- Actual-value expressions.
- Definitions of variables and helpers upon which each expression depends.
- Comparison behavior of the author's checking function.

Reject unsupported dynamic constructs where their meaning cannot be established statically.

The existing `script_literal()` approach is insufficient for this purpose.

#### Step 2. Produce an independent 54-row correspondence table

Each row should record:

```text
C1 ID
Author script location
Printed page and occurrence
Author expression and dependencies
Author expected value and comparison rule
Refute expression
Refute scale and predicate
Documented transformation
Equivalence assessment
Supporting evidence and reviewer
```

Use a bijection between the intended author checks and the 54 manifest IDs. Detect missing, duplicated or substituted checks.

The author's `docs/paper_numbers.md` is a potentially useful corroborating source, identified in `docs/plans/v0.5.22-charter-sources.md` at `2081d8fe:143`. Its content is unavailable here, so I have not relied on it.

#### Step 3. Compare semantics in a restricted representation

Translate both sides independently into a small representation of:

- File access and key paths.
- CSV row selection and indexing.
- Ordered lists.
- Aggregations and filters.
- Arithmetic operators and constants.
- Units and scale factors.
- Rounding, significant digits and range comparisons.

Conservative structural equivalence is sufficient for straightforward cases.

Do not automatically reorder floating-point expressions or accept algebraic transformations whose equivalence depends on assumptions about missing values, typing, rounding or denominators.

For every unsupported transformation, require an explicit justification or leave the row unresolved.

#### Step 4. Test the evaluator independently

Use synthetic operands to establish the semantics of the Refute implementation, including:

- Missing keys, default values and duplicate fields.
- Integer versus floating-point and Boolean versus string behavior.
- Indexing and aggregation boundaries.
- Positive and negative rounding ties.
- Significant-digit transitions.
- Exact range endpoints and values immediately outside them.
- Nonfinite numbers and malformed observations.

Freeze the numerical model explicitly. `compare/c1.py:245-280` uses decimal rounding derived from floating-point representations. Whether that satisfies a particular author's check must be determined from the source and registered comparison policy.

#### Step 5. Resolve the nontrivial translations

Three examples demonstrate why a literal match alone is insufficient.

| Row | Existing evidence | Required adjudication |
|---|---|---|
| **C1-08** | `c1_manifest.csv:9` compares `plan/bound_pairs − elbadry/bound_pairs` with 1. The recorded script literal is 253. | These predicates are not independently equivalent. Establish whether the intended claim is the absolute count or the printed difference. If equivalence relies on C1-06 establishing 252, record and verify that dependency explicitly. |
| **C1-23** | `c1_manifest.csv:24` scales the file value by 100 and rounds to one decimal place. The script literal is 0.996. | Verify the author's actual computation, the percentage conversion and the origin of the rounding policy. Literal scaling alone does not establish predicate equivalence. |
| **C1-49** | `c1_manifest.csv:50` computes a value from literals and checks the range `[0.04, 0.39]`. The author's recorded expected literal is `True`. | Inspect the actual Boolean expression, formula and endpoint operators. Establish that the claimed comparison concerns the range only. The printed point value 0.17 is outside the scope of that check. |

For example, the following synthetic state demonstrates the C1-08 distinction without evaluating any real scientific input.

| Plan count | Baseline count | Absolute check `= 253` | Difference check `= 1` |
|---:|---:|---|---|
| 253 | 252 | Pass | Pass |
| 253 | 251 | Pass | Fail |
| 254 | 253 | Fail | Pass |

The aggregate all-rows predicate may still be equivalent if the baseline is independently required to equal 252. The individual row interpretation and failure explanation would remain different.

That distinction should be decided before locking.

### What a human must still read

A human reviewer should inspect:

1. The actual pinned script, including all 54 calls, helper definitions and relevant assignments.
2. The corresponding paper passages and any authoritative mapping documentation.
3. Every nonliteral transformation and every precision interpretation.
4. The resulting correspondence table, independently of the original manifest author where feasible.

The reviewer should specifically distinguish:

- An equivalent transcription.
- A justified translation of printed language.
- A Refute-defined comparison policy.
- An unresolved disagreement.

A Refute-defined policy must never be attributed to the author without evidence.

### Why this also affects authority

`docs/plans/v0.5.22-lock-spec.md:42-47` records that the agent had already seen the relevant published outputs and informally knew whether most rows held.

Open:6 justified direct replication on the basis that the checks were the author's and that no Refute choice rested on those files.

The expression audit is therefore essential to the credibility of that justification.

If material interpretations were selected using known outputs and cannot be independently established from prior authoritative text, the claim cannot simply inherit the earlier direct-replication rationale.

---

# 5. Recommendation

## 5.1 Preferred path

**Choose a substantially simplified local, offline execution.** This would be a revised version of A2's option A, with a different resource-accounting commitment.

The choice should be made explicitly by the maintainer as a change of approach.

| Property | Simplified local execution | Corrected option B |
|---|---|---|
| Author code | None | None |
| Scientific downloads | None, using verified existing objects | Required under A2's proposal |
| Existing PDF and script access | Already part of the local evidence design | Requires separate local and hosted responsibilities |
| Execution identity | Verified local snapshot tied to pushed lock | Additional external workflow and dispatch identity |
| Embargo | Private local evidence | Private repository, logs, artifacts and access settings |
| Resource evidence | Local measurement and bounded outputs | Platform evidence plus independent download accounting |
| Additional failure modes | Local interruption and snapshot drift | Dispatch, checkout, fetch, billing, artifact expiration and workflow drift |

A2:45-49 rejects the local design principally because the earlier charter's hard enforcement promises cannot be satisfied reliably on Windows.

I would remove those particular promises from the new design while preserving the actual caps and stops.

### Minimum local design

- One explicitly authorized local revalidation.
- One authorized comparison from the verified lock.
- A fresh execution directory and immutable input identity.
- The existing closed expression language and verified-buffer approach, after the semantic audit.
- Bounded named outputs, finalized together.
- One before-record and one after-record per scientific execution.
- Resource measurements and conservative admission checks against the approved caps.
- An interruption produces a stop and records whatever evidence exists.
- No automatic recovery, conditional rerun, resumable close or special reservation ledger.
- No further scientific execution without its applicable authorization.

Rules:64 explicitly says:

> A caps ledger only for runs above 5 CPU-h.

The current scale does not justify rebuilding such a ledger under another name.

A local design must still demonstrate a reasonable basis for remaining within its caps, including temporary storage and applicable copies. If the maintainer requires a hard, independently enforceable resource ceiling covering every abnormal termination, the local alternative may be unsuitable. In that case, use B only after establishing the platform's actual guarantees.

## 5.2 If option B is selected

I would retain R0's four corrections, with the following qualifications.

| R0 issue | Required correction |
|---|---|
| Immediate publication after delivery | Require notification, the applicable independent gate and then publication. Apply the mandatory waiting period to negative claims. |
| Hash of the after-entry as the sole seal | Seal the deterministic experimental core, including the lock, outputs, logs, verdict and manifest. Record annex hashes separately. |
| Output-producing comparator inside the gate | Use the existing permitted verification route. Make the sealed evidence available locally. A separate scientific execution requires the appropriate authorization. |
| Previously exposed files | Establish a new, phase-specific direct-replication rationale from the author's pre-existing checks. Preserve the exposure disclosure and earlier attempts. |

Evidence: `R0:75-80`, `Reply:17-25,57-62,75-102`, `.claude/commands/gate-review.md:20-31`, `Open:5-6`.

The last two are conditional prohibitions. A genuine read-only recount is expressly permitted by Rules:123-124. Direct replication of a genuinely pre-existing author claim has a recorded precedent. Neither provision licenses an unrestricted new execution or the automatic reuse of prior authority.

### Four additional corrections to B

**1. Correct the resource model.**

A2:62-65 and 135-138 treat a 14 GB SSD as evidence of a download cap. That inference is invalid. A job can repeatedly download and discard material without filling its disk.

The CPU arithmetic of two CPUs for ten minutes gives approximately 0.333 CPU-h under the assumed bound. The proposed 0.5 CPU-h leaves margin, but its evidentiary basis still depends on actual runtime and cancellation behavior. The local revalidation also needs coverage.

**2. Bind the external workflow independently.**

Before dispatch, verify the workflow at its immutable revision against the locked attachment. Afterward, compare the actual run record, revision, attempt, input lock SHA and artifact identity.

A2:199 already recognizes that self-verification by the private stub is insufficient.

**3. Complete the execution chain.**

Bind these identities:

```text
Freeze-verified commit V
    ↓
Pushed lock commit K, parent V
    ↓
Verified lock digest and raw bundle inventory
    ↓
Authorized workflow revision and attempt
    ↓
Verified input buffers
    ↓
Finalized outputs and effective verdict
    ↓
Sealed experimental core
```

The comparison must receive the expected identity from the independently verified receipt. It must not establish its own expected identity from whatever files happen to be present.

**4. Resolve the remaining charter contradictions.**

- A2:142-146 names a pre-approved rerun, while line 164 says none is pre-approved.
- A2:73 says nothing runs locally until the gate, although lines 136-146 require local revalidation.
- A2:154 requires delivery before any public text, which risks recreating the former limits-report contradiction. Restrict that condition to result-disclosing text.
- A2:177 must follow the governing gate and reply order.
- The effective reply rule should be the documented 30 days from sending, with up to 14 days of justified extension, unless a different governing rule is properly established.

One useful repository fact is that `docs/plans/v0.5.22-charter-sources.md` at `2081d8fe:22-24` already records CC BY 4.0 metadata for both Zenodo records, including the preprint. That is relevant evidence for deciding how page excerpts may be retained or published. It should be checked against the intended use and attribution requirements.

I have not independently verified current GitHub Actions limits, billing, retention or account settings. The network prohibition precludes that verification here.

## 5.3 What would most likely cause the next failure?

In descending order of concern:

| Risk | Why it matters |
|---|---|
| **1. Recreating the launcher in another form** | A hosted timeout, billing controls, workflow authentication, artifact recovery and resource accounting could become a new expanding enforcement project. |
| **2. Another incremental page-matching fix** | A whitespace patch can solve G-2 while introducing false matches or false rejections elsewhere. |
| **3. Discovering semantic discrepancies at freeze** | The expressions have not been independently demonstrated to represent the author's computations and comparison rules. |
| **4. Treating R0 as an exhaustive approval contract** | Convergent reviews explicitly preserves newly discovered blockers and a fresh whole-commit freeze review. |
| **5. Leaving authority and CI interpretation unresolved** | The review budget may again be consumed by prerequisites that should have been settled at opening. |

## 5.4 What would make it converge?

I would organize the work around four decisions.

### Decision 1. Establish scope and authority

Before implementation, settle:

- The direct-replication rationale.
- The applicable limits labels and prior attempts.
- The scientific execution boundary.
- The CI interpretation.
- The resource evidence standard.
- The precise meaning of the 54 checks.

The historical record establishes three unsuccessful attempts, although v0.5.22 was the original broader phase and the following two were C1-only attempts. The advance rule at `ROADMAP.md:27-35` specifically refers to three **correction rounds**. I would request an explicit change-of-approach decision without claiming the repository has conclusively classified all three as correction rounds.

### Decision 2. Resolve scientific interpretation first

Make C-07 and C-09 independent prerequisites for locking.

A verified script-to-manifest correspondence and a reviewable PDF transcription should exist before substantial effort is spent on execution infrastructure.

If the correspondence cannot be established, stop and record the limitation. Do not redesign the numerical policy around the observed author outputs.

### Decision 3. Require evidence of properties, with minimal implementation

Use R0 as a non-exhaustive checklist, in accordance with `A2:93-105`.

For each historical blocker, record one of:

- Resolved by an applicable check.
- Resolved by an exact procedural record.
- Inapplicable because the relevant claim, promise or component has been removed.
- Still blocking, with the affected step identified.

Every new blocker should state a concrete state, step, consequence and applicable rule. A purely hypothetical improvement belongs in the backlog unless it satisfies Rules:156-160.

### Decision 4. Preserve the existing review discipline

Retain the review budgets, delta rounds, independent freeze review, permitted verification round, exact-SHA CI and separate lock and run approvals.

Do not begin another attempt with a plan to obtain additional review rounds if the first three fail.

---

## Final judgment

**C1 remains scientifically feasible in principle.** The three unsuccessful phases establish a failure to converge on an approvable execution design. They provide no evidence that the paper's numbers are wrong, and they establish no infeasibility of the comparison itself.

I recommend proceeding only with a genuinely reduced design, preferably local and offline, with option B as the alternative if its external guarantees are independently established.

The most valuable next deliverable is the independently auditable **54-row correspondence between printed evidence, author computation and Refute predicate**.

No additional execution machinery can compensate for an error in that correspondence.

**Current status remains unchanged:** no open phase, no approved new charter, no lock, no C1 execution, no paper verdict and no authorization to proceed.