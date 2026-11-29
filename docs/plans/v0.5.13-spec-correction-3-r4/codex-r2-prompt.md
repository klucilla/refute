# Codex, round 2: the fixes after round 1

Same task and rules as round 1 (read only). Revision 4 was edited after your round 1 answer
(`docs/plans/v0.5.13-spec-correction-3-r4/codex-r1-answer.md`). The diff you reviewed is kept as
`codex-r1-diff.patch`; the current diff from revision 3 is `diff-from-r3.patch`, in the same
folder.

The changes since round 1:
1. **Your blocking item 1** (the floor decision, section 4):
   - the plain K = 4 mean: "an expected count of about 39 of 3,000, by section 5's model ... so
     #224 would be expected to stay unmet. The review says 'for certain'; the count is an
     expectation, not a certainty";
   - "No option calibrates block noise in general": the 0.69 is now qualified by phase ("as
     little as about 0.69 ... at an offset of about half a bin; at smaller offsets grid 0 sees
     more (0.82 at a tenth of a bin, by `h(x)` of the K criterion below)").
2. **Your non-blocking item 6** (section 3): "Riley's overlapping estimator uses every position;
   Scott averages several shifted histograms. Neither uses four fixed shifts; K = 4 approximates
   the average over all positions."
3. **Your non-blocking item 3** (test 6): a separate note after B4's marker, outside the review's
   text, saying that for the test-6 fixtures whose expected record is `not_assessed`, "the final
   values" means that the record holds none of `sigma_r`, `sigma_odd`, `sigma_even`, `oe_box`.

Your non-blocking item 2 is left as it is (B3's wording is the review's, word for word).

Check that these fixes are correct and complete, that they keep B1 to B4 word for word, and that
nothing else changed since round 1 (compare `codex-r1-diff.patch` with `diff-from-r3.patch`).
Answer briefly: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, blocking or not,
with the line of revision 4.
