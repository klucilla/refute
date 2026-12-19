QUESTION 1: Non-blocking under item 6, unless §5.7 is retained.
QUESTION 2: A narrow exception requires prior blind review.

## Question 1. Classification of F1

**My classification is non-blocking under item 6 for v0.5.29, on the stated scenario.** The historical classification of F1 in v0.5.27 remains unchanged.

**(i) The link is a valid starting condition.** Amendment 1 expressly admits a planted link when the link itself constitutes the post-lock modification that verification must detect.

- `CLAUDE.md:189-192` establishes this exception for both routes.
- `docs/plans/review-amendment-1/blind-review-2-answer.md:112-118` explains precisely why it exists.
- `docs/plans/v0.5.27-charter.md:81` establishes that every operative file is covered and any post-lock edit is `TAMPERED`.

Consequently, Fable's original reason for excluding F1 (`docs/plans/consult-2026-12-19/fable-answer.md:47`) no longer suffices under the adopted wording.

**(ii) A valid start alone establishes no qualifying consequence.**

The execution order is established statically.

| Step | Evidence |
|---|---|
| Import `bundle` from the checkout | `check_bundle.py:46-52` |
| Import `c1` before verification | `compare/bundle.py:35-41` |
| Inventory without following links | `compare/bundle.py:213-232` |
| Classify detected redirects as `TAMPERED` | `check_bundle.py:178-201` |
| Withhold subsequent bundle verification and reject the check | `check_bundle.py:269-290` |

Importing Refute's own unchanged module through a redirected path, followed by the correct refusal, establishes none of the consequences enumerated in `CLAUDE.md:191`. The checker itself is verification, so its refusal does not consume a registered scientific execution (`check_bundle.py:6-8`).

An additional unauthorized module or protected-data exposure cannot simply be presumed. Conversely, an existing protected file could be the destination of the single modification itself. That would require separate examination of the actual access restriction and consequence. C1 has no hidden data (`docs/plans/v0.5.27-charter.md:28`).

The recorded F1 supplies a proposed regression, without a qualifying executed reproduction and JUnit evidence (`docs/validation/v0.5.27/freeze-review/freeze-answer.md:21-33`).

**One qualification concerning junctions.** I would not guarantee that every `compare/` junction produces `TAMPERED`. `compare/bundle.py:35-44` derives `TOP` from the resolved module location, and `check_bundle.py:313-324` uses that value. A redirected directory can therefore change the checkout examined. A demonstrated incorrect verification status would independently qualify under (b). The stated refusal scenario establishes no such result.

**(iii) Restating §5.7 would make F1 blocking under (a).** The first limb of `CLAUDE.md:190` covers an established breach of an applicable charter requirement without executable reproduction. The promise in `docs/plans/v0.5.27-charter.md:55` is contradicted by the startup imports. The bundle also makes that promise in `check_bundle.py:23-28` and `calibration/v0.5.27/README.md:141,152`. The new charter must explicitly delimit which historical promises it incorporates.

### Proposed charter wording

> The raw inventory lists entries without following links and classifies detected redirects as TAMPERED.  
> The checker imports checkout modules before that inventory. Startup is outside the inventory's no-follow guarantee.  
> F1 remains recorded as a limitation, including the separate evidence command's ordinary-file reads.  
> No guarantee of refusal before every access is incorporated from v0.5.27.  
> All standing lock-integrity, data-access and approval requirements remain applicable.

## Question 2. Eligibility after X1

**My reading requires route (b), a narrow exception adopted after fresh blind review.** A new maintainer authorization under route (a) is insufficient on the present record.

### Why the earlier precedent is insufficient

The strongest argument for route (a) is genuine. `CLAUDE.md:52-54,238-239` describes confirmation of what exploration selects and defines direct replication of published claims. `docs/validation/v0.5.23/open-v0523-body.md:5-7` expressly adopted that interpretation for author-fixed checks.

However, three considerations determine my conclusion.

1. **Item 4 imposes two cumulative conditions.** `CLAUDE.md:131-137` requires unexposed targets or data **and** independence from methodological choices, with prospective data as the alternative. Byte identity supports the independence of the comparison rule from X1. It cannot restore unexposed status. `CLAUDE.md:78-81` also preserves the existing rule in doubt.

2. **X1 materially changed the exposure record.** Earlier attempts had never evaluated these 54 comparison values (`docs/plans/v0.5.28-charter.md:13-19`). X1 recorded all 54 outcomes, including C1-45 (`docs/validation/v0.5.28/close-v0528-body.md:5-9`). The comparison's outcome is now foreseeable. The former authorization was expressly phase-specific (`docs/validation/v0.5.27/open-v0527-body.md:22-28`).

3. **Rerun approval and scientific eligibility are separate requirements.** `CLAUDE.md:83-90,119-128,132-137` requires both. Approval permits the specified repetition. It does not waive the eligibility condition for a verdict.

The distinction was already recognized in `docs/plans/v0.5.23-charter-review/README.md:33-36`. Route (a) would require applicable existing authority covering **previously evaluated comparison outcomes**, beyond the earlier authorization concerning already-read files. I find no such standing authority.

### Why blind review is required

`ROADMAP.md:69-77` requires fresh blind review before adoption of a rule change. Permitting a verdict despite known exposure creates an exception to item 4, even if confined to one claim and expressed through a phase decision.

Keeping the comparator unchanged is valuable evidence against post-result tuning. Restricting fixes to package validation likewise preserves the comparison methodology, provided those fixes do not redefine acceptance. Neither resolves exposure eligibility.

The eligibility review is distinct from the subsequent mandatory freeze review. C1 remains paused under `docs/validation/v0.5.28/close-v0528-body.md:9-10`.

### Proposed charter wording

> This seventh and final attempt requires the separately adopted, blind-reviewed C1 exposure exception and explicit resumption in #218.  
> Cite v0.5.22 through v0.5.28, all applicable labels, X1's 53/54 agreement and unresolved X-01. This is not a blind confirmation.  
> Preserve V's comparison path, manifest, inputs, thresholds, verdict algorithm and C1-45 unchanged. Package fixes cannot alter row evaluation or acceptance rules.  
> E4, C1 and V1 each require named approval with reason, exact procedure and trigger. Lock and execution retain their separate stops.  
> X1 remains exploratory. Only the separately locked execution may supply verdict evidence. No eighth attempt.

**Bottom line.** F1, as specified, does not independently prevent a new attempt. The exposure requirement does. Under unchanged standing rules and without an applicable exception, C1 remains paused for confirmatory work.

I verified `HEAD` at `c6425088` and confirmed that the bundle's Git tree is identical to V. This was a read-only consultation. No files were written, tests executed, scientific data accessed or changes made.