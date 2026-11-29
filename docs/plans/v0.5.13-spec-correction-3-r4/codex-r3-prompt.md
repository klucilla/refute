# Codex, round 3 (the last): the fix after round 2

Same task and rules (read only). Revision 4 was edited after your round 2 answer
(`codex-r2-answer.md`). The diff you reviewed in round 2 is kept as `codex-r2-diff.patch`; the
current diff from revision 3 is `diff-from-r3.patch`, in the same folder.

The changes since round 2:
1. **Your blocking item 1** (section 4, "No option calibrates block noise in general"): it now
   reads "rule 2 gives less than the needed variance: 0.6875 (about 0.69) at an offset of half a
   bin, and as little as 0.65625 at three eighths of a bin; at smaller offsets grid 0 sees more
   (0.82 at a tenth of a bin), all by `h(x)` of the K criterion below."
2. **Your non-blocking item 3** (section 3): "Neither prescribes four fixed shifts".

Check that the fix is correct, that B1 to B4 remain word for word, and that nothing else changed
since round 2 (compare `codex-r2-diff.patch` with `diff-from-r3.patch`). Then give your final
verdict on the whole of revision 4 against AW3: `SURVIVED`, `WEAKENED` or `REFUTED`, with
numbered findings, blocking or not, and the line of revision 4.
