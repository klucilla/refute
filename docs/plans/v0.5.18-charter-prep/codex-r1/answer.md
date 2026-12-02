Reviewed `1f24fcd54892b6c126611ac597c261141313e4c4` read-only, in one round. I independently recomputed the planning arithmetic. I did not run F1 or read any curves. The replacements below refer to the original line numbers and together keep the charter within 150 lines.

## 1. Sizing and criterion 1 · BLOCKING

- A pooled rate and design effect do not determine the tail of a panel count. Clopper–Pearson is exact for independent binomial trials. Applying it to effective counts does not give the stated coverage.
- v0.5.17 tests joint passage of all six gates, with coverage in **each arm**, paired star-level losses, the two-tail R-a envelope, S1 and S2, and separate defect targets. The draft’s 1.10 comes from the base R6 N1 null indicator.
- I reproduce the projected rates `0.004415`, `0.041282`, `0.084540` and powers `0.166`, `0.853`, `0.170` for `b = 0.98, 1.00, 1.01`. Those powers assume six independent null/red decisions, no losses and constant `b`. [Projection](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/docs/plans/v0.5.18-charter-prep/projection.py)
- The script sums to **28.83 CPU-h**, already above the 24 CPU-h planning stop. It divides the four-arm panel run, plus stress cases, by 2,000 and counts the two NR-R5 versions again in its overhead. Timing the actual oracle is essential. [Panel runner](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/docs/validation/v0.5.13/tools/s3_panel.py:958)
- Whole-panel inference at `0.05/12` needs **107 independent panels per cell even with perfect tallies**. At the prep’s undetrended row cost and overhead, four such cells project to about **329 CPU-h** before diagnostics. A viable 30 CPU-h execution has yet to be demonstrated.

**Replace lines 14–20 with**

```markdown
## 1. The question
Specify F1 correction 5, accounting for correlated noise and the detrend's response. Measure
whether it passes v0.5.17's six proposed gates jointly with probability ≥ 0.95 under §4, with
the inherited defect targets ≤ 0.05. Report the exposed panel R check separately (§5).
```

**Replace lines 60–63 with**

```markdown
## 4. The synthetic measurement
- **Binding model:** v0.5.17 D1 §§1–2 at G = 100, m = 20, N = 2,000 per class and arm. Use its
  fixed synthetic geometry pool and draw scheme, W and R6, and R6 with S1 or S2 separately.
  Draw one fresh cadence noise realization per star occurrence, shared by its slots and paired
  arms. Keep L shared by the arms, and count exhausted geometry, invalid sizing and F1 losses.
  For S1, draw the prescribed stressed standardized contrasts and draw the remaining raw noise
  from the base Gaussian conditional on those contrasts. An incompatible lift leaves S1 unresolved.
  For S2 multiply the denominator variance by the shared k, keeping the physical injection fixed.
```

**Replace lines 67–79 with**

```markdown
- **Arms:** use the inherited common-depth bands and alternating deeper parity, and the two-tail
  R-a bounds over a ∈ [1, 1.5]. Derive σ_ref from generating contrast variance and a, without F1.
  Check that the binding-arm box shifts leave the fitted denominator and assessment invariant;
  otherwise the envelope is unresolved. Report a = 1 separately.
- **Decision:** on independent two-class panel replicates, count all six gates jointly with
  c_N = 17, D = 2.00, c_R = 61 and c_L = 199. Null requires nonzero assessment, a lost row never
  rejects, and coverage applies separately to each arm. Require the one-sided Clopper–Pearson
  lower bound ≥ 0.95 in every binding cell. Also require the inherited one-class N1 null-pass
  and R1 red-pass upper bounds ≤ 0.05 in each cell. A1 fails by logic. Use α = 0.05/12 per bound.
- **Size:** D1 sets a fixed replicate count before measurement using exact binomial power at
  stated planning alternatives and metered end-to-end cost. Report the joint power bound and
  cost. At least 107 replicates per cell are necessary. If no planned size fits, record not run
  under §9. The effective-count projection is planning arithmetic.
```

## 2. R6-dt and discrimination · CHANGE

