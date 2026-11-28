# v0.5.13, Part A, step 2 (#227): the proposed plan, revision 2 (not the manifest)

**Revision 1** was written under the maintainer's decision AB2 (#218, block AB, recorded at
comment 7241202507). It was revised once after Codex's round (verdict `WEAKENED`, six findings, all
applied) and stored as `plan-proposed.md` (commit `b44de698`).

**Revision 2** follows the maintainer's review AC (#218, block AC, recorded at comment 7241590825).
It changes three things:
- AC1, the MES reference set: section 2, item 3, now gives the spec's exact text and both
  readings, and leaves the choice to the maintainer;
- AC2, the classification of a failure: section 4;
- the calendar (section 7), for that choice.

Revision 2 was reviewed in Codex's round 2, in the same thread as round 1. The verdict was
`WEAKENED`, with four findings, all applied below.

Codex's replacement texts are quoted as written where they set a rule. Labels: `exploratory`,
`method_status: not_validated`. **Nothing here is written or run yet:** no manifest, no test, no
probe.

## 1. What binds step 2

- **The charter's step 2** (commit `04402e7a`, section 3, Codex r1 item 1):
  - push a branch-to-assertion manifest before the probe;
  - for each #223 field determined by the generator, freeze the expected value, its independent
    derivation and its tolerance;
  - use the circular phase distance with one grid step; the generated profile and the sampled
    cadence overlap for depth; and the generating depth, noise and cadence or epoch counts for
    MES;
  - give the basis of every tolerance, and list every field the model does not determine;
  - freeze the JUnit IDs and strict expected failures before the probe;
  - keep failed probes;
  - an oracle correction preserves the original, and a source correction requires the exact-diff
    stop;
  - the assertions are derived from the generating model's parameters, independently of
    `tests/v0512_oracles.py`.
- **The order proof** (section 8, Codex r1 item 6, and r2 item 3):
  - the evidence commit binds the source SHA, the commands, the input and configuration hashes,
    the trigger and the case IDs;
  - the checker verifies the exact push SHA, the CI run ID, `event=push`, `record-only`, and a CI
    `created_at` earlier than the journal start. A mismatch blocks the launch.
- **The exit criterion** (section 3, criterion 2): #227 passes when every required assertion
  passes in the final JUnit, without a skip or an expected failure, with the order proved by a
  push.
- **The stops.** Section 9: stop 3 (`src/`, by its exact diff with Codex's review) and stop 8 (an
  unapproved rerun). Process diet 2, item 2: a pre-registration checkpoint is never merged with
  the step after it.
- **The amendments.**
  - Amendment 4 sets step 2's checkpoint: 2026-12-05, met by 23:59:59 UTC that day.
  - Amendments 1, 2, 3 and 5b do not change step 2. Amendment 2 decided #226, which is met (V1).
- **#227's text** names the review's correction: the secondary's phase within one grid step,
  `delta_pri` and `delta_sec` against the injected depths, and MES against depth, sigma and count.
  Of the 130 values asserted in v0.5.12's `cases.json`, 6 are `source: model`.

## 2. What the manifest must fix

One manifest (JSON) and its README, written by a generator script from a **recipe-only input**.

1. **The input, prepared separately (Codex item 5).**
   - A separate unit extracts, from the 47 cases of `cases.json` (8 C, 14 N without N09, 25 R),
     only `id`, `recipe`, `branches`, `entry` and `patches` (item 2) into `recipes.json`. It is
     hashed, and nothing else is written.
   - The generator reads only `recipes.json`, `tests/v0512_fixtures.py` (the geometry: `times()`,
     P, t0, T) and the spec's constants. It never loads `cases.json`, the oracle or `src/`. A test
     checks its imports and the files it opens.
2. **The branch-to-assertion map** (Codex item 2, as written):
   > For each #223 case, map branch, entry point, fault injection and asserted field to its test
   > ID or explicit exclusion reason. Preserve legacy state and reason checks. Distinguish exact
   > geometry, model intervals and realization-dependent outputs. Include FA1/FA2 and computable
   > coverage even for C08. Count valid C01 fit cadences by candidate-epoch parity in the
   > inclusive ±2T window. Classify C01's selected secondary and C08's selected extrema as
   > realization-dependent. Check sampled parity means before classifying equal-depth statistics.

   Three classes, each field in exactly one:
   - **exact geometry** (atol 0): counts, coverage, FA1 and FA2 (closed forms of T/P), and the fit
     cadences by parity;
   - **model intervals:** phases, `delta_pri`, `delta_sec`, MES, C02's `OE_box`, and the 6 legacy
     model values with their inherited tolerances stated;
   - **realization-dependent,** not asserted, each with its reason:
     - the selected extrema of the null C08 and the selected secondary of C01;
     - ter and pos, `F_red` and MS1 to MS6;
     - `OE_box` and `OE_trap` where the sampled parity means are equal. These are classified only
       after the sampled parity means are checked.
