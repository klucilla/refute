# Codex review, v0.5.19 block DM, lock round 16 (budget round 21 of 30) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`ee72b18d6f8b5e6202366f6ffc894d9446896615`. Review `git diff f6cebce1 ee72b18d`, four commits:

- `4cbe247e`: ROADMAP links the two amendments (adopted and approved) next to the charter.
- `cd3ad84f`: ruff format only, in two stored answers of yours (`codex-lock/answer-r11.md`,
  `answer-r13.md`; CI's format check failed on a Python block in each); the README records the
  new sizes and SHA-256 and the commits holding the answers as received.
- `e062ced6`: runner revision 12 (schema `refute-v0519-runner-10`), its tests, the maintainer's
  decision stored as `lock/sources/adopt2-v0519.json`, and the draft protocol (sections 1g, 4, 10).
- `ee72b18d`: two more tests (below) and the draft's adoption wording made historical.

The three amendment files are unchanged since `975ed56b`; `amendment_package.py check --head`
and `review_apply.py check --head` pass at `ee72b18d`. `docs/plans/v0.5.19-amendment-review/
MANIFEST.json` is unchanged on purpose: it is the hashed record of the reviewed package, so its
ROADMAP excerpt hash is the one from packaging time, not drift (regenerating it would only restamp
it because `4cbe247e` edited ROADMAP).

## The maintainer's decision (ADOPT2-V0519, #218 comment 7412189864, unedited)

Items 1 and 2 adopt pool rule amendment 1 and approve charter amendment 1 (Codex budget 30
rounds); item 3 says the runner bound by the lock's code hash governs. Item 4, verbatim:

> 4. Lock preparation continues: fix CI (ruff format) first; then Codex lock round 15's three runner findings, with the attempt record made authoritative outside the run's cache (each count or supporting attempt is committed and pushed to origin before it is sent, its outcome after; reserve, then read the clock, then send; an attempt with no recorded outcome is explicit and counts as used); the non-blocking chain_of fix. Codex: at most three rounds (budget rounds 21 to 23 of 30). If round 23 is not APPROVABLE, the agent stops and I decide whether to end the phase with the measurement 'not run'.

## What was done with your round-15 answer

- **Finding 1 (authoritative record).** Each count query and each supporting capture has an
  attempt record at `docs/validation/v0.5.19/run/attempts/<key>.jsonl` (`attempt_rel`), the
  existing chained `Journal` with its binding header. `AttemptLedger.append` writes the record and
  then `run.publish([rel], ...)` (commit and push to origin) before returning; a failed push
  raises. `step_count` and `step_eligibility` call `run.fetch()` (git fetch origin main) first.
  `open_ledger`: never pushed (`run.pushed(rel) is None`): refused if ever committed, or if the
  local file holds anything but its header; pushed: refused unless `run.last(rel) == pushed` and
  the working file equals `run.blob(pushed, rel)` (a missing file is restored from the blob). Any
  refusal is a `StepRefused` "stop for the maintainer"; no request is sent.
- **Finding 2 (reserve, clock, send).** `caom_query(..., reserve=, late=)`: `reserve()` (the start
  pushed), then the one clock reading, then the cutoff check; past it, `late(t)` pushes an outcome
  `{"state": "not sent"}` and nothing is sent. `capture`: start pushed, then `t0 = now()`; outside
  `[moment, end)` an outcome `not sent` is pushed and the loop ends; the transfer deadline is
  `min(TRANSFER_S, end - t0)`, after the reservation.
- **Finding 3 (unfinished).** `resume_attempts` closes an open start with an outcome
  `{"state": "unfinished"}` (pushed) and returns the sent attempts and the state; nothing follows a
  state outcome (`ledger_attempts` refuses). `count_query` then returns the query with
  `attempt_state: "unfinished"`, no times and no count; `capture` returns no data. `step_count`
  skips the unsent companion of an unfinished query (no pushed record) and leaves out, in later
  rounds, every sector with an unfinished query (`unfinished_sectors`); `sector_eligibility`
  returns unresolved for such a sector. With every sector public or stopped, the step refuses.
- **Non-blocking.** `chain_of` refuses a line that is not a JSON object.
- **Tests** (`tests/test_v0519_runner.py`, 184 passed, JUnit): the pushed record decides (a
  rolled-back, diverging or emptied local file, a stale checkout, a committed-but-unpushed record:
  each refuses with no request; a deleted file is restored and its answer reused); a failed push of
  a start sends nothing, a failed push of an outcome stops the restart; a reservation whose own
  push reaches the cutoff or the window's end is `not sent` for counts and captures, and stays so;
  the capture's deadline is the time left after the reservation; an unfinished count leaves its
  sector unresolved and unpolled; an unfinished round goes through `step_eligibility` (the other
  sector eligible); a call before the window refuses before any record is opened; `chain_of` on
  `b"1\n"`.

## Design edges, for an explicit ruling

- **E1.** A start whose round is never resumed (the run ends, or the release cutoff passes) stays
  an open start in the pushed record; that round is not written and not used. Is that explicit
  enough, or must something close it?
- **E2.** The writer's lock file stays in the run's cache (`<cache>/attempts/<key>.lock`). It only
  excludes a second writer; it is no authority (a lock left by a crash is a stop).
- **E3.** A failed push of an outcome is a permanent stop for the maintainer (the local record is
  ahead of its pushed blob); the runner never repairs it.
- **E4.** `not sent` is terminal: a reservation made before or after its window ends that query or
  capture for good (the eligibility step refuses before the window, ahead of any record).
- **E5.** Every attempt record push is a push to `main` and starts a CI run (about two pushes per
  attempt). The count step's own commit stays the round's push witness.

## Questions

- **Q1.** Are your round-15 findings 1 to 3 and the `chain_of` fix applied correctly and
  completely, as ADOPT2-V0519 item 4 asks, with no new defect in `runner19.py`, the draft or the
  tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Rule on E1 to E5: `ACCEPTABLE` or `NOT_ACCEPTABLE` each, with the exact change if not.
- **Q3.** Is there anything else, in the runner, the draft or the adopted texts, that still blocks
  the lock (charter §6.4)? List it all now: only two more rounds remain after this one.

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
TEXTS: SOUND | DEFECT
RUNNER: READY | NOT_READY
```

`TEXTS` is about the three adopted amendment files and the draft protocol; `RUNNER` is about
`runner19.py` as the lock's code. Then `Q1:` to `Q3:` with reasons; an exhaustive list of numbered
blocking findings with harm, file and lines and the exact old and new text; then non-blocking
findings with exact text. Put no Python code block in the answer (the stored answer must pass
`ruff format --check`); quote code inline.
