# Codex review, v0.5.19 lock draft and runner, lock round 4 (budget round 9 of 20) (#218, #224)

Same rules as rounds 1 to 3: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`a63d06343942763dd2f3fa244cb840d912333d29`. Review `git diff cfbbc81b a63d0634` (the round-3
record) and the files it touches; the frozen `harness19.py`, its pinned files and `src/` are
unchanged. The maintainer answered your round-3 findings with the comment LOCKPREP-V0519 (#218,
comment 7388615839), stored verbatim in `docs/validation/v0.5.19/lock/sources/lockprep-v0519.json`
and quoted in protocol section 1a. Its items 1 to 4 and 6 are binding decisions: check their
implementation; do not reopen them. Block DG may use rounds 9, 10 and 11 at most.

**Blocking criterion (LOCKPREP item 5).** A finding is blocking only if it could change a recorded
outcome, admit an exposed or ineligible star, allow a second attempt, or lose a record. Tag each
blocking finding with the one harm it causes. Every other finding is non-blocking (it goes to the
backlog, #59). The maintainer asked for simplification: prefer removing code to adding guards.

## What changed

- **Item 1 (product-specific failure).** `runner19.get` keeps a body only for HTTP 200 with a
  declared Content-Length equal to the bytes received, under one total wall-clock deadline
  (`TRANSFER_S` 300 s, checked before the request and every chunk; `SOCKET_S` 30 s per socket
  operation). A position is consumed only for: no entry in the validated lookup; a complete 200
  starting with the FITS `SIMPLE  =` card whose kept bytes fail `product_failure`; an unusable
  curve or undefined A. Everything else is a `WalkStop` with nothing consumed; 3 stops at one
  position stop the walk for the maintainer (`STOPS_PER_TIC`).
- **Item 2 (eligibility).** `lock/tools/caom_zero_count.py` ran before the lock (record
  `lock/sources/caom-zero-count-2026-12-03.json`): SPOC 2-minute timeseries counts with
  `dataRights` PUBLIC and with no rights filter: S110 0/0, S111 0/0, S109 6032/6043 (the
  discriminating control for the rights filter). The script was reformatted by ruff after it ran,
  format only. `zero_count_ok` re-derives each count from the stored response text and its
  SHA-256 and checks the request against `caom_request`. `sector_eligibility` requires (a) the
  locked release-note index parsed whole and not listing the sector, (b) a checked zero in both
  counts completed before the lock timestamp, and (c) the bulk script `tesscurl_sector_<S>_lc.sh`
  captured complete (bytes kept, SHA-256) inside the release cutoff's 24 h window with a
  Last-Modified strictly after the lock, at or before the cutoff and not after its own capture.
  404 on all attempts: not eligible; missing, ambiguous or conflicting: unresolved.
  `t_obs_release` is no longer used.
- **Item 3 (single attempt).** Before the first scorer call the measurement journal header and
  `run/measure-start.json` are committed and pushed; scoring runs once in one attended batch; an
  incomplete batch, lost or different local state is `interrupted` (INCONCLUSIVE); no rescoring,
  no stale-lock recovery. The walk journal is committed and pushed after every batch
  (`Run.journal_state`); lost or rolled-back walk state is a `WalkStop`.
- **Item 4 (simplification) and round-3 defects 3, 4, 6, 7, 8.** Cap raises removed; reaching a cap
  stops. Closure only for `CLOSE_REASONS`; `step_close` removed. Launch (`LAUNCH-V0519 <panel
  SHA-256>`) and abandon (`ABANDON-V0519 <lock commit>`) decisions verified through the GitHub API
  (`verify_approval`: author klucilla, unedited, exact first line). The code hash is computed
  from the lock commit's tree (`lock_tree_code_hash`) and the working tree must equal it at
  launch. The finished walk is re-derived from the pushed journal (`replay_walk`) and the panel
  checked against it before scoring. Exposure gaps need a disposition `{kind: bounded | superset,
  record, record_sha256, exclude_tics}` checked by SHA-256 at the lock commit; the inventory's
  schema, lock-parent provenance and required records are checked; otherwise the frame is
  unresolved. Captures are dated after the body is read. `step_results` has a terminal path when
  the release cutoff's captures were not made in their window.
- **Non-blocking L7.** Protocol section 9 states that `metrics.v` covers completed stars only.
- **Cutoffs proposed (section 8).** Release 2027-02-07, walk 2027-02-14, phase deadline
  2027-02-21 (LOCKPREP item 6); alternative 2027-01-12 / 2027-01-19.

Tests: `tests/test_v0519_runner.py`, 80 synthetic tests (JUnit: 80 passed, 0 failed, 0 errors,
0 skipped). ruff check and format clean.

## Questions

- **Q1 (LOCKPREP item 2, asked by the maintainer).** Does the implemented eligibility rule
  satisfy pool rule §2 as written (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41)? Consider in
  particular: (i) whether "zero before the lock, listed after it" dates the first public release
  strictly after the lock; (ii) the interval between the zero-count query (2026-12-03) and the
  lock, including a bulk script rewritten by MAST after a release that fell inside that interval
  (protocol section 10, item 2); (iii) whether the bulk script's Last-Modified dates the release
  by the cutoff. Answer `Q1: YES` or `Q1: NO`, and if NO, what exact evidence or procedure would
  make it YES. A NO leaves the sector unresolved and the agent stops.
- **Q2.** For each of the eight round-3 blocking findings: resolved by LOCKPREP and this revision,
  or not? For any not resolved, the remaining blocking defect (file, line, failure path, harm, the
  smallest fix, preferably a removal).
- **Q3.** Any new blocking defect introduced by this revision?
- **Q4.** Is protocol section 10 complete as the list of what the maintainer must decide or obtain
  at the lock? Name anything missing.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1: YES` or `Q1: NO` with the reason; numbered blocking findings, each with its harm, file and
line, and the exact fix; non-blocking findings; short answers to Q2 to Q4.
