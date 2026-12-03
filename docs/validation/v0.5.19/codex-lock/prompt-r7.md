# Codex review, v0.5.19 lock draft and runner, lock round 7 (budget round 12 of 20) (#218, #224)

Same rules as rounds 1 to 6: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`0fd6e5d3847235e60d83398dc049da3c2ac38d7b`. Review `git diff b1c9058d 0fd6e5d3` (your round 6 was
on `b1c9058d`; two commits: `c4a36d5a` applies your round-6 findings, `0fd6e5d3` closes two paths of
the same class found before this round) and the files it touches; the frozen `harness19.py`, its
pinned files and `src/` are unchanged. ELIG-V0519 items 1 to 4 and LOCKPREP-V0519 items 1, 3, 4
and 6 remain binding decisions: check their implementation; do not reopen them. **This is the last
round block DH allows (rounds 10 to 12).** Nothing after it can be reviewed, so no fix will follow
it in this block.

**Blocking criterion (LOCKPREP item 5, kept by ELIG item 4).** A finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. Tag each blocking finding with the one harm it causes. Every other finding is
non-blocking (backlog, #59).

## What changed, per round-6 finding

1. **Untimed verified counts.** `checked_counts` keeps every count that `count_of_query` verifies,
   as `(count, requested, completed)`, with the times `None` when they do not parse or the request
   is after the completion. Such a count is still seen: a PUBLIC count above zero decides its
   round (and is then unresolved, since `observation` needs both counts with usable times), and an
   unfiltered count above zero is a prior positive that makes any later zero unresolved.
   `step_count` also stops counting a sector once any verified PUBLIC count above zero is seen.
2. **Parser and partial reads.** `caom_count_of` returns a count only for a `COMPLETE` response
   whose `data` is a list of exactly one dict with exactly one non-negative integer value, else
   None; it never raises. `caom_query` keeps `IncompleteRead.partial` bytes (with their SHA-256,
   as text or base64), on the transfer path and on the HTTP-error body path, and parses a count only
   when the transfer succeeded (`why` is None). A round is written with failed queries included.
3. **Unscored closure.** When the start's push witness is unavailable after the retries, or at or
   after the phase deadline, `step_measure` appends one `closed` record to the header-only journal,
   reason `start witness unavailable` or `start witness late` (both now in `CLOSE_REASONS`), and
   commits and pushes the journal; no scorer call. `step_results` records `closure` (the
   journal's closure reason). If that push fails, the journal is committed but not pushed:
   `git_evidence` raises `NotPushed` (a `StepRefused` subclass) and `step_results` refuses ("stop
   for the maintainer") rather than recording an interruption, so results are never pushed
   together with an unreviewed journal commit. A lost or differing journal stays `interrupted`.
4. **No second sizing.** `step_panel` refuses, before any sizing, a panel step that exists
   locally, was committed or is in `origin/main`. After a sizing stop, `step_results` records
   `panel_stop` (the panel step's commit, SHA-256 and CPU).

Protocol revision 7: sections 4 (count queries), the eligibility paragraph, the panel, the
measurement, its state, the decision, and section 10 item 1 (now stating your Q1 (b) position).

Tests: `tests/test_v0519_runner.py`, 114 synthetic tests (JUnit: 114 passed, 0 failed, 0 errors,
0 skipped). ruff check and format clean. The draft regenerates byte-identical at this commit.

## Questions

- **Q1 (asked again by the maintainer).** Does the evidence of ELIG item 1, as implemented now,
  satisfy pool rule §2 as written (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41)? Answer
  `Q1: YES` or `Q1: NO`, and say separately (a) whether any implementation gap remains, and (b)
  whether the monotonic-visibility evidence remains a gap.
- **Q1b.** If no implementation blocker remains and the only open point is (b), which section 10
  item 1 leaves to the maintainer to decide or obtain before the lock: is the verdict on the lock
  draft and runner as the basis for the lock approval `APPROVABLE` or `NOT_APPROVABLE`? Answer
  this as the verdict line requires; it is a question, not a suggested answer.
- **Q2.** For each of your four round-6 blocking findings: resolved, or not? For any not resolved,
  the remaining defect (file, line, failure path, harm, the smallest fix).
- **Q3.** Any new blocking defect introduced by `c4a36d5a` or `0fd6e5d3`?
- **Q4.** Is protocol section 10 complete as the list of what the maintainer must decide or obtain
  at the lock, and does its item 1 state your position accurately? Name anything missing or
  misstated.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1: YES` or `Q1: NO` with the reason and the (a)/(b) split; the answer to Q1b; numbered blocking
findings, each with its harm, file and line, and the exact fix; non-blocking findings; short answers
to Q2 to Q4.
