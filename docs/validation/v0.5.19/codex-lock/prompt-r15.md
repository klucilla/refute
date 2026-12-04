# Codex review, v0.5.19 block DL, lock round 15 (budget round 20 of 20, the last) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`81724ec6935afd02fe673dd006c06c176cef844a`. Review `git diff a128e5ad 81724ec6`: it applies your
round-14 findings. The three amendment files are unchanged since `975ed56b`;
`review_apply.py check --head` and `amendment_package.py check --head` still pass.

Correction to my round-14 prompt: it said `Run` has no `pushed`. That was wrong (you corrected
it in finding 3). The prompt is stored unchanged as sent, with this note in the README.

What was done with your round-14 answer:

- Blocking 1 and 4: an attempt ledger per request (`open_ledger`: the existing `Journal`, an
  exclusive `O_EXCL` lock file and a SHA-256 chain, under `<run cache>/attempts/<key>.jsonl`; its
  header binds the lock commit, the step, the sector and the exact request: for counts the rights
  filter, URL and request body; for the supporting capture the TAP URL and the window's moment).
  `ledger_attempts` reads start/outcome pairs numbered 1, 2, ...; anything else refuses. Both
  `count_query` and `capture` record the start before the request (for counts through
  `caom_query`'s `on_start`, after the cutoff check) and the whole outcome before any wait or
  return. A restart reuses a verified answer, resumes after recorded failures with the remaining
  limit and waits from the last completion (the capture keeps its original window), and sends
  nothing after a start with no outcome: the capture's sector is unresolved; the count query is
  recorded unfinished (no count) in its round, which keeps its number. A mismatched header, a torn
  or unchained line, or a lock file left by a crash is a `StepRefused` (stop for the maintainer),
  never overwritten. Your wording is in the draft's section 4 for the supporting request.
- Blocking 2: `release_of_record` checks 1 to `CAPTURE_ATTEMPTS` attempts, the accepted one last
  (HTTP 200, no `why`, its SHA-256 and completion the capture's), every earlier one failed, every
  start and completion inside `[cutoff, cutoff + 24 h]` with the start before the window's end, and
  each start at least `CAPTURE_WAIT_S` after the completion before it.
- Blocking 3: `recorded(run, step)` is `exists or committed(rel) or pushed(rel) is not None`, used
  by both step guards; `count_steps` refuses when the next count is committed or pushed.
- Non-blocking: the `rnd` fixture uses sequential times (PUBLIC from `start` to the middle, the
  unfiltered query from the middle to `t`); the expiry reason is your text.
- Tests: `tests/test_v0519_runner.py` 178 passed (JUnit), with new cases for the ledgers across a
  crash in the wait and in the request (counts and captures), reuse of verified answers, a
  restarted count round (a verified positive kept when a repeat would answer zero), pushed-only
  guards, the window and wait checks, and a mismatched or locked ledger.

Known limits, declared in the draft: the ledgers live in the run's local cache until the step is
committed, so a lost cache cannot be detected before then; a round not committed before the
eligibility step, or interrupted and resumed after the release cutoff (the count step refuses at
or after the cutoff), is not used; an interrupted query costs that query in its round.

## Questions

- **Q1.** Are your round-14 findings 1 to 4 applied correctly and completely, with no new defect in
  `runner19.py`, the draft or the tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Are the declared limits acceptable under N6 and the pool rule as amended?
  `Q2: ACCEPTABLE` or `Q2: NOT_ACCEPTABLE`, with the exact change if not.
- **Q3.** Anything else that would make the adoption of pool rule amendment 1 or the approval of
  charter amendment 1, with this runner, unsound.

This is the last round the budget allows (APPLY-V0519 item 6). Your findings in this round will
**not** be applied in this block: they go to the maintainer at the stop as open findings, recorded
in the draft's section 10 and in #59. So separate clearly what bears on the texts to be adopted
from what bears only on the runner (which needs a later lock round before any lock).

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
TEXTS: SOUND | DEFECT
RUNNER: READY | NOT_READY
```

`TEXTS` is about the three amendment files as they would be adopted and approved; `RUNNER` is
about `runner19.py` and the draft as the lock's code. Then `Q1:` to `Q3:` with reasons; an
exhaustive list of numbered blocking findings with harm, file and lines and the exact old and new
text; then non-blocking findings with exact text.
