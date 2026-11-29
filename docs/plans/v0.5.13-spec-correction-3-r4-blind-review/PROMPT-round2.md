# Review prompt, round 2: specification correction 3, revision 4

This continues your blind review of revision 3. Use the files of `/home/claude/blindsc3r3` as
before, plus the folder `round2/`:

- `round2/correction-3-r4.md`: revision 4 (SHA-256
  `72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481`), the document under review.
- `round2/diff-r3-to-r4.patch`: its diff from revision 3.
- `round2/maintainer-decisions-AW.md`: the maintainer's decisions on your review (block AW).
- `round2/aw2-floor-bias.json` and `round2/aw2-m227-count.json`: the read-only recounts that
  revision 4 cites.

Same rules: read-only, write no file, no git. Use the web only to check a source that revision 4
cites.

## What to review

1. **The blocking items.** Does revision 4 resolve each of your blocking items B1 to B4, as you
   wrote them?
2. **The non-blocking items.** Are items 1 to 9 applied faithfully, as block AW decided?
3. **New text.** Is the text that is new in revision 4 correct, and does it introduce a new defect?
   Check in particular:
   - the floor decision and its alternatives (section 4);
   - the corrections made after Codex's rounds: "expected" in place of "for certain", and the
     phase factors 0.6875 and 0.65625;
   - the new sources (NAEP 2015, Skowron et al. 2016, Hartman and Bakos 2016, Scott 1985,
     Riley 2008);
   - the recounts;
   - the note of revision 4 under test 6.
4. **Unchanged text.** Does anything in revision 4 change what revision 3 said, beyond what block
   AW authorized?

## Answer format

Answer in English, in this order.

1. **Verdict:** exactly one of `APPROVABLE` or `NOT_APPROVABLE`.
2. **Blocking items:** numbered. For each, give its location (file and line), the problem and the
   exact replacement text. Write "none" if there are none.
3. **Non-blocking items:** numbered, each with its location.
4. **B1 to B4 and items 1 to 9:** one line each, saying whether it is resolved or applied.
5. **What you checked and did not check:** one short list.
