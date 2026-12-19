**AMEND-V0529-1: v0.5.29 charter, amendment 1 (the declared limit and X-01, literally).**

1. **The amendment.** [docs/plans/v0.5.29-charter-amendment-1.md](https://github.com/klucilla/refute/blob/d507ba0ccf87d04b380486dcbe2e6d4f19cda560/docs/plans/v0.5.29-charter-amendment-1.md), commit `d507ba0ccf87d04b380486dcbe2e6d4f19cda560`, SHA-256 `ee14086f6dd715e69421e4012ca0323d5397a40baa66866f70c9e7c16f600c79`, dated 2026-12-19. Its only change: in charter section 5, item 3, "`DECLARED` gains the X1 sentence of section 3" becomes "`DECLARED` gains the declared limit of section 3, literally, and the X-01 sentence of section 2, literally". `NOT_BLIND`, `DISCLOSURE`, `LIMITS` beyond the labels already provided, the docstring and table of `verdict.py`, the comparator and everything else stay as they are. It changes no row's computation and no token of the comparator, and no choice in it comes from X1's outcomes. The charter-final (`298a7ce8…`) and the determination-final (`1ed77f7f…`) are not edited.

2. **The blind review.** One pass, Codex, new conversation, thread `01a28fad-2d55-7881-bfa4-3f68c49551b5`. Its folder held only the five files: `CLAUDE.md`, `ROADMAP.md`, the charter-final, the determination-final and the amendment. Prompt SHA-256 `21f73e506527423abc7517a10732549f106532cdf0a14c1c4f5db2e533f0ea37`; answer SHA-256 `fba6a8bf1c0a4f35c71efac00ba3ba342d403d175f38e51f596a1e331300857b` ([record](https://github.com/klucilla/refute/tree/618cb50e6902b61d7d797a3dbabac44e86ae2456/docs/plans/v0.5.29-charter-amendment-1/blind-review)). **Verdict: ACCEPTABLE AS WRITTEN.** It found that no condition of withdrawal is triggered, provided the amendment is approved before it is applied, and that nothing is weakened. It asked for no edit, so the reviewed file is the final text.

3. **Results known when it was written.** X1 (v0.5.28): 54 of 54 rows evaluated, 53 agree, C1-45 disagrees, 0 not decided. The build at `216c86cb61e8596a9ae9e0c8e23b174e292e2c44` and its round's final review: NOT APPROVABLE, A1 and A2, both (a). A2 was corrected at `42da71148e0d8060aba9636d64d82d6cee353e27`. A1 is the contradiction this amendment resolves. Doubt 1 is recorded: Codex answered (C), Fable answered (A). No lock, no freeze, no scientific execution.

4. **Order after this approval.**
   - Apply the change in `calibration/v0.5.29/compare/verdict.py` (`DECLARED` only).
   - Add a test that the generated verdict, the claim and the dossier README carry both texts literally, taken from the charter, with `claim.yaml` regenerated.
   - Commit the candidate V2 and run `scripts/ci_evidence.py V2 --level full`.
   - Run the freeze review as in block 1: one pass, then one correction and one delta round in the same conversation. It verifies the fix of A1; there is no new build review.
   - Stop before any lock or drand.

**Approved.**