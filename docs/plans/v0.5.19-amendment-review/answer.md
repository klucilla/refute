APPROVABLE_WITH_CHANGES

Blind review of pool rule amendment 1 (reviewer copy) and charter amendment 1 for v0.5.19. This is a language-model review, not a verdict; the maintainer decides adoption.

Short names used below:

- **AB** = `docs/plans/v0.5.19-amendment-review/amendment-blind.md`
- **CA** = `docs/plans/v0.5.19-charter-amendment-1.md`
- **PR** = `docs/plans/v0.5.17-pool-rule.md`
- **CH** = `docs/plans/v0.5.19-charter.md`
- **DE** = `docs/plans/v0.5.19-amendment-review/decision-extracts.md`
- **RM** = `docs/plans/v0.5.19-amendment-review/roadmap-how-phases-work.md`
- Records are named by file name under `docs/validation/v0.5.19/lock/sources/`.

## Summary

- **Manifest:** all 16 listed files (15 under `files`, plus the prompt) match their size and SHA-256. No file is missing and no extra file is present.
- **One blocking finding (B1):** AB §4 limit 1 does not declare two ways the bracket can date a pre-lock sector as post-lock. It is fixed by text alone.
- **Nine non-blocking findings (N1 to N9):** seven carry exact replacement text; N3 and N6 are for the maintainer's choice.
- **No number, cutoff, candidate sector, class, gate or order changes,** and I propose no new evidence source.
- **Not verifiable from the package:** the authoritative amendment file and its SHA-256 `d60a4e01…6c93`, its byte identity with the reviewer copy, the literal decision quotes, and any behaviour of MAST beyond the two controls.

| ID | Where | Blocking | Change |
|---|---|---|---|
| B1 | AB 138-143 | yes | Declare a wrong zero answer and a late filter match in limit 1 |
| N1 | AB 101 | no | Fix the query order inside a round |
| N2 | AB 144-149 | no | Declare other public routes to the files in limit 2 |
| N3 | AB 128-129 | no | No text; the maintainer should know external statements are excluded in both directions |
| N4 | AB 28-29 | no | Add the Sector 110 FFI statements to the "known" list |
| N5 | AB 163 | no | Have the lock fix one literal limits label |
| N6 | AB 118-127 | no | No text; a single failed request can spend round 3 of 3 |
| N7 | CA 14, 20-21, 41; AB 6 | no | "Second paragraph" is not lines 33 to 36 |
| N8 | CA 19-20 | no | Name all four byte-identical parts |
| N9 | CA 22 | no | Say how the charter's other mentions of revision 3 read, and that the lock records both hashes |

## 1. Exactness

**The quoted old text is exact.** AB lines 91-94, with the quote prefix removed, equal PR lines 33-36 byte for byte (script comparison on the file with SHA-256 `68347cfe…2f39`). PR line 32 is blank and line 37 begins "If the evidence cannot place…". AB lines 131-134 describe the untouched lines (26 to 32, 37 to 41) correctly.

**The replacement (AB 98-129) is complete as a rule, but not yet implementable without lock definitions.** It states the evidence, its three parts, the conditions on (c), the dating interval, the unresolved cases and the supporting condition. Read with PR lines 37-41 it leaves no outcome undefined in principle.

**Terms a lock would still have to define:**

