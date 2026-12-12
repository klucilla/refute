# One question of rule (v0.5.25, block HL, doubt 1)

You are a read-only adviser. Read only this clone (commit 94e130f7f937b67693e51f4064dd12eddc8c63b6). Do not
write, run code, use the network or post anything. Answer in English, in at most 350 words. Start with the
model you are.

## The situation
Phase v0.5.25 is open (`docs/validation/v0.5.25/open-v0525-body.md`, charter
`docs/plans/v0.5.25-charter-r2.md`, conditions `docs/plans/v0.5.25-conditions-r2.md`, with the table "Named
executions"). E3 is the page check: `revalidation/page_check.py` writes a transcription of pages 1, 2, 3, 6
and 7 of the pinned preprint (each glyph with position, size and baseline) and then matches the 54 rows. It
runs once; a second attempt needs the maintainer's approval. Its script does not exist yet. It needs a new
layout-aware PDF interpreter (standard library only), written from `calibration/v0.5.24/revalidation/pdf_pages.py`.

The preprint is already exposed: it was read in v0.5.22's block GA, and v0.5.24's check-2 and check-3 wrote
its full page text without positions. What that text does not show is the PDF's inner structure: which text
operators it uses, whether every font has a width table and a ToUnicode map, how superscripts are placed,
how wide a thin space is.

## The question
Before E3, may the agent develop and test the new extractor on the preprint's pages 4 and 5, which no one of
the 54 rows cites, outside the named executions? Nothing would be transcribed from pages 1, 2, 3, 6 or 7,
no row would be matched, and no row would get a value. It would be logged before and after in
`docs/validation/v0.5.25/run-log.jsonl` as an exploratory diagnostic.

Candidate answers (others are welcome):
- **A.** No: only synthetic PDFs before E3. If E3 then fails on the real file's structure, the maintainer is
  asked for a second attempt.
- **B.** Yes, as a logged exploratory diagnostic under CLAUDE.md, Process diet 2, item 4. It is not a rerun
  and not one of the charter's capped "scientific executions".
- **C.** Yes in principle, but it is a scientific execution beyond "E1 to E4 and 1 run", so it first needs the
  maintainer's one line that raises the cap.

## What to weigh
CLAUDE.md: "Process diet" (which executions caps count), Process diet 2, items 1 and 4 (what a rerun is; when
a new diagnostic may reuse exposed data), "No check may PASS without evidence that it examined data", and
"results are never tuned to pass a gate". The charter: sections 4.1, 4.5, 4.6, 5 and 8. The conditions: C-06,
C-07, C-25, C-39 and "Named executions". OPEN-V0525: items 4, 9, 10 and 11.

Give: your answer (A, B, C or another); the rule text that decides it, with file and section; the limits you
would put on it; and what would make the answer wrong.
