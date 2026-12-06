VERDICT: FIX_REQUIRED

## Blocking findings

1. **Criterion 4 still requires approved instructions.** The report says the trial may proceed while the revised draft awaits approval. STOPPT allows a pinned ZIP before the README is *committed*. The charter still requires the instructions to be *approved*. Keep the trial pending and update the template to record the approved draft hash and the tested checkout `64cee073`. The ZIP contains the older README, so supply the approved instructions separately if needed. [Report:118](/C:/Projetos/refute/docs/reports/v0.5.21-report.md:118) · [Charter:97](/C:/Projetos/refute/docs/plans/v0.5.21-charter.md:97)

2. **Separate CI evidence from runtime checks.** The CI log establishes 68 demo test IDs and aggregate skip counts. It does not identify which cases skipped, so remove “none skipped” or cite per-case results. The cited transition tests inspect markup and the scene table. Both saved controllers passed my in-memory execution check. Record that separately and identify the earlier browser fallback check as prototype (a) evidence. [Report:74](/C:/Projetos/refute/docs/reports/v0.5.21-report.md:74) · [Report:97](/C:/Projetos/refute/docs/reports/v0.5.21-report.md:97)

3. **Correct the first `src/` stop history.** The report implies all four conditions were satisfied at commit time. Round 5’s report-coverage finding remained open in `3eb997a3`, and STOPPT accepted the exception afterward. Record that sequence in Deviations. [Report:186](/C:/Projetos/refute/docs/reports/v0.5.21-report.md:186) · [STOPPT-V0521](https://github.com/klucilla/refute/issues/218#issuecomment-7462122416)

4. **Account for the earlier clone removals.** The 229-file deletion log reconciles, but the report mentions the earlier review clones without listing their deleted roots or linking their deletion records. Add that accounting and identify any missing evidence. [Report:156](/C:/Projetos/refute/docs/reports/v0.5.21-report.md:156) · [CLAUDE.md:479](/C:/Projetos/refute/CLAUDE.md:479)

## Non-blocking

- The corrected draft fixes all three round-7 findings, preserves the labels, and contains no forbidden wording. The root README stayed unchanged.
- The logged run and page hashes, Ubuntu timings, and #59 entries match. The license excerpts match the upstream sources, and the stored consult was preserved. [ESA license](https://www.cosmos.esa.int/web/gaia-users/license) · [Upstream licenses](https://github.com/ipaulsmith/tyc7188-gaia-dr4-search#data-and-licences)
- All 123 archived destinations, the manifest, and the cleanup script matched Drive’s SHA-256 metadata. The 55 tracked duplicates matched their Git blobs, and the other 51 logged files were regenerable.

