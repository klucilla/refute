# v0.5.19 pool rule amendment 1: blind review prompt

You are a fresh, read-only reviewer of the Refute repository (github.com/klucilla/refute). Work on a
clean checkout of the pushed commit that holds this prompt (`docs/plans/v0.5.19-amendment-review/`).
The files under review are as at commit `4859ca75489fe212247be28f5b0bd19a91e56072`, the commit of
the amendment; no listed file changes after it. Do not create, edit or delete files in the checkout,
run nothing that writes to it, use no internet, fetch no light curve, target list, index or other
data, and read only the files listed in `MANIFEST.json` (next to this prompt; it gives each file's
size and SHA-256: check them first and stop if one differs). Of `ROADMAP.md`, read only the
section "How phases work" and the v0.5.19 part of "Current phase" (from the heading "## How phases
work" to the heading "### Previous phase record: v0.5.18"). You have seen none of
the deliberations that produced the amendment; do not read Codex rounds, consults, run outputs or
any file not listed, even where the amendment links to them. Keep the review static. Answer in
English. Budget: at most 400,000 tokens. This review is authorized by SOURCE-V0519 (#218, comment
7398690642), item 2: one fresh read-only Fable session (`claude-fable-5-2`) run by the maintainer's
adviser. It is a language-model review, not a verdict; the maintainer decides adoption.

## Context

Issue #224 asks for real-noise gates of F1, the TESS pack's odd-even check, before F1 may run on
real data. The v0.5.19 charter (`docs/plans/v0.5.19-charter.md`) is #224's third and last round:
one confirmatory measurement on fresh stars admitted by the pool rule
`docs/plans/v0.5.17-pool-rule.md` revision 3, frozen by SHA-256 in the charter's §3, passed by the
rule freeze review (`docs/plans/v0.5.19-freeze-review/RECORD.md`) and adopted. No lock, seed,
ordering, target list or light curve of the prospective pool exists.

The pool rule's §2 asks for "dated MAST or TESS evidence" that a sector's first public SPOC
2-minute light curves were released strictly after the lock and by the release cutoff, evidence that
"must date the product release itself". The maintainer's decisions LOCKPREP-V0519, ELIG-V0519,
EVID-V0519 and SOURCE-V0519 (stored verbatim in `docs/validation/v0.5.19/lock/sources/`) tried to
supply it. The builder reports that no MAST or TESS record found does so. SOURCE-V0519 item 2 then
asks for a dated amendment of §2 that accepts Refute's own witnessed bracket (ELIG-V0519, item 1) as
the dated evidence. The amendment is `docs/plans/v0.5.19-pool-rule-amendment-1.md`. It changes a
rule a lock will use, so `ROADMAP.md`, "How phases work", item 6, requires this blind review before
adoption.

The amendment's §2 table (Codex lock rounds 1 to 9) is the builder's declaration: those files are
not listed and you must not read them. Judge it only against the listed approval records and
evidence records, and say what you cannot verify.

## Questions

1. **Exactness.** Is the quoted old text exactly lines 33 to 36 of the pool rule as hashed in the
   manifest? Is the replacement text exact, complete and unambiguous enough to be implemented by
   deterministic code and fixed in a lock? Name every term a lock would still have to define.
2. **Scope.** Does the replacement loosen anything beyond the source of the evidence: index
   absence, the metadata-only limit before the lock, the "unresolved" rule and the decision at the
   release cutoff, the candidate sectors and cutoffs of ELIG-V0519 item 2, §§3 to 5, or any number?
   Is it faithful to ELIG-V0519 item 1 and to SOURCE-V0519 item 2?
3. **Soundness.** Under the replacement, can a sector whose SPOC 2-minute light curves were public
   before the lock, or not public by the release cutoff, be found eligible, other than through the
   limit §4.1 declares? Are the limits of §4 accurate and complete, and are they declared strongly
   enough for later results to carry them?
4. **Declaration.** Is §1's statement of what was known and not known complete and accurate against
   the listed records? Does anything in them bear on when Sectors 110 or 111 become public that is
   not declared? Is "a rule change made with no #224 data known" (SOURCE-V0519 item 2) accurate?
5. **Consistency.** Is the amendment consistent with the charter (§§1, 3, 5 and 8), `CLAUDE.md`
   (pre-registration order, hidden data, rerun rules, "results are never tuned to pass a gate", "no
   earlier verdict changes", the Process diet 2 items on records and charters) and `ROADMAP.md`
   ("How phases work", the advance rule)? Does adoption need anything the amendment omits (for
   example a dated charter amendment, since the charter pins revision 3 by SHA-256)?

## Your answer

Begin with one verdict on the amendment: `APPROVABLE`, `APPROVABLE_WITH_CHANGES` or
`NOT_APPROVABLE`. Then answer questions 1 to 5 in order, with file and line references. For each
requested change give the file and lines and the exact old and replacement text. Mark each finding
blocking or non-blocking; a finding is blocking if, left as it is, it could admit a sector or a star
the pool rule as amended should exclude, change a recorded outcome, allow a second attempt or lose a
record. Change no number and choose no new evidence source; if the amendment cannot be made sound
by text changes, say `NOT_APPROVABLE` and say why. End with the list of files read and the SHA-256
values checked.
