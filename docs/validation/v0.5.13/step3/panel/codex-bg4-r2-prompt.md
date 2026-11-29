# Codex, BG4 round 2 (the same conversation): the panel tools after the maintainer's BH1

The same rules as round 1: read only, run nothing, no network, nothing under `K:\Meu Drive\Pessoal\Segurança`.

## What changed

**The maintainer's decisions on your round 1** (block BH, #218, BH1; translated):

> 1. the 80 % rule: over the NOMINAL cadences of the SPOC two-minute product (the plan, line 113),
>    as in the cost probe (60 of 75 in a 150-minute window);
> 2. the sizing: without the 10-bin minimum; exactly the plan's prescription (lines 115 to 119:
>    inverse-variance weights; red term = variance of the means of nonoverlapping out-of-transit
>    bins, duration wide, minus the expected white variance, floored at zero); a non-finite
>    reference makes the slot non-evaluable (line 129);
> 3. the decision: refuse a row whose hash differs from manifest R, a duplicate row and an
>    unknown state, and check the hash of its own code;
> 4. AM2's reports: the default detrend's upper-clip count per star and per class, the declared
>    limit with my AM2 text, the red-control approximation and S2's 4 limits written in full;
> 5. the two tool findings: the run checks manifest R's fields against the screening; the tools
>    read amendment 9's adoption record.

**Block BH's rule:**
- a finding that only brings the code back to what the approved plan (`step3/plan-proposed.md`) or a decision of the maintainer already says is fixed, and the work goes on;
- a tool finding is fixed, and the work goes on;
- a finding that requires changing a rule, threshold, cell, seed or result beyond that stops the work.

**Amendment 9 is adopted** (BH0): `docs/plans/v0.5.13-amendment-9/adoption.md`. The meter is `launch_v9.py`.

**The commit:** `git show HEAD`, which changes `tools/s3_panel.py`, `tools/s3_screen.py` (`amendment9_problems`) and the two test files. The JUnit counts 47 of 47 passed; do not run the tests.

## What to check

1. Is each of your round-1 findings resolved as the maintainer decided, without a new deviation from the plan? In particular, check:
   - `draw_geometry`, `MIN_PER_EPOCH`;
   - `reference_terms`;
   - `records_problems`, `decide_code_problems`;
   - `am2_limit`, `s2_limits`, the clip counts, `dump`;
   - `manifest_r_problems`;
   - `amendment9_problems`.
2. Anything still blocking in the chain gate, single use, the decision or the reports. Check also anything the fixes broke.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- one of: tool-only, plan-conformance, or a rule change beyond the plan;
- its file and line.
