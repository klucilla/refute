# Codex, BF3 round 2 (the same conversation as round 1): the screening manifest, frozen again

The same rules as round 1:
- read only, and run nothing;
- no network;
- nothing under `K:\Meu Drive\Pessoal\Segurança`;
- no light curve and no MAST access.

## What happened since your round 1 (blocks BF, BG and BH, #218)

- **Your four round-1 findings were fixed** (commit `a6633eff`). The re-freeze then refused: the projection did not fit the old ceilings (`step3/screen/bf2-projection-stop.md`).
- **Amendment 9 is adopted.** It sets 50,400 CPU-s, 9 GB, and one reading: `consumed + 1.1 × (remaining projection + reserves) ≤ ceiling`. See `docs/plans/v0.5.13-amendment-9/adoption.md`. The meter is `tools/launch_v9.py`.
- **The panel's tools were written** (`tools/s3_panel.py` and the units `s3-panel-*`). They were corrected by the maintainer's decisions and reviewed in another conversation: rounds `REFUTED`, `WEAKENED` and `WEAKENED`. Round 3's four tool and plan-conformance items were fixed after that last round (the last commit before this manifest). They are part of what you now review, because this manifest binds them.
- **The screening tool `tools/s3_screen.py` now:**
  - uses amendment 9's ceilings and reading in `projection`;
  - checks the adoption (`amendment9_problems`, with git's comparison);
  - binds the code of the rest of the chain in `chain_code_sha256` (`chain_code_problems`), checked at the freeze, at every screening part and by the panel's freeze and run;
  - binds the order-proof witness to the receipt's revision and time (`receipt_problems`).
- **The frozen manifest:** `docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json`, frozen through `launch_v9.py` as the unit's declared `checker` retry, with its reason in the journal. The metered copy is in `.cache/v0513/runs/s3-screen-manifest-r5__ea26cf229c82/`. It is uncommitted.

## Block BH's rule (translated)

> A Codex finding that only brings the code back to what the approved plan
> (step3/plan-proposed.md, 8e11e884…) or a decision of mine already says: fix it and go on. A
> tool finding: fix it and go on. A finding that requires changing a rule, threshold, cell, seed
> or result beyond that: STOP.

BH4 will then prepare one approval comment for the maintainer: the screening manifest's pre-registration line, plus the chain (MAST reads → classification and selection log pushed → manifest R pushed → panel once → decision), with the deterministic check between each step.

## What to check

1. **The manifest against the tools.** Are the lists, the order and the reconciliation unchanged from round 1? Check also the binding, the projection (its numbers and amendment 9's reading) and `chain_code_sha256` (the right files, their committed blobs).
2. **The whole chain from this manifest to the decision.**
   - Can any step run without its approval record, its order proof or the bound code? Can it read anything but the frozen products?
   - Does the chain have a gap the single approval would have to cover by trust alone?
   - Name each deterministic check, by tool and field, that a step must pass.
3. **The panel's round-3 fixes** (`reference_problem`, the record shape in `records_problems`, the slot-ID binding in `manifest_r_problems`, the receipt witness binding). Are they right?
4. **Rerun or not:** the freeze and the later steps.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- one of: tool-only, plan-conformance, or a rule change beyond the plan;
- its file and line.
