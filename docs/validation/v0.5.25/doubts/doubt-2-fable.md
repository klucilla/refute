Model: Fable 5.2 (claude-fable-5-2).

**Answer: B.** Adopt the rule with one added condition and one tie rule.

**Reason.** The three conditions are sound as a conjunction: I found no natural page where all hold and the digit continues the number. They are sufficient for C1-33, and safe in direction: the rule can only remove one doubt, in `_neighbours`, under a narrow conjunction, so no matched row can change.

But all three describe the *next* line, and each is shaped by the recorded layout:
- the 1.5 threshold sits between the usual 1.0 and the observed 1.9;
- "letters after the number" exists because the title's number is roman;
- the form is exactly `3.3.`.

That is tuning in form, though disclosed and in the conservative direction. The evidence that is not tuned to the title lies on the number's own line, and the rule ignores it: a decimal is split across lines only when the line is full. The planned true-case control already has "a short last line", yet nothing in the rule reads it.

**Change.**
4. **Room:** the line of the full stop ends short of the right end of the line just above it (same block: one usual step above, overlapping in x) by more than the width of the next line's leading number run plus one blank at that size. The digits would have fitted, so the break was not forced. If there is no such line above, the doubt stays.

C1-33 keeps passing by the recorded figures: the line ends at 177.8, in a column that reaches 561.9. This needs only `x0`, `x1`, `y` and `size`, which `transcription.jsonl` already holds, so `pdf_pages.py` and the SHA-256 stay.

Tie rule: if "most common font and size" is a tie on either line, or either line has no letters, the result is `unresolved`. I could not check the fonts of the real line, since the transcription is not in git. A short line that is mostly mathematics may have few letters.

**Controls (synthetic).**
- A full line ending in `8.` followed by a title that satisfies conditions 1 to 3: `unresolved`. It must fail before the change and pass after.
- A font tie: `unresolved`.
- A one-line paragraph, with no line above: `unresolved`.

**Counterexample to the rule as written (contrived).** A justified line, full to the margin, ends `... a ratio of 12.`. A float set "here" opens a gap of two steps. The paragraph resumes `5. Gaia Collaboration et al. ...`, mostly italic. Distance, form and typeface all hold, and the number is 12.5. Condition 4 keeps it `unresolved`. It is unlikely, but with no third run the extra condition costs nothing.

**Not more than needed otherwise.** Keep the form and typeface conditions. Do not generalise to unnumbered titles or `3.3 Title` (proportionate checks; charter 4.6). Clear only the preceding token's doubt. Log the rule under its own name (HL-6), with the exposure statement beside it, so the gate reads it as post hoc (C-07: an ambiguous continuation stays `unresolved`).

**What would make this wrong.**
- The line above the number's line is not a full line of the same block (for example a displayed equation). C1-33 would then stay `unresolved`. Check that on the recorded baselines 418.6 and 406.1 before spending the run.
- The real letters tie in font.
- The maintainer reads "results are never tuned" as forbidding any rule written after the failure. Then the answer is no rule, and the row rests on the human read as a declared limit.
