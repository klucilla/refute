# One question of design (v0.5.25, block HM, doubt 1 of this block): when does a full stop at a line's end close the number before it?

You are a read-only adviser. Read only the repository clone at commit b668e276fda965e48868a5bb626375203fd0bdcb. Do not write, run code, use the
network or post anything. Answer in English, in at most 450 words. Start with the model you are.

## The situation
`calibration/v0.5.25/revalidation/page_check.py` (with `grammar.py` and `pdf_pages.py`) matches 54 printed numbers with a fixed transcription of
a PDF. A token in doubt never matches. In its one run (`docs/validation/v0.5.25/e3/README.md`), row C1-33 stayed `unresolved`: the sentence ends
in `8 x 10^-5.` at the end of a line, and the next line of the page is the title `3.3. Is the arrangement stable?`. `grammar._neighbours` takes a
full stop and a digit across a line end as a possible decimal continuation. It does not receive the layout.

The maintainer has approved writing the corrected tools now (finding HL-6 in `docs/backlog/v0.5.25-round-review-findings.md`): "a written
rule from the layout (heights of the lines, size or weight of the title), with an ambiguous gap still `unresolved` and its control". Only
synthetic pages may be used. A second run needs a later approval, and there will be no third one.

**Exposure:** the rule is written after the failure, and after reading the recorded layout around C1-33: baselines 418.6, 406.1 (the number's line,
which ends at x = 177.8 in a column from 50.7 to 561.9), then 382.4 (the title, from x = 237.6 to 375.1), 365.9, 353.5. All are 9.96 points. The
title's number is in the text's roman font; its words are in an italic font. The usual step is about 12.5 points.

## The proposed rule
The gap before the digit is a block boundary, and only then the full stop raises no doubt, if **all three** hold for the line that follows
the line of the full stop, in the transcription's order:
1. **Distance:** its baseline is lower, by more than 1.5 times the page's usual step (the median of the positive steps of at most 3 times the size between
   consecutive lines of the page).
2. **Form:** it is a numbered title: one or more groups of one or two digits each followed by a full stop, then a blank, then a capital letter.
3. **Typeface:** the most common font and size of the letters after that number differ from the most common font and size of the letters of the
   line of the full stop.
If one fails or cannot be established, today's doubt stays (`unresolved`). Every other doubt stays as it is. `pdf_pages.py` does not change, so the
transcription of a second run must have the first one's SHA-256.

Controls planned (synthetic): the true case, with a short last line and a centred title; and, each `unresolved`: same typeface with a larger gap; another
typeface at the usual step; a gap of exactly 1.5; digits with no title form; a decimal that goes on in the next line; a title in another
column (higher on the page); a page with too few lines to know its step.

## The question
Is this rule sound and sufficient: can a page exist where all three hold and the digit still continues the number? Is it more than is needed, or
tuned to C1-33? Candidate answers: **A.** adopt as it is; **B.** adopt with a change (say which, and its control); **C.** another rule.

Weigh: `CLAUDE.md` ("results are never tuned to pass a gate"; "No check may PASS without evidence that it examined data"; Convergent reviews, item 5,
proportionate checks); the charter `docs/plans/v0.5.25-charter-r2.md`, sections 4.1, 4.5 and 4.6; the conditions
`docs/plans/v0.5.25-conditions-r2.md`, C-07.

Give: your answer; the reason; a concrete counterexample if you have one; what would make the answer wrong.