The paired baseline and qualified label are useful. Keep R6-dt **reported only** because AM2 extends the declared model. The draft omits AM2’s widened mask and its all-cadence convention. It also leaves the delivered shift after detrending undefined. Reuse R6 inputs so the comparison isolates detrending. [AM2 implementation](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/docs/validation/v0.5.13/tools/s3_panel.py:434)

**Replace lines 64–66 and 80–81, respectively, with**

```markdown
- **R6-dt, reported only:** reuse paired R6 curves and injections on a D1-sized subset. Use
  Panel R's `detrend_every_cadence` with default `DetrendParams`, masking ± one box duration
  per epoch. Divide flux and errors by the trend at every cadence and report would-be clips.
  Report per-arm counts and the delivered red shift against an independently simulated
  post-detrend contrast SD at the same geometry. R6-dt is outside criterion 1.
```

```markdown
- **Baseline:** score F1 at 774ce6e8 on the same inputs. Report the same panel bounds and paired
  R6-dt differences. If both versions clear every binding decision, record criterion 1 as
  `met, non-discriminating` and carry that qualification into the later pre-registration.
```

## 3. Design B′ · CHANGE

The covariance propagation and white floor are coherent in principle. The derivative in the draft is for **fixed F1 weights**. AM2 divides errors by `g`, so F1 actually uses weights `g²/s²`, which change when the trend changes. Also, `detrend_parts` returns the trend and output keep mask. It does not return the samples used in each quadratic fit. The oracle needs that fit state or an equivalent reconstruction. [F1 weights and contrast](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/src/refute/packs/tess/screen_d5.py:312)

**Replace lines 43–54 and line 58, respectively, with**

```markdown
- **(B′) Covariance propagation, chosen.** Retain F1's signed contrast and threshold 3.
  Write y = F/g, with raw flux F and trend g. Let q be the signed normalized F1 weights,
  μ_p the weighted mean of the corresponding parity, and S the derivative of the returned
  trend with its fit selections fixed. Use V = max(V_white, hᵀΣ̂h), where
  h = q/g − Sᵀ(F q/g²) + Sᵀ(2 q (y − μ_p)/g). Without detrending, h = q.
  V_white = s²(1/W_odd + 1/W_even) from 774ce6e8, with its capped baseline scale s².
  Estimate Σ̂ from raw normalized out-of-window flux after per-segment slow-component
  removal. D1 specifies the smoother, lag support, gap and missing-pair handling, and a
  positive-semidefinite Bartlett-tapered estimator. Capture the actual fit samples, rank
  handling, knot blend and cadence map. An unsupported or invalid fit or estimate is
  `not_assessed`. Test h against finite differences of the reweighted signed contrast with
  clip decisions held fixed. Report floor use and finite-sample covariance uncertainty.
```

```markdown
  B′ is the sole design for this charter. No vetting tool's code is read.
```

## 4. Process and NR-R5 · BLOCKING

- The charter may sequence D1, measurement and NR-R5 through execution records. Requiring a **push as evidence of eligibility** adds the exploratory order proof that item 1 bars. Recording the executed SHA is provenance.
- Three Codex rounds on the exploratory specification breach item 1. A mandatory Fable blind review also breaches it. The maintainer can separately commission a blinded advisory read. The formal rule-freeze review belongs to confirmation.
- NR-R5 has a valid reason and approval route, contingent on explicit opening-comment approval. The unit JSON defines the command. The committed result supplies per-star tallies. Compare against those tallies and identify the historical harness by its own hashes. [Process diet 2](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/CLAUDE.md:83) · [Committed Panel R result](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/docs/validation/v0.5.13/step3/s3-result-r.json)

**Replace lines 85–95 with**

```markdown
## 5. Panel R (named rerun NR-R5, reported only)
Ask whether correction 5 lowers the excess null rejections on exposed Panel R while retaining
red-control sensitivity. Run once after §4's binding measurement completes, whatever its result,
only if the opening comment explicitly approves this procedure as an exception to DIRECTION-2026-11-30
item 2. Use manifest `docs/validation/v0.5.13/manifests/s3-manifest-r.json` and only its null and red
arms. Rebuild from the local cache using the recorded Panel R harness and 774ce6e8 F1; verify
product, normalized curve and injected-input SHA-256 values. Preserve recorded non-evaluable rows.
Compare baseline per-star arm counts with `docs/validation/v0.5.13/step3/s3-result-r.json`.
On missing input or mismatch, stop and record the gap. Otherwise score the same inputs once with
the measured oracle. Report per-class planned, rejected and lost counts with 95% star-bootstrap
intervals, side by side, at Panel R's original 5 σ_ref. The check is exploratory and post hoc.
```

