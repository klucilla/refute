# Codex round 2 on Process diet 3: fidelity of the final text only

You are a read-only reviewer. Do not write, edit or delete any file, and do not run anything that
changes state. Your working folder is a clean checkout of commit
`c0430f23782c4d663d95fd12c005f5a4d323fd4b` of this repository.

## The question

Is `docs/plans/process-diet-3-final.md` a faithful assembly of its sources? Check **fidelity
only**. Do not review whether the rules are good, safe or wise; that was the blind reviews' task,
and the maintainer decides adoption.

## The sources

1. `docs/plans/process-diet-3-draft.md`: the draft ("D:n" is its line n).
2. `docs/plans/process-diet-3-confirmation-review/answer.md`: the confirmation blind review. Its
   section 2 (K1 to K7) and section 3 give replacement texts; its section 4 gives coherence edits;
   its section 5 says how the final text is made: the draft plus sections 2 and 3, verbatim, as a
   literal diff to `CLAUDE.md` and `ROADMAP.md`.
3. `docs/plans/two-lanes-proposal.md`: the proposal the draft builds on (its table, section 2.2
   and the change texts of its section 3, rows 1 to 6, are carried into the rule text).
4. `CLAUDE.md` and `ROADMAP.md` at this commit: the line anchors the final text names.

## What to check

1. **Literal presence.** Every replacement text the confirmation review gives (sections 2 and 3,
   and the coherence phrases of section 4) appears in the final text word for word, allowing only
   whitespace differences. Every rule text of the draft that the review keeps appears word for
   word, with the review's replacements applied exactly where the review says.
2. **Nothing lost.** Nothing of the draft is dropped without a replacement. The final text's
   section 10 names the draft lines it replaces and by what; check that list against the draft.
3. **Nothing added.** Inside the literal diff (every ```text block, and every quoted phrase the
   final text says is inserted), there is no wording that none of the sources gives. Placements
   and readings the sources do not give must be listed in the final text's section 7, "Open
   points", and not decided in the diff.
4. **Anchors.** The line numbers the final text names in `CLAUDE.md` and `ROADMAP.md` hold the text
   it says they hold at this commit.
5. **Hashes.** The SHA-256 values in the final text's header match the files they name.

A scripted check and its report are in `docs/plans/process-diet-3-codex/round-2/`. Do not rely on
them: check independently, and say whether the script checks what it claims.

## Your answer

In English, at most about 900 words:

1. A verdict on the first line: `FAITHFUL`, `FAITHFUL_WITH_FIXES` or `NOT_FAITHFUL`.
2. Each finding with its location (final text section or line, and the source line), the exact
   source wording and the exact final wording, and whether it blocks adoption of the text as a
   faithful assembly.
3. What you checked and what you did not check.