1. The exact count request: service, columns, every filter and its value, which define "SPOC 2-minute light-curve observations" and "the same sector". The records use `Mast.Caom.Filtered`, `COUNT_BIG(*)`, `obs_collection` TESS, `dataproduct_type` timeseries, `provenance_name` SPOC, `sequence_number`, and `t_exptime` 119 to 121 (`caom-zero-count-2026-12-03.json`). The amendment text fixes none of these.
2. "Verified" count: HTTP status, body `status` "COMPLETE", the row and paging shape, the integer parse of `Column1` (its declared field type is "string"), and what "raw response" covers (body bytes; headers or not).
3. "Usable times" and "the lock's registered clock checks": the clock source, the tolerance, and strict or inclusive comparison at each edge. Request times are self-reported by the runner; a stored HTTP `Date` header would be a second clock.
4. "Round": the order of its two queries, their maximum separation, whether a failed request may be repeated inside the round, how the two sectors share rounds and commits, and the schedule (start, cadence, stop). DE line 24 says polling runs "until the first non-zero count"; AB does not say when polling stops. Rounds after (c) could only remove a sector (AB 114-115), so the stop must be fixed in advance.
5. "Qualifying" and "last" in (b) (AB 105-106). Two readings exist: an unpushed later zero pair makes an earlier pushed pair (b), or it leaves the sector unresolved. Both are sound; the lock must pick one.
6. The status of a round that is neither a zero pair nor (c): a failed or unverified response, or `PUBLIC` zero with unfiltered above zero. AB 113-114 ("missing, ambiguous or contradictory") does not say whether such a round between (b) and (c) leaves the sector unresolved.
7. "Committed" and "pushed": descent from the lock commit, and which `ci.yml` push run counts if a commit has several.
8. "Before the lock" in (a): by commit ancestry or by time, and whether (a) must be pushed.
9. "By the release cutoff" (AB 108, 109): inclusive or not. DE line 24 says "at or before".
10. Which records count for AB 114-115 ("any verified count above zero … that precedes a zero pair"): whether the pre-lock exploratory records are included.
11. The supporting query: endpoint, table, exact ADQL, format, "whole answer", the MJD conversion and its precision, and "at the release cutoff, within the lock's capture window". The control query used `dbo.obspointing` (`tobs-evidence-2026-12-04.json`, `runner_release_query`).
12. The literal definition of "publicly available" and the literal limits label (N5).

**N1 (non-blocking): the query order inside a round is not fixed.** AB 107-109 requires the unfiltered count of (c) to be at least the `PUBLIC` count. During an ingest the counts grow: Sector 109 answered `PUBLIC` 6,032 at 18:53:27Z and unfiltered 6,043 three seconds later (`caom-zero-count-2026-12-03.json`). If the unfiltered query ran first, a growing sector could fail this check, and AB 112-114 would then leave it unresolved for good. This can lose a sector; it cannot admit one.

- File and line: AB line 101 (inside the "change" block, so both the authoritative file and the copy).
- Old: `API, one query with the `dataRights` filter `PUBLIC` and one without it, for the same sector's`
- New: `API, one query with the `dataRights` filter `PUBLIC` and then one without it, for the same sector's`

## 2. Scope

**Nothing listed in the question is loosened:**

- Index absence stays (AB 98, 128).
- The metadata-only limit before the lock stays (PR 29-31), and AB 117 adds that no product, target list or light curve is opened for the bracket.
- "Unresolved" and the decision at the cutoff stay (PR 37-41), and AB adds further unresolved cases.
- Candidate sectors and cutoffs are unchanged and match DE line 28.
- §§3 to 5 and every number are untouched.
- "Strictly after the lock" becomes "after the lock commit's push", which is not earlier than the lock.

**Two changes go beyond the source of the evidence. Both are declared or decided:**

- **What is dated changes.** PR 35 ("The evidence must date the product release itself") is removed. The bracket dates the visibility of metadata rows to the API. AB 116-117 defines this and limit 2 declares it; it follows DE line 24.
- **N3 (non-blocking, no text proposed): external statements are excluded in both directions.** AB 128-129 says a release note, the holdings page and a bulk script's Last-Modified "are not evidence". Under revision 3 dated MAST or TESS evidence decided eligibility. Under the replacement, a dated MAST statement that placed a release before the lock would not make a sector unresolved. I propose no text, because making such a statement count against a sector would add an evidence source, which this review may not choose. The maintainer should adopt knowing this.

**Fidelity to the quoted requirements:**

- DE line 24 (ELIG item 1): met, and stricter. A zero pair is required instead of a zero count; (b) must be pushed before (c) is requested; (c) cannot be replaced.
- DE line 42 (AMENDPREP item 2): met. First verified `PUBLIC` non-zero whatever its companion (AB 106-107, 112-113); raw-response retention (AB 102-103); `t_obs_release` strictly after the lock push as a required supporting condition (AB 118-127); withdrawal as a declared limit (AB 138-143).
- DE line 34 (SOURCE item 2): "citing every earlier attempt" is met in the copy by AB §2's five methods and the reference to CH §2. I cannot verify the authoritative file's citations of earlier reviews and decisions.
- (a) is generalized from "the pre-lock zero counts already committed" to any zero pair committed before the lock. The committed record qualifies for Sectors 110 and 111: it holds requests, URL, request and completion times and raw responses, and each stored `response_text` hashes to its `response_sha256` (checked by script).