**Replace lines 97–116 with**

```markdown
## 6. The work
1. Specify B′ and build a tested oracle outside `src/` in `docs/validation/v0.5.18/tools/`.
2. Record D1's model and derivative checks, seeds, timing, sizes and stops before measurement.
3. Run the synthetic measurement, then NR-R5 when §5 permits. Prepare the report and gate in every branch.
Keep one specification at `docs/plans/v0.5.18-f1-correction-5.md` and record the executed SHAs.

## 7. Reviews and the gate
- One exploratory Codex round per question, including the specification. Budget 10 rounds,
  then stop. Process diet 3 governs follow-ups, mandatory return reviews and budget exclusions.
  Findings go to a direct fix or #59, with standing maintainer stops preserved.
- The maintainer may separately commission one fresh read-only Fable advisory read of the
  specification (~300,000 tokens), with scoped known results and without deliberations.
  Its advice is optional for execution. Formal blind rule review occurs at confirmatory freeze.
- The gate is a separate fresh read-only Fable session (~300,000 tokens) on the clean pushed
  dossier, prompted only with the gate protocol and phase name. Store both answers unchanged
  with model, thread ID, prompt and SHA, recording unavailable metadata explicitly.
```

## 5. Stops, caps, records and factual claims · CHANGE

The carried labels and seven-day time box match the records. Specify what happens when the budget cannot support criterion 1, keep report approval and closure explicit, and track gate findings. Real-panel `a` and `b` require an independent true-noise reference. BM supports the interpolation-error hypothesis, and the note explicitly limits the causal claim. [F1 real-noise note](/C:/Projetos/refute/.cache/v0518cw/codex-checkout/docs/validation/v0.5.14/note/f1-real-noise-note.md)

**Replace lines 33–40 with**

```markdown
- **Post-result design.** The thresholds, Panel R, BM, the 2026-11-30 direction reviews and
  earlier correction results are known. Cite them in any later pre-registration. Only
  the prospective pool in `v0.5.17-pool-rule.md` revision 3 protects confirmation.
- **Confirmation is another phase.** Its freeze review considers the gate proposal, pool rule
  and correction 5 together before adoption and lock. It checks source equivalence to the
  oracle and fixes the F1 SHA, seeds and attempt under its own authorization.
- **Single attempt.** If criterion 1 fails, report the result and end this design round.
```

**Replace lines 118–142 with**

```markdown
## 8. Stops
1. **Opening comment:** approve the committed charter by SHA, confirm the round count, explicitly
   approve NR-R5 and authorize the two Fable purposes, number and cost. Link ROADMAP before work.
2. **Final comment:** explicitly decide report approval, specification disposition and closure.
   Track WEAKENED findings. REFUTED requires an explicit case (c) decision to close with limits.
Standing stops remain. The specification is input to the later freeze review.

## 9. Caps
- 30 CPU-h under the v0.5.16 job-object meter and caps ledger, including failed and abandoned
  scientific runs. Forecast used plus remaining CPU, checks and a reserve from D1 timing.
  Above 80%, trim reported work or stop before the affected run for a one-line cap raise.
  If the binding design still cannot fit, record criterion 1 as not run.
- 0 GB of downloads, 2 GB peak disk. CLAUDE.md machine rules apply.

## 10. Exit criteria and records
1. **Synthetic:** all §4 binding decisions hold. Report bounds, baseline and every cell's
   disposition, including unresolved or unrun cells. Claim no infeasibility.
2. **Specification:** complete, tested and Codex-reviewed. Assess independently of criterion 1.
- Seven calendar days from approval, subject to ROADMAP item 3. At expiry record each criterion
  as met, failed or not run. Only the maintainer closes or advances the phase.
- One report carries the literal labels and links the append-only run and errata logs.
```

**Overall verdict: APPROVABLE WITH CHANGES.** The revised charter can define a sound exploratory test. Its 30 CPU-h budget remains conditional on measured feasibility.

