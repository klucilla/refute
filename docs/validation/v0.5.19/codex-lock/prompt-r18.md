# Codex review, v0.5.19 block DM, lock round 18 (budget round 23 of 30, the last ADOPT2 allows) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`a40bec6a39afcab04fad2af42ebfca1ba52ad183`. Review `git diff 6cd8f1d8 a40bec6a` (two commits:
`ff2b93f9` applies your round-17 answer and stores it; `a40bec6a` adds a one-shot
`Journal.close`, a real-git test and the declared operating conditions). The three amendment files
are unchanged since `975ed56b`; `amendment_package.py check --head` and `review_apply.py check
--head` pass at `a40bec6a`.

What was done with your round-17 answer:

- **Finding 1.** `Journal(..., held=True)` no longer releases on a construction failure; its
  caller (`open_ledger`) releases once. `Journal.close` is now one-shot (`closed` flag), so a
  second call never removes a later writer's lock.
- **Finding 2.** `git_publish` takes one checkout-wide lock (`PUBLISH_LOCK`,
  `.cache/v0519/run/publish.lock`, git-ignored) before the fetch and releases it in `finally`
  after the last check; a held lock refuses. With nothing staged, `HEAD` must still be the fetched
  tip, each path's `hash-object` must equal its blob at that tip, and the commit returned is
  `git log -1 <tip> -- paths`.
- **Finding 3.** Before the commit, the staged set must be a subset of the requested paths.
- **Finding 4.** `Run.write` refuses a step present locally, ever committed or pushed, and creates
  the file with `open("xb")`; a `FileExistsError` is a stop and the existing bytes stay.
- **Non-blocking.** `take_lock` closes its descriptor in `finally`.
- **Tests** (`tests/test_v0519_runner.py`, 191 passed, JUnit): a contender taking the lock at the
  one release keeps it; a held publication lock; a path staged by someone else after the
  clean-index check (no commit, no push); a reservation committed by someone else between staging
  and the check (`HEAD moved`, origin unchanged); two writers of one step; and the real `Run`
  wiring (fetch, synced, pushed, last, blob, committed, `git_publish`) on real git with a local
  bare repository as origin: the record on origin after its append, restored when deleted, a
  truncated copy stopping, a local-only commit stopping the steps, a second `close` releasing
  nothing.
- **Draft section 4** now declares the operating conditions: one runner process in one checkout
  of `main`, equal to `origin/main` with a clean index at each publication; any other push to
  `main` during a step stops the run; locks are never waited on or recovered; records are LF
  ASCII and `.gitattributes` (`* text=auto eol=lf`, checked with `git check-attr`) keeps each
  working file equal to its blob.

## Design edges, for an explicit ruling

- **E6.** A foreign push to `main` during a step makes the publication refuse (before the fetch:
  `HEAD` is not the tip; between the fetch and the push: the push is not a fast-forward): the run
  stops for the maintainer; no request was sent after an unpushed reservation.
- **E7.** A writer's or publication lock left by a crash is a stop, never waited on or recovered.
- **E8.** `fetched` (fetch plus `HEAD` equal to `origin/main`) is checked at the entry of
  `step_count` and `step_eligibility` only; every publication repeats the check under the lock.
- **E9.** `release_lock` unlinks the lock path with no owner check; only its holder calls it.

## Questions

- **Q1.** Are your round-17 findings 1 to 4 and the non-blocking change applied correctly and
  completely, with no new defect in `runner19.py`, the draft or the tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Rule on E6 to E9: `ACCEPTABLE` or `NOT_ACCEPTABLE` each, with the exact change if not.
- **Q3.** Is there anything else, in the runner, the draft or the adopted texts, that still blocks
  the lock (charter §6.4)?

This is the last round ADOPT2-V0519 item 4 allows. Your findings in this round will **not** be
applied in this block: if the verdict is not APPROVABLE, they go to the maintainer, who decides
whether to end the phase with the measurement 'not run'. So, for each finding, state its harm
class: (a) it can send a request without a pushed reservation, (b) it can lose or rewrite a
pushed record, (c) it can admit a sector or a star that should not be admitted, or (d) it only
stops the run (fails closed). And say for each whether it **blocks the lock** or is hardening.

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
TEXTS: SOUND | DEFECT
RUNNER: READY | NOT_READY
```

Then `Q1:` to `Q3:` with reasons; an exhaustive list of numbered blocking findings with harm
class, file and lines and the exact old and new text; then non-blocking findings with exact text.
Put no Python code block in the answer (the stored answer must pass `ruff format --check`); quote
code inline.
