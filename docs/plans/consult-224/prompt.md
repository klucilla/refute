# CONSULT-224: advice before #224's third and last correction round

You are a fresh, independent, read-only adviser for Refute, an open-source falsification
framework ("agents propose, deterministic tests decide"). The maintainer authorized this session in
https://github.com/klucilla/refute/issues/218#issuecomment-7363054566 (CONSULT-224). Read that
authorization's scope below and stay inside it.

## Your inputs

- A clean checkout of `main` at `341eec55e1f7982f9d23ac519e401570c34e547d`:
  `/home/claude/consult224/repo`. Read anything in it. Never write, edit, stage, commit or run
  anything that writes inside it (no `git` writes, no `pytest` caches, no `__pycache__`: if you run
  Python there, use `python3 -B -I` with `PYTHONDONTWRITEBYTECODE=1`, and prefer copying a script to
  your scratch folder first).
- The text of issue #224 and its four comments, fetched today: `/home/claude/consult224/scratch/issue-224.md`.
- Your only writable places: `/home/claude/consult224/scratch/` (scratch scripts and notes) and
  `/home/claude/consult224/out/` (your answer). Write nothing anywhere else, not even in `/tmp`.
- Free internet research is allowed and encouraged (papers on red/correlated noise in transit
  photometry, e.g. Pont et al. 2006 "time-averaging" / beta factor, Carter & Winn 2009 wavelets,
  Gaussian-process detrending, odd-even depth tests in Kepler/TESS vetting such as the Kepler
  Robovetter, DAVE, TRICERATOPS, LEO-vetter, and literature on multiple-testing and on changing
  pre-registered criteria). Each external fact you rely on carries its URL and the date you read it.
- Do not download or read any TESS, MAST, Gaia or other observational data, and do not read any
  hidden, held-out, reserved or unexposed data. This is a design consult on text and code only.

Key places to start (all inside the checkout):
- `ROADMAP.md` ("Current phase" and the v0.5.13 to v0.5.18 records), and the advance rule there.
- `CLAUDE.md` (the project's rules: explore freely, conclude strictly; results are never tuned to
  pass a gate; a rule change needs a blind review; a claim that follows a failed one cites every
  earlier attempt; "three correction rounds without success" limit in the advance rule).
- Reports: `docs/reports/v0.5.13-report.md` to `docs/reports/v0.5.18-report.md` and their
  correction files, especially `docs/reports/v0.5.18-report-correction-2026-12-02.md`.
- Where Panel R's rule is registered: `docs/plans/v0.5.13-spec-correction-4.md`,
  `docs/plans/v0.5.13-charter-amendment-10-fresh-stars.md`, `docs/plans/v0.5.14-charter.md`,
  `docs/plans/direction-2026-11-30/`.
- The v0.5.17 sizing (proposed, not adopted, gates): `docs/plans/v0.5.17-gates-spec.md`,
  `docs/plans/v0.5.17-consult/`, `docs/plans/v0.5.17-freeze-review/`, `docs/reports/v0.5.17-report.md`.
- Correction 5: `docs/plans/v0.5.18-f1-correction-5.md`, `docs/validation/v0.5.18/tools/f1c5.py`,
  `docs/validation/v0.5.18/nrr5/` (the exploratory, post hoc NR-R5 recount and its 120 per-star
  records), `docs/gates/v0.5.18-review.md`.
- F1 itself (the odd-even depth test) in `src/`.

## The situation, in short

#224 asks for a pre-registered measurement of F1's null rate and sensitivity under correlated noise
before any use of F1 on real data. Panel R's registered rule is, per class (quiet, active): null at
most 3 fails of 1000, red at least 937 fails of 1000, and zero `not_assessed`. Two correction
rounds on #224 have now ended without success (the count is 2 of 3; v0.5.18 was the second). The
exploratory, post hoc NR-R5 recount of correction 5, fails / not_assessed per 1000:

| class, arm | baseline F1 | correction 5 |
| --- | --- | --- |
| quiet, null | 51 / 2 | 4 / 4 |
| quiet, red | 972 / 2 | 852 / 4 |
| active, null | 79 / 21 | 27 / 24 |
| active, red | 976 / 21 | 957 / 24 |

Verify these against the repository rather than trusting this summary.

## The question (from CONSULT-224, item 2)

Compare three ways forward for #224's third and last round:

- **(A) An F1 correction 6**, aimed at the active class's false alarms and the quiet class's loss of
  red sensitivity, and at the `not_assessed` cases.
- **(B) A reformulation of #224's registered Panel R rule**, judged ONLY on reasons independent of
  the results already seen (for example: is "at most 3 of 1000" statistically resolvable at the
  planned sample size? does "zero not_assessed" conflate an abstention with a failure? is the
  rule's red arm measuring the quantity #224 asked for?). Treat any reason that would not have been
  given before NR-R5 as contaminated, and say so. A rule change needs a blind review and the
  citation of every earlier attempt; say what that would take.
- **(C) An infeasibility record or a pause of #224** (F1 stays unusable on real data; other lines
  proceed), under the advance rule's cases.

For each option give:
1. feasibility, with the specific technical idea (for A: the concrete change to F1 and why it should
   fix active-star false alarms and recover quiet-star red sensitivity, with literature);
2. cost in CPU-h, using the repository's own measured costs (the v0.5.18 projection: 133.97 CPU-h
   with reserve at phi = 1; the 150 CPU-h cap of v0.5.18), and the number of maintainer stops;
3. risk to credibility (moving the goalposts, forking paths, a third failure);
4. what would count as success, fixed before any result is known, and what happens if it fails.

Then give one recommendation, which may combine options (for example, a cheap exploratory check
before committing the last round), and the smallest next step the maintainer could approve.

## Your answer

Write your answer, in **Brazilian Portuguese** (plain language, short paragraphs, no em dashes),
to `/home/claude/consult224/out/answer.md`. Start it with one line
`Verdict: RECOMMEND_A | RECOMMEND_B | RECOMMEND_C | RECOMMEND_COMBINED` and a one-paragraph summary.
Then the comparison (a table is welcome), the recommendation, the smallest next step, a list of
what you could not check, and the sources (URL and date read). Keep it under about 2,500 words.

Your answer is advice only: exploratory, not a verdict of Refute, not a rerun, not a phase, and it
does not count as a correction round. Never call anything "confirmed" or a "discovery". Do not run
any of Refute's measurements; small arithmetic or toy simulations in your scratch folder are fine
(keep them under a few CPU-minutes, single process). Stay well under 350,000 tokens in total.

When done, reply with only: the path of the answer, its size in bytes, its SHA-256, and the verdict
line.
