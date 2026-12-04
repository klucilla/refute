# Codex review, v0.5.19 lock draft and runner, lock round 9 (budget round 14 of 20) (#218, #224)

Same rules as rounds 1 to 8: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`429fb696b26b635dc1a0d2acf8b9a5e12f4cda30`. Review `git diff 3e5155b0 429fb696` (your round 8 was
on `0c3c446d`; `3e5155b0` only stored your round-8 answer; `429fb696` is block DJ) and the files
it touches; the frozen `harness19.py`, its pinned files and `src/` are unchanged.

The maintainer's new decision is **SOURCE-V0519** (#218, comment 7398690642), stored verbatim in
`docs/validation/v0.5.19/lock/sources/source-v0519.json` and quoted in section 1d of
`docs/validation/v0.5.19/lock/protocol-draft.md`. It drops the release-note (DRN) path after your
round-8 answer. ELIG-V0519, LOCKPREP-V0519, EVID-V0519 item 3 and SOURCE-V0519 are binding
decisions: check their implementation; do not reopen them. SOURCE-V0519 item 3 allows at most two
rounds in this block (budget rounds 14 and 15); this is the first.

**Blocking criterion (LOCKPREP item 5, kept by SOURCE item 3).** A finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. Tag each blocking finding with the one harm it causes. Every other finding is
non-blocking (backlog, #59).

## The question (SOURCE-V0519 item 1)

Pool rule §2 (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41) requires "dated MAST or TESS
evidence that its first public SPOC 2-minute light curves were released strictly after the lock
and by the release cutoff. The evidence must date the product release itself."

SOURCE-V0519 item 1 makes MAST's `t_obs_release` (said to be the IVOA ObsCore `obs_release_date`)
that evidence, **only if you find, from MAST's TAP schema or documentation and the IVOA ObsCore
standard (each recorded), that the field is the date the product became publicly available at
MAST**. If you answer NO, no lock is proposed and item 2 (a dated amendment of §2, its blind
review and the maintainer's adoption) applies; the amendment will cite the facts you name.

## The evidence (section 8 of the draft; everything recorded, metadata only)

`docs/validation/v0.5.19/lock/tools/tobs_evidence.py` read, anonymously, on 2026-12-04 between
02:30:36Z and 02:33:15Z, and stored in `lock/sources/tobs-evidence-2026-12-04.json` (each fetch
with URL, UTC times, status, size and SHA-256; every body kept outside the repository by SHA-256
under `C:\Projetos\refute\.cache\v0519dj\evidence\`, read only if you want to check it; the TAP
answers are also stored as text in the record). An earlier run of the same tool at 02:18Z gave
the same schema answers; its record was overwritten by this one, which adds the runner's own
query.

For `t_obs_release`:

- MAST's CAOM TAP schema (`TAP_SCHEMA.columns` of `https://mast.stsci.edu/vo-tap/api/v0.1/caom`):
  `t_obs_release` exists only in `dbo.allpointing`, `dbo.calpointing` and `dbo.obspointing` (MAST's
  portal views), described "release date mjd", UCD `time.release;meta.dataset`, unit `d`.
- MAST's CAOM field page (https://mast.stsci.edu/api/v0/_c_a_o_mfields.html): "t_obs_release |
  Release Date | Dataset release date | May be displayed in the Portal as YYY-MM-DD HH:MM, but
  should be searched as MJD | float | MJD"; "dataRights | Data Rights | Data Rights | valid
  values: public,exclusive_access,restricted".
- IVOA ObsCore 1.1 Recommendation (REC-ObsCore-v1.1-20170509.docx, SHA-256 `db43354b...`): on
  `obs_release_date`, "It specifies the date of public release for an observation or a data
  product. This time stamp is a convenient way to distinguish public and private observations and
  also tell users when a specific data product will become available. ... could be NULL. An
  observation with a NULL value in the releaseDate attribute is proprietary by definition." On
  `data_rights`, "allows mentioning the availability of a dataset. Possible values are: public,
  secure, or proprietary". Also (paragraph 182): "Version 1.0 and Version 1.1 of ObsCore are
  focused on public data. However optional fields like obs_release_date and data_rights are
  proposed to also support proprietary data."

Against it (please weigh these explicitly):

- MAST's `ivoa.obscore` table (its ObsCore 1.1 view) has 31 columns and **neither
  `obs_release_date` nor `data_rights`**. No MAST schema text found here maps `t_obs_release` to
  `obs_release_date`; the mapping is by name and UCD only.
- `dbo.caomplane` (the product planes) describes `datarelease` "date of data release",
  `metarelease` "date of metadata release", `recordcreated` "timestamp of first load into
  database" (plane times are shown without a time zone).
- **Sector 107 control:** all 13,000 SPOC 2-minute rows have `t_obs_release` 61314.0 =
  2026-10-01T00:00Z; planes `datarelease` 2026-10-01 00:00:00; `recordcreated` 2026-10-01
  19:39:33 to 2026-10-02 00:19:41; MAST's holdings history (block DI record) has v1805, "Oct 02,
  2026 09:42, Sector 107 non-FFI files ingested."
- **Sector 108 control:** all 10,802 rows have `t_obs_release` 61355.0 = 2026-11-11T00:00Z;
  planes `datarelease` 2026-11-11 00:00:00; but `recordcreated` 2026-11-12 19:51:56 to 22:43:19:
  the stated release date precedes the rows' first load into MAST's database by about 44 hours
  (about 20 hours for Sector 107). Every value is a midnight date. No v0.5.19 record holds a
  Sector 108 count made before 2026-12-03, so no recorded count brackets its actual appearance.
- The runner's exact query (`runner19.tap_release_query`, sent by `runner19.tap_get`) returned on
  both controls: Sector 107 `n` 13000, `n_dated` 13000, earliest 61314.0; Sector 108 `n` 10802,
  `n_dated` 10802, earliest 61355.0. The count API at that capture: Sector 107 13000 and 13000;
  Sector 108 `PUBLIC` timed out, 10802 with no rights filter (the 02:18Z run gave 10802 and 10802).

## What changed in the runner (schema `refute-v0519-runner-7`)

1. **SOURCE-V0519 item 3: the DRN code is removed** (`drn_link`, `pdf_text`, `drn_release`,
   `release_note`, `DRN_STATEMENT`, `DRN_EVIDENCE`, the `zlib` import). The locked release-note
   index stays (pool rule §2's absence check, `drn_sectors`).
2. **SOURCE-V0519 item 1.** `tap_release_query` / `tap_release_url` (one aggregate row: `n`,
   `n_dated`, earliest and latest `t_obs_release`, MJD); `tap_get` (MAST's TAP sends no
   Content-Length: the body is read to its end within the deadline and a byte bound, and is whole
   only if `tap_release_of` parses it: exact header, one row, CRLF-terminated); `release_capture`
   (in the cutoff's capture window, by `capture`); `release_of_record` (re-derives the parse from
   the stored text, its SHA-256 and the locked URL). `sector_eligibility`, after the count
   bracket: rows present and all dated; not fewer rows than the first PUBLIC count; earliest date
   strictly after the lock timestamp and at or before the cutoff; every checked, timed post-lock
   PUBLIC zero requested before the date; the first PUBLIC count above zero completed at or after
   it. Otherwise unresolved.
3. **Your round-8 finding 2:** the last comparison uses the PUBLIC answer's own completion
   (`got["PUBLIC"][2]`), not the later of the two.
4. **Your round-8 finding 4:** `step_results` passes `lost` (the working journal `missing` or
   `differs`) to `final_decision` / `measurement_state`, which then give `interrupted`; the pushed
   rows, closure and journal hash stay recorded.

Protocol revision 9: sections 1c (superseded items marked), 1d, the eligibility paragraph (d),
the measurement state, section 8 (the evidence above), section 10 item 1. Tests:
`tests/test_v0519_runner.py`, 148 synthetic tests (JUnit: 148 passed, 0 failed, 0 errors, 0
skipped). ruff check and format clean.

## Questions

- **Q1a (SOURCE-V0519 item 1, the condition).** Does the recorded evidence establish that
  `t_obs_release` is the date the product became publicly available at MAST? `Q1a: YES` or
  `Q1a: NO`, with the reason; for NO, name each fact (with its record) that decides it.
- **Q1b.** Does the rule as implemented (`sector_eligibility` with `release_of_record`) satisfy
  pool rule §2 as written? `Q1b: YES` or `Q1b: NO`, with the reason.
- **Q1.** `Q1: YES` only if both are YES; otherwise `Q1: NO`.
- **Q2.** Are your round-8 findings 2 and 4 resolved? For any not resolved, the remaining defect
  (file, line, failure path, harm, the smallest fix).
- **Q3.** Any new blocking defect in `429fb696`, in particular in `tap_get`, `tap_release_of`,
  `release_capture`, `release_of_record`, `sector_eligibility`, `step_eligibility`,
  `measurement_state` and `step_results`?

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1a:`, `Q1b:` and `Q1:` with the reasons; numbered blocking findings, each with its harm, file
and line, and the exact fix; non-blocking findings; short answers to Q2 and Q3.
