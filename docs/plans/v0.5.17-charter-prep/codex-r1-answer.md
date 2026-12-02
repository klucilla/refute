NOT_APPROVABLE

The draft at `d1c75ae025f5fdbe2dbbf2367655e0b0b852de15` captures the requested direction, but it leaves several choices open that could change which design certifies. The replacements below use the original line numbers and bring the charter to **150 lines**. This is a review of draft text for the maintainer. No files were changed and no scientific code was run. [Block CS](https://github.com/klucilla/refute/issues/218#issuecomment-7330036898)

## Blocking items

### 1. Distinguish opening, post-result design, and advancement

The charter needs a ROADMAP link before work starts. The opening comment must fix the round count, as lines 103–104 already require. The advance-rule amendment permits another phase on this line after the v0.5.16 close with declared limits. It does not confer scientific acceptance. Replace “every result known” with a scoped declaration, and keep the consult’s fitted values out of the executable design. [CLAUDE.md](C:/Projetos/refute/.cache/v0517/codex-checkout/CLAUDE.md:83) · [ROADMAP.md](C:/Projetos/refute/.cache/v0517/codex-checkout/ROADMAP.md:27)

**Replace lines 3–6 with**

```markdown
> **DRAFT. No phase is open.** Prepared under block CS (#218, comment 7330036898).
> Before work starts, link this charter in ROADMAP.md and obtain the maintainer's approval of its
> commit SHA in #218. All scientific outputs are `exploratory`, `method_status: not_validated`.
> Process diet 2 as amended by Process diet 3 applies. The lanes remain on hold.
```

**Replace lines 27–38 with**

```markdown
- **Post-result design.** The choice of model, scenarios, grid and balancing follows
  [v0.5.13's known results](v0.5.14-charter-prep/known-results-r2.md), the direction reviews and
  v0.5.14 note, v0.5.16 ([specification](v0.5.16-gates-spec.md), report, [correction](../reports/v0.5.16-report-correction-2026-12-01.md)
  and gate), and the [consult](v0.5.17-consult/RECORD.md) (`PURSUE_MODIFIED`). Prior counts, fitted
  correlations and candidate thresholds are context only. Use the inherited design definitions
  and new synthetic streams. No recorded case is re-scored; no pilot or result changes the rules.
- **Single attempt.** If sizing fails, there is no new sizing round. The maintainer decides
  between a dated, blindly reviewed reformulation of #224 and a pause. If the phase succeeds,
  the planned next phase is F1 correction 5 (red-noise-aware), subject to its own authorization.
  This sizing is exploratory. #224 and Part B still require the applicable confirmation.
```

### 2. Fix the statistical decisions and the pool rule before execution

**Statistics.** The balance objective needs a one-class estimand, a finite search, and deterministic ties. S1 needs an explicit definition of ρ. Multiplying Gaussian contrast correlations by four can break positive semidefiniteness and does not generally quadruple rejection-indicator correlation. D1 can specify the construction once the charter fixes the estimand, invariants, and failure disposition. For S2, the existing simulator scales the random residual while keeping the injected red shift fixed. Under a multiplier on **F1’s variance**, the cutoffs scale by √k in true-sigma units and the injected shift stays fixed. Reuse the S2 tallies for the sd 0.2 report. [v0.5.16 D1 record](C:/Projetos/refute/.cache/v0517/codex-checkout/docs/validation/v0.5.16/d1/d1-record.md:27) · [D2 simulator](C:/Projetos/refute/.cache/v0517/codex-checkout/docs/validation/v0.5.16/tools/d2_sim.py:222)

**Pool.** OPEN-V0516 requires affirmative evidence of first public release after lock. MAST’s index alone cannot establish that date. “Every TIC Refute has read” needs a documented inventory of product and case-level exposure across sectors, with gaps handled explicitly. A public list can count distinct TICs, while product availability, exclusion-adjusted yield, and activity class require later evidence. [MAST release-note index](https://archive.stsci.edu/tess/tess_drn.html) · [OPEN-V0516](C:/Projetos/refute/.cache/v0517/codex-checkout/docs/validation/v0.5.16/approvals/OPEN-V0516.md:5)

**Replace lines 41–78 with**

```markdown
- **Designs:** G ∈ {20, 40, 60, 100}; m ∈ {100, 50, 33, 20}, respectively; N = Gm per class
  and gated arm. Assume two classes with the same law and a filled panel. Use the v0.5.16 D1
  geometry, losses L, valid-depth rules and both R-a tail envelopes over a ∈ [1, 1.5].
  R-b is unresolved. Set c_L = ⌈0.10N⌉ − 1; A1 in either gated arm fails logically.
- **Balance on base 6 h:** for each G, maximize min(P_I(null pass) − (1 − ε), 0.05 − P_N1(null pass))
  over integer c_N = 0…N, ε = 0.05/6. For red, maximize the analogous one-class minimum using the
  ideal lower rejection envelope and R1 upper rejection envelope over c_R = 1…N and D = 2.00…4.25
  in 0.25 steps. Use derivation frequencies, including losses and zero-coverage rules. Break
  null ties by smaller c_N; red ties by smaller D, then larger c_R.
- **Base:** white (600 ppm), and that white noise plus AR(1) RMS 1e-3, τ = 6 h. The two anchors
  were picked post-result to span white and a prior failing case; conclusions cover these cells.
- **S1 (6 h):** target 4× the base within-star null-indicator ρ for I and N1 on assessed pairs,
  preserving contrast marginals, losses and arm pairing. Use a common stressed noise law for all
  states; in D1 fix its valid construction, ρ calculation and tolerance, and check attainment
  independently of verification counts. An invalid or unattained stress leaves the design unresolved.
- **S2 (6 h):** draw one independent k per star, shared by its slots and arms, ln k ~ N(0, 0.2²).
  Multiply the F1 variance by k in I, N1 and R1: multiply rejection cutoffs by √k in true-sigma
  units and keep the physical shift and a unchanged. Apply the envelopes with these cutoffs.

## 4. The work
1. **D1 record:** document the fixed algorithms, model checks (including adapted base contrast
   and covariance checks), seeds, run sizes, estimates and stops before scientific execution.
   One Codex round on D1 and its tools. Record the tested tool SHAs and freeze all choices before
   derivation; use no prior outcome, fitted correlation or trial result to set a threshold.
2. **Derive** on `v0517-derive`: 10,000 replicates per G in base 6 h. Derive c_N, c_R and D by §3.
   Commit and push the values before verification or diagnostics. Keep them fixed in every cell.
   Draw each stream independently conditional on the fixed synthetic geometry pool.
3. **Verify** on `v0517-verify`: 20,000 independent panel replicates per G and cell (white, 6 h,
   6 h + S1, 6 h + S2). Use the joint ideal pass of all six (lower bound ≥ 0.95), one-class N1 null
   pass and one-class R1 red pass (upper bounds ≤ 0.05). The defect gate bounds full pass in
   either class by symmetry. One-sided Clopper–Pearson at 0.05/48 over the 48 decisions. With
   valid checks and a complete grid, select the smallest G with all 12 decisions certified.
4. **Control** on `v0517-control`: 20,000 panels per G at the same thresholds, geometry and loss
   law, with independent signed contrasts within stars, conditional on geometry and losses.
   Keep paired arms. Report the same tallies and bounds as diagnostics; exclude from selection.
5. **Heterogeneity:** report 6 h results for both sd 0.1 (20,000 panels per G on `v0517-het`) and
   0.2 (reuse S2 tallies), regardless of selection. Report ρ, design effect and decision margins.
6. **Specification** (`docs/plans/v0.5.17-gates-spec.md`): record the derivation, OC results, checks
   and §2 declaration. Propose a dated correction for confirmatory use only if criterion 1 is met.
7. **Pool rule** (`docs/plans/v0.5.17-pool-rule.md`), text only: specify the future sector order and
   deadline before lock. Require dated MAST or TESS evidence of first public SPOC 2-minute release
   after lock; index absence alone is insufficient. Use sector target lists as the sole TIC frame.
   Define TIC deduplication and sector priority. Exclude prior pools and TICs with past product
   or case-level exposure from permitted ledgers, manifests and run logs. Document gaps.
   Exclude TICs in the dated, hashed ExoFOP TOI export and a named, versioned EB catalogue.
   Specify hashes, TIC matching, licence and coverage. Uncertain eligibility stays unresolved.
   Prescribe a locked seed and SHA-256(`seed/TIC`) order with numeric TIC ties. After lock use the
   v0.5.13 activity statistic A and first G distinct TICs per class in walk order. No eligible sector or a class shortfall leaves the check unmet.
   Optional counts now are distinct list TICs per sector, without exclusions, product or class claims.
8. Submit both exact rule texts to the §6 freeze review when they are ready for adoption. Prepare
   the report and phase gate in every branch within standing stops.
```

### 3. Bound exposure, review authority, and both failure branches

Public target lists and sector-level release metadata are within the requested scope. The draft identifies no prohibited read as completed, but “committed records” is too broad as a future permission. A fresh stream also cannot authorize a rerun of an already recorded case.

The two Fable sessions are appropriate. The first reviews the exact rules at the proposed confirmatory freeze, as required by item 6. The second is the independent phase gate. Keep the pool text independently assessable if sizing fails. The full pre-registration needs the eventual F1 SHA and belongs with the later confirmatory work. This leaves one final decision comment even after a failed gate. [CLAUDE.md](C:/Projetos/refute/.cache/v0517/codex-checkout/CLAUDE.md:114) · [ROADMAP.md](C:/Projetos/refute/.cache/v0517/codex-checkout/ROADMAP.md:59)

**Replace lines 81–87 with**

```markdown
- **Read:** fresh synthetic data, exposed records needed for §2, and, only if needed for step 7,
  public target-list TICs and sector-level MAST release metadata. Log sources, dates and purpose.
- No curves, DEV-T/DEV-H or Panel R products, DEV-T 121–287 per-target records, other protected records or prospective outcomes.
  TOI and EB snapshots, eligibility joins and curve-based classification belong to confirmation.
- **Seeds:** base = SHA-256 of the approved charter commit's lowercase hex ID. D1 enumerates
  stream labels, including self-tests, and checks collisions against applicable prior recorded seeds
  and ranges, including v0.5.16. Log failures. A new label does not authorize a rerun of a recorded case.
  Each scientific command has one launched attempt subject to the standing rerun rule.
```

**Replace lines 90–100 with**

```markdown
- **Codex:** one exploratory round per question; up to three on the rule change at freeze.
  Budget 8 rounds, then stop; resume the same thread for follow-ups under Process diet 3.
  The final Codex review, gate and standing reviews are outside the budget. Findings go to a
  direct fix or #59 (Working mode, item 2). For findings, return to the maintainer only for
  changes to targets or defects, a cap, or a standing rule the charter cannot remove.
- **Rule freeze review:** one fresh read-only Fable session by the adviser (~300,000 tokens).
  Provide the charter, exact gate and pool rules, derivation and scoped known-results list.
  The reviewer has seen neither deliberations nor reserved data. Review precedes adoption and any lock.
- **Gate:** one separate fresh read-only Fable session by the adviser (~300,000 tokens) on a
  clean checkout of the pushed dossier SHA, with only the gate protocol and phase name as prompt.
  Store both answers unchanged with model, thread ID, prompt and reviewed SHA. Handoffs are pauses.
```

**Replace lines 105–109 with**

```markdown
2. **One final comment:** explicitly decide report approval, rule disposition and closure in #218.
   Adoption requires both criteria, an `APPROVABLE` freeze review of the exact texts, and a
   `SURVIVED` gate or a `WEAKENED` gate with every issue tracked. On `REFUTED`, only an explicit maintainer
   decision to close with declared limits under case (c) can close the phase.
All standing stops remain, including scope, caps, reruns, dependencies, locks and public text.
```

**Replace lines 119–125 with**

```markdown
1. **Gate sizing:** all 12 decisions certified for a selected design under §§3–4. On failure,
   report the bounds, control and each design's disposition, including unresolved or unrun cells.
   Claim no infeasibility, carry on with the pool-rule text and prepare the report and gate.
2. **Pool rule:** complete, Codex-reviewed text under step 7, assessed independently of sizing.
   Include the selected design and proposed gates in the handoff if available. This is input to
   later pre-registration, which will fix the final F1 SHA, N, seeds and single confirmation attempt.
   If incomplete, record gaps and retain the draft. If either criterion fails, defer blind review
   until an actual freeze for confirmatory use. If review is withheld or fails, record why; proceed
   to report and gate with no adoption or repeat review authorized here.
```

### 4. Make the caps and expiry executable

The old 5,320 CPU-s is a useful reference. **About 2 CPU-h is plausible** with geometry reuse, a diagonal control, and reuse of the S2 tallies. It remains an estimate because stress construction, the D-grid sweep, and the adapted checks have no measured cost. The seven-day rule requires an execution stop and a disposition for each criterion. [v0.5.16 gate review](C:/Projetos/refute/.cache/v0517/codex-checkout/docs/gates/v0.5.16-review-translation-en.md) · [ROADMAP.md](C:/Projetos/refute/.cache/v0517/codex-checkout/ROADMAP.md:51)

**Replace lines 112–116 with**

```markdown
- **CPU:** 3 CPU-h. Use D2's measured 5,320 CPU-s as a planning reference. D1 budgets all streams,
  checks and overhead within the cap. The job-object meter counts failed and abandoned attempts.
  The launcher refuses an over-budget allowance and stops at its allowance; no caps ledger.
- **Downloads:** 0 GB of curves. Optional public target lists and sector release metadata share
  a 0.05 GB cap if step 7 needs them. **Peak disk:** 2 GB. CLAUDE.md machine rules apply.
```

**Replace lines 128–129 with**

```markdown
- Stop seven calendar days after approval, unless extended beforehand under ROADMAP.md item 3.
  At expiry record each criterion as met, failed or not run. Expiry closes and advances nothing.
- One report links the append-only run and errata logs. Log all scientific attempts and executed tool SHAs; carry the literal prior limits.
```

**Replace lines 135–138 with** the following to stay at 150 lines.

```markdown
- Kish (1965), *Survey Sampling* (design effect).
```

## Non-blocking findings

- **Monte Carlo resolution.** K = 48 is correct for four designs × four cells × three decisions. The one-sided bounds at 20,000 require observed rates of roughly **≥0.9547** for the ideal and **≤0.0453** for a defect. That leaves room at the consult’s illustrative N1 rate of 0.025 and ideal rates of 0.986–0.996. Near either target, failure to certify remains plausible. The consult’s fitted model provides no assurance about the stressed cells.
- **Scope of the result.** The declared 6-hour choice and inherited D grid are defensible for this exploratory round. The result can identify the smallest *certified* G on the complete grid, conditional on the model, the geometry pool, and a filled panel. The two stresses are tested separately. R-b, other scenarios, and actual panel yield remain unresolved. The control isolates the effect of removing contrast correlation conditional on the retained loss and geometry model. It cannot establish a universal causal explanation for v0.5.16.
- **Catalogue and snapshot.** MAST’s TESS-EBs v1.0 is a workable named exclusion source under CC BY 4.0 with attribution. Its advertised coverage is sectors 1–26, so it supports “excluded TICs listed in this release.” Freeze the ExoFOP export source, timestamp, hash, and TIC normalization in the later lock. Activity-class counts require the locked curve-based screen. [MAST TESS-EBs](https://archive.stsci.edu/hlsp/tess-ebs)

