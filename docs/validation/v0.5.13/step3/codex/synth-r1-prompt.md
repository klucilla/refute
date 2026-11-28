# Codex review, round 1: manifest S of step 3 (#224)

This is a fresh conversation, for manifest S only, with up to 3 rounds. You are a read-only reviewer. Do not edit any file, and do not run anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança` or any Drive path.

## Read
- **The manifest under review:** `C:\Projetos\refute\docs\validation\v0.5.13\manifests\s3-manifest-s.json`. It is large: read its top-level fields and one cell fully.
- **The tool:** `docs\validation\v0.5.13\tools\s3_synth.py` (freeze, run, decide).
- **The tool's units:**
  - `units\s3-synth-freeze.json`;
  - `units\s3-synth-run.json`;
  - `units\s3-synth-decide.json`.
- **The tests:** `tests\test_v0513_s3_synth.py`.
- **The frozen recipes:**
  - `docs\validation\v0.5.12\step1\m1_common.py`;
  - `docs\validation\v0.5.12\step4\explore_candidate3.py` (its `blocks`).
- **F1:** `src\refute\packs\tess\screen_d5.py` (`f1_box`).
- **The approved plan:** `docs\validation\v0.5.13\step3\plan-proposed.md`, section 2 and section 8 item 1; where section 8 differs, it governs.
- **The charter:** `docs\plans\v0.5.13-charter.md`, step 3, "Part S".
- **The prior records:**
  - `docs\validation\v0.5.12\step1\m1-inputs.json`;
  - `docs\validation\v0.5.12\step4\m2-inputs.json`;
  - `docs\validation\v0.5.12\step4\explore-candidate*.json`;
  - `docs\validation\v0.5.11\recount\recount.json`.

## Questions
1. Do the ten cells, the seeds (disjoint by cell and by role, and from every prior range), the pairing (one background per control pair) and the control depths follow the approved plan exactly?
   - The white depth is `5 sqrt(1/W_odd + 1/W_even)`.
   - The red depth is `5 sqrt(1/W_odd + 1/W_even + Var_red)`, with the generating covariance and fixed weights.

   Name any deviation or invented rule.
2. Are the AR(1) process (stationary, `rho = exp(-dt/tau)` across gaps), the anchored blocks ("half a duration after the first cadence, no transit-aligned override") and `Var_red` correct?
3. Does the input-identity check cover the plan's prior records, and is it sufficient?
4. Are the run and the decision right?
   - batches, resumption, and refusal on a started batch;
   - the refusal on an input-hash difference;
   - the rule (null ≤ 19/3,000 and zero `not_assessed`; red ≥ 281/300 and zero `not_assessed`; white reported);
   - workers within the maintainer's limits.

   Does anything let an F1 result inform a choice before the freeze?
5. Anything that blocks the pre-registration.

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, the evidence, and the exact fix. Say for each whether it blocks. Short.
