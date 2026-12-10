# Codex review, round 1 of at most 3: the v0.5.23 charter draft (block HA, #218)

You are a read-only reviewer. The working directory is a clean clone of `klucilla/refute` at
`9c5db5feb8d287050c552c2612dede46e92a5706` (main, with v0.5.22 closed), plus one uncommitted file:
`docs/plans/v0.5.23-charter.md`, the draft under review (150 lines; the limit is 150).

**Question (answer exactly this):** Is this approvable AS A CHARTER? Answer APPROVABLE or NOT
APPROVABLE; list blocking findings separately from non-blocking ones; lock-level detail belongs in the
lock-spec, not here.

**Context you may read:**
- The project rules: `CLAUDE.md` (Process diet 2, items 1, 2, 4, 5, 7; Working mode; non-negotiable
  rules) and `ROADMAP.md` ("How phases work").
- The earlier attempt on the same target: `docs/plans/v0.5.22-charter.md`,
  `docs/plans/v0.5.22-lock-spec.md` (sections 1 to 3 and 6 are about C1),
  `docs/validation/v0.5.22/close-v0522-body.md`, `docs/reports/v0.5.22-report.md`,
  `docs/backlog/v0.5.22-freeze-review-findings.md` (F1 to F5, N1, G1 to G4).
- The C1 code and manifest of v0.5.22's bundle: `calibration/v0.5.22/compare/c1.py`, `common.py`,
  `run.py`, `verdict.py`, `calibration/v0.5.22/c1_manifest.csv`, `calibration/v0.5.22/replicate-pack.diff`.
- Sources: `docs/plans/v0.5.22-charter-sources.md`, sections 1, 3 and 4.

**Decisions the maintainer already took (do not reopen them; check only that the charter implements
them faithfully):**
- The phase is v0.5.23, C1 only, on the pinned commit `5c1808b` of the author's repository.
- The charter has three phase stops: opening, lock, close.
- It must state: the question and what the C1 verdict does and does not mean; the citation of
  v0.5.22 and why F1 to F5 do not apply to a C1-only attempt while N1 does (fix it or give C1 its own
  simple download); the exposure (files and manifest read in block GA; the manifest reused but
  revalidated row by row against the printed text, without comparing values, and frozen again at the
  lock); local execution, no GitHub Actions, no new repository, no encryption; inputs checked by
  SHA-256, reusing `.cache/v0522/inputs` if the hashes match; reviews (charter up to 3 rounds, lock-spec
  up to 3 rounds, a fresh freeze review as the last review before the lock where any blocking finding
  means no lock and a close with limits, a fresh gate); the right of reply (a neutral notice in issue
  #1 and an e-mail sent by the maintainer; if the result is not REPRODUCED, 14 days, and until then the
  public repository holds only hashes); caps of at most 4 agent blocks, 1 CPU-h, 0.2 GB of downloads,
  1 GB of peak disk and 7 days from the approval; exit criteria each assessed on its own, with what is
  recorded when each fails; out of scope: C2 to C5, the census, and the `replicate` pack in `src/`
  unless the lock needs it, in which case that is a decision separate from the lock stop.

Do not create, edit or delete files. Do not run tests or any network command. Be concrete: for each
finding give the line of the draft, the problem, a scenario where it bites, and the smallest fix.
