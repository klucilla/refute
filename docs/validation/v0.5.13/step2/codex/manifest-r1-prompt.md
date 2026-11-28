# Codex review, round 1 of up to 3: the #227 branch-to-assertion manifest (step 2 of v0.5.13)

This is a fresh conversation. You are a read-only reviewer: do not edit any file, and do not run
anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.
**Do not open `src/`, `tests/v0512_oracles.py`, `docs/validation/v0.5.12/step2/cases.json`, or
any `cases*.json` or probe result.** The expected values must be checkable from the recipes, the
fixtures and the spec alone. This is a pre-registration: the probe has not run.

## What was decided (read, do not reopen)
- The approved plan: `C:\Projetos\refute\docs\validation\v0.5.13\step2\plan-proposed-r2.md`
  (approved in #218, block AD2), with **reading A** of the MES reference set (AD1): reference =
  `d(t,0) > T` and `d(t,φ) > T`.
- **AF1** (the maintainer's decision of 2026-11-28, #218), in English: where the model cannot
  guarantee the returned cell within one grid step under the frozen 5σ bounds, the phase becomes
  realization-dependent, by the same rule plan r2 applies to C01's selected secondary and C08's
  extrema. The accepted cells come from the frozen rule, computed by the generator: every
  eligible cell whose 5σ upper bound reaches the lower bound of the best cell. The manifest
  records the computed list and the computation. δ_sec and MES_sec of C04 stay asserted, bound to
  the returned cell, each with its own cell's 5σ interval; a returned cell outside the computed
  set fails. C03 keeps the one-step phase assertion. No tolerance, rule or target changes. If
  another field shows the same situation, the same rule applies and each case is listed; if it
  does not fit, the work stops.
- **AF2:** the schema unit's fixes after its single Codex round (REFUTED, five findings) were not
  reviewed again. Review them here.

## Read
- The spec: `C:\Projetos\refute\docs\plans\v0.5.11-spec.md`, sections 5 and 6, and F1 by
  `C:\Projetos\refute\docs\plans\v0.5.12-spec-correction-2-r1.md`, section 4.
- The inputs: `docs\validation\v0.5.13\step2\recipes.json`, `docs\validation\v0.5.13\step2\schema.json`,
  `tests\v0512_fixtures.py`.
- The case design (intended states only): `docs\validation\v0.5.12\step2\cases_build.py`.
- The generator: `docs\validation\v0.5.13\tools\m227_expect.py`; its output
  `docs\validation\v0.5.13\step2\manifest.json` and `manifest-README.md`.
- The checks: `docs\validation\v0.5.13\tools\m227_complete.py` (output `step2\complete.json`) and
  `docs\validation\v0.5.13\tools\m227_collect.py` (output `step2\collect.json`).
- The probe: `docs\validation\v0.5.13\step2\probe_m227.py`, and the evaluator it calls,
  `tests\v0512_case_eval.py` (`records()` and `_close()` only).
- The units: `docs\validation\v0.5.13\units\m227-expect.json`, `m227-complete.json`,
  `m227-collect.json`, `m227-probe.json`.
- AF2: `docs\validation\v0.5.13\tools\m227_schema.py`, `docs\validation\v0.5.13\units\m227-schema.json`,
  `tests\test_v0513_m227_schema_guard.py`, and that round's findings,
  `docs\validation\v0.5.13\step2\codex\schema-r1-answer.md`.

## Questions
1. **The map.** Is every field of every C case in exactly one class, with the right class?
   Check in particular: the FIXED set against `cases_build.py`'s intended states; the C08 null
   (no injected target; its extrema realization-dependent; coverage, FA1, FA2 and F1 asserted);
   C01's selected secondary; `oe_box` only where the sampled parity means differ by 5 SE or more;
   F1_trap fit cadences by parity in the inclusive ±2T window; F3's `R_star_rsun`; the six legacy
   values and their inherited tolerances (do `atol`/`rtol` match v0.5.12, and does the probe apply
   `_close`'s rule?).
2. **The derivations.** Are the expected values and intervals right from the spec and the
   recipes: the noiseless profile under reading A, the exact laws (noncentral χ² for σ_w², the bin
   variance, s² and Q₀; Gaussian for δ), the Bonferroni split, the monotone propagation through
   MES, σ_par and OE_box, the tie envelopes (1e-9 d), the bins from the first valid time, FA1/FA2?
   Recompute at least C03's and C04's secondary and one F1 case independently.
3. **AF1.** Is `accepted_set` the maintainer's rule as written, and the same comparator as the
   phase-allowance check? Is the best cell defined defensibly? Is the computed set for C04 right
   (the manifest says 70, 71, 72), and is any other field in the same situation but not caught?
   Are the δ/MES intervals per accepted cell and their split right?
4. **The probe, the completeness check and the collection.** Can the probe pass when the code
   is wrong, or fail when it is right (cell mapping from the reported phase, integer counts,
   missing keys, `rel` with rtol 0)? Does `m227-complete` prove what plan items 1 and 5 require
   (opened files, imports, seeds, byte identity)? Does `m227-collect` prove the probe is outside
   CI's collection?
5. **AF2, the schema unit after its fixes.** Do the fixes of the five findings hold? Can a value
   reach the output, stdout, stderr or the journal? Does the guard test prove the guard?

## Answer
- One verdict: `SURVIVED`, `WEAKENED` or `REFUTED`.
- Then the findings, numbered, each with file and line, the evidence, and the exact fix. Say for
  each whether it blocks the pre-registration.

Short.
