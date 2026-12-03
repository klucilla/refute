# Codex review, v0.5.19 lock draft and runner, lock round 6 (budget round 11 of 20) (#218, #224)

Same rules as rounds 1 to 5: read only, sandbox read-only, no network, no file changes, no Python
that fetches data. The working folder is a clean checkout at commit
`b1c9058d07a758691f4c48e40c2406066574439f`. Review `git diff d7f3e2a3 b1c9058d` (your round 5 was
on `d7f3e2a3`) and the files it touches; the frozen `harness19.py`, its pinned files and `src/` are
unchanged. ELIG-V0519 items 1 to 4 and LOCKPREP-V0519 items 1, 3, 4 and 6 remain binding decisions:
check their implementation; do not reopen them. Block DH may use rounds 10, 11 and 12 at most; this
is round 11.

**Blocking criterion (LOCKPREP item 5, kept by ELIG item 4).** A finding is blocking only if it
could change a recorded outcome, admit an exposed or ineligible star, allow a second attempt, or
lose a record. Tag each blocking finding with the one harm it causes. Every other finding is
non-blocking (backlog, #59). The maintainer asked for simplification: prefer removing code to
adding guards.

## What changed, per round-5 finding

1. **Verified positives are kept.** `checked_counts(queries, sector)` keeps each count that checks
   on its own (exactly one query per rights filter, `count_of_query` not None, request time not
   after completion), so a failed companion no longer erases it. In `sector_eligibility`, a round
   with a checked PUBLIC count above zero decides the sector: unresolved unless the round also has
   a checked unfiltered count at least as large (and the other conditions below). A checked
   unfiltered count above zero with PUBLIC zero or failed marks a positive; any later complete zero
   observation is then unresolved ("a zero count after the positive count of ..."). Only a complete
   zero observation (both counts checked and zero) can be the bracket's zero.
2. **Chronology and order.** `step_eligibility` requires each count step's `_commit` to differ from
   and descend from its predecessor's (the first from the lock record's), else it refuses. A zero
   qualifies only if requested more than `CLOCK_TOLERANCE_S` (60 s) after the lock timestamp and
   pushed with push + tolerance at or after its completion. The public observation qualifies only
   if pushed with push + tolerance at or after its completion, completed and pushed at or before the
   cutoff, and the zero's push + tolerance is at or before the public observation's request. A step
   with no push witness cannot be the zero, and a public observation without one is unresolved.
   `step_count` waits until the lock timestamp + tolerance before its first round.
3. **Response bytes.** `caom_query` stores `response_sha256` of any bytes received (an HTTPError's
   body included, read from the exception), `response_text` when they decode as UTF-8, else
   `response_base64`; the count is parsed after the digest is saved. Failed responses remain
   unusable.
4. **Pushed history.** `Run.pushed(rel)` (default `git log -1 --format=%H origin/main -- rel`,
   injectable in tests) decides the start in `step_results`. A start record committed or present
   locally but not pushed is a StepRefused for the maintainer; a pushed start lost locally keeps
   its commit (`start_commit`) and is `interrupted` without rescoring.
5. **Deadline and witness.** `step_measure` checks the phase deadline last in preflight, just
   before the journal header and the start record. After the start is written and published, it
   reads the start's push witness (up to `WITNESS_ATTEMPTS` = 10 reads, `WITNESS_WAIT_S` = 60 s
   apart). No witness, or a witness at or after the deadline: the step returns
   `{"state": "not scored", ...}`, the start stands and no scorer call happens.
6. **Extractor pin.** `PINNED` includes `exposed_tics.py`; the lock record pins it and `Run.lock()`
   verifies it with the others before `step_frame` loads it (`exposed_tool(run.root)`).
7. **Sizing stop.** On `CapReached` while sizing, `step_panel` writes the panel step
   `{"panel": None, "stop": <reason>, "cpu_s": <spent>}`; `step_measure` refuses a None panel and
   `step_results` reports the sizing stop upstream. No cap raise.

Non-blocking item (cutoff before each POST) is in #59. Protocol revision 6: sections 4 (count
queries, clock tolerance, post-lock counts, eligibility), 5, 6, 8 and 10. Section 10 item 1 now
lists your monotonic-visibility point as the maintainer's to obtain or decide.

Tests: `tests/test_v0519_runner.py`, 101 synthetic tests (JUnit: 101 passed, 0 failed, 0 errors,
0 skipped). ruff check and format clean.

## Questions

- **Q1 (asked again by the maintainer).** Does the evidence of ELIG item 1, as implemented now,
  satisfy pool rule §2 as written (`docs/plans/v0.5.17-pool-rule.md`, lines 33 to 41)? Answer
  `Q1: YES` or `Q1: NO`. If NO, say separately (a) whether any remaining gap is in the
  implementation, and (b) whether the only remaining gap is the monotonic-visibility evidence you
  named in round 5, which section 10 item 1 leaves to the maintainer.
- **Q2.** For each of your seven round-5 blocking findings: resolved, or not? For any not resolved,
  the remaining defect (file, line, failure path, harm, the smallest fix, preferably a removal).
- **Q3.** Any new blocking defect introduced by this revision (in particular in `checked_counts`,
  `sector_eligibility`, the commit-chain check, `Run.pushed`, the witness read in `step_measure`,
  and the sizing stop)?
- **Q4.** Is protocol section 10 complete as the list of what the maintainer must decide or obtain
  at the lock? Name anything missing.

## Answer format

Start with one line `VERDICT: APPROVABLE` or `VERDICT: NOT_APPROVABLE` (the lock draft and the
runner as the basis for the lock approval, the items of section 10 left to the maintainer). Then
`Q1: YES` or `Q1: NO` with the reason and the (a)/(b) split; numbered blocking findings, each with
its harm, file and line, and the exact fix; non-blocking findings; short answers to Q2 to Q4.
