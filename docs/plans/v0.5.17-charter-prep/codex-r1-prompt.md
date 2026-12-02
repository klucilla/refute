You are reviewing, read-only, a draft phase charter in this repository. Do not create, edit or delete files; do not run scientific code; read-only `gh` is fine. Answer in English.

**The file:** `docs/plans/v0.5.17-charter.md` at this checkout's HEAD `d1c75ae025f5fdbe2dbbf2367655e0b0b852de15`. It is a draft; it opens no phase. At most 150 lines (it has 138): any replacement text you propose must keep it at 150 or fewer.

**What the maintainer asked it to contain** (block CS, #218 comment 7330036898; it follows section 5 of `docs/plans/v0.5.17-consult/answer-translation-en.md`):
- the question: #224's thresholds derived in the correlated model, balanced (margin for the ideal and for N1), N ≈ 2,000 rows per class; a grid of 20, 40, 60, 100 stars per class (slots adjusted); the smallest number of stars that also certifies under the stresses (ρ × 4; heterogeneity sd 0.2 in ln k); targets 0.95 / 0.05 and defects N1, R1, A1 unchanged;
- the corrected yardstick: an independent-rows control run; heterogeneity reported without condition; fewer simultaneous decisions; enough Monte Carlo replicates;
- the prospective pool's eligibility rule (text only, for the confirmatory phase), with targets counted only from the public sector target lists, reading no curve; it goes to the blind review;
- everything declared post-result, citing v0.5.13, v0.5.16 and the consult; a single attempt (if it fails, no new sizing round, and the maintainer decides between reformulating #224 or pausing; if it passes, the next planned phase is F1's correction 5, outside this phase);
- reviews: the rule review and the gate, each one fresh Fable session by the adviser, about 300,000 tokens; the rule for Codex findings;
- stops: only the opening comment (which fixes the round count "2nd of 3 on #224", authorizes the reviews and the post-phase plan) and one final comment; caps 3 CPU-h, 0 GB of curves (public target lists at most 0.05 GB, only if the rule needs them), 2 GB of disk; a 7-day time box; a Codex round budget.

**Read as needed:** `CLAUDE.md` (Exploratory and confirmatory work; Process diet 2 items 1, 2, 4, 5, 7); `ROADMAP.md` ("How phases work", items 3 and 6; the v0.5.16 and v0.5.13 records); `docs/plans/v0.5.16-charter.md`; `docs/validation/v0.5.16/d1/d1-record.md`; `docs/plans/v0.5.16-gates-spec.md`; `docs/reports/v0.5.16-report-correction-2026-12-01.md`; `docs/gates/v0.5.16-review-translation-en.md`; `docs/plans/v0.5.17-consult/`; `docs/validation/v0.5.16/tools/d2_sim.py` (the simulation the new phase would adapt).

**Check and answer:**
1. **Rules.** Compliance with CLAUDE.md and ROADMAP.md: the charter limits of Process diet 3; post-result declaration; the advance rule and the round count; stops; the blind-review and gate rules (item 6); exposure (is reading public target lists and MAST's release-note index allowed, and is anything read that must not be?).
2. **The statistics.** Is the design sound and decidable: the balanced thresholds (definition), a derivation stream separate from verification, the S1 and S2 stresses as specified (and is leaving their mechanism to the D1 record acceptable), the choice of the 6-hour scenario post-result, K = 48 and 20,000 replicates against the expected margins, the selection of the smallest G, the control run, the D grid? Anything that would let a threshold be tuned to known results (v0.5.16's numbers, the consult's)?
3. **The pool rule.** Is §4 step 7 a workable and honest eligibility rule (prospective sectors, exclusions, order, class), and are any parts missing or risky (licence of an eclipsing-binary catalogue, the TOI snapshot, what "every TIC Refute has read" means operationally)?
4. **Completeness against the block**, the caps (is ~2 CPU-h plausible?), the exit criteria and their failure branches, the time box, the Codex budget.
5. **Absolute statements** a later gate could turn into a failed criterion.

**Your answer:** a verdict line `APPROVABLE` or `NOT_APPROVABLE` (as draft charter text for the maintainer's decision; it approves nothing), then blocking items (each with its exact replacement text and the lines it replaces), then non-blocking items, briefly. Keep the charter within 150 lines.
