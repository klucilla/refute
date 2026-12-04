# v0.5.19 pool rule amendment 1: Refute's witnessed bracket as the dated evidence of §2 (reviewer copy)

> **Text only; not adopted.** Dated 2026-12-04 (UTC). The reviewer's copy of
> `docs/plans/v0.5.19-pool-rule-amendment-1.md` (revision 2). It amends the pool rule
> `docs/plans/v0.5.17-pool-rule.md` revision 3 (7,911 bytes, SHA-256
> `68347cfea741c2ba342c3bb2c38ad1c5c05028d6d97428b62ed3feb8fe9b2f39`), §2, lines 33 to 36 only.
> Revision 3 is the rule this phase uses: the v0.5.19 charter's §3 freezes it by SHA-256, and it
> was adopted for this phase. The "known" and "not known" lists, §3 (the change) and §4 (the
> limits) below are byte-identical to the authoritative file's; the authoritative file also cites
> the earlier reviews and decisions, which are left out here. Labels: `exploratory`,
> `method_status: not_validated`; carried: the v0.5.19 charter's labels.

## 1. Declaration: a rule change, with no #224 data of this measurement known

This is a **declared rule change**. §2 asks for "dated MAST or TESS evidence that its first public
SPOC 2-minute light curves were released strictly after the lock and by the release cutoff", and
"the evidence must date the product release itself". The amendment replaces that external evidence
with Refute's own witnessed bracket of count-only queries, keeps MAST's `t_obs_release` as a
required supporting condition only, and declares its limits (§4). The earlier evidence methods are
listed in §2.

<!-- identical:begin known -->
**Known when it was drafted** (metadata only; every record committed in
`docs/validation/v0.5.19/lock/sources/`, SHA-256 given):

- `cutoff-evidence-2026-12-03.json` (`33d09636d83f7ee20834a5e15bae55cadaac14957deb2c691f5ffad89bb5d57b`),
  2026-12-03 15:40Z to 15:41Z: the TESS sector table (Sector 110 observed 2026-10-31 to 2026-11-26,
  Sector 111 2026-11-26 to 2026-12-22); MAST's holdings page (Sector 109 non-FFI ingest "likely" to
  start 2026-12-03; Sector 110, Orbit 2, Part b early FFI releases "likely" on 2026-12-01, shown as
  completed at 2026-12-04 00:46Z in `drn-evidence-2026-12-04.json`, with TESSCut through that part);
  the release-note index (last note DRN 145, Sector 107); the bulk light-curve
  scripts' Last-Modified for 25 released sectors (12 to 45 days after each sector's end; HTTP 404
  for Sectors 109 to 112); count-only queries, Sector 107 13,000 and 108 10,802, Sectors 109 to 112
  zero;
- `caom-zero-count-2026-12-03.json` (`a6171dd07feedbe4bb01331bf3392c0458218a0aad5396b917668bc26f987c70`),
  18:53:18Z to 18:53:33Z: Sector 109 `PUBLIC` 6,032 and unfiltered 6,043 (zero at 15:41:10Z the
  same day, so already public on 2026-12-03); Sectors 110 and 111 zero with and without the
  `dataRights` filter;
- the `t_obs_release` window counts on Sectors 107 and 108 with test bounds
  (`caom-release-check-2026-12-03.json`, `05adc3617073586d68e302d749b8bd79748483a9f776187355dd7b2f12191191`;
  `caom-release-check-2-2026-12-03.json`, `823b22d604e7d84fc32a45c1a15efd08f01c8659314efdd8fcb01eede135045c`),
  MAST's CAOM field page (`caom-fields-2026-12-03.json`,
  `479dccf74ca22a0218ef273f2773c97a4c945be49d1c9e6157af078598205346`) and the `dataRights` case
  check on Sector 107 (`caom-rights-case-2026-12-03.json`,
  `8196542ea21eb5ce041bf130187f0e41268d3565cdf94d25f356ab5350b6ee3d`);
- the historical controls on Sectors 107 and 108 (already released and exposed): their release
  notes and holdings history (`drn-evidence-2026-12-04.json`,
  `52748d9e4bf7b3ec04e2f33e47f4f22904492b125cb93c042464fb5b9c56e833`), and their `t_obs_release`,
  plane times and counts with MAST's TAP schema and IVOA ObsCore 1.1 (`tobs-evidence-2026-12-04.json`,
  `7c5d83a988615f189227501be345edeb6f8417a9fc87bc01bb44cd24ef5e1030`). That record is the second
  capture of 2026-12-04: its Sector 108 `PUBLIC` count failed (a read timeout). An earlier capture
  the same day was written to the same path and is not retained, so its Sector 108 `PUBLIC` count
  is on no record;
