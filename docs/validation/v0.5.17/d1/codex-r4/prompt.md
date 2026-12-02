Round 4 of the same review. The checkout `C:/Projetos/refute/.cache/v0517/codex-d1-checkout` is now at commit `a0f9996e7e2b1a66a82e1d7e73fc0d06eb33f7ae` (detached, clean). Same rules: read-only; do not create, edit or delete files; do not run any tool of the phase, not even its self-tests; read-only Python of your own on committed files is fine (for example `tail_enclosure` alone, which reads no data); do not compute the derived thresholds or any result. Answer in English.

**What changed** (`git diff d409a230 a0f9996e -- docs/validation/v0.5.17`): your round-3 blocking item. `sim17.py` now states and applies an explicit floating-point error budget (constants `S1_H_REL`, `S1_REL`, `S1_DELTA_R`, `S1_ABS`; `tail_enclosure`, `rho_enclosure`, the ratio bounds in `_calibrate_one`), and the D1 record revision 4, §2, lists each term with its bound. The two wording points are applied.

**Check and answer:** does the budget now justify the enclosure used to certify S1 (each term's bound and whether the widening covers it; the lookup at both ends of the transformed correlation's interval; the indices at the ends of the knot array)? Anything else blocking before the binding chain (`seeds-2`, `selftest-toy-2`, `d17-check`, ...)?

**Your answer:** a verdict line `SOUND` or `FIX_REQUIRED`, then each blocking item with the exact change (file and lines), then non-blocking items, briefly.
