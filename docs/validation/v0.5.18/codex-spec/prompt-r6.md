Round 6, a final check (same read-only rules). The checkout under review now sits at commit `0e099858ce6014725a3ea3aa6f829bb4d9d77554` (detached; check with `git rev-parse HEAD` and stop if it differs). Read `git diff 706a7e76 0e099858 -- docs/validation/v0.5.18 tests/test_v0518_d1_tools.py`: your round 5's texts applied. One addition is not your text: `cell_quadratic`, the undecorated helper that computes your S1 covariance formula, is exempt from the pin together with `arm_variances`.

Check, by number:

1. Are your round 5 items 1 to 4 applied as you required (file and line)?
2. Is `runlog18.module_shape` / `pin_ast_ok` now sound for `geometry-1`, and does it hold on the current `sim18.py` (the test `test_geometry_pin_holds_on_the_current_sim18`)?
3. Does `sim18.cell_quadratic` compute q_d' C_cell q_d with your S1 formula for each column, and is its test a real check?

Do not reopen the design. Answer in English, short. First line exactly one of `CHECKED` or `FIX_REQUIRED`. Then the three numbered answers, each at most three lines, with file and line, and for each needed fix the exact replacement text. A fix you require now is applied without a further round unless it changes a binding threshold or cell list.
