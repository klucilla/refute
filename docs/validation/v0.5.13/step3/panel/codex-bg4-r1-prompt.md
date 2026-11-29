# Codex, BG4 round 1 (a new conversation): the tools of manifest R and the panel

You are a read-only reviewer in the Refute repository (current directory).
- Do not modify any file.
- Do not run the freeze, the run, the decision, any test, pytest, or anything that reads a light curve, reaches MAST or calls F1.
- Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.
- You have no network.

## The decision (block BG, #218; translated)

> BG3. THE TOOLS OF MANIFEST R AND OF THE PANEL, as the approved step 3 plan requires (section
> 4, items 3 and 5; AM2 for the detrend): the injections, the slot and SNR sizing, the detrend
> with detrend_parts and the default DetrendParams (dividing at every cadence, removing none),
> the panel run and the decision, from the record only. Each unit is committed before its first
> run, single use as in S2, no change in src/. Tests only with synthetic data and fake fixtures.
>
> BG4. Up to 3 Codex rounds on BG3's tools, until SURVIVED. Commit and push.
>
> Rules: no rerun; no lock; no change to a verdict, an approved record or anchored bytes.
> Nothing of the screening or the panel runs in this block. A blocking finding in a TOOL (one
> that touches no rule, threshold, cell, seed or result) is fixed and the next round runs; a
> finding that touches a rule or a result stops the work.

## What to read

Everything is committed at HEAD (`git show HEAD --stat`):
- **The tool:** `docs/validation/v0.5.13/tools/s3_panel.py`. Its docstring states what it implements.
- **The units:** `units/s3-panel-freeze.json`, `units/s3-panel-run.json` and `units/s3-panel-decide.json`.
- **The tests:** `tests/test_v0513_s3_panel.py`, 39 of 39 passed with the screening tests through the meter. Do not run them.
- **What it reuses:**
  - `tools/s3_screen.py`: the binding to the corrected F1 and S2, `receipt_problems`, `walk`, `apply_masks` and `refute_origin_problems`. This commit also changed its projection to amendment 9's ceilings and reading;
  - `tools/m227_sc3_probe_v2.py`, the single-use guards;
  - `tools/s3_gate.py`;
  - S2's single-use run in `tools/s3_synth2.py`, as the model.
- **The rules:**
  - the approved plan `docs/validation/v0.5.13/step3/plan-proposed.md`: section 3, Part R; section 4, items 3 and 5; section 8, items 2 and 4;
  - revision 4 `docs/plans/v0.5.13-spec-correction-3-r4.md`, line 555;
  - amendment 9, proposed: `docs/plans/v0.5.13-charter-amendment-9-cpu-download.md`. The panel runs through `launch_v9.py` only after its adoption;
  - `src/refute/packs/tess/detrend.py` (`detrend_parts`), `params.py` (`DetrendParams`), `screen_d5.py` (`f1_box`) and `adapter.py` (`read_spoc_lightcurve`).

## What to check

1. **Fidelity to the plan.** Do the tools implement the plan's Part R exactly? Check each of these:
   - the seeds: the base seed from the approval commit's ID, the measurement ID `v0513-s3-initial`, and per-slot PCG64;
   - the slots and bands: 17, 17 and 16, with targets 12.5, 22.5 and 45;
   - the geometry: 2.5-hour boxes, periods log-uniform over 1 to 6 days, the epoch uniform over one period, 128 draws, and at least two epochs per parity holding 80 % of their nominal cadences;
   - the sizing: inverse-variance weights, the floored red term from duration-width out-of-transit bin means, `N_eff` from the epoch weight sums;
   - the four arms: the alternating ratio 0.60 at the same mean, the white and red controls of section 8 item 2, and validity in (0, 0.20];
   - the stress trapezoid;
   - AM2's detrending: `detrend_parts`, the default params, division at every cadence, no cadence removed, the clip count reported;
   - F1 at the injected ephemeris;
   - the rule: null ≤ 3/1,000 and red ≥ 937/1,000 per class, zero `not_assessed`, and losses as `not_assessed`;
   - the reported items.

   Name any deviation, and say whether it touches a rule or is tool-only.
2. **Rerun or not.** Is any step a rerun under Process diet 2, item 4? Does anything read hidden data or score a case outside the single run?
3. **The chain gate.** Can manifest R be frozen, or the panel run, unless all of these hold?
   - the F1 binding;
   - the screening manifest's approval and journaled receipt;
   - the selection log committed, pushed alone with its journaled receipt, with no shortfall and its walk reproduced;
   - for the run: manifest R's journaled receipt, `ci_evidence --level full` on the src/ commit, and the committed, clean code.

   Is the panel bound to the corrected F1 (`774ce6e8`) and to the exact cached bytes of the screened products?
4. **Single use.** Can the panel's cases be scored twice, or outside one plain `launch_v9.py` launch of `s3-panel-run`? Is the marker created exclusively before any F1 call and checked by every batch? Do the workers import refute from `src/` with bytecode only under the run's folder? Does a refused or incomplete run stop?
5. **The decision** reads only manifest R and hash-checked batch records. Are its tallies, Wilson intervals, cluster bootstrap and stress report right?
6. **The tests** use synthetic data and fake fixtures only, and read and download nothing real.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- tool-only or touching a rule or result;
- its file and line.
