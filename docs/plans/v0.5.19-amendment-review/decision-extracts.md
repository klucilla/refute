# v0.5.19 pool rule amendment 1: decision extracts for the blind review

> The operative clauses of the maintainer's decisions that bind the two texts under review, quoted
> literally from the stored records in `docs/validation/v0.5.19/lock/sources/` (each record holds
> the issue comment's body verbatim, with its SHA-256). Only clauses the reviewer needs are quoted;
> "[…]" marks an omission. The records themselves are not part of this package. Each quoted
> segment is checked as a literal substring of its record's body by
> `docs/validation/v0.5.19/lock/tools/amendment_package.py`. Labels: `exploratory`,
> `method_status: not_validated`.

## Phase status (facts, not quoted)

- The v0.5.19 charter is approved as committed at `ba44599e659c0cf0c4bfb3cb7fbd82b7d101f6b7`
  (#218, comment 7379077007); its file still carries the header "DRAFT, not approved", and the
  approved blob is not edited.
- Pool rule revision 3 and the class scope Path 2 (only the quiet class decides) are adopted for
  this phase (#218, comment 7383217388).
- No lock, seed or ordering exists.

## The bracket and the candidate sectors

From `elig-v0519.json` (#218, comment 7390566088), item 1:

> Refute witnesses first public availability itself, with count-only queries to MAST's anonymous public API (with and without the dataRights filter; raw responses stored with UTC times and SHA-256; no light curve, target list or product read): (a) the pre-lock zero counts already committed; (b) a zero count for each candidate sector run after the lock commit is pushed, committed and pushed; (c) later count queries, each committed and pushed, until the first non-zero count. A candidate sector is eligible only if its last zero count is after the lock push and its first non-zero count is at or before the release cutoff. "Publicly available" means visible to that anonymous public API; this definition is declared in the lock. Missing or ambiguous evidence leaves the sector unresolved.

From `elig-v0519.json`, item 2:

> Candidate sectors S110 and S111, earliest eligible first. Cutoffs (UTC): release 2027-02-07T00:00:00Z, walk completion 2027-02-14T00:00:00Z; phase deadline 2027-02-21T00:00:00Z as already recorded.

## The amendment of §2 and its review

From `source-v0519.json` (#218, comment 7398690642), item 2:

> […] the agent drafts a dated amendment to pool rule §2 that accepts Refute's own witnessed bracket (ELIG-V0519) as the dated evidence, declared as a rule change made with no #224 data known and citing every earlier attempt, and I authorize one fresh read-only Fable blind review of that amendment by the adviser (claude-fable-5-2, at most 400,000 tokens, about 300,000 expected). Its adoption remains my stop.

From `source-v0519.json`, item 4:

> Recorded for clarity: under charter §5, a lock that never comes leaves the measurement 'not run' and spends round 3 of 3.

From `amendprep-v0519.json` (#218, comment 7409573501), item 2:

> […] the first-positive rule written as the first verified PUBLIC non-zero count, whatever its companion query; raw-response retention written out. The amendment's dated evidence is Refute's witnessed bracket (a zero count after the lock push; the first verified public non-zero count by the release cutoff), with t_obs_release strictly after the lock push as a required supporting condition (the S107 and S108 controls show t_obs_release before the first plane load). A release before the lock that is withdrawn before the post-lock zero count is a declared limit.

From `amendprep-v0519.json`, item 3:

> The agent drafts and commits a dated charter amendment 1: if pool rule amendment 1 is adopted, it replaces revision 3's §2 for this phase; the Codex budget of §8 rises from 20 to 30 rounds; it states that no #224 data for v0.5.19 are known. I approve it citing its SHA after the blind review.

From `amendprep-v0519.json`, item 4:

> […] the adviser runs the blind review authorized in SOURCE-V0519 item 2, covering both texts.