- the results of #224's earlier rounds, as the charter's §2 declares them.

**Not known:** no lock, seed or ordering exists; no post-lock count; no target list, TIC, product
or light curve of Sector 110 or 111, or of any prospective sector; no outcome of the measurement.
The amendment touches only how a sector's release is dated. It changes no number, class, gate,
order, exclusion or cutoff.
<!-- identical:end known -->

## 2. Earlier evidence methods and observations

Each method below was tried, before this amendment, as evidence for §2's second paragraph. The
records are those of the "known" list; the observations are quoted or summarized from them.

1. **Counts by `t_obs_release` window.** CAOM counts of a sector's SPOC 2-minute rows whose
   `t_obs_release` falls in a test window, with and without the `dataRights` filter `PUBLIC`
   (`caom-release-check-2026-12-03.json`, `caom-release-check-2-2026-12-03.json`).
2. **The pre-lock zero count with the bulk script's Last-Modified.** A count-only query showing
   zero rows before the lock, with the `Last-Modified` of the sector's bulk light-curve download
   script as the release date (`caom-zero-count-2026-12-03.json`,
   `cutoff-evidence-2026-12-03.json`; observed lags of 12 to 45 days after each sector's end).
3. **A witnessed bracket of count-only queries,** in an earlier wording of this amendment's §3.
4. **MAST's data release notes and the holdings page's edit history,** tried on Sectors 107 and
   108 (`drn-evidence-2026-12-04.json`). Observed: the Sector 107 note (DRN 145) carries the date
   "October 1, 2026" under its authors' names, and the recorded parser did not extract a public release date; the
   guessed address of a Sector 108 note returned HTTP 404 and the index linked none; the holdings
   page's history dates the page's edits (for example "Sector 107 non-FFI files ingested.",
   version 1805, Oct 02, 2026 09:42).
5. **MAST's `t_obs_release` read through its CAOM TAP service,** with MAST's TAP schema, its CAOM
   field page and the IVOA ObsCore 1.1 Recommendation (`tobs-evidence-2026-12-04.json`). Observed:
   MAST's field page describes `t_obs_release` as "Dataset release date"; MAST's `ivoa.obscore`
   table has neither `obs_release_date` nor `data_rights`; Sector 107's earliest `t_obs_release` is
   2026-10-01T00:00Z and its planes' first `recordcreated` 2026-10-01 19:39:33; Sector 108's are
   2026-11-11T00:00Z and 2026-11-12 19:51:56 (recorded without a time zone).

<!-- identical:begin change -->
## 3. The change (exact text)

In `docs/plans/v0.5.17-pool-rule.md`, §2, replace lines 33 to 36:

> A sector must be absent from the locked release-note index and have dated MAST or TESS evidence
> that its first public SPOC 2-minute light curves were released strictly after the lock and by the
> release cutoff. The evidence must date the product release itself. Record its URL, retrieval
> timestamp and SHA-256. Index absence alone is insufficient.

with:

> A sector must be absent from the locked release-note index and have dated evidence that its first
> public SPOC 2-minute light curves were released strictly after the lock and by the release cutoff.
> The evidence is Refute's own witnessed bracket of count-only queries to MAST's anonymous public
> API, one query with the `dataRights` filter `PUBLIC` and then one without it, for the same sector's
> SPOC 2-minute light-curve observations. Keep each exact request, URL, raw response, UTC request
> and completion times, and response SHA-256. A zero pair requires two verified zero counts with
> usable times. The evidence has three parts: (a) a zero pair completed and committed before the
> lock; (b) the last qualifying zero pair, requested after the lock commit's push and committed and
> pushed before (c) was requested; and (c) the round containing the first individually verified
> `PUBLIC` count above zero. Both responses in (c) must be verified, have usable times, and
> complete by the release cutoff. Its unfiltered count must be at least as large as its `PUBLIC`
> count, and its commit must be pushed by the cutoff. Record post-lock rounds in commit order and
> verify each push using the `created_at` of the exact commit's `ci.yml` push run, applying the
> lock's registered clock checks. Date the transition after the first request of (b) and at or
> before the completion of the `PUBLIC` response in (c). A verified positive still identifies (c)
> if its companion, timing or push witness fails verification. Missing, ambiguous or contradictory
> evidence leaves the sector unresolved, and no later round can replace (c). Any verified count
> above zero, with or without the filter, that precedes a zero pair leaves the sector unresolved.
> "Publicly available" means visible to that anonymous public API; the lock declares this
> definition. No product, target list or light curve is opened to build the bracket.
> **Supporting condition (required; it does not date the release).** At the release cutoff, within
> the lock's capture window and before any TIC is extracted, one aggregate metadata query to MAST's
> CAOM TAP service over the same sector's SPOC 2-minute light-curve rows, with no rights filter,
> returns the number of rows, the number with a `t_obs_release` and the earliest `t_obs_release`;
> it is kept like a count response (exact request, URL, raw response, UTC request and completion
> times, SHA-256). It must be a whole answer, its rows must be at least as many as the `PUBLIC`
> count of (c), every row must carry a `t_obs_release`, and the earliest `t_obs_release`, read as
> UTC (MJD from 1858-11-17T00:00Z), must be strictly after the lock commit's push time. It is not
> compared with the times of the counts. A failed, unverified or incomplete answer, or one that
> does not meet these conditions, leaves the sector unresolved.
> A count or supporting request that returns no complete, verified answer (timeout, connection
> error, non-200 status, truncated body) may be repeated within the capture window and retry limit
> fixed in the lock; any complete, verified answer is final and never repeated.
> Index absence alone is insufficient; a release note, the holdings page and a bulk script's
> Last-Modified are not evidence, and `t_obs_release` serves only as the supporting condition.

Lines 26 to 32 and 37 to 41 of §2 (the locked release-note and target-list indexes, the metadata-only
limit before the lock, "unresolved" and the decision at the release cutoff), §§1 and 3 to 6 and the
header stay as they are. The candidate sectors (110 and 111) and the cutoffs (release
2027-02-07T00:00:00Z, walk completion 2027-02-14T00:00:00Z) stay as they are fixed for this phase.

## 4. Declared limits

1. **Monotonic visibility and true zero answers are assumed, not shown.** If a sector's light curves
   were visible to the anonymous API before the lock, then withdrawn before (b) and listed again
   before (c), the bracket would date the re-listing, not the first release. The same holds if the
   API answers zero in (b) while the rows exist (a stale, cached or faulty answer), or if rows
   loaded before the lock match the count request's filters only later. Only a verified count above
   zero followed by a zero pair inside Refute's own record is detected. The supporting condition
   rejects such a sector only if MAST keeps a `t_obs_release` at or before the lock commit's push on
   its rows; the records cannot show that it does. No MAST statement or dated history of the API's
   answers covers this.
2. **"Public" is the API's view.** The bracket dates the first observed visibility of the metadata
   rows to the anonymous API, not the upload of the files or MAST's nominal release date. In the
   Sector 107 and 108 controls the recorded `t_obs_release` values are midnight dates and the
   planes' first recorded loads (`recordcreated`, recorded without a time zone) come about 20 and
   44 hours later (`tobs-evidence-2026-12-04.json`). The controls give no measured interval from
   the nominal release to first public API visibility or file access. Files may be reachable by
   another public route (a direct archive address, a cloud copy or a bulk script) before the API
   lists their rows; the bracket does not detect this.
3. **Why the counts are not compared with `t_obs_release`.** Because a nominal date can precede the
   first load, a post-lock zero count requested after the earliest `t_obs_release` can occur and
   does not by itself contradict the bracket. The supporting condition compares that date with the
   lock commit's push only.
4. **A release after the lock can be lost.** A sector first visible after the lock can carry an
   earliest `t_obs_release` at or before the push and is then unresolved. The historical controls
   do not bound how long after the push this can happen. This can lose an eligible sector; it
   cannot admit one.
5. **Resolution is the bracket's width.** The date is an interval set by the count rounds' times;
   the push witnesses and the runner's clock tolerance decide order at its edges.
6. **Before (b) only the pre-lock zero is known.** Part (a) is not a boundary of the bracket: the
   interval from (a) to the lock is covered by (b) only under limit 1.

Every later result that uses a panel admitted under this amendment carries these limits. The lock fixes one literal label for them.
<!-- identical:end change -->

## 5. Review and adoption

- **Review:** this blind review, of this copy and of `docs/plans/v0.5.19-charter-amendment-1.md`.
  It is a language-model review, not a verdict.
- **Adoption** is the maintainer's decision. Before a lock may use this replacement, a dated
  charter amendment states what was known, binds the exact reviewed pool-rule amendment by
  SHA-256, and supersedes the charter's §3 pin for §2 only; the maintainer approves it in the phase
  issue, citing its commit SHA. The frozen revision 3 remains the base text. Charter amendment 1 is
  that amendment (drafted, not approved).
- **If adopted,** the runner and the lock implement §3, and the lock declares §4's limits. **If not
  adopted,** no lock uses it, and the charter's §5 applies: a lock that never comes leaves the
  measurement "not run" and spends #224's round 3 of 3.
