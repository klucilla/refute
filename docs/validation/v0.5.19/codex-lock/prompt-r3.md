# Codex review, v0.5.19 lock draft and runner, round 3 of at most 3 (#218, #224)

Same rules as rounds 1 and 2: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is now a clean checkout at commit `4e69333898e984b3800c8c0e71868eb13ff71454` (child of the
round-2 commit `eae10fa4`). Review `git diff eae10fa4 4e69333898e984b3800c8c0e71868eb13ff71454` and the files it touches; the frozen
`harness19.py`, its tests and `src/` are unchanged. This is the last round the charter's budget
allows for the lock draft (budget round 8 of 20). Nothing found here is fixed before the lock
approval stop: every finding goes to the maintainer with the draft.

## What changed, per round-2 blocking finding

1. **Lookup and product absence.** `validate_lookup` now checks every entry (its TIC is assigned to
   that sector and its file name carries that TIC and sector), else `WalkStop` before any read.
   *Not changed:* a 404 on every attempt while the control is obtainable, and a non-FITS body,
   still consume a position as "unreadable product", because the pool rule §5 says a missing or
   unreadable product consumes its position; making them a stop changes which failures consume,
   a rule change left to the maintainer (protocol section 10, item 3).
2. **Eligibility records.** `sector_eligibility` checks each of the four CAOM count records and
   the bulk script's HEAD as received (`received`: URL equal to the request's, completion time in
   [cutoff, cutoff + 24 h], a 64-hex response SHA-256); `caom_count` and `http_head` record the
   completion time. `drn_sectors` returns `None` unless the capture holds `</html>` and lists
   every Sector 1 to `DRN_COMPLETE_THROUGH` = 107 (the 2026-12-03 capture). The versioned probe
   `lock/tools/caom_release_check2.py` (record `caom-release-check-2-2026-12-03.json`) uses the
   current request: Sector 107 through-lock 13000, population 13000; Sector 108 in-window 10802,
   population 10802; both 13000 / 10802 without `dataRights`. *Not settled:* whether
   `t_obs_release` dates first public availability (MAST documents only "Dataset release date")
   and whether the `dataRights` filter discriminates; both are in section 10, item 2, as items for
   the maintainer's recorded acceptance or further evidence.
3. **Reservations, timeouts, accounting.** Each read writes a `begin` record with its reservation
   before any transfer; its outcome (`position` or `stop`) carries actual use; `journal_usage`
   charges actual use per outcome and the reservation of any `begin` or `start` without an outcome.
   `_guard` gives each transfer a socket timeout `min(TRANSFER_TIMEOUT_S = 300 s, time left before
   the cutoff or batch end after the wait)` and pauses (nothing consumed) when less than 30 s is
   left. One clock reading (`t_end`) both tests the cutoff and dates the position. Stop records
   carry CPU. `Run.usage` counts the walk journal once plus the panel's recorded CPU. A cap raise
   is only a committed `run/cap-raise.json` citing the maintainer's issue comment
   (`AUTHORIZATION`), each cap at least the locked value (`Run.caps`), passed to the walk and the
   measurement.
4. **Crash recovery and terminal validation.** `run_measurement` validates the journal first; a
   refused record without its closure gets the closure appended and returns "closed"; start records
   carry their reservation; any other exception writes a `failed` record and re-raises.
   `verified_records`: exactly one closure, last; nothing but the closure after a refusal.
   `measurement_state` treats a refusal as terminal; `final_decision` requires the last record to
   be `closed`. `check_walk_journal`: header first, `begin → position | stop`, `finished` at most
   once and last; run at `WalkReader` init and in `step_panel`. *Not changed:* another checkout or
   a restored cache could start afresh or roll back a prefix; a witness (a push of the journal's
   last SHA-256 per batch or per star) is a procedure the charter does not register (section 10,
   item 4).
5. **Results and launch.** `Run.lock()` checks at launch that `runner19.py`, `harness19.py` and the
   `src/` code hash equal the pins the lock record writes (`step_lock_record` writes `pins`);
   every later step uses it. `Run.not_final()`: nothing runs once `results` exists.
   `step_results` writes only from a terminal state: unresolved frame or no eligible sector; or a
   closed measurement of the committed panel; a walk without its panel, or a resolved frame without
   a finished walk, is refused. It binds the claim (commit, SHA-256) and both journals' last
   SHA-256. `_measured_panel` parses `claim.yaml` as a YAML mapping with `measurement_id`,
   `lock_commit`, `panel_sha256` and an `authorization` matching the issue comment URL, committed
   in a descendant of the panel's commit and not the same commit.
6. **Exposure gaps.** `exposed_tics.py` (schema 3): traversal errors, a missing root, a root with
   no file, and `.fits` names without a TIC are unbounded gaps; every gap has a `disposition` key
   (`None` in the draft). `step_frame` calls `exposure_gap_exclusions`: the inventory must list its
   gaps and each needs a disposition `{kind: ruled out | bounded, record, exclude_tics}`, else the
   frame is unresolved; a bounded gap's TICs are excluded. Over-inclusion under pool keys is
   accepted as conservative.

Non-blocking from round 2: the old `caom_release_check.py` is kept as historical evidence (it
predates `dataRights`); L7 `metrics.v` of a star refused mid-way is not kept (section 10, item 6).

Tests: `tests/test_v0519_runner.py`, 58 synthetic tests, all pass locally (JUnit: 58 passed, 0
failed, 0 errors, 0 skipped).

## Questions

- **R1.** For each of the six round-2 blocking findings: resolved, or not? For any not resolved,
  label what remains as exactly one of: **code defect** (file, line, the failure path and the exact
  fix), **maintainer decision** (a rule or procedure choice the code cannot make), or **missing
  external evidence** (what evidence, from where).
- **R2.** Any new blocking code defect introduced by revision 3?
- **R3.** Is protocol section 10 complete as the list of what the maintainer must decide or obtain
  before the lock? Name anything missing.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as a basis for the lock approval, with the items of section 10 left to the maintainer).
Then numbered blocking findings, each labelled code defect / maintainer decision / missing external
evidence (file and line, problem, exact fix or decision needed), non-blocking findings, and short
answers to R1 to R3.
