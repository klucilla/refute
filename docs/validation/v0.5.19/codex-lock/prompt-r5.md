# Codex review, v0.5.19 lock draft and runner, lock round 5 (budget round 10 of 20) (#218, #224)

Same rules as rounds 1 to 4: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`d7f3e2a3ccb1843c842a6fdfeb35409cffbd5afd`. Review `git diff 2a142b97 d7f3e2a3` (the round-4
record) and the files it touches; the frozen `harness19.py`, its pinned files and `src/` are
unchanged. The maintainer answered your round-4 answer with the comment ELIG-V0519 (#218, comment
7390566088), stored verbatim in `docs/validation/v0.5.19/lock/sources/elig-v0519.json` and quoted in
protocol section 1b. Its items 1 to 4 are binding decisions, as are LOCKPREP-V0519 items 1, 3, 4
and 6 (section 1a; ELIG item 1 replaces LOCKPREP item 2's DRN-or-bulk-script upper bound): check
their implementation; do not reopen them. In particular ELIG item 3 decides the CPU control (a
check before each star with the largest per-star cost measured so far; no launcher-level control),
answering the CPU half of your round-4 finding 3. Block DH may use rounds 10, 11 and 12 at most.

**Blocking criterion (LOCKPREP item 5, kept by ELIG item 4).** A finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. Tag each blocking finding with the one harm it causes. Every other finding is
non-blocking (it goes to the backlog, #59). The maintainer asked for simplification: prefer
removing code to adding guards.

## What changed

- **ELIG item 1 (eligibility witnessed by Refute).** `runner19.caom_query` records one anonymous
  count-only POST to `https://mast.stsci.edu/api/v0/invoke` (`caom_request`, PUBLIC or no rights
  filter) whole: request, URL, UTC times before the request and after the body, status, response
  text and SHA-256, the count; it never raises. `count_of_query` accepts a count only if HTTP 200,
  the locked request and URL, and the count re-derived from the stored text. `observation` pairs
  the two counts of one round for one sector. `step_count` writes the post-lock rounds as steps
  `run/count-NNN.json` (count-001 bound to the lock record, each later one to the previous count),
  each committed and pushed through `git_publish`, only for priority sectors without a public
  observation yet, refused at or after the release cutoff and after the eligibility. The
  `lock-record` driver runs the first count at once. `sector_eligibility` (rounds in committed
  order, each with its push run's `created_at` read in `step_eligibility`): eligible only if the
  first public observation (PUBLIC count above zero) was completed and its step pushed at or before
  the release cutoff and a zero observation (both counts zero) requested after the lock timestamp
  precedes it; a zero requested at or before the lock, a first public with no post-lock zero, no
  public by the cutoff, or anything missing: unresolved. `PUBLICLY_AVAILABLE` declares the
  definition in the lock. The bulk script is no longer eligibility evidence: `step_frame` captures
  it for the product lookup only.
- **ELIG item 2.** S110 and S111, cutoffs 2027-02-07 / 2027-02-14 / 2027-02-21 (unchanged values).
- **ELIG item 3.** `star_cpu_check` before each panel star is sized (`freeze_panel`, raises
  `CapReached`, the panel step refuses) and each star is scored (`score_panel`, closes `cap
  reached`); the aggregate measurement CPU preflight is removed.
- **Round-4 findings applied (ELIG item 4).** 2: `product_failure` catches only `OSError` and
  `fits.VerifyError`. 3 (deadline half): `get` refuses a body completed after the total deadline.
  4: `step_results` decides a start from `run.committed(measure-start)`; a lost local start record
  or journal is `interrupted` (`start_problem`), prev `panel` if the start record cannot be loaded.
  5: `step_measure` compares the panel's ordered stars with `panel_identity` of the replayed walk.
  6: `step_measure` refuses at or after the phase deadline. 7: gap TICs come from the
  authenticated gap record (schema `refute-v0519-gap-disposition-1`, `gap`, `kind`, `tics`); the
  inventory's `required` must equal `exposed_tics.required_check` recomputed on the lock parent's
  files (`Run.blob`) against the inventory's union.
- **Protocol** revision 5: sections 1b, 4 (parameters, post-lock counts, eligibility), 5, 6, 8, 10.

Tests: `tests/test_v0519_runner.py`, 88 synthetic tests (JUnit: 88 passed, 0 failed, 0 errors,
0 skipped). ruff check and format clean.

## Questions

- **Q1 (asked again by the maintainer).** Does the evidence of ELIG item 1, as implemented,
  satisfy pool rule §2 as written (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41)? Answer
  `Q1: YES` or `Q1: NO`, and if NO, the exact remaining gap and what would close it.
- **Q2.** For each of your seven round-4 blocking findings: resolved by ELIG-V0519 and this
  revision, or not? For any not resolved, the remaining blocking defect (file, line, failure path,
  harm, the smallest fix, preferably a removal).
- **Q3.** Any new blocking defect introduced by this revision (in particular in the count steps,
  their chain, `sector_eligibility`, `step_eligibility` and the frame's exclusions)?
- **Q4.** Is protocol section 10 complete as the list of what the maintainer must decide or obtain
  at the lock? Name anything missing.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1: YES` or `Q1: NO` with the reason; numbered blocking findings, each with its harm, file and
line, and the exact fix; non-blocking findings; short answers to Q2 to Q4.