3. **Phase, depth and cell selection** (Codex item 3, as written, except for the reference set,
   which r2 replaces by the spec's text below):
   > Enumerate the specified grid, including wraparound, cell eligibility, 2T/3T exclusions and
   > the smallest-index tie rule. At each cell, compute δ from the complete sampled profile using
   > `d(t,φ)>T` for the reference and `d(t,φ)≤T/2` for the event. Allow one circular grid step
   > from the injected phase and bind δ and MES to the returned cell. Verify the phase allowance
   > against competing cells under the frozen noise bounds.

   **The reference set of the MES cells: the spec's exact text** (`docs/plans/v0.5.11-spec.md`,
   the frozen section 5):
   - **Line 182 (Shared quantities):** "**The out-of-transit baseline** [choice]: the points with
     d(t, 0) > T (strict). Every box depth uses this one baseline."
   - **Line 203 (Report-only MES series):** "**The box depth at phase φ:** δ(φ) = x̄(baseline
     points with d(t, φ) > T) − x̄(points with d(t, φ) ≤ T/2)."

   No other line defines the MES reference set. Line 209 sets only the counts a cell needs: at
   least 3 in-event points and 10 reference points.

   Lines 165 to 168 also apply: the valid-point filter comes first.

   **Two readings, and the choice is the maintainer's before the manifest** (AC1). Codex's round
   2, as written:
   > Apply the valid-point filter first. The event uses all valid points with `d(t,φ) ≤ T/2`. For
   > the reference, A applies both `d(t,0) > T` and `d(t,φ) > T`, excluding the primary window. B
   > applies only `d(t,φ) > T`, allowing the primary window into the secondary reference. The
   > defined baseline and "Every box depth" favor A. The maintainer chooses and records the
   > reading before the manifest.

   Revision 1 and Codex's round 1 both used reading B, which shows that line 203 can be read that
   way. The plan does not choose.

   **C04 under each reading.** The unit `c04-readings` (tool `tools/c04_readings.py`) computed it
   from the recipe, the fixtures and the spec only (no `src/`, no oracle, no case record):
   noiseless flux, equal weights, MES = δ·√n/σ with σ = 1e-4 and σ_r = 0. The grid step is
   0.0070383 in phase, over 143 cells. The secondary event is the same cell in both readings:
   j = 71, φ = 0.4997185, 105 in-event points.

   | Reading | Reference points at the secondary cell | δ_sec | MES_sec | δ_pri (j = 0) |
   | --- | --- | --- | --- | --- |
   | A (primary excluded) | 3,470 | 0.00049048 | 50.26 | 0.00998573 |
   | B (primary included) | 3,678 | 0.00020499 | 21.01 | 0.00998573 |

   The injected secondary depth is 0.0005. Under A, the shortfall comes from the sampled overlap of
   the cell's in-event window with the injected box. Under B, the primary's points in the
   reference lower its mean.

   **The same computation for C03,** for information: the secondary cell is j = 61,
   φ = 0.4293356, against 0.4324324 injected (one grid step). δ_sec is 0.00358095 under A and
   0.00329547 under B, against 0.004 injected.

   **What these values are** (Codex's round 2, as written):
   > The diagnostic uses noise-free flux and the generating white-noise scale `σ = 10⁻⁴`, with
   > `σ_r = 0`. Under A/B, C04 selects cell 71 with δ = `0.00049048`/`0.00020499` and fixed-scale
   > MES = `50.26`/`21.01`. C03 selects cell 61 with δ = `0.00358095`/`0.00329547` and fixed-scale
   > MES = `366.94`/`337.69`. Applying the spec's baseline and bin estimators to the noise-free
   > flux yields MES ≈ `19.49`/`8.15` for C04 and `17.57`/`16.17` for C03, at the same cells.
   > These are diagnostic values.

   The values with the spec's estimators are Codex's own computation; the meter did not recompute
   them. The manifest's MES expectations follow item 4's joint bounds, not these diagnostics.

   **Whichever reading is chosen:**
   - the expectation is the full noiseless profile at each cell under that reading;
   - the expected `delta_sec` is the profile's value at the returned cell, not the injected
     depth.

   **The chosen reading is frozen before the manifest,** recorded in #218 and in the manifest.
   It is never changed after the probe: a failure on that field is classified under section 4,
   which preserves the reading.
4. **Noise and tolerances, frozen before any expectation is generated** (Codex item 4, as
   written):
   > Before generating expectations, freeze five-Gaussian-SE tail coverage for fixed-cell depth
   > contrasts, exact counts, and simultaneous bounds over the eligible cells. For MES, derive
   > joint bounds from the cadence Gaussian model for δ, the primary-baseline variance and the
   > clipped bin-variance excess, including injected signal, actual bin occupancies and shared
   > samples. Propagate through the ratio and report the family error bound. For C02 use
   > correction 2's parity contrast and effective epoch counts. Preserve the six legacy model
   > checks and identify their inherited tolerances explicitly. Stop if the new bounds cannot
   > support the fixed acceptance criteria.

   **No per-field tuning.** If a bound cannot support the fixed criterion, the work stops and is
   reported. The bound is not widened.
5. **Completeness, checked by a script.** Every case, branch, entry point, fault injection and
   section 5 output field appears exactly once in the map.
6. **The JUnit IDs and the strict expected failures.** The IDs come from a collection that runs no
   case. No strict expected failure is planned. Any one is named with its reason before the push,
   never after.
7. **The binding** (Codex item 1): the source SHA, the commands, the input and configuration
   hashes (`recipes.json`, the generator, the test file), the case IDs, the test IDs, the strict
   expected failures and the approval trigger.

## 3. What runs, in order

Codex item 1, as written:
> Keep the #227 probe outside automatic test discovery. Before approval, run only static checks
> and collection that executes no case. Push code and tests separately. Push the manifest in one
> non-merge fast-forward `CI: order-proof` commit binding the source SHA, commands, input and
> configuration hashes, case IDs, test IDs, strict xfails and approval trigger. After explicit
> #218 approval, verify the exact push SHA, CI run ID, `event=push`, `record-only` and
> `created_at` earlier than the probe journal start. Block on any mismatch. Pass only if all
> frozen IDs occur exactly once and pass in final JUnit, with zero errors, skips or xfails.
> Preserve failed attempts and original manifests. Require the exact-diff stop before a `src/`
> correction and separate approval of any rerun's reason and procedure.

The units, each committed before its first run:
1. **`m227-recipes`:** the recipe-only extraction, hashed.
2. **`m227-expect`:** the generator writes the manifest and the README.
3. **`m227-complete`:** the completeness check, and the generator's import and file guard.
4. **`m227-collect`:** the collection that executes no case. The probe's tests live outside
   automatic discovery, for example in a path or under a marker that CI does not collect, so
   CI's run of the code push does not run them.
5. **Code and tests pushed** in a normal commit. `src/` is not changed.
6. **A fresh Codex conversation reviews the map and the tolerance derivation,** reading only the
   recipes, the fixtures and the spec (Codex item 5). Up to 3 rounds, because this is a
   pre-registration.
7. **The manifest pushed** in a single `CI: order-proof` evidence commit. **This is the stop:** the
   maintainer approves the probe in #218. The pre-registration checkpoint is not merged with the
   probe.
8. **`m227-probe`, once, after that approval and the receipt check.** `pytest` on the frozen IDs,
   with `--junitxml`.
9. **The record:** the JUnit, its counts read from the XML, and the decision.

## 4. What decides

- **#227 passes** when all frozen IDs occur exactly once and pass in the final JUnit, with zero
  errors, skips or expected failures, and the order is proved by the push (exit criterion 2).
- **A failure stops step 2.** The attempt and the original manifest are kept, and the cause is
  classified:
  - **(a) A manifest error** (an oracle correction): a new manifest version preserves the
    original, with a new order proof. The re-probe needs the approval of its reason and exact
    procedure in #218.
  - **(b) A `src/` defect in a #223 value:** the exact-diff stop, with Codex's review and the
    maintainer's approval, then a re-probe approved the same way.
- **The rules for a classification and a correction** (AC2):
  1. **When a correction of an expected value (case a) is valid.** Only when it cites the
     derivation error in the recipe or in the spec, and that error can be shown without the
     probe's result. The observed difference alone is never a reason.
  2. **Who decides (a) or (b).** Each classification goes through one Codex round and the
     maintainer's approval in #218, before any new manifest is written.
  3. **What a corrected manifest can change.** Only the expected value whose derivation error was
     shown. No tolerance, field or class changes, and the reading of section 2, item 3, stays.
  4. **The count.** The report counts the corrections, with the cited error of each.
  5. **The whole rule** (Codex's round 2, as written):
     > Freeze the approved reading before the manifest. After a failure, preserve the attempt and
     > original manifest. Obtain one Codex round and #218 approval for each classification before
     > corrective work. Correct an expected value only when the cited recipe or specification
     > demonstrates the derivation error without the probe result. Preserve the reading,
     > tolerances, fields and classes, and count each correction in the report. If the cause
     > remains unresolved, keep #227 stopped. Require exact-diff review and approval before a
     > source correction, stop 4 for any specification correction, and a new order proof plus
     > separate approval of the exact procedure before any re-probe.
- **No target, tolerance or rule changes after the probe.**

## 5. The oracle values already seen: a declared limit

**What was seen:**
- While reading for V5 (2026-11-27), the agent saw the start of `cases.json`, including oracle
  values of the computed records (F2 and U1 of C01, C03, C04 and C08).
- The v0.5.12 gate review, section 3, row 4, also discloses a C03 value: the oracle gives
  0.4293 for the secondary's phase.

**What it affects.** The expected values come only from the recipes, through a recipe-only input
prepared separately, so they cannot read the oracle values. Three choices could still reflect what
the agent saw, and cannot be shown blind:
- which fields are asserted;
- how each field is classified;
- the tolerance derivation.

**The mitigations:**
- one tolerance rule, frozen in this plan before any expected value is generated;
- every field classified, with completeness checked by a script;
- the recipe-only input;
- a fresh Codex conversation that reviews the map and the tolerances from the recipes, the fixtures
  and the spec only (Codex item 5).

**The label, proposed for the manifest and the report:**

> #227's model assertions were written after the agent had seen part of the v0.5.12 oracle values
> (V5, 2026-11-27) and the C03 value in the v0.5.12 gate review (section 3, row 4); the expected
> values come only from a recipe-only input, and the tolerance rule was frozen before they were
> generated, but the choice of fields and tolerances is not blind.

The existing targets and exit criterion 2 are carried forward unchanged.

## 6. Cost

- **CPU:** under 0.3 CPU-h. The charter reserves 1 CPU-h for #227.
- **Downloads:** none, beyond the `gh`, push and Codex units.
- **Codex:**
  - this plan's rounds (revision 1: `WEAKENED`; revision 2: in the same thread);
  - a fresh conversation on the manifest, with up to 3 rounds;
  - one round for each classification of a failure (AC2).

## 7. Calendar to 2026-12-05 (checkpoint by 23:59:59 UTC)

Codex item 6, as written:
> Target 1 December for the reviewed evidence push and 2 December for the first probe,
> conditional on approval and receipt verification. Reserve 3–5 December for a possible
> correction, subject to the applicable reviews, approvals and measured headroom. Report a missed
> checkpoint in #218 the same day and leave #227 unmet until it passes.

| Date | Work | Stop |
| --- | --- | --- |
| 2026-11-28 | This plan and Codex's round; revision 2 under AC | **STOP: the plan and the choice of reading A or B (section 2, item 3), for the maintainer** |
| 2026-11-29 to 11-30 (after the plan's approval and the choice of reading) | The recipe extraction, the generator, the completeness check, the test file (outside discovery) and the units; ruff and static checks; the code push; the fresh Codex review of the map and the tolerances | Codex's round 2, as written: "Before the fresh blind review, record authorization of its purpose, round count and cost. Stop if a bound cannot support the criterion. Keep the evidence-push checkpoint and probe approval separate, and report any missed checkpoint in #218 that day." The authorization asked for: one fresh Codex conversation, up to 3 rounds, about 50 MB estimated per round. |
| 2026-12-01 | The manifest pushed with `CI: order-proof` | **STOP: the pre-registration checkpoint; the maintainer approves the probe** |
| 2026-12-02 | The receipt check; the probe, once; the JUnit counts and the decision | **STOP: the result** |
| 2026-12-03 to 12-05 | Margin for one correction cycle, subject to its reviews, approvals and the measured headroom | each stop as in section 4 |

If the checkpoint is missed, it is reported in #218 the same day, and #227 stays unmet until it
passes.