## 3. Soundness

**Not public by the cutoff: no path found.** (c) needs a verified `PUBLIC` count above zero that completes by the cutoff, and a push witnessed by GitHub's `created_at` by the cutoff. The second witness does not depend on the runner's clock. The remaining gap is limit 2: rows can be listed before files are reachable.

**Public before the lock: three paths exist.** Each needs a zero pair after the lock push and an earliest `t_obs_release` after the push.

1. Withdrawal and re-listing. Declared in limit 1.
2. **B1 (blocking): a wrong zero answer.** The API answers zero in (b) while the rows exist (a stale, cached or faulty answer). Not declared.
3. **B1 (blocking): a late filter match.** Rows loaded before the lock match the request's filters only later (for example a metadata value corrected after the lock). Not declared.

Paths 2 and 3 have the same structure as limit 1 and are stopped by the supporting condition under the same proviso: MAST keeps a `t_obs_release` at or before the push. In the two controls the nominal date precedes the first plane load by 19.7 and 43.9 hours (`tobs-evidence-2026-12-04.json`), so a sector loaded before the lock would normally carry an earlier date. The records cannot show that this always holds. B1 is blocking because, left as it is, a panel could be admitted through a path that the carried limits do not name.

- File and lines: AB 138-143 (inside the "change" block, so both files).
- Old:

```
1. **Monotonic visibility is assumed, not shown.** If a sector's light curves were visible to the
   anonymous API before the lock, then withdrawn before (b) and listed again before (c), the bracket
   would date the re-listing, not the first release. Only a verified count above zero followed by a
   zero pair inside Refute's own record is detected. The supporting condition rejects such a sector
   only if MAST keeps a `t_obs_release` at or before the lock commit's push on its rows; the records
   cannot show that it does. No MAST statement or dated history of the API's answers covers this.
```

- New:

```
1. **Monotonic visibility and true zero answers are assumed, not shown.** If a sector's light curves
   were visible to the anonymous API before the lock, then withdrawn before (b) and listed again
   before (c), the bracket would date the re-listing, not the first release. The same holds if the
   API answers zero in (b) while the rows exist (a stale, cached or faulty answer), or if rows
   loaded before the lock match the count request's filters only later. Only a verified count above
   zero followed by a zero pair inside Refute's own record is detected. The supporting condition
   rejects such a sector only if MAST keeps a `t_obs_release` at or before the lock commit's push on
   its rows; the records cannot show that it does. No MAST statement or dated history of the API's
   answers covers this.
```

**N2 (non-blocking): limit 2 does not name the direction that matters.** Files could be reachable by another public route before the API lists their rows. The adopted definition (DE line 24) puts this outside "publicly available", so the rule as amended does not exclude it, but later results should carry it. The records give one relevant observation: in both controls the bulk script's Last-Modified follows the last recorded plane load by about 8 minutes (Sector 107) and 2 minutes (Sector 108), if `recordcreated` is UTC. They cannot establish when the files themselves became reachable.

- File and lines: AB 148-149 (both files).
- Old:

```
   44 hours later (`tobs-evidence-2026-12-04.json`). The controls give no measured interval from
   the nominal release to first public API visibility or file access.
```

- New:

```
   44 hours later (`tobs-evidence-2026-12-04.json`). The controls give no measured interval from
   the nominal release to first public API visibility or file access. Files may be reachable by
   another public route (a direct archive address, a cloud copy or a bulk script) before the API
   lists their rows; the bracket does not detect this.
```

**Accuracy of the other limits.** Limits 3 to 6 are accurate. Limit 2's "about 20 and 44 hours" matches the record. Limit 4 is correct that the controls do not bound the loss. In practice it means a sector whose nominal date falls at or before the lock push is lost even if its rows appear up to about two days after it.

**Facts the records cannot establish:**

- the time zone of `recordcreated` and the convention of `t_obs_release` (AB reads it as UTC; if it were US Eastern midnight the reading is the stricter one);
- whether the anonymous API lists non-public rows at all (the 11-row difference on Sector 109 may be ingest growth between two queries);
- whether MAST ever rewrites `t_obs_release`, withdraws a sector or caches a count.

**N5 (non-blocking): the limits have no literal label.** AB 163 and CA 22 say later results "carry" the limits. The project's convention is a literal label (RM 32-36, CH 7-14). Six paragraphs cannot be carried literally.

