# Codex, BF3 round 1 (a new conversation): the screening manifest and the tools it calls

You are a read-only reviewer in the Refute repository (current directory).
- Do not modify any file.
- Do not run the freeze, the screening, any test, pytest, or anything that reads a light curve or reaches MAST.
- Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.
- You have no network.

## The decisions (block BF, #218; translated)

> BF1. S2, once [...]. If the 10 cells pass: record that #224 advances to Part R and go on to BF2.
>
> BF2. THE SCREENING MANIFEST (only if S2 passed), as the approved step 3 plan (section 4, item 4;
> AM4) and revision 4 (AT1, line 555) require:
> - the frozen DEV-H and DEV-T lists (cap of 120 on DEV-T, from amendment 6 rev3), the order,
>   the exposure reconciliation;
> - the binding to the corrected F1 (774ce6e8, revision 4, the approved S2 and BF1's result);
> - the CPU and download projection to the panel, within the current ceilings (43,200 CPU-s,
>   8 GB);
> - if the projection does not fit, STOP with the options.
>
> BF3. Up to 3 Codex rounds on the screening manifest and the tools it calls, until SURVIVED.
> Then commit and push with the order proof.
>
> Rules: no rerun; no lock; no change to a verdict, an approved record or anchored bytes. No real
> curve is read in this block and no MAST product is downloaded: the screening is only frozen,
> it does not run. A blocking Codex finding in a TOOL (one that touches no rule, threshold, cell,
> seed or result) is fixed and the next round runs; a finding that touches a rule or a result
> stops the work.

## State

- **S2:**
  - it ran once and passed: `step3/s3-result-s2.json`, `s2_passes: true`, commit `0877e2fa`;
  - its decision record is `step3/s2-decision.md`;
  - its approval record is `step3/prereg-approval-synth2.json` (commit `c33ee7cb`).
- **The screening tool:** `docs/validation/v0.5.13/tools/s3_screen.py`, schema 5, committed at HEAD with its tests and the unit `units/s3-screen-manifest-r5.json`.
  - `git log -3` and `git show HEAD --stat` show the change since AT4's version (schema 4).
  - BF2 added `blob_sha`, `bound_record`, `record_problems`, `binding_problems`, `f1_binding`, `s2_run_cpu_s` and `projection`.
  - BF2 also added the binding check in `manifest()` and in `preflight()`.
- **The frozen manifest:** `docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json`, written once by the unit `s3-screen-manifest-r5`.
  - The unit's run folder `.cache/v0513/runs/s3-screen-manifest-r5__aa4af0054ccb/` holds the metered copy of the manifest.
  - The file is uncommitted and unpushed.
  - `manifests/s3-screening-manifest.json` is AT4's earlier, never-pushed schema-4 output; it is not used.
- **The rules:**
  - the approved plan `step3/plan-proposed.md` (sections 3, 4 and 8);
  - amendment 6 rev3 `docs/plans/v0.5.13-charter-amendment-6-rev3.md`;
  - revision 4 `docs/plans/v0.5.13-spec-correction-3-r4.md` (line 555; section 7 for the CPU);
  - the gate `tools/s3_gate.py` and `tools/s3_approval.py`;
  - the pools `step3/pools-r3.json` and `tools/s3_pools.py`;
  - the meter `tools/launch_v8.py` to `launch_v1.py`.
- **The tests:** `tests/test_v0513_s3_screen.py`, 23 of 23 passed through the meter. Do not run them.

## What to check

1. **Rerun or not.** Process diet 2, item 4 defines a rerun as an execution that gives a case a new value of an output it already has on record. Is the freeze, or the later screening as frozen, a rerun? AT4's schema-4 manifest was never pushed or approved, and no star has a recorded activity class. If either is a rerun, say exactly which, as blocking.
2. **The binding.** Do the freeze and every screening part refuse unless all of these hold?
   - S2's manifest, approval record, receipt, result and revision 4 are committed with the recorded SHA-256 and equal in the tree;
   - `s2_passes` is true and the ten cells pass;
   - the approval approves manifest S2;
   - src/ at HEAD, in the index and in the tree equals the src/ commit of manifest S2.

   Is there any path to a MAST read without them, or with a different F1?
3. **The lists, the order and the reconciliation.** Are they unchanged from AT4's rules?
   - DEV-H is the whole frozen eligible order (8); DEV-T is the first 120 of its order;
   - the masks, `skipped` and full-phase masks, and the 60-arcsec Kepler check;
   - the pre-read check, the protected identifiers and the differences from `pools-r3.json`.

   Check also that nothing in the manifest lets a product outside the lists, or a product with another SHA-256, be read.
4. **The projection.**
   - Are its inputs the recorded ones: the ledger at the freeze, S2's metered run from the journal, the cost probe?
   - Is the arithmetic right, and is the high end conservative?
   - Does it fit 43,200 CPU-s less the 9,000 CPU-s of reserves, and 8 GB less 10 %?

   Say what it leaves out.
5. **The screening gate path** (`screen` → `preflight` → the binding, `s3_gate.check("screen", ...)` → parts and markers). Can anything reach MAST before the maintainer's approval record of this manifest and its passed order-proof receipt? Can it reach anything other than the frozen products, or a part twice?
6. **The tests** use fake records only, and read and download nothing.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- tool-only or touching a rule or result;
- its file and line.
