# Codex review, v0.5.19 block DM, lock round 17 (budget round 22 of 30) (#218, #224)

Same rules as before: read only, sandbox read-only, no network, no file changes, no Python that
fetches data. The working folder is a clean checkout at commit
`6cd8f1d8c0826de891b235c74093e24414a7165b`. Review `git diff ee72b18d 6cd8f1d8` (one commit): it
applies your round-16 answer. The three amendment files are unchanged since `975ed56b`;
`amendment_package.py check --head` and `review_apply.py check --head` pass at `6cd8f1d8`.

What was done with your round-16 answer:

- **Finding 1.** `take_lock` / `release_lock` are split out of `Journal`; `Journal(...,
  held=True)` uses a lock its caller already holds. `open_ledger` takes the writer's lock before
  `run.pushed`, the history check, the comparison and the restoration; a contender that cannot take
  it raises the stop without touching the file; any other refusal releases the lock it took. The
  lock is held through every append and push until `close`.
- **Finding 2.** `git_publish(root, paths, message, commit=None)`: fetch `origin main`; refuse
  unless `HEAD` equals `origin/main` and the index is clean; stage the paths; with nothing staged,
  return the last commit touching them (it is in `HEAD`, which is `origin/main`); else commit
  (`commit_checked`, injectable), require the commit's parent to be the fetched tip and its
  changed paths to equal the staged ones, push `<sha>:refs/heads/main`, fetch, and require
  `origin/main` to be that commit. A failed push leaves `HEAD` ahead, so every later publication
  refuses. `Run.synced` (HEAD equals origin/main) and `fetched(run)` are checked at the entry of
  `step_count` and `step_eligibility`, before any record is opened or request sent.
- **Non-blocking.** The draft's section 4 states E1 with your text.
- **Tests** (`tests/test_v0519_runner.py`, 187 passed, JUnit): a contender while another writer
  holds the lock, with the local file missing and then behind its blob, leaves it untouched; a
  committed-but-unpushed count outcome stops the next count round and the eligibility step before
  any record or request; `git_publish` on real git with a local bare repository as origin (one
  commit of the staged path on the tip, nothing new returns the pushed commit, a dirty index, a
  local-only commit, a failed fetch, and a push refused by a `pre-receive` hook, after which every
  publication refuses and `origin/main` is unchanged).

## Questions

- **Q1.** Are your round-16 findings 1 and 2 and the non-blocking change applied correctly and
  completely, with no new defect in `runner19.py`, the draft or the tests? `Q1: YES` or `Q1: NO`.
- **Q2.** Is there anything else, in the runner, the draft or the adopted texts, that still blocks
  the lock (charter §6.4)? List it all: one round remains after this one (budget round 23).

## Answer format

Start with three lines:

```
VERDICT: APPROVABLE | NOT_APPROVABLE
TEXTS: SOUND | DEFECT
RUNNER: READY | NOT_READY
```

Then `Q1:` and `Q2:` with reasons; an exhaustive list of numbered blocking findings with harm,
file and lines and the exact old and new text; then non-blocking findings with exact text. Put no
Python code block in the answer (the stored answer must pass `ruff format --check`); quote code
inline.
