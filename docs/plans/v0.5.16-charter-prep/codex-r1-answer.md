NOT_APPROVABLE

This is a text review of `18ef7a7689851d9a58316cf266e20c2ff2d03a8e` for the maintainer’s decision. The replacements below use the original line numbers and leave **136 lines**, including the final blank. I used the repository’s #224 status record and the supplied block CP requirements because `gh` could not access its configuration. The review was read-only.

## Blocking items

**Lines 3–7 and 18–33 · Opening, advancement and post-result disclosure.** Require the ROADMAP link before work starts. Part B requires #224 to pass, including its outstanding conditions. The historical results informed the scenarios, so the charter should state where that influence enters. [CLAUDE.md](C:/Projetos/refute/.cache/cp/codex-checkout/CLAUDE.md:83)
```markdown
> **DRAFT.** Prepared under block CP (#218, comment 7323053136).
> Work starts after the charter is linked from ROADMAP.md and the maintainer approves its SHA in #218.
> All scientific outputs here are exploratory, `method_status: not_validated`. Process diet 2 as
> amended by Process diet 3 applies, including items 2, 4 and 7. The lanes stay on hold.
```
```markdown
- **Correction on #224.** Preserve all earlier records and verdicts, including `panel_passes: false`,
  and carry the adopted v0.5.13 limits label. #224 stays open and unmet. Part B stays blocked until
  #224 passes, including confirmation under the adopted real-noise gates. Synthetic limits
  (≤19/3,000 and ≥281/300), high-SNR trapezoids, items from #209 and synthetic B6 are out of scope.
- **Post-result design.** Cite [the known-results index](v0.5.14-charter-prep/known-results-r2.md),
  v0.5.12's `explore-candidate3.json`, the unapproved v0.5.14 draft (E1 did not run), the three
  [direction reviews](direction-2026-11-30/README.md), and the v0.5.14 note.
  Panel R recorded null 51/79 and red 972/976 per 1,000, with 2/21 sizing losses.
  Set 2's cutoff of 6 coincides with stage A's quiet count at ν₀ = 2. The a range and L
  are post-result scenarios informed by stage A, BM and Panel R. Bound the conclusions accordingly.
  Derive thresholds from the OC models. Prior case counts may only document the design's history.
  Do not re-emit or re-score any recorded outcome, including Panel R, S2 and stage A.
```

**Lines 36–59 · Define the probability model and fix the targets.** Exact variance gives the stated null rate under the Gaussian assumption. The two red expressions cross at \(D=4.5\). At \(D=3\), their worst-ideal and best-R1 rates are about 0.159 and 0.067. This leaves room for a count threshold and defeats the blanket impossibility argument. It leaves feasibility under clustering, losses and depth limits open. The actual rejection rule is two-sided. “Same real noise” is necessary for R1, and its comparison also needs the same delivered shift, estimator and harness. Phantom windows can miss noise specific to the injection windows, and their estimation errors can correlate with the scoring contrast. The replacement uses the requested **0.95 joint / 0.05 per defect** throughout.
```markdown
- **Panel:** 20 distinct stars per activity class, with the existing activity rule and manifest R
  cadence, box, period, mask and eligibility rules. Choose one integer m in 1…100, giving N = 20m
  planned rows per class and per gated arm. All §1 probabilities condition on both classes filling.
  A shortfall leaves the real-noise check unmet. The prior ~5% active shortfall assumes iid historical yield.
- **I:** the paired signed contrasts are jointly Gaussian, with mean zero in the null arm and
  the delivered odd–even depth difference in the red arm. F1 uses the true contrast variance.
  Its two-sided cutoff `|Z| > 3` gives 2Φ(−3) ≈ 0.27% on an evaluable null row.
- **Defects:** change only the named feature in one class, testing each class. **N1:** variance
  divided by 1.5 (null rate ≈1.43%). **R1:** variance multiplied by 2.25 with the same true
  noise, delivered depths, estimator and harness as I. **A1:** ≥⌈0.10N⌉ lost or `not_assessed`
  planned rows in either gated arm, from any cause, covered by the deterministic loss cutoff.
- **Counts:** null rejections among assessed rows, red rejections out of N, and the larger
  lost count across the two gated arms. A lost row never counts as a red rejection. Zero
  assessed coverage is `INCONCLUSIVE` and cannot pass. Separate harness and F1 losses.
- **L:** independent stars have loss probabilities 0.95, 0.025, 0.025 for zero, ⌈0.04m⌉ or
  ⌈0.42m⌉ slots, respectively. Choose lost slots uniformly, shared across paired arms and
  independent of the contrast. I, N1 and R1 add no F1 losses on evaluable rows in this model.
- **Red:** size from σ_ref or an F1-independent estimate of the true σ from uninjected phantom
  windows. For fixed reference multiplier D, the signed Gaussian rate is Φ(D/a − 3k),
  where a = σ_real/σ_ref and k = σ_F1/σ_real. The binding OC uses both tails and manifest R's
  valid-depth bounds. Use the same nuisance model for I and R1 over a ∈ [1, 1.5].
  For phantoms, specify masks, detrend, estimator, bias, scatter, dependence on the measured
  contrast and missing estimates. Include sizing failures in coverage. Soundness is model-bound.
```

