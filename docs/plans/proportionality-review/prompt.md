# The one-page proportionality rule: blind review prompt

## Delivery (for the adviser)

The adviser pins the reviewed commit SHA, runs
`docs/plans/proportionality-review/build_manifest.py check --ref <sha>` with the project's
virtual-environment Python (it only reads), and exports only the listed files from that commit
into an empty directory, with no repository history:

```
git archive --format=zip -o proportionality-review.zip <sha> docs/plans/proportionality-rule-draft.md CLAUDE.md docs/plans/proportionality-review/roadmap-how-phases-work.md docs/data-publication.md docs/plans/proportionality-review/prompt.md docs/plans/proportionality-review/MANIFEST.json
```

The adviser checks every exported file against that commit's `MANIFEST.json` and confirms that the
draft fits on one printed page, then gives only these files to one fresh read-only Fable session
(`claude-fable-5-2`), with network and write access off, no repository history and no earlier
review context, at most 400,000 tokens in all.

## Instructions (for the reviewer)

You are a fresh, read-only reviewer for the Refute project (github.com/klucilla/refute). You
receive only the files listed in `MANIFEST.json` (next to this prompt), with their repository
paths; the adviser has checked them against it. Review only these files: read no other material,
use no internet, run no code, fetch no data, create or change no file. `roadmap-how-phases-work.md`
is the section "How phases work" of `ROADMAP.md`, cut as the manifest's `roadmap_excerpt` states.
Answer in English. Budget: at most 400,000 tokens. This is a language-model review, not a verdict;
the maintainer decides adoption.

## Context

Refute runs its work in phases. A confirmatory phase has a charter, a pre-registration and a lock
(SHA-256) before hidden or fresh data are read, deterministic tests, an independent gate, and
maintainer approvals ("stops"); the rules are in `CLAUDE.md` and in the ROADMAP excerpt. The
maintainer asked for a one-page rule that makes the preparation of a confirmatory measurement
proportional to the measurement, with the five points quoted under "Mandate" at the top of
`docs/plans/proportionality-rule-draft.md`. The draft is not adopted and neither `CLAUDE.md` nor
`ROADMAP.md` has been edited for it; its section 7 lists what adoption would change. ROADMAP.md,
"How phases work", item 6 requires a fresh blind review before a rule change in either file. A
standing record outside the excerpt (`ROADMAP.md`, line 105) states: "Process diet 3: the lanes are
on hold and not in force". `docs/data-publication.md` holds the rules for public text and
publication that section 5 of the draft names.

## Questions

1. **Faithfulness.** Does the draft do what each of the mandate's five points asks, and nothing
   beyond it? Name any point it misses, narrows or widens.
2. **Safeguards.** Can the draft, as written, weaken any safeguard of `CLAUDE.md` (Process diet 2,
   item 7; the pre-registration process; the non-negotiable rules; "results are never tuned to pass
   a gate"; "no earlier verdict changes") or the advance rule and its amendment of 2026-11-21? Look
   in particular at option (a) of section 6, at the exposure search of section 2, at a projection M
   or a multiple k chosen to suit the work, at what counts as a Codex round on a lock, at the stops
   section 4 plans and keeps, and at what section 5 lets a release do outside a phase.
3. **Checkability.** Can every bound, count and choice in the draft be checked later from committed
   records by deterministic code or by a reader, without the builder's account? Name every term that
   a charter or a lock would still have to define.
4. **Consistency.** Is the draft consistent with `CLAUDE.md` and the ROADMAP excerpt? Is section 7's
   list of changes complete and accurate: does adoption need a change in either file that section 7
   omits, or conflict with a text that section 7 does not name?
5. **Length and clarity.** Does it stay at one page and read without ambiguity? Name any sentence
   that two readers could apply differently.

## Your answer

Begin with one verdict on the draft: `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or `NOT_APPROVABLE`.
Then answer questions 1 to 5 in order, with file and line references. For each requested change
give the file and lines and the exact old and replacement text. Mark each finding blocking or
non-blocking; a finding is blocking if, left as it is, it could weaken a safeguard, let a lock or a
result escape a rule that applies today without saying so, or leave a bound that cannot be checked.
Choose no number or numeric policy for the maintainer (k, M and the round cap are the
maintainer's); if text changes cannot make the draft sound, say `NOT_APPROVABLE` and say why. End
with the list of files read and, for each payload, the SHA-256 recorded in the manifest verified by
the adviser.
