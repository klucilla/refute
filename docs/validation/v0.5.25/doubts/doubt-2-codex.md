I’m GPT-6 Codex.

## Answer: B. Adopt with one additional constraint

Apply the proposed exception **only when the preceding number ends in a complete superscript exponent and both the full stop and the following digit are at base level.**

Keep all three proposed conditions. Preserve every other doubt.

## Why the three conditions alone are insufficient

Consider this synthetic page:

| Baseline | Printed text | Typeface |
|---|---|---|
| 425 | Previous paragraph | Roman |
| 412.5 | The measured value was 12. | Roman |
| 389 | 5. *Further observations follow.* | Roman digit, italic words |
| 376.5 | Subsequent text | Roman |
| 364 | Subsequent text | Roman |

The intended reading is `12.5. Further observations follow.` The decimal has been split across lines, followed by an italic sentence.

All three conditions hold:

- **Distance:** 23.5 > 1.5 × 12.5.
- **Form:** `5. F` satisfies the numbered-title pattern.
- **Typeface:** the letters change from Roman to italic.

The proposed rule could incorrectly match `12`. Unusual typography is sufficient to defeat it. C-07 requires that ambiguous continuation remain `unresolved`.

## Why the additional constraint helps

`grammar._exponent` already distinguishes a superscript continuation from a base-level character. A base-level point followed by a base-level digit cannot extend the preceding superscript exponent under that grammar.

This supplies independent grammatical evidence alongside the layout evidence. It also limits the exception to a structural class of tokens, without identifying C1-33, its value, its page or its coordinates.

**Additional paired controls:**

- The counterexample above must remain `unresolved`.
- The identical layout with `6 × 10⁻⁴.` followed by `5. Further observations follow.` as a genuine heading must match.
- A superscript decimal continuation under otherwise qualifying layout must remain `unresolved`.

Record the actual gap, estimated step, heading pattern, typeface comparison and glyph levels supporting each exception. The transcription remains unchanged.

## Exposure and proportionality

The 1.5 threshold is a post-exposure design choice, not independently validated evidence. Disclose it and freeze the rule before the authorised second attempt. No manifest adjustment is justified by HL-6.

This is proportionate under `CLAUDE.md`, item 5, and consistent with charter §§4.1, 4.5, 4.6 and C-07.

## What would make me wrong

If a valid synthetic page demonstrates that a base-level point and digit can continue a completed superscript exponent under the fixed transcription's level classification, my additional constraint is insufficient. That case must remain `unresolved`.
