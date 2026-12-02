Round 5 of the same review. The checkout `C:/Projetos/refute/.cache/v0517/codex-d1-checkout` is now at commit `3e9717d32ab89bd38d911b22104588bfa513aaab` (detached, clean). Same rules: read-only; do not create, edit or delete files; do not run any tool of the phase, not even its self-tests; read-only Python of your own on committed files is fine (for example `tail_enclosure` alone, which reads no data); do not compute the derived thresholds or any result. Answer in English.

**What changed** (`git diff a0f9996e 3e9717d3 -- docs/validation/v0.5.17`): your two round-4 items. `tail_enclosure` splits the integrand at 1 − sin u = 1/128 (constants `S1_SPLIT`, `S1_EXP_REL`, `S1_TINY`, `S1_END`), `rho_enclosure` takes each stored correlation's enclosure (`S1_R_IN`) before the affine transform, reads both ends of the transformed interval's absolute value, and normalizes by the enclosure of q(1) (`total_lo`, `total_hi`); D1 revision 5, §2, items (i) to (vii), states the budget.

**Check and answer:** does the budget now justify the enclosure used to certify S1? Anything else blocking before the binding chain?

**Your answer:** a verdict line `SOUND` or `FIX_REQUIRED`, then each blocking item with the exact change (file and lines), then non-blocking items, briefly.