- File and line: AB 163 (both files).
- Old: `Every later result that uses a panel admitted under this amendment carries these limits.`
- New: `Every later result that uses a panel admitted under this amendment carries these limits. The lock fixes one literal label for them.`

**N6 (non-blocking, no text proposed): one failed request can spend round 3 of 3.** AB 119 allows "one" supporting query, and AB 126-127 makes a failed answer leave the sector unresolved. AB 112-114 does the same for a failed companion of (c). A read timeout is on record for exactly this kind of request (`tobs-evidence-2026-12-04.json`, Sector 108 `PUBLIC`). This is conservative for soundness and can only lose a sector, but under CH 79-84 the loss is `INCONCLUSIVE` and ends #224's last round. Allowing a repeat of a request that returned no whole answer would change the rule, so it is the maintainer's choice before adoption, not a lock detail.

## 4. Declaration

**The "known" list is accurate against the records.** Checked by script or by reading:

- the capture times 15:40:42Z to 15:41:15Z and 18:53:18Z to 18:53:33Z;
- the Sector 110 and 111 dates;
- 25 bulk scripts with lags of 12 to 45 days (recomputed), and HTTP 404 for Sectors 109 to 112;
- counts 13,000, 10,802 and zero for 109 to 112 at 15:41Z, and 6,032 and 6,043 for Sector 109 at 18:53Z;
- MJD 61314 = 2026-10-01 and 61355 = 2026-11-11; the test bounds 61350 and 61400 = 2026-11-06 and 2026-12-26;
- the first plane loads 2026-10-01 19:39:33 and 2026-11-12 19:51:56;
- no `obs_release_date` or `data_rights` among the 31 columns of `ivoa.obscore`;
- the Sector 108 `PUBLIC` timeout.

All eight records are listed. AB §2 items 1 to 5 match the records. No record contains a TIC, a target list or a light curve.

**Not declared, and bearing on Sectors 110 or 111:**

- **N4 (non-blocking): Sector 110's FFI data are already public.** The holdings page says the early releases of "Sector 110 - Orbit 2, Part b" FFIs were "likely" on 01 Dec 2026 (`cutoff-evidence-2026-12-03.json`). At 2026-12-04 00:46Z it shows them "COMPLETED", TESSCut "through Sector 110 - Orbit 2, Part b", and the Sector 109 ingest "IN PROGRESS" (`drn-evidence-2026-12-04.json`). These are not SPOC 2-minute light curves, so PR §2 is not touched, but the fact concerns Sector 110 and is in the delivered records.
  - File and lines: AB 28-29 (inside the "known" block, so both files).
  - Old:

```
  Sector 111 2026-11-26 to 2026-12-22); MAST's holdings page (Sector 109 non-FFI ingest "likely" to
  start 2026-12-03); the release-note index (last note DRN 145, Sector 107); the bulk light-curve
```

  - New:

```
  Sector 111 2026-11-26 to 2026-12-22); MAST's holdings page (Sector 109 non-FFI ingest "likely" to
  start 2026-12-03; Sector 110, Orbit 2, Part b early FFI releases "likely" on 2026-12-01, shown as
  completed at 2026-12-04 00:46Z in `drn-evidence-2026-12-04.json`, with TESSCut through that part);
  the release-note index (last note DRN 145, Sector 107); the bulk light-curve
```

- **The timing the lags imply is not stated.** Twelve to 45 days after each sector's end gives 2026-12-08 to 2027-01-10 for Sector 110 and 2027-01-03 to 2027-02-05 for Sector 111. Sector 109 itself took 33 days. So Sector 110 may become public within days of the drafting date, and is lost if that precedes the lock push (or its nominal date does, limit 4). Sector 111's 45-day bound falls two days before the release cutoff. This is an inference from declared numbers, not new data. No text change is requested.
- **The holdings page announced Sector 109's ingest date in advance, and the counts turned positive on that date.** One occasion only. This is not evidence under the rule.
- **Sectors 108 and 109 are public but absent from the release-note index** (same index hash in both captures). This confirms that index absence is weak, which AB 128 already states.

**"A rule change made with no #224 data known."** The unqualified phrase of DE line 34 would not be accurate: #224's earlier results are known. Both texts qualify it correctly: AB 13 ("of this measurement"), AB 52 and CA 29-34. With that qualification the statement is consistent with everything delivered. I cannot verify the negatives (no target list opened, no post-lock count) beyond the absence of such content in the records.

