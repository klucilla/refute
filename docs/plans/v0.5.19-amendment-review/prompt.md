# v0.5.19 pool rule amendment 1 and charter amendment 1: blind review prompt

## Delivery (for the adviser)

Give the reviewer only the files of this package, exported from the pushed commit that holds this
prompt (or any later commit in which every listed file still matches `MANIFEST.json`) into an
empty directory, with no repository history and no other file:

```
git archive --format=zip -o v0519-amendment-review.zip HEAD docs/plans/v0.5.19-amendment-review/amendment-blind.md docs/plans/v0.5.19-amendment-review/decision-extracts.md docs/plans/v0.5.19-charter-amendment-1.md docs/plans/v0.5.17-pool-rule.md docs/plans/v0.5.19-charter.md CLAUDE.md docs/plans/v0.5.19-amendment-review/roadmap-how-phases-work.md docs/validation/v0.5.19/lock/sources/cutoff-evidence-2026-12-03.json docs/validation/v0.5.19/lock/sources/caom-zero-count-2026-12-03.json docs/validation/v0.5.19/lock/sources/caom-release-check-2026-12-03.json docs/validation/v0.5.19/lock/sources/caom-release-check-2-2026-12-03.json docs/validation/v0.5.19/lock/sources/caom-fields-2026-12-03.json docs/validation/v0.5.19/lock/sources/caom-rights-case-2026-12-03.json docs/validation/v0.5.19/lock/sources/drn-evidence-2026-12-04.json docs/validation/v0.5.19/lock/sources/tobs-evidence-2026-12-04.json docs/plans/v0.5.19-amendment-review/prompt.md docs/plans/v0.5.19-amendment-review/MANIFEST.json
```

(`HEAD` is the checked-out commit.) Run the review in one fresh read-only Fable session
(`claude-fable-5-2`), at most 400,000 tokens, on the unpacked directory only.

## Instructions (for the reviewer)

You are a fresh, read-only reviewer for the Refute project (github.com/klucilla/refute). You
receive only the files listed in `MANIFEST.json` (next to this prompt), with their repository
paths. Check every file's size and SHA-256 against the manifest first, and stop if one differs or
is missing. Read nothing else, use no internet, fetch no light curve, target list, index or other
data, create or change no file, and keep the review static. `roadmap-how-phases-work.md` is the
section "How phases work" of `ROADMAP.md`, cut as the manifest's `roadmap_excerpt` states. Answer
in English. Budget: at most 400,000 tokens. This is a language-model review, not a verdict; the
maintainer decides adoption.

## Context

Issue #224 asks for real-noise gates of F1, the TESS pack's odd-even check, before F1 may run on
real data. The v0.5.19 charter (`docs/plans/v0.5.19-charter.md`) is #224's third and last round:
one confirmatory measurement on fresh stars admitted by the pool rule
`docs/plans/v0.5.17-pool-rule.md` revision 3, frozen by SHA-256 in the charter's §3. The phase's
status (the charter's approval, the rule's adoption, the class scope) is stated at the top of
`decision-extracts.md`. No lock, seed, ordering, target list or light curve of the prospective
pool exists.

The pool rule's §2 asks for "dated MAST or TESS evidence" that a sector's first public SPOC
2-minute light curves were released strictly after the lock and by the release cutoff, evidence
that "must date the product release itself". SOURCE-V0519 item 2 authorizes an independent review
of a prospective replacement for the dated evidence in §2. Review `amendment-blind.md` against the
frozen pool rule, the binding requirements in `decision-extracts.md`, and the metadata records in
the manifest. The package lists the earlier evidence methods and observations. Draw your own
conclusions from those inputs and identify any facts the records cannot establish. ROADMAP.md,
"How phases work", item 6 requires this review before adoption.

The same review covers charter amendment 1 (`docs/plans/v0.5.19-charter-amendment-1.md`), which
would make the replacement binding for this phase. It binds the authoritative amendment
(`docs/plans/v0.5.19-pool-rule-amendment-1.md`, not delivered) and the reviewer copy by SHA-256.
The authoritative file adds only the citations of earlier reviews and decisions; its "known" and
"not known" lists, its §3 and its §4 are byte-identical to the reviewer copy's, which the
maintainer verifies at adoption. Review what you receive and say what you cannot verify.

## Questions

1. **Exactness.** Is the quoted old text exactly lines 33 to 36 of the pool rule as hashed in the
   manifest? Is the replacement text, the supporting condition included, exact, complete and
   unambiguous enough to be implemented by deterministic code and fixed in a lock? Name every term
   a lock would still have to define.
2. **Scope.** Does the replacement loosen anything beyond the source of the evidence: index
   absence, the metadata-only limit before the lock, the "unresolved" rule and the decision at the
   release cutoff, the candidate sectors and cutoffs, §§3 to 5, or any number? Is it faithful to
   the requirements quoted in `decision-extracts.md`?
3. **Soundness.** Under the replacement, can a sector whose SPOC 2-minute light curves were public
   before the lock, or not public by the release cutoff, be found eligible, other than through the
   limits §4 declares? Are the limits of §4 accurate and complete, and are they declared strongly
   enough for later results to carry them?
4. **Declaration.** Is §1's statement of what was known and not known complete and accurate against
   the delivered records? Does anything in them bear on when Sectors 110 or 111 become public that
   is not declared? Is "a rule change made with no #224 data known" accurate?
5. **Consistency and the charter amendment.** Is the amendment consistent with the charter (§§1, 3,
   5 and 8), `CLAUDE.md` (pre-registration order, hidden data, rerun rules, "results are never
   tuned to pass a gate", "no earlier verdict changes", the Process diet 2 items on records and
   charters) and the "How phases work" section (the advance rule)? Does charter amendment 1 do what
   the quoted requirements ask, bind the amendment correctly, state what was known, and change
   nothing else? Does adoption need anything the two texts omit?

## Your answer

Begin with one verdict on the two texts together: `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or
`NOT_APPROVABLE`. Then answer questions 1 to 5 in order, with file and line references. For each
requested change give the file and lines and the exact old and replacement text. Mark each finding
blocking or non-blocking; a finding is blocking if, left as it is, it could admit a sector or a star
the pool rule as amended should exclude, change a recorded outcome, allow a second attempt or lose a
record. Change no number and choose no new evidence source; if the texts cannot be made sound by
text changes, say `NOT_APPROVABLE` and say why. End with the list of files read and the SHA-256
values checked.
