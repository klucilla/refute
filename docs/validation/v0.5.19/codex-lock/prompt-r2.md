# Codex review, v0.5.19 lock draft and runner, round 2 of at most 3 (#218, #224)

Same rules as round 1: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is now a clean checkout at commit
`eae10fa4bb0b31bf044ac1817f30176534fc2261` (child of the round-1 commit `d96e3d6c`). Review
`git diff d96e3d6c eae10fa4` and the files it touches; the frozen `harness19.py`, its tests and
`src/` are unchanged.

## What changed, per round-1 blocking finding

1. **L4 typed outcomes** (`runner19.py`, `WalkReader._fetch`, `_read_new`, `read_class`,
   `validate_lookup`, `fits_identity`). `_fetch` returns `None` only when every locked attempt
   ended with HTTP 404; any other failure (timeout, 5xx, short read, no status) is a `WalkStop`
   ("ambiguous transfer failure"), nothing consumed. After a 404 on every attempt the fixed control
   product is fetched; if it is not obtainable as recorded (SHA-256), `WalkStop` ("outage").
   The per-sector bulk lookup is validated before the walk (`validate_lookup`: every eligible
   sector parsed, missing share ≤ `LOOKUP_MISSING_MAX` = 0.10, every file name's TIC and sector
   match the assignment), so a missing lookup cannot turn into a series of "missing" positions. A
   received product is identified by `fits_identity` (FITS header TICID and SECTOR) before
   classification: a name mismatch is a `WalkStop`; only a positively identified format failure
   (the identity reader names it) is "unreadable"; any unexpected exception in reading or
   classifying is a `WalkStop` ("runner defect"), journaled as a stop record, not a position.
   The streak stop now counts consecutive consumed failures of either kind.
2. **Eligibility evidence** (`caom_request`, `caom_count`, `eligibility_queries`,
   `sector_eligibility`; protocol section 4). Each CAOM count is a bound record (request, URL,
   UTC retrieval time, response SHA-256, count) and must equal the exact request for its sector
   and window. Four queries: through the lock, in the window, after the cutoff, and the
   population with no window; `in_window + after_cutoff` must equal the population (an undated or
   earlier row makes it unresolved). The filter now includes `dataRights` public; MAST's field page
   is recorded (`lock/sources/caom-fields-2026-12-03.json`: `t_obs_release` "Dataset release
   date", `dataRights` values) and the filter's case-insensitivity is recorded
   (`caom-rights-case-2026-12-03.json`). The lock record must bind the lock commit's exact-SHA
   push run and precede the cutoff; an empty release-note parse is `unresolved`, never "absent".
3. **Deadlines and caps** (`WalkReader._guard`, `read_class`, `run_measurement`). Before every
   transfer and every retry wait: the walk cutoff (including the wait), the batch time, and caps
   with a reservation of `2 × FETCH_ATTEMPTS` product bounds, one disk bound and
   `WALK_CPU_RESERVE_S`. After the read the cutoff is checked again before the position is
   committed. Attempts, bytes, CPU and any product exposure are journaled on stop records too.
   On resume every journaled position must be dated before the cutoff. The measurement reserves
   `max(MEASURE_CPU_RESERVE_S, the largest star so far)` before each star.
4. **Journal** (`Journal`, `read_chain`). Every record carries the SHA-256 of the previous
   record (a chain from the header); an exclusive `.lock` file (O_EXCL) is held from validation
   through writes; the header must match exactly; fsync per record. The walk takes only the
   header-bound order (`run_walk(reader)`); replay checks position, TIC and the chain. The
   measurement journal's header binds the panel's SHA-256; `verified_records` checks panel
   membership, `start → rows | refused`, at most one start per TIC, and the 40 distinct planned
   (slot, arm) rows before anything reaches `decide`.
5. **Scope and closure** (`run_measurement`, `close_measurement`, `measurement_state`,
   `final_decision`). The scope is locked to the whole panel (no `deciding` option). An explicit
   terminal `closed` record; a harness refusal is recorded with its TIC and reason and then
   closes. States: `not run`, `open` (no decision), `complete`, `interrupted`. Every admitted TIC
   goes to `decide`, with empty rows where there is no verified result. The panel must equal the
   finished walk's admissions and bind the walk journal's last hash.
6. **Exposed TICs** (`lock/tools/exposed_tics.py`, schema 2; protocol section 5). Required
   records are named and must be read with their declared fields (`part-b-exposure.json`
   `exposed_tics`, `pools-r3.json` `order.DEV-H` and `order.DEV-T`, Manifest R `stars`), else the
   run exits 2. Parse failures and unread areas are unbounded gaps; the Drive archive and `.cache`
   were read by paths only in this draft, so they are listed as unbounded gaps with their counts.
   The draft states that every unbounded gap is resolved before the lock (a content scan, ID-only
   manifests, or the maintainer's recorded decision), otherwise affected TICs are excluded.
7. **Drivers and L7** (`Run`, `step_*`, `main`; protocol section 6). Each step reads only
   committed, pushed, chained earlier steps (`git_evidence`), writes its record once, and binds
   the claim, the locked files, the eligibility, frame, order and panel; the measurement's scorer
   is `screen_d5.f1_c5` unless a test injects a fake (`step_measure`). The runner keeps
   `metrics.v` from the same F1 call per TIC, slot and arm; `v_ratios` joins it to the frozen
   `sigma_ref` after the gates (no rescoring).

Non-blocking: the lag wording ("calendar-day bulk-script lag in the selected 25 sectors"), the
holdings-page note, "gives Sector 111 the same 47-day window", and L6 now states the assessed
denominator, a 95 % Wilson interval, and a star-cluster ratio-estimator interval.

Tests: `tests/test_v0519_runner.py`, 51 synthetic tests, all pass locally (JUnit: 51 passed, 0
failed, 0 errors, 0 skipped).

## Questions

- **R1.** Is each of the seven round-1 blocking findings resolved? For any that is not, give the
  file and line, the remaining failure path and the exact fix.
- **R2.** Any new blocking defect introduced by the revision (in particular in the journal chain
  and lock file, `verified_records`, the driver chain, or the 404-only "missing" rule)?
- **R3.** Section 10 of the draft lists the items left to the maintainer before the lock (the
  cutoff choice, the extension date, the unbounded exposed-TIC gaps). Is anything else needed
  before the lock that is not listed?

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as a basis for the lock, with the open items of section 10 left to the maintainer). Then
numbered blocking findings (file and line, problem, exact fix), non-blocking findings, and short
answers to R1 to R3.
