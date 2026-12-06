# Codex review of block DW (three commits), one round

You are a read-only reviewer (sandbox read-only). The working folder is a clean clone of the Refute
repository at `2aaf4c85` (detached; read through Git objects, `git show 2aaf4c85:<path>`, if your
folder is elsewhere). Do not write, use no network, run no Python that writes files. Read
`CLAUDE.md` and `ROADMAP.md` ("How phases work", "Current phase") first.

## The block (the maintainer's message, summarized)

1. Record the completed 0.5.20 publication after checking the maintainer's facts through the
   public APIs with a script stored in the repository; a `docs/sources/` record (rule of #34); a
   dated section in `docs/releases/v0.5.20-publication.md` (or a separate file if that one is an
   approved or published record under Process diet 2, item 5); the 0.5.20 version DOI first among
   the version DOIs of `CITATION.cff`, the concept DOI staying the main `doi`.
2. Clean `.cache/v0520dv`: a per-file inventory with SHA-256, archive to the Drive what has value,
   delete the regenerable through `scripts/cache_guard.py`; a README listing each deleted path;
   paths outside `.cache` only listed.
3. A charter draft for the next phase, the visual side of `refute demo`, at most 150 lines,
   Process diet 2 item 1, from `docs/plans/strategy-2026-12-05/` and RELEASE-0520-GO (#218 comment
   7448410810; item 2: the proportionality rule is not adopted; each new charter sets a
   preparation cap tied to the projected cost, at most 5 Codex rounds per lock with a missed cap a
   stop and never a budget amendment, and at most three stops of its own). Scope: (i) a
   self-contained HTML report and (ii) the six-scene animation, both from a real demo run, labelled
   synthetic and `method_status: not_validated`; no new TESS data, no network in tests, no new
   verdict; zero new dependencies preferred, any indispensable one a stop with the 7-day cooldown;
   caps for CPU-h, downloads (expected 0) and peak disk; checkable exit criteria including "an
   outsider runs the demo from the README and opens the report"; stops: the first `src/` commit
   with Codex's diff review, any dependency change, any public text, the phase report and gate.
   Do not open the phase.

## What to check

Commits `75d211d2` (step 1), `46a43be7` (step 2) and `2aaf4c85` (step 3), against `605e3289`.

1. Step 1: does `docs/releases/v0.5.20-checks/publication_check.py` read what the records say it
   read, and does `publication-check.json` support every statement of the new section
   "Publication completed (2026-12-06)" and of `docs/sources/zenodo-record-v0520-2026-12-06.md`?
   Is the CRLF finding on the release body stated correctly? Is editing
   `v0.5.20-publication.md` in place allowed (is it approved, published, locked or hashed)?
   `CITATION.cff`: valid, the ordering as asked.
2. Step 2: is `archive_and_clean.py` safe (the guard before every `unlink` and `rmdir`, the clone
   check, re-hash before deletion, the per-line log), and do the README, inventory, manifest and
   logs agree?
3. Step 3, the charter `docs/plans/v0.5.21-charter.md`: does it satisfy every requirement above
   and Process diet 2 item 1 (question, target and data scope, caps, exit criteria each assessed on
   its own with what may still run, reviews, stops; a zero-tolerance target states its reason; no
   more than three own stops; nothing that removes a stop of item 2 or a safeguard of item 7)? Is
   every exit criterion checkable by a record? Is the gate under item 6 correctly invoked? Is
   anything in it out of scope, missing, ambiguous or unenforceable? Does it open the phase or
   touch `src/` (it must not)?
4. Anything not in English, a pronoun naming a person, or a printed secret.

Begin with one verdict line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings with file and
line and the exact replacement text, each marked blocking or non-blocking. Under 900 words.