**A lost capture.** AB 49-51 declares that an earlier capture of `tobs-evidence-2026-12-04.json` was overwritten. Nothing material is lost: the Sector 108 `PUBLIC` count of 10,802 is on two other records. If the phase's append-only log or errata log does not already record it, it should (`CLAUDE.md` lines 128-130).

## 5. Consistency and the charter amendment

**Consistent with the charter.**

- CH §1 and §3: the frozen file is not edited and its hash stays valid as the base.
- CH §5: nothing allows a second attempt. (c) cannot be replaced, the supporting query is single, and no eligible sector by the cutoff remains `INCONCLUSIVE`.
- CH §8: the Codex budget rises from 20 to 30 with the rest unchanged, as DE line 46 asks.

**Consistent with `CLAUDE.md` and "How phases work".**

- Pre-registration order is kept: the rule changes before any lock, seed or data.
- Count-only and aggregate queries read no hidden data.
- No threshold, target or verdict changes; no earlier verdict changes.
- Each round's push can meet the order-proof conditions (`CI: order-proof`, a single commit, no code path).
- The amendment form meets Process diet 2 item 1: dated, states what was known, approved by commit SHA before the work it covers.
- RM 64-69: this review is the blind review of the changed paragraph before the first lock that uses it.
- The advance rule's "fresh confirmation set" still rests on Refute opening no product before the lock, which the amendment keeps.
- Repeated count rounds should be registered in the lock as the procedure, so that no round reads as a rerun (`CLAUDE.md` lines 119-124).

**Charter amendment 1 does what DE line 46 asks:** conditional replacement for this phase, the Codex budget, the statement of what was known, and approval by SHA after this review. Three wording points remain.

- **N7 (non-blocking): "the second paragraph" is not lines 33 to 36.** PR's second paragraph of §2 runs from line 33 to line 41 (no blank line after 36). "That paragraph only" could be read as superseding lines 37 to 41, which AB 131-132 says stay. The line numbers govern, so I rate it non-blocking.
  - CA line 14. Old: `replacement block quoted in its §3 replaces lines 33 to 36 (the second paragraph) of §2 of` New: `replacement block quoted in its §3 replaces lines 33 to 36 (the first four sentences of the second paragraph) of §2 of`
  - CA lines 20-21. Old: `This supersedes the charter §3's pin of revision 3 for that` / `   paragraph only; revision 3 stays the base text` New: `This supersedes the charter §3's pin of revision 3 for those` / `   lines only; revision 3 stays the base text`
  - CA line 41. Old: `pool rule revision 3 outside the paragraph of item 1. No earlier verdict changes.` New: `pool rule revision 3 outside the lines of item 1. No earlier verdict changes.`
  - AB line 6 (header, outside the identical blocks). Old: `§2, second paragraph only.` New: `§2, lines 33 to 36 only.`
- **N8 (non-blocking): the identity claim is narrower than the amendment's own.** CA 19-20 names §3 and §4, while CA 32 relies on the "known" list.
  - CA lines 19-20. Old: `whose §3 and §4 are` / `   byte-identical to the amendment's.` New: `whose "known" and "not known" lists, §3 and §4 are` / `   byte-identical to the amendment's.`
- **N9 (non-blocking): the charter still names "revision 3" in §§1, 3 and 6, and the lock is not told to bind both files.**
  - CA line 22. Old: `rule. Every later result that uses a panel admitted under it carries the amendment's §4 limits.` New: `rule. Wherever the charter names pool rule revision 3 (§§1, 3 and 6), it is read with that replacement, and the lock records the SHA-256 of revision 3 and of the amendment. Every later result that uses a panel admitted under it carries the amendment's §4 limits.`

**What adoption needs beyond the two texts:**

1. Apply the accepted changes verbatim to the authoritative file and to the copy (B1, N1, N2, N4 and N5 sit inside the identical blocks), and have Codex confirm that nothing else changed.
2. Recompute both SHA-256 values and update CA lines 17 and 19. The current values will no longer match, and CA's own hash changes with them.
3. Re-check the byte identity of the four parts.
4. Record adoption of the pool rule amendment and approval of the charter amendment as two explicit approvals, each citing a commit SHA (`CLAUDE.md` lines 106-107). Whether the changed text needs another review is the maintainer's call; the authorization quoted in DE line 34 covers one.
5. Link the charter amendment where the charter is linked from the phase's ROADMAP section.
6. In the lock: the definition of "publicly available", the limits label, both hashes, and every term of the list in question 1.

