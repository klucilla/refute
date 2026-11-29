# Codex, BC1 (one round): the approved #227 rerun procedure, before it runs

You are a read-only reviewer in the Refute repository (current directory). Do not modify any
file. Do not run any test or the probe. Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.
You have no network.

## The decision (BC1, #218, block BC; translated)

> One Codex round on the three approved files (probe, wrapper, unit): the probe reproduces the
> checks of #227's probe without change; the 183 are the 16 new ones plus the 167 frozen ones;
> the wrapper runs only on the src/ of 774ce6e8 and writes ok only with 183 of 183; the unit is
> scientific, without retry; nothing scores an S2 case. A blocking finding is a STOP: nothing
> runs and no file changes without a new approval.

The approval (#218, comment 7257602493) names the procedure as committed in
`506d6f3288ff0262732f8ba0865a7e8b3bbf46bf` and BC2 requires `m227-sc3-junit.json` to give
`ok: true` with 183 of 183 passed, 0 failures, 0 errors, 0 skipped.

## What to read

- **The three approved files (commit `506d6f32`):**
  - `docs/validation/v0.5.13/step3/s2/probe_m227_sc3.py` (the probe);
  - `docs/validation/v0.5.13/tools/m227_sc3_probe.py` (the wrapper);
  - `docs/validation/v0.5.13/units/m227-sc3-probe.json` (the unit).
- **#227's probe and its inputs (not edited):** `docs/validation/v0.5.13/step2/probe_m227.py`,
  `docs/validation/v0.5.13/manifests/m227-manifest.json`,
  `docs/validation/v0.5.13/manifests/m227-sc3-manifest.json`,
  `docs/validation/v0.5.13/step2/recipes.json`, `tests/v0512_case_eval.py`.
- **The src/ commit and its evidence:** `docs/validation/v0.5.13/step3/s2/ay2-ci-evidence.json`
  (`after_sha`), `git log -1 -- src/refute/` paths touched by `774ce6e8`.
- **The test runner:** `scripts/run_tests_affinity.ps1`; `pyproject.toml` (`[tool.pytest]`).
- **The meter:** `docs/validation/v0.5.13/tools/launch_v8.py` and the chain it loads
  (`launch_v7.py` ... `launch_v1.py`): how `scientific` / `emits_case_values` units are refused a
  retry, how `outputs` are copied.
- **S2's seed ranges:** `docs/validation/v0.5.13/tools/s3_synth2.py` (uncommitted, `BASE`, the
  declared ranges), only to check that the probe touches none of them.

## What to check

1. Do `probe_m227_sc3.py`'s per-assertion checks equal `step2/probe_m227.py`'s, line for line in
   substance (same comparisons, tolerances, fields, order), with only the assertion list and the
   input SHA checks added?
2. Are the 183 assertions exactly #227's 183 IDs in #227's order, with the 16 of
   `m227-sc3-manifest.json` replacing #227's entries of the same IDs and the other 167 taken
   unchanged from `m227-manifest.json`? Does collection refuse otherwise (subset, SHA-256 of
   #227's manifest and of the recipes, 183 distinct)?
3. Does the wrapper refuse to run unless `src/` at HEAD and in the working tree equals
   `774ce6e8`'s and the inputs are committed and clean? Can it write `ok: true` with anything
   other than 183 passed of the 183 expected IDs, 0 failing, 0 errors, 0 skipped, none missing,
   extra, repeated or with the wrong classname?
4. Is the unit scientific and `emits_case_values`, so that the meter refuses any retry? Are its
   outputs the two files named?
5. Does anything in the probe or the wrapper build, run or score an S2 case (seeds 225,000,000 +
   ..., measurement `v0513-s3-s2`), call F1 or the oracle on S2 data, or read a real light curve?

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