**Lines 62–88 · Make sizing decidable, keep D3 exploratory and defer confirmation.** Two-point operating characteristics are appropriate. The design effect approximates count variance using the correlation of the **row indicators**. It cannot establish joint tail probabilities from a contrast correlation alone. Fix the search and uncertainty rules before simulation. D3 qualifies as a new diagnostic if it emits only the new geometry quantity, logs the question, quantity and cases before reading, and leaves existing scores intact. Making its exposed-panel result veto criterion 1 gives it a binding role. Manifest R has 50 slots per star, so D3 also cannot establish the covariance for every proposed \(m\) or measure in-window red noise.
```markdown
1. **D1, analytic:** derive two-point operating characteristics (OC), using 1+(m−1)ρ as a
   variance approximation for exchangeable row indicators within a star. Before D2, record
   the finite candidate grid, deterministic tie-break, nuisance bounds and their analytic or
   synthetic justification, run sizes and simultaneous 95% Monte Carlo decision bounds.
   Cover the full declared a range by a conservative bound or mark that target unresolved.
   Allocate 0.05 across six ideal gates or bound their joint event directly. Do not use prior
   F1 outcomes or D3 to choose or change parameters, scenarios, grids or stopping rules.
2. **D2, synthetic:** simulate paired arms jointly with signed contrast covariance, across-star
   variation, loss and sizing as declared. No-detrend F1 checks the synthetic model only.
   Report nonbinding heterogeneity at sd(log variance ratio) 0.1 and 0.2. Seeds derive from
   SHA-256 of the approval commit's lowercase hex ID and IDs `v0516-d2` and `v0516-d2f`.
   Check collisions against prior seed records, including Part S, AU3, AV1, S2 and v0.5.12.
3. **Select** the smallest m meeting §1 with the declared bounds. Search coverage limits below
   ⌈0.10N⌉, null upper and red lower counts, and both allowed red sizing methods.
4. Record parameters, derivations, OC evidence and dispositions in `docs/plans/v0.5.16-gates-spec.md`
   as a proposed dated correction. Commit and push the specification before D3.
5. **D3, exploratory geometry diagnostic:** log question, quantity and cases before reading.
   Verify Panel R's cached product hashes. Use only times, masks and flux errors in the
   calculation of signed, weighted contrast correlations under independent cadence errors.
   Use its existing 50 slots per star. Compare that geometry proxy with D2 and report it
   alongside Panel R, post hoc, including provenance, coverage and any missing cache.
   D3 neither re-scores cases nor determines criterion 1, thresholds or adoption.
6. If criterion 1 is met, write `docs/plans/v0.5.16-confirmatory-prereg.md` as text only, with
   one Codex round. Specify the next phase's exact F1 SHA, adopted gates, N, new seed rule and
   collision checks, and eligibility for previously unread SPOC 2-minute products from an
   evidenced unexposed or prospective pool. Fix a deterministic order and TOI mask rule.
   The next phase locks the pool with its order proof before protected access, then selects the
   first 20 distinct stars per class in order and freezes its panel before F1 scoring. Cite
   earlier attempts. One attempt. No eligible pool, class shortfall or failure leaves the
   check unmet, with the gates unchanged.
7. If criterion 1 is met, seek the §6 blind review. In every branch prepare the phase report.
```

**Lines 91–95 · Correct the exposure boundary.** Manifest R’s split is correct, as are the named prior synthetic sets. The eight eligible DEV-H positions include five masked without a read in step 3. DEV-T 121–287 stayed unread for the F1 follow-up, but v0.5.6 Part B had already read their curves. The known-results index links to `pools-r3.json`, which contains those targets’ earlier outcomes. Cite the index without opening or packaging that payload. D3 itself specifies only exposed products. [Exposure record](C:/Projetos/refute/.cache/cp/codex-checkout/docs/plans/v0.5.13-charter-amendment-6-rev3.md:112)
```markdown
- **Allowed:** only manifest R's 40 cached products for D3 (3 DEV-H, 37 DEV-T); newly generated
  synthetic cases; prior synthetic, screening, Panel R, BM and stage A records as in §2.
- DEV-T 1–120 and the eight eligible DEV-H positions are prior development data. DEV-T 121–287
  were held back from this F1 follow-up and read in v0.5.6 Part B. Keep those products and
  their per-target records out of this phase and its reviews. No hidden or unexposed reads.
```