**Not verifiable here:** whether more than 20 Codex rounds were already used before the budget change is approved; the phase status facts of DE 13-18; that the quoted decision clauses are literal; that `CLAUDE.md` and the ROADMAP excerpt are current.

## Files read and SHA-256 values checked

All sizes and hashes below were computed and match `MANIFEST.json`. `MANIFEST.json` itself: 3,300 bytes, SHA-256 `0ffe62725f3c1f3f2ddba080079fc8b93affcd8d1d92eb4a847bc2fc8b5c4329` (computed; no reference value given).

| File | Bytes | SHA-256 |
|---|---|---|
| `docs/plans/v0.5.19-amendment-review/prompt.md` | 6,727 | `5c423c663ac0e8adc8d10ef162ff00ead2d2b4276f65544493fe60ae26b0dd23` |
| `docs/plans/v0.5.19-amendment-review/amendment-blind.md` | 13,375 | `1e9ec81f097317664ba887496e2da42c9d42b8066c26e7133fec736d5d1d591e` |
| `docs/plans/v0.5.19-amendment-review/decision-extracts.md` | 3,996 | `aa79b6026b993afbe308a9272c31bb2faa5092047c305a1c685b8ade086162d7` |
| `docs/plans/v0.5.19-charter-amendment-1.md` | 2,891 | `8e42691b378450a465ef99ab816200574f38d48cad5ca38ba42407eeea94bb2e` |
| `docs/plans/v0.5.17-pool-rule.md` | 7,911 | `68347cfea741c2ba342c3bb2c38ad1c5c05028d6d97428b62ed3feb8fe9b2f39` |
| `docs/plans/v0.5.19-charter.md` | 12,438 | `360f835287d6283532827a2680e2cfe609db0e9b4907e64cc93eda60e42123f1` |
| `CLAUDE.md` | 38,218 | `12e46f913cdc2014f570f2bec00131d01a0973b48e0ad75bc426bba0c9619f5e` |
| `docs/plans/v0.5.19-amendment-review/roadmap-how-phases-work.md` | 5,919 | `8e8d4a7ce6ff9f5ae58ebabe29e5a0d3530fbab278edeed9a3eb7ae2164ea7ee` |
| `…/sources/cutoff-evidence-2026-12-03.json` | 36,864 | `33d09636d83f7ee20834a5e15bae55cadaac14957deb2c691f5ffad89bb5d57b` |
| `…/sources/caom-zero-count-2026-12-03.json` | 8,235 | `a6171dd07feedbe4bb01331bf3392c0458218a0aad5396b917668bc26f987c70` |
| `…/sources/caom-release-check-2026-12-03.json` | 923 | `05adc3617073586d68e302d749b8bd79748483a9f776187355dd7b2f12191191` |
| `…/sources/caom-release-check-2-2026-12-03.json` | 11,564 | `823b22d604e7d84fc32a45c1a15efd08f01c8659314efdd8fcb01eede135045c` |
| `…/sources/caom-fields-2026-12-03.json` | 751 | `479dccf74ca22a0218ef273f2773c97a4c945be49d1c9e6157af078598205346` |
| `…/sources/caom-rights-case-2026-12-03.json` | 2,230 | `8196542ea21eb5ce041bf130187f0e41268d3565cdf94d25f356ab5350b6ee3d` |
| `…/sources/drn-evidence-2026-12-04.json` | 12,063 | `52748d9e4bf7b3ec04e2f33e47f4f22904492b125cb93c042464fb5b9c56e833` |
| `…/sources/tobs-evidence-2026-12-04.json` | 25,150 | `7c5d83a988615f189227501be345edeb6f8417a9fc87bc01bb44cd24ef5e1030` |

("…/sources/" stands for `docs/validation/v0.5.19/lock/sources/`.)

Two values named in the package could not be checked, because their files were not delivered: the ROADMAP.md hash `33437482…cc5a` in the manifest's `roadmap_excerpt`, and the authoritative amendment's hash `d60a4e01…6c93` in CA line 17.

Nothing else was read, no internet was used, and no file of the package was created or changed. Small check scripts were run from a scratch folder outside the package.
