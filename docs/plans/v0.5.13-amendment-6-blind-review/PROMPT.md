# Review prompt: v0.5.13 charter, amendment 6 (DEV-T's screening cap, 40 to 120)

You are an independent reviewer. Use only the files in this folder; `MANIFEST.md` lists each one
with its source and SHA-256. Work read-only. Nothing of the sessions that wrote these files and
nothing of their Codex reviews is included, except what the files themselves state.

## What to review

`amendment-6.md` is a proposed amendment to the approved phase charter `charter.md` (already
amended by `amendment-1.md`, `amendment-3.md`, `amendment-4.md` and `amendment-5b.md`; amendment 2
concerns step 1 only and is not included). It would raise the number of DEV-T stars that step 3
may screen for its real-light-curve panel from 40 to 120, walked in the same frozen order.
`step3-plan-approved.md` is step 3's approved plan. `records/` holds the pool derivations, counts,
evidence and the caps ledger at the amendment's commit, and the maintainer's decisions on step 3.

Assess whether amendment 6 is fit to be adopted as written:
- whether its rule is complete, unambiguous and checkable by deterministic code;
- whether it is consistent with the charter, the adopted amendments, the approved plan and the
  project's rules in `excerpts/`;
- whether its statements about the records (counts, known results, costs) are accurate;
- whether it weakens any safeguard: pre-registration order, exposure and hidden-data rules,
  the sampling of the panel, selection bias toward a result, or the decision rule;
- in particular, whether raising the cap after the pool counts are known, but before any activity
  class is measured, can bias step 3's result, and what the amendment must state or bind to
  prevent that.

## Answer format

Answer in English, in this order.

1. **Verdict:** exactly one of `APPROVABLE` or `NOT_APPROVABLE`.
2. **Blocking items:** numbered. For each item give:
   - its location (file and line);
   - the problem;
   - the **exact replacement text** that would resolve it.

   Write "none" if there are none.
3. **Non-blocking items:** numbered, each with its location.
4. **What you checked and did not check:** one short list.
