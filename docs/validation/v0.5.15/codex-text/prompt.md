You are reviewing public text of the Refute repository, read-only. One round; no follow-up. A
fresh conversation. The working folder is a clean detached checkout of
`4b58327f12766e6bed4a8f66f4c534ef9fd1ce8a`.

## What to review

Two drafts of phase v0.5.15 (`docs/plans/v0.5.15-charter.md`, sections 2 to 4, and its amendments
1 and 2 in `docs/plans/`):
- `docs/showcase/v0.5.6.md`: a page presenting v0.5.6 part B, Refute's one locked confirmatory
  result, from committed records only.
- `docs/showcase/readme-section-draft.md`: the lines proposed for the root `README.md` (the
  `refute demo` quick start and a short section on the same result).

The charter's binding text (Codex's earlier blocking item 3, as written): "Cover matched events,
agreement with TFOPWG, stratum differences, both INCONCLUSIVE counts and the sample-only
interpretation. Zero tolerance for claiming a confirmed discovery or method validation because
neither is established. ... The showcase may quote "confirmed planets" as the published stratum
name." And (item 2): "Showcase values come only from already published v0.5.6 records, cited by
repository path and committed-blob SHA-256."

The records: `docs/reports/v0.5.6-report.md`, `docs/reports/v0.5.6-report-addendum-2026-11-23.md`,
`calibration/v0.5.6/` (`claim.yaml`, `claim.lock.json`, `part-b-draw.json`,
`part-b-verdict.json`, `part-b-verdict.md`), `docs/validation/v0.5.6/part-b-strata.json`,
`docs/validation/v0.5.6/verify_part_b_draw.py`, `docs/gates/v0.5.6-review.md`. The demo the
README lines describe is `src/refute/demo/` (a logged run took 20.3 s locally; the CI time is not
known yet).

## Questions

1. **Fidelity.** Is every number, date, SHA, name and statement on the page and in the README
   lines exactly what the records say? List each mismatch with the record's file:line.
2. **The caveats.** Are matched events, agreement-not-independence, the strata's differences,
   both INCONCLUSIVE counts and the sample-only reading present and as prominent as the verdict?
   Is anything worded so a reader could take it as a confirmed discovery, a validation of the
   method, or a verdict on a TOI?
3. **The SHA-256 table.** Do the cited blob hashes match the files at `873c76ed`
   (`git show 873c76ed:<path> | sha256sum`)?
4. **The demo lines.** Are they accurate about what `refute demo` does and labels?
5. **Clarity for a newcomer**, briefly: anything confusing or missing that a reader needs.

## Answer format

First line exactly one of `APPROVE` or `FIX_REQUIRED` (`FIX_REQUIRED` only for a factual error, a
missing caveat, or wording that claims a discovery, a validation or a verdict on a TOI; mark each
such finding **blocking**). Then the five answers with file:line evidence. Under 700 words, in
English.
