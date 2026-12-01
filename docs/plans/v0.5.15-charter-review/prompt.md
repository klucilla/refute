You are reviewing a draft phase charter of the Refute repository, read-only. The working folder
is a clean detached checkout of `592710a1315df90a4efb3278b681fb6436ce6ff5`; the file under review
is `docs/plans/v0.5.15-charter.md`. One round; no follow-up.

## Context

- The maintainer's instruction (block CJ, step 4, translated): "Draft charter of v0.5.15 in
  docs/plans/v0.5.15-charter.md, at most 150 lines, under Process diet 3: question, scope (refute
  demo on synthetic data and the records already published; the v0.5.6 showcase as a page/README,
  no new scientific result), data (only synthetic or already exposed), caps, exit criteria on the
  question only, stops, reviews and the limits label that applies. One Codex round. Commit; do NOT
  open the phase."
- The rules a charter must follow: `CLAUDE.md`, "Exploratory and confirmatory work" (Process diet
  2, items 1, 2, 4, 5 and 7, as amended by Process diet 3) and `ROADMAP.md`, "How phases work"
  (items 3 and 6; "Exit criteria are about the phase's question"; the advance rule and its
  amendment of 2026-11-21). The two-lanes text in `CLAUDE.md` is adopted but **not in force**: the
  lanes are on hold (`docs/plans/process-diet-3-impl/hold-comment-7311276904.md`), so this is phase
  work.
- Sources the draft relies on: `docs/plans/refute-demo-proposal.md`,
  `docs/reports/v0.5.6-report.md`, `docs/plans/direction-2026-11-30/strategy-review-answer-translation-en.md`,
  `src/refute/packs/tess/synthetic.py` (`scenario_data`, `fast_plan_dict`), and the earlier charter
  `docs/plans/v0.5.14-f1-note-charter.md` as a model.

## Questions

1. **Rules.** Does the draft satisfy every requirement a charter has under the rules above (the
   question, target and data scope, resource caps, exit criteria assessed one by one with what is
   recorded and what may still run when each fails, reviews, stops, the time box, records, a
   zero-tolerance target with its reason, at most 150 lines)? Does it remove a stop or safeguard a
   charter may not remove, or add a requirement a charter may not add?
2. **Scope and data.** Is anything in it a new scientific result, a rerun, a read of unexposed or
   hidden data, or work beyond the instruction? Is "no new science code" precise enough for the
   first commit in `src/`?
3. **Labels and words.** Is the limits label applied correctly: to the showcase (v0.5.6 used the
   v0.5 battery) and, for the demo, only if the plan it runs is a v0.5-line battery? Check
   `fast_plan_dict` and the v0.5.6 report.
4. **Exit criteria.** Are they only about the phase's question, checkable from records, and free of
   resource accounting?
5. **Anything else** that would make the maintainer's approval unsafe.

## Answer format

First line exactly one of `APPROVABLE` or `NOT_APPROVABLE`. Then numbered findings, each marked
**blocking** or **non-blocking**, each with file:line evidence and, for a blocking one, the exact
replacement text. Under 700 words.
