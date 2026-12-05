# Codex review: the one-page proportionality rule draft and its blind-review package (block DT, step 4), one round

You are a read-only reviewer (sandbox read-only). The working folder is a clean clone of the Refute
repository checked out at `e47a52f42be23add56451167bdab61d0a7ab5371` (detached). Do not write anything, use no network, and run no
Python that writes files (reading files, `git` read commands and
`python docs/plans/proportionality-review/build_manifest.py check` are fine: it only reads).

## What was authorized

STRATEGY-2026-12-05, item 4 (stored in `docs/plans/strategy-2026-12-05/strategy-2026-12-05.json`,
field `body`): "A one-page proportionality rule is drafted (the cost of preparing a confirmatory
measurement is bounded by a declared multiple of the measurement's own cost; exposure declared from
committed records as a limit; at most 5 Codex rounds per lock, a missed cap being a stop and never
a budget amendment; three maintainer stops per phase; engineering releases are not phases). I
authorize one fresh read-only Fable blind review of it, run by the adviser (claude-fable-5-2, at
most 400,000 tokens, about 250,000 expected). Its adoption is my decision and may share the release
comment." The block's instructions add: the draft says what it changes in CLAUDE.md and ROADMAP.md
without editing them; the blind-review package is blind to the deliberations, static, without
internet, answers in English with APPROVABLE / APPROVABLE_WITH_CHANGES / NOT_APPROVABLE and the
exact text of each change, with a cap of 400,000 tokens.

## What to review

1. **The draft** `docs/plans/proportionality-rule-draft.md` against the mandate, `CLAUDE.md` and
   `ROADMAP.md` ("How phases work"):
   - Does each of the five points do what the mandate asks, no less and no more?
   - Can it weaken a safeguard (Process diet 2, item 7; pre-registration order; hidden data; rerun
     approval; coverage; deterministic verdicts; the advance rule), in particular through option
     (a) of section 6, the exposure search of section 2, a chosen M or k, the counting of Codex
     rounds, or the stops of section 4?
   - Is every bound and count checkable from committed records?
   - Is section 7 ("What adoption would change") complete and accurate: does adoption need a
     change of CLAUDE.md or ROADMAP.md that it omits, or conflict with a text it does not name?
   - Is it one page and unambiguous?
2. **The package** `docs/plans/proportionality-review/` (`prompt.md`, `MANIFEST.json`,
   `roadmap-how-phases-work.md`, `build_manifest.py`):
   - Is it blind to the deliberations (no strategy consult, no Codex answer, no builder's
     reasoning, no hint of the expected verdict)?
   - Is it static and without internet, in English, with the three verdicts, the exact text of
     changes, and the 400,000-token cap?
   - Does `MANIFEST.json` match the files (`build_manifest.py check`), and is the ROADMAP excerpt cut
     exactly as stated?
   - Does the reviewer get everything needed to answer each question, and nothing that leaks a
     conclusion?

## Your answer

Begin with one verdict line: `APPROVABLE` or `FIX_REQUIRED`. Then the findings, numbered, each with
file and line, why it matters, and the exact replacement text. Mark each blocking or non-blocking.
Choose no number for the maintainer. Keep it under 1,200 words.
