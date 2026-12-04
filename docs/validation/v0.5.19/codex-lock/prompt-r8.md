# Codex review, v0.5.19 lock draft and runner, lock round 8 (budget round 13 of 20) (#218, #224)

Same rules as rounds 1 to 7: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`0c3c446da80d368d0b426cb4dc1b8d5378dd4d25`. Review `git diff 0fd6e5d3 0c3c446d` (your round 7 was
on `0fd6e5d3`; `86813e1f` only stored your round-7 answer; `0c3c446d` is block DI) and the files
it touches; the frozen `harness19.py`, its pinned files and `src/` are unchanged.

The maintainer's new decision is **EVID-V0519** (#218, comment 7396910293), stored verbatim in
`docs/validation/v0.5.19/lock/sources/evid-v0519.json` and quoted in section 1c of
`docs/validation/v0.5.19/lock/protocol-draft.md`. ELIG-V0519, LOCKPREP-V0519 and EVID-V0519 are
binding decisions: check their implementation; do not reopen them. EVID-V0519 item 3 allows at
most two rounds in this block (budget rounds 13 and 14); this is the first.

**Blocking criterion (LOCKPREP item 5, kept by EVID item 3).** A finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. Tag each blocking finding with the one harm it causes. Every other finding is
non-blocking (backlog, #59).

## The evidence for Q1 (EVID-V0519 item 2)

Pool rule §2 (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41) requires "dated MAST or TESS
evidence that its first public SPOC 2-minute light curves were released strictly after the lock
and by the release cutoff. The evidence must date the product release itself."

`docs/validation/v0.5.19/lock/tools/drn_evidence.py` read, on 2026-12-04 between 00:46:02Z and
00:46:47Z, anonymously, and stored in `lock/sources/drn-evidence-2026-12-04.json` (each fetch
with URL, UTC times, status, size and SHA-256; the bytes kept outside the repository by SHA-256):

- The release-note index, https://archive.stsci.edu/tess/tess_drn.html (SHA-256 `ba8eccc5...`).
  Its newest row is DRN 145, Sector 107; it has no Sector 108 row.
- Sector 107's release note,
  https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_107_drn145_v01.pdf (HTTP 200,
  1,848,885 bytes, SHA-256 `0eb0a443...`, Last-Modified `Wed, 11 Nov 2026 14:25:21 GMT`, PDF
  CreationDate `D:20261105191300Z`). Its text (`runner19.pdf_text`, whitespace removed,
  lowercased) holds these date-like strings: `october1,2026` twice, each right after the title
  "TESS Data Release Notes: Sector 107, DR145" and the author list, with no label; and the orbit
  start and end times of its Table 1 (2026-08-09 to 2026-09-07). `runner19.drn_release` finds no
  statement of a public release date. Every occurrence of "release", "public" and "available"
  in its text is the series boilerplate, "these data release notes provide information on the
  processing and export of data ...", "the data products included in this data release are ...",
  "this report is available in electronic form at https://archive.stsci.edu/tess/", or the FITS
  header keywords "available in the light curve data product". The record keeps every date-like string with 80 characters of context, so you can check this;
  the PDF's bytes are at `C:\Projetos\refute\.cache\v0519di\evidence\0eb0a443508a67e7f2586f75f3949599762e62eed03c3eb9f42e4bf258180492`
  (read only, if you want to check its text with `runner19.pdf_text`; no network).
- Sector 108: the index links no release note; the one URL guessed from the index's file pattern
  (`tess_sector_108_drn146_v01.pdf`) gave HTTP 404.
- CAOM counts at that time (SPOC 2-minute timeseries, `PUBLIC` and no rights filter): Sector 107
  13000 and 13000; Sector 108 10802 and 10802.
- MAST's TESS holdings page (Confluence) banner, forward-looking and overwritten: "Next TESS Data
  Expected: Sector 109 Data Ingest for non-FFI files Likely Date to Start Ingest: 03 Dec 2026
  Status: IN PROGRESS ...". Its page history
  (https://outerspace.stsci.edu/pages/viewpreviousversions.action?pageId=35094700) is readable
  without an account: 1685 versions since Feb 27, 2019, each with a publication date shown without
  a time zone and an optional free-text comment. Versions whose comment names Sector 107 or 108:
  v1805, Oct 02, 2026 09:42, "Sector 107 non-FFI files ingested."; v1810, Oct 09, 2026 10:29,
  "Sector 108 o2b FFIs complete"; v1820, Oct 21, 2026 09:12, "Added missing cadences for Sector
  108 o1a"; v1823, Oct 23, 2026 14:43, "TICA Sector 108 updates". No comment names Sector 108's
  non-FFI ingest.

## What changed in the runner (schema `refute-v0519-runner-6`)

1. **EVID-V0519 item 1.** `step_eligibility` captures the release-note index and, per priority
   sector, the PDF it links (`drn_link`, `release_note`, kept by SHA-256), and `drn_release` reads
   one stated public release date with `DRN_STATEMENT`. `sector_eligibility` adds, after the
   count bracket: a dated note; the date's day begins strictly after the lock timestamp and ends
   by the release cutoff; the qualifying zero was requested before that day ends and the public
   observation completed after it begins. Otherwise unresolved. The holdings schedule is not
   implemented.
2. **Your round-7 finding 2 (EVID item 3: "check that the journal commit is on origin/main before
   any other check").** `step_results` first compares `Run.last` (the journal's last local commit)
   with `Run.pushed` (its last commit in `origin/main`) and refuses on a difference.
3. **Your round-7 finding 1 (EVID item 3: "read and verify the journal before the start-push
   query").** It then reads the journal blob of its last pushed commit (`chain_of`, the header
   check), records the working file as `same`, `differs` or `missing`, and records the closure;
   only then looks up the start's push run. If that lookup fails and the journal holds a `start`
   record, the results are refused (run again; a lasting failure is a stop); otherwise
   `start_push` is None with `witness_problem`.

Protocol revision 8: sections 1c, the eligibility paragraph (d), the measurement state and the
decision, section 8 (the release-note evidence above), section 10 (the Q4 wording you asked for in
round 7 and item 1). Tests: `tests/test_v0519_runner.py`, 134 synthetic tests (JUnit: 134 passed,
0 failed, 0 errors, 0 skipped). ruff check and format clean.

## Questions

- **Q1 (EVID-V0519 item 2; the maintainer's question).** Does the DRN, as the evidence above shows
  it, satisfy pool rule §2 as written ("dated MAST or TESS evidence … must date the product
  release itself")? Answer `Q1: YES` or `Q1: NO`, with the reason, judged on the Sector 107 note
  and on the Sector 108 state.
- **Q1h (informational only; it does not change the answer to Q1).** Would the holdings page's
  dated version history, as described above, date the product release itself under §2? Answer
  `Q1h: YES`, `Q1h: NO` or `Q1h: UNCLEAR`, with the reason.
- **Q2.** Are your two round-7 blocking findings resolved? For any not resolved, the remaining
  defect (file, line, failure path, harm, the smallest fix).
- **Q3.** Any new blocking defect in `0c3c446d`, in particular in `drn_link`, `pdf_text`,
  `drn_release`, `release_note`, `sector_eligibility`, `step_eligibility` and `step_results`?
- **Q4.** Does section 10 now carry the wording you asked for in round 7, and is it complete?

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1: YES` or `Q1: NO` with the reason; `Q1h:` with the reason; numbered blocking findings, each with
its harm, file and line, and the exact fix; non-blocking findings; short answers to Q2 to Q4.
