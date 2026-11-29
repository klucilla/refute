# Codex, BD2 round 1: version 2 of the #227 rerun procedure

You are the same read-only reviewer as in BC1 (this conversation). Do not modify any file. Do not
run the probe, the wrapper, any test or pytest. Do not open anything under
`K:\Meu Drive\Pessoal\Segurança`. You have no network.

## The decision (BD0 and BD1, #218, block BD; translated)

> BD0. The approval APPROVE-BC-RERUN-M227-SC3 is void, by BC1. The three files of 506d6f32 are
> not edited: the corrected version uses new files (suffix _v2 or equivalent), and the old ones
> stay as a record.
>
> BD1. THE CORRECTED VERSION (new probe, wrapper and unit), covering:
> - finding 3: the wrapper requires committed and clean, and equal to HEAD, scripts/
>   run_tests_affinity.ps1, pyproject.toml, uv.lock and every tests/ module that the probe or
>   the evaluator import (tests/v0512_case_eval.py and tests/v0512_fixtures.py included, and any
>   other found by reading the imports); and the probe, before the first case, refuses if
>   refute.__file__ is not inside the src/ of the checked checkout (src/ equal to 774ce6e8a76d…);
> - finding 5: single use as in #227's probe (step2/probe_m227.py, _claim): a single-use
>   credential of the run and a consumption marker created with exclusive open (mode "x") before
>   the first case, bound to the commit and the SHA-256 of the three files; if the marker exists,
>   everything fails before any case. Also, the wrapper refuses any argument, and the unit does
>   not accept a repetition --approval (if the meter cannot do that per unit, the wrapper checks
>   in the journal that there is no earlier "before" of this unit and refuses if there is);
> - finding 2: the new manifest must hold exactly 16 overlay rows, no repeated ID; any duplicate
>   is a refusal;
> - nothing else changes: the assertion checks stay identical to #227's probe, and ok still
>   requires 183 of 183.
> Guard tests (refusals and the single-use marker) only with fake fixtures, without calling the
> real probe or any #223 case.
>
> BD2. Up to 3 Codex rounds on the three new files and the guard tests, until SURVIVED with no
> blocking finding.

## What to read

- **New (uncommitted until BD3):**
  - `docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py`;
  - `docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py`;
  - `docs/validation/v0.5.13/units/m227-sc3-probe-v2.json`;
  - `tests/test_v0513_m227_sc3_v2_guards.py` (it passed 18 of 18 through the meter; do not run it).
- **Old (unchanged, the record):** `step3/s2/probe_m227_sc3.py`, `tools/m227_sc3_probe.py`,
  `units/m227-sc3-probe.json` (commit `506d6f32`); your BC1 answer `step3/s2/codex-bc1-answer.md`.
- **#227's single use:** `step2/probe_m227.py` (`_claim`), `tools/m227_probe.py`,
  `tools/m227_launch_check.py` (`pytest_env`, `env_problems`).
- **The meter:** `tools/launch_v8.py` and its chain to `launch_v1.py` (`check_retry`, the
  logical key, the `before` entry's fields, the run folder, `outputs`).

## What to check

1. Finding 3: does the wrapper bind every file whose content decides the run (runner, pytest
   configuration, lock, every `tests/` module reached by the probe and the evaluator, `src/`
   including untracked files), and does the probe refuse before its first case unless `refute`
   is imported from the checkout's `src/refute`?
2. Finding 5: can the procedure run its cases twice, or once outside a plain `launch_v8.py`
   launch of this unit (an `--approval`, a retry, an extra argument, a direct pytest call, a
   second launch after any earlier attempt, finished, failed or abandoned)? Is the marker bound
   to the src/ commit and the three files' SHA-256, created exclusively before pytest starts,
   and required with the credential by the probe before any case?
3. Finding 2: is any overlay manifest with other than 16 distinct rows refused, at the wrapper
   and at collection?
4. Is everything else unchanged: the assertion checks identical to #227's probe, the 183
   assertions, the environment, the JUnit decision and `ok` (183 of 183, 0 failures, 0 errors,
   0 skipped)?
5. Do the guard tests use only fake fixtures, never calling the wrapper's `main`, never importing
   or running the probe and evaluating no #223 case, and do they test the guards that matter?

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
