QUESTION 1: Non-blocking (item 6) for the scenario as the reviewer wrote it; but one variant I could only trace, not run, may qualify under (b) and must be tested before the charter records F1 as a limit.
QUESTION 2: Route (a) (the maintainer's authorization, no rule change) is available, but only if no choice made after X1 can change a row or the verdict token; otherwise it needs route (b) and a blind review.

Read-only: no Python ran, nothing was written. All paths are relative to `.cache/v0529/main`.

## Question 1

**(i) The link is a valid start for (b).** A junction for `compare/` or a link for `compare/c1.py`, made after the lock, is itself an edit the lock must detect: `raw_bundle` classes it TAMPERED "by presence alone" (`calibration/v0.5.27/check_bundle.py:192-196`; CLAUDE.md:245). The exception was added for exactly this case: the second blind review objected that a lock-integrity test could be excluded as "a planted link" (`docs/plans/review-amendment-1/blind-review-2-answer.md:66,118`; `final-text-v3.md:41-42`). Only the start is admitted; a listed consequence is still required.

**(ii) No listed consequence in the reviewer's scenario.** Its target is a synthetic folder with copies of the modules, or a sentinel (`docs/validation/v0.5.27/freeze-review/freeze-answer.md:21-29`). Against (b)'s list (CLAUDE.md:191):
- Wrong verdict, row, coverage or criterion status: none; the check evaluates nothing (`check_bundle.py:6-8`).
- Wrong verification status: none; the result is a refusal or an import crash, never a pass.
- Registered execution lost: none; this is verification before E4.
- Protected data read out of order: none; C1 has no hidden data (`docs/plans/v0.5.27-charter.md:28`) and the sentinel is not the author's file.
- Third-party or different code at the target is a second independent fault. It is also no worse than a plain edit of `check_bundle.py` itself, which no check hosted in the clone can catch.

**The variant that could flip this (unverified trace).** `compare/bundle.py:35,44` sets `TOP` from `Path(__file__).resolve()`, and `check_bundle.py:313` uses `bundle.TOP`. If `resolve()` follows the junction, the check examines the target's tree, not the clone it was started in.
- With an arbitrary target the receipt is probably UNREADABLE or a crash, not the TAMPERED your prompt assumes; still no pass.
- With the junction pointing at a sibling clean clone's `compare/` (`main_of` accepts `e4`, `c1`, `v1`, `bundle.py:75-82`; the procedure itself creates them), the receipt could say pass for a clone that holds a link. That is a wrong verification status from one edit.
- Whether "the target is a sibling clone" counts as a second fault is arguable. I read it as not one; under item 1 a disagreement goes to the maintainer.
- The `compare/c1.py` single-file link does not move `TOP`, so it stays non-blocking.

**(iii) Yes, restating section 5.7 would make F1 an (a) finding.** (a) covers a requirement "required by ... a charter" (CLAUDE.md:190). A charter saying "refuses a redirected path before anything opens it" (`v0.5.27-charter.md:55`) is contradicted by `check_bundle.py:47-51`. The same claim sits in the bundle: `check_bundle.py:25-28`, `README.md:141,152` ("resolved ... nothing else reads a folder that is not the locked one"). Carrying C-04 or the README's dispositions by reference imports it too.

**The charter must say:**
1. What V does: the inventory lists without following links and marks a link or unknown name as not the locked bundle; the checker's own imports (`bundle`, `c1`, `inputs`) and the evidence command's `on_disk` run before that.
2. That this is a declared limit, with F1 recorded non-blocking and the README rows for D1 and B1 corrected to match, not "resolved".
3. That the builder runs one synthetic test of the sibling-clone junction before the freeze; if the receipt passes, F1 is a (b) blocker and is fixed or the lock is not made.
4. That clones are fresh, made by the operator, and no claim is made against a hostile local actor.

## Question 2

**Reading.** The text cuts against route (a) in two places: an exposed target is "unusable for confirmation" (CLAUDE.md:117) and verdicts need data "unexposed and [that] did not inform the choices" (CLAUDE.md:133). Neither was literally met in v0.5.22 to v0.5.27 either; the files were read in block GA. Route (a) rested on a recorded reading, not on the text being silent:
- the sentence governs what exploration picks (CLAUDE.md:52), and a replicate's checks are the author's (CLAUDE.md:238; `docs/validation/v0.5.27/open-v0527-body.md:24-26`, "changes no rule");
- the v0.5.23 review left the choice between (a) and (b) to the maintainer as a precondition, not a defect (`docs/plans/v0.5.23-charter-review/ha-r3-answer.md:7-9`).

**What X1 changes.** The files' exposure is the same. What is new is that the outcome is known, so basis (3), "no choice of Refute rests on the files", now holds only for choices fixed before X1. Decisions in force already foresee a later confirmatory attempt that cites X1 (`docs/plans/v0.5.28-charter.md:8`; `docs/validation/v0.5.28/close-v0528-body.md:9`).

**Blind review.** ROADMAP.md:69-72 requires it for a rule change in CLAUDE.md or ROADMAP.md, or of a rule or threshold a lock uses. A per-phase authorization that edits no text and no threshold is not one. So I follow the stored Fable answer (`docs/plans/consult-2026-12-19/fable-answer.md:90`) over Codex's call for a blind-reviewed determination (`codex-answer.md:232`); the maintainer may still choose that voluntarily.

**Where route (a) fails.** Any choice made after X1 that can change a row or the verdict token. The package check decides complete versus `INCONCLUSIVE`, so its fixes are such choices unless bounded. Three things to pin:
- F3 is recorded in `compare/run_c1.py:209-220` (`docs/backlog/v0.5.27-freeze-review-findings.md:18`), which stays byte-identical, so its fix must sit in `compare/package.py:65-76`. That is a change to what "complete" means.
- `verdict.py` gains labels, so "byte-identical" must be scoped to the algorithm and precedence.
- X1 ran without the package check (`v0.5.28-charter.md:18`) and its private outputs exist.

**Risk.** A freeze reviewer may still tag CLAUDE.md:133 as an (a) breach. The authorization must be a recorded decision before that review; a dispute goes to the maintainer.

**Charter wording for route (a):**
1. "Authorized anew for this phase only, as direct replication; changes no rule; no precedent. Not a blind confirmation: X1 (53 agree, C1-45 disagrees) was known when this was approved, and the unchanged table's result is foreseeable."
2. "`c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py`, `compare/run_c1.py` and the algorithm and precedence of `verdict.py` equal V byte for byte, checked before the lock; V was pushed before X1's before-entry."
3. "Fixes only for findings recorded before X1 (the v0.5.27 freeze findings at their commit), only in the package check, designed and tested on synthetic fixtures; X1's private outputs are not opened. A new finding that needs another change is a stop."
4. "E4, C1 and V1 are named reruns (reason, procedure, trigger); the pre-registration cites the six attempts, X1 and X-01."
5. "If a post-X1 choice is found to affect a row or the token, no verdict; C1 stays paused."

**If route (b) instead:** a one-sentence exception to item 4 for deterministic replication of author-fixed checks on already exposed public artifacts with all operative files frozen before any outcome was known, adopted after its blind review, before the phase opens.
