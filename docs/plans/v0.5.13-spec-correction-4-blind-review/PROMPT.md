# Review prompt: specification correction 4 and charter amendment 10, revision 2 (v0.5.13, step 3, #224)

You are an independent reviewer. Use only the files in this folder; `MANIFEST.md` lists each one
with its source and SHA-256. Work read-only and write no file. Nothing of the sessions that wrote
these files and nothing of their Codex reviews is included, except what the files themselves say.
You may use web search or fetch, but only to check a source that a file here cites, or to look for
published methods that bear on the questions below. Cite every web source with its URL and the date
you read it. You may run read-only Python (`python3 -I`) on the package's files to recompute
numbers, and you write nothing to disk.

## Context

F1 is an odd-even transit-depth test (`code/screen_d5.py`). Its specification is in `specs/` and
`history/correction-3-r4.md`, which was adopted.

**Earlier results:**
- **Part S** (synthetic) failed. Correction 3 then passed its synthetic follow-up S2
  (`records/s3-result-s2.json`).
- **Part R** is the real-curve panel: 40 real TESS 2-minute stars, 20 quiet and 20 active, with
  injected transits. It ran once under the approved plan (`records/step3-plan-approved.md`, with
  the decisions in `records/step3-approval-AM.md`) and failed (`records/s3-result-r.json`):
  - null false alarms were 51 of 1,000 (quiet) and 79 of 1,000 (active), against a limit of at
    most 3;
  - the red controls passed their counts (972 and 976 of 1,000, against at least 937);
  - but 2 and 21 cases were `not_assessed`, against a limit of zero.
- **A diagnostic** then ran once, approved as a rerun: `records/bm-diagnostic-v2.json`, its plan
  `records/diagnostic-plan-v2.md` and its report `records/diagnostic-report-bo2.md`. It is
  exploratory and post hoc.

**What the maintainer decided** (`decisions/`): try a correction within v0.5.13 rather than close
the phase with declared limits. Correction 4 and amendment 10 are reviewed together, here, and
are adopted together only if found approvable.

**Under review:**
- `correction-4.md`: a proposed change to F1. It inflates each parity's variance by a factor
  computed from the dispersion of the per-epoch means, with one parameter ν₀. ν₀ is calibrated
  only on exposed data and frozen before any fresh star. Then come a synthetic follow-up S3 and a
  new real-curve panel R2 on fresh stars.
- `amendment-10-rev2.md`: a proposed charter change.
  - It opens DEV-T positions 121 onward, in the frozen order (`records/pools-r3.json`), as fresh
    stars for R2.
  - It keeps the 40 panel stars for exploration only.
  - It supersedes, for this follow-up only, amendment 6 rev3's ban on changing the screening cap
    after any real-curve F1 result.
  - It raises the CPU and download ceilings.
  - Its own projection says that its proposed ceilings (57,600 CPU-s, 10 GB) do not fit. It lists
    options: (a) 64,800 CPU-s and 11 GB; (b) a reduced scope; (c) no start.
  - `history/amendment-10-rev1.md` is its first revision.
- **Two points a checker left open on amendment 10 rev2,** given here as claims to verify, not as
  facts:
  - the new panel's launch check should use the meter's charged consumption recorded for that very
    launch, not the ledger, which can lag;
  - correction 4's text says the panel tool only starts storing the metrics, which may conflict
    with that.
- `external/literature-review.md` is a language-model literature review of correction 3, not a
  project record. Use it as leads to check.

## What to review

1. **Soundness and likely success.** Is correction 4's rule a sound correction of what the
   diagnostic found? Weigh the diagnostic's findings:
   - the white term is right;
   - an epoch-level excess, with heavy tails;
   - the excess appears with the detrend (50 of 51 quiet failures beyond 3σ with it, 5 without);
   - failures concentrate near gaps, edges and masks, and near flares for active stars;
   - few odd epochs (2 or 3 in many slots);
   - "no uniform factor works": the null needs at least 5.52, the red control tolerates less than
     1.20.

   Recompute what you can from the records. Is the rule likely to meet both gates (null at most
   3 of 1,000 per class, red at least 937, zero `not_assessed`), or is it likely to fail again?
2. **Better-grounded alternatives.** Is there a published, better-grounded way? Consider:
   - open decision D1, "phantom windows": masking windows at other phases in the detrend so that
     the per-epoch term is estimated from identically treated windows;
   - empirical threshold calibration as LEO-Vetter, the Kepler bootstrap or the Robovetter do;
   - modelling the trend-interpolation error under the masked windows;
   - D2 (flares) and D3 (non-evaluable slots).

   For each, say what it would change and what it risks under the frozen gates and the deadline
   (the seal by 2026-12-17).
3. **Calibration and tuning.**
   - Is ν₀'s calibration on exposed data (the 40 panel stars and S2's synthetic development cases)
     frozen before any fresh data, with its grid and choice rule fixed in advance?
   - Is it confirmed only on fresh stars and fresh seeds?
   - Are all known results bound (Part S, AU3, AV1, S2, BI2, the panel, the diagnostic), and are
     the earlier attempts cited?
4. **Specification.** Is correction 4 complete, unambiguous and checkable by deterministic code?
   Would its tests catch an implementation that misses its intent?
5. **Amendment 10 rev2.**
   - Is superseding amendment 6 rev3's ban justified and safe? (Fresh positions in the frozen
     order; no choice of stars; no use of exposed stars for confirmation.)
   - Is the projection right?
   - Which ceiling option is supported?
   - Are the two open points real, and how should they be resolved?
6. **Safeguards.** Does anything weaken a safeguard of the charter, its amendments or the
   project's rules (`excerpts/`)?
7. **Feasibility.** Can the path (calibration, S3, screening, R2, then step 4 and the seal) fit by
   2026-12-17? If not, what is the honest alternative?

## Answer format

Answer in English, in this order.

1. **Verdict:** one of `APPROVABLE` or `NOT_APPROVABLE`, given separately for correction 4 and
   for amendment 10 rev2.
2. **Blocking items:** numbered. For each, give:
   - its location (file and line);
   - the problem;
   - the **exact replacement text** that resolves it.

   Write "none" if there are none.
3. **Non-blocking items:** numbered, each with its location.
4. **Choices for the maintainer:** at least these:
   - the rule itself versus its alternatives;
   - D1, D2 and D3;
   - the ceiling option.

   For each, give the options, what each risks, and your recommendation.
5. **Likelihood:** your honest estimate of whether R2 would pass under correction 4 as written,
   and under your recommended changes, with the reasoning.
6. **What you checked and did not check:** one short list.
