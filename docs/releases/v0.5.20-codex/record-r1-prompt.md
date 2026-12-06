# Codex check of block DU's records (release 0.5.20 published; the blind review stored), one round

You are a read-only reviewer (sandbox read-only). The working folder is a clean clone of the Refute
repository at `69aa14eb` (detached; read it through Git objects, `git show 69aa14eb:<path>`, if
your folder is elsewhere). Do not write, use no network, run no Python that writes files.

## The mandate

The maintainer's decision RELEASE-0520-GO (#218 comment 7448410810), as given by the maintainer:
item 1, the blind review ran (Fable `claude-fable-5-2`, about 205,000 tokens, by the adviser, on the
package exported from `5b3eddf4`, static, no internet, prompt and manifest SHA-256 as committed,
every payload checked by the adviser, one A4 page at 10.5 pt with 2 cm margins), answer SHA-256
`a8fc14402ebf581da318573346991dde9ebf605179c5b2cf5d21d4174a502184`, 38,842 bytes,
`APPROVABLE_WITH_CHANGES`, B1 to B8 blocking, eleven non-blocking; item 2, the rule is not adopted
(reason: with its fixes it outgrows one page, and B8 shows adoption needs further edits to
CLAUDE.md and ROADMAP.md that would need their own blind review); instead each new charter sets,
under Process diet 2 item 1, a preparation cap tied to the measurement's projected cost, at most
five Codex rounds per lock (a missed cap a stop, never a budget amendment) and at most three stops
of its own; no standing rule changes; item 3, the release notes as committed at `5b3eddf4` and the
tag `v0.5.20` on it are approved, with a deterministic check before the tag (no claim locked
without committed results; the commit still the tip of main); the maintainer approves the PyPI
deployment and publishes Zenodo.

## What to check (commit `69aa14eb` against its parent `5b3eddf4`)

1. `docs/plans/proportionality-review/RECORD.md`: faithful to items 1 and 2, nothing added or
   left out that matters; `answer.md` is the stored answer (size and SHA-256 above; read-only
   hashing is fine).
2. `docs/releases/v0.5.20.md`: only the four fields in braces changed, and each value matches the
   publication record.
3. `docs/releases/v0.5.20-publication.md` and `docs/releases/v0.5.20-checks/`: is the item-3 check
   sound (does `lock_check.py.txt` find every locked claim, and is "committed results" shown for
   each), are the tag, run and hash statements consistent with the stored outputs, and does
   anything claim more than the evidence shows?
4. `CHANGELOG.md`: the one changed heading.
5. Anything in the commit that is not in English, names a person's pronoun, or prints a secret.

Begin with one verdict line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings with file and
line and the exact replacement text, each marked blocking or non-blocking. Under 700 words.
