You are reviewing, read-only, a charter draft in this clean checkout of the Refute repository
(commit 1f24fcd54892b6c126611ac597c261141313e4c4). One round only. Answer in English.

## What to read
- `docs/plans/v0.5.18-charter.md` (the draft, at most 150 lines) and `docs/plans/v0.5.18-charter-prep/`
  (README.md, projection.py, projection.json: planning arithmetic only).
- The rules: `CLAUDE.md` (Process diet 2 items 1, 2, 4, 5, 7; Process diet 3 is in the "Process
  diet" lines on Codex and the caps ledger) and `ROADMAP.md`, "How phases work" (items 3 and 6).
- Context: `docs/plans/v0.5.17-gates-spec.md` (the proposed gates, §5), `docs/plans/v0.5.17-charter.md`,
  `docs/validation/v0.5.17/d1/d1-record.md`, `docs/validation/v0.5.16/tools/d2_sim.py`,
  `src/refute/packs/tess/screen_d5.py` (F1 at correction 3 r4), `docs/validation/v0.5.14/note/f1-real-noise-note.md`,
  `docs/plans/v0.5.13-spec-correction-4-blind-review/result/answer.md`, `docs/plans/v0.5.14-charter.md`
  (its J design), and `docs/plans/direction-2026-11-30/`.

## The maintainer's request (block CW, #218), in short
Write a charter for "F1 correction 5", red-noise-aware: 1 to 3 literature-grounded candidate
designs, the chosen one fixed before any execution; it must pass v0.5.17's six gates with their
targets under v0.5.17's declared synthetic model; a reported-only check on the exposed panel R.
Declare post-result development, that only the prospective pool protects confirmation, and that
confirmation is another phase. Two Fable sessions (blind review of the specification, gate),
~300k tokens each. Count it as correction 5 and list earlier attempts. Stops: only the opening
comment and one final comment. Caps: CPU, 0 GB of new curves, disk, 7-day time box, a Codex
budget. At most 150 lines.

## Questions (give a verdict on each, then any other blocking item)
1. **Sizing and criterion 1.** Is the acceptance-region criterion (§4: one-sided Clopper–Pearson
   bounds at 0.05/9 on star-cluster effective counts against per-row rates derived from the gates
   at design effect 1.10) a sound and checkable reading of "passes v0.5.17's six gates with their
   targets"? Is 25,000 rows per arm at the stated joint power, and the 30 CPU-h cap, realistic?
   Check projection.py's arithmetic.
2. **R6-dt and discrimination.** v0.5.17's model has no detrend, so F1 at 774ce6e8 may pass it too.
   Is a detrended cell, binding unless the opening comment demotes it, plus the "met,
   non-discriminating" label, the right handling? Is the cell well enough defined for D1?
3. **Design B′.** Is `V = max(V_white, qᵀ J Σ̂ Jᵀ q)` with Σ̂ from the raw out-of-window flux and J
   linearized at frozen robust weights coherent with how AM2's `detrend_parts` and F1 work? Name any
   flaw that makes it unworkable, not mere risk.
4. **Process.** Under Process diet 2 item 1, a charter for exploratory work may not require an order
   proof, a frozen manifest, an approval of a first run, a blind review or more than one Codex round
   per question. Do "pushed before" orderings (D1 region before any correction-5 output; the
   measurement before NR-R5), the blind review "at the maintainer's request", or "up to three Codex
   rounds on the specification" breach that? Is NR-R5 a correctly approved rerun (reason, exact
   procedure, approval before it runs)?
5. **Anything else blocking:** stops, caps, labels, records, factual errors against the repository.

## Output
For each question: verdict (OK / CHANGE / BLOCKING), the reason in at most five lines, and, for
CHANGE or BLOCKING, an exact replacement text for the charter that keeps it at most 150 lines.
End with one overall verdict: APPROVABLE AS DRAFT, APPROVABLE WITH CHANGES, or NOT APPROVABLE.