**Lines 98–115 · Authorize one blind review and a separate phase gate.** The separately mandated threshold review rules out the single-Codex shortcut. Fable is appropriate for the independent gate, and item 6 leaves the model choice open. Block CP asks for one blind review. The adoption decision, report approval and conditional close can share one comment with explicit dispositions. [ROADMAP.md](C:/Projetos/refute/.cache/cp/codex-checkout/ROADMAP.md:59)
```markdown
- **Codex:** 12 rounds, then stop. One per question, up to three for the gate-rule change.
  Resume by thread. The final round review, phase gate and standing reviews are outside the budget.
- **Rule review:** one fresh read-only Fable by the adviser (about 300,000 tokens) to review the
  exact proposed thresholds and their derivation before adoption. Give it the charter, specification,
  derivation and scoped known-results records, without prior deliberations or reserve data.
- **Phase gate:** one separate fresh read-only Fable by the adviser (about 300,000 tokens), binding,
  on a clean checkout of the pushed dossier SHA. The prompt is only the protocol and phase name.
  Retain reviews unchanged with model, thread, prompt and SHA. Total planned Fable cost ~600,000 tokens.

## 7. Stops
1. The maintainer approves the charter SHA in #218.
2. The maintainer authorizes the applicable §6 reviews by purpose, number and cost before they run.
3. In one #218 comment, explicitly approve the report, adopt the reviewed specification for
   confirmation only if both criteria are met and it is `APPROVABLE`, and authorize closure
   conditional on `SURVIVED` or `WEAKENED` with every issue tracked. If adoption is unavailable,
   record its disposition in that comment. A `REFUTED` gate gives no closure under this approval.
   Only the maintainer records closure under the advance rule. All standing stops remain in force.
```

**Lines 118–121, 124–133 and 136–137 · Define failure, missing cache and expiry.** The caps fit the process rules. Adoption is a stop decision. The exit criteria should assess sizing evidence and the ready text. A limited search can establish which candidates were excluded and which targets remain unresolved. Formal infeasibility carries separate review and approval requirements.
```markdown
- 4 CPU-h total (D2 ≤3, D3 ≤0.5), 0 GB downloads, 2 GB peak disk. No caps ledger.
- Count failed and abandoned scientific executions. Stop at a cap. Only a prior #218 cap raise
  can authorize a justified replacement download of exposed Panel R products (~0.2 GB).
  Otherwise record missing cache and continue within scope. CLAUDE.md machine rules apply.
```
```markdown
1. **Gate sizing:** demonstrate both §1 targets under the declared model, with N, thresholds and
   red sizing fixed. If unmet, distinguish excluded designs from unresolved targets, record
   the evidence, skip steps 6 and 7's blind review, mark criterion 2 not run and prepare the
   report and phase gate. Formal infeasibility requires the advance rule's reviews and approval.
2. **Ready confirmation text:** deliver the complete, reviewed §4 step 6 text. If incomplete,
   record the missing elements, retain the draft, and continue any applicable rule review,
   report and phase gate. If the blind review is withheld or fails, record why and proceed
   with report and phase gate. No adoption or repeat blind review is authorized in that branch.
```
```markdown
- Stop execution seven calendar days after approval unless the maintainer logs a reason and
  new deadline before expiry. Record each criterion as met, failed or not run. Expiry closes
  and advances nothing (ROADMAP.md item 3).
- One report links the append-only `docs/validation/v0.5.16/run-log.jsonl` and errata log.
  Apply CLAUDE.md items 4 and 5 to run entries, corrections and preservation of prior records.
```

**Cut lines 139–147.** The linked statistical review supplies the background references.

## Non-blocking checks

- The historical counts, earlier verdicts, synthetic limits and v0.5.13 limits label are consistent with the repository records. The 12-round Codex budget and seven-day time box are appropriate.
- **Claims to keep bounded at the gate.** L3–7 asserts no prior execution; the charter can establish what it authorizes. L24–31 asserts exhaustive knowledge and non-use; the evidence is the disclosed inputs and documented design choices. L39–58 gives a historical fill estimate, Gaussian rates, a noise range and a loss scenario; each depends on its stated assumptions. L50–55 asserts universal fixed-depth infeasibility. L71–72 overstates what a bounded search can establish. L77–81 implies cache availability and real-noise validation from geometry. L83–86 assumes a genuinely unexposed reserve, a filled panel and a future F1 version. Those need evidence in the phase that uses them.

