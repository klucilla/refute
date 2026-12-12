# Doubts of v0.5.25 (#218)

OPEN-V0525, item 8: at most two doubts per agent block; for each, one new Codex conversation and one
Claude Fable 5.2 subagent, both read-only, with the same question and material. The agent decides.

## Doubt 1 (block HL, 2026-12-12): testing the page reader on pages 4 and 5 before E3

- **Question:** [doubt-1-question.md](doubt-1-question.md). May the new page reader be developed on pages 4
  and 5 of the pinned preprint, which no row cites, before E3 runs once?
- **Codex** (`gpt-6.3-astra`, effort high, sandbox read-only, thread `01a268a5-1dba-73c1-9067-77cfce2c5084`):
  [doubt-1-codex.md](doubt-1-codex.md). C, only with the maintainer's line; without it, act as in A.
- **Fable** (`claude-fable-5-2`, one subagent): [doubt-1-fable.md](doubt-1-fable.md). C, only after the
  maintainer's line; not B.
- **Decision: A for this block.** Reading the PDF is a scientific execution, and the approval covers E1 to E4 and
  one run. There is no such line, so the page reader saw only synthetic PDFs before E3. If E3 does not
  resolve a row because of the file's structure, that is E3's result, and a second attempt is the
  maintainer's decision.

## Doubt 2 (block HM, 2026-12-12): when a full stop at a line's end closes the number before it (HL-6)

- **Question:** [doubt-2-question.md](doubt-2-question.md). Are distance, title form and typeface, all three, enough to say
  that the digit on the next line does not continue the number?
- **Codex** (`gpt-6.3-astra`, effort high, sandbox read-only, thread `01a26a3e-0fef-7a52-986b-c4e48a5ab3ea`):
  [doubt-2-codex.md](doubt-2-codex.md). B: the three, and only after a complete exponent with the stop and the digit at the
  base level; its counterexample is `12.` before `5. Further observations`.
- **Fable** (`claude-fable-5-2`, one subagent): [doubt-2-fable.md](doubt-2-fable.md). B: the three, the number's line must
  have room left, and a tie of typefaces is `unresolved`.
- **Decision: B, with Codex's condition and Fable's tie rule.** After a complete exponent, a full stop and a digit at the base
  level cannot belong to the same number, whatever the layout. The "room" condition covers numbers with no exponent, which
  the rule never closes, so it would add a threshold and no protection. At least five steps are needed to know the
  usual one.
- **Exposure:** the rule was written after E3 left C1-33 unresolved, and after reading its layout (run log, `dev-read-6`).
  The second attempt of E3 is not an independent test of the rule; the synthetic controls are its only test.

The answers are stored as given, except for the end of the file.
