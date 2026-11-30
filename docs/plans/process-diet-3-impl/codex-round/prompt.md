# Codex: the round's one review of block CD (Process diet 3 implementation)

You are a read-only reviewer. Do not write, edit or delete any file, and do not run anything that
changes state. Your working folder is a clean checkout of commit
`60977a697a24dd05c94bce933fe5664450aed1e0` of this repository.

## What to review

All the commits of the round, `b527b532aca36bf118707d361828ab62795076e8..60977a697a24dd05c94bce933fe5664450aed1e0`
(`git log --stat` on that range):

- `4c9f8a65`: commit 1, the adopted rule text in `CLAUDE.md` and `ROADMAP.md` (already reviewed in
  its own round: `docs/plans/process-diet-3-impl/codex-commit1/`; re-check only if the later
  commits interact with it).
- `dce7d474`, `e07ef4ab`: records (`docs/plans/process-diet-3-impl/`, the v0.5.14 run log's tail).
- `60977a69`: commit 2, the implementation: `scripts/lane.py`, `scripts/commit_checked.py`
  (step 6b), `.github/workflows/ci.yml` (the plan job's "Lane check" step and `issues: read`),
  `tests/test_lane.py`, `tests/test_lane_experimental_imports.py`, `calibration/OPEN-LOCKS.json`,
  `CHANGELOG.md`, `docs/engineering/log.jsonl`.

The authority is the adopted text, now in `CLAUDE.md` ("## Two lanes"; Working mode (v0.3),
item 1) and `ROADMAP.md`, and the adoption comment
`docs/plans/process-diet-3-impl/adoption-comment-7293536206.md` (item 3 names the files the
implementation may touch; item 4: no open lock). The final text's section 6 gives the order.

## Questions

1. **Conformance.** Does `scripts/lane.py` implement the lists of "## Two lanes", section 2.1, and
   the conditions (per path; the `Lane-Approval` and `Open-Lock` trailers; the `docs/plans/`
   exception outside a phase; the open-locks block; the append-only engineering log; the tree
   check against the maintainer's comment) as the text states? Name any path the classifier puts
   in a class the text does not give it, and any condition missing or added.
2. **Interpretations.** The implementation makes these choices where the text is silent; say for
   each whether it conflicts with the text or weakens a safeguard:
   - the lanes are enforced for a commit only when its **parent's** `ROADMAP.md` records
     ``lanes in force from `<sha>` `` (so commit 3, which records it, is not itself checked);
   - a commit is "in an open phase" when its parent's **or** its own `ROADMAP.md` says so;
   - the tree check is not applied when a phase is open (section 2.1 lets the trailer cite a
     charter, stop or report approval, which cannot cite a future tree);
   - the commit-time check (no network) does not run the tree check; the `lane` job does;
   - `calibration/OPEN-LOCKS.json` is a JSON list of claim ids, and the parent's and the commit's
     lists are joined.
3. **Safety and robustness.** Can a change pass the commit-time or CI check while it should fail
   (for example through renames, copies, type changes, merges, a non-fast-forward push, a pull
   request from a fork, a missing token, an API error, a ROADMAP.md the parser misreads)? Does any
   error path pass instead of failing? Does the CI step leak or misuse the token?
4. **Scope.** Did the round touch any file outside adoption item 3's list (records under
   `docs/plans/` aside), `pyproject.toml`, `uv.lock` or a dependency, or create
   `src/refute/experimental/`?
5. **Tests.** Do the tests check what section 6 asks (list equality with the `CLAUDE.md` text,
   per-path conditions, the open-locks block, the log prefix, the trailer, the tree check, both
   forms of "phase open", the experimental import rule), without the network?

## Your answer

In English, at most about 1,000 words:

1. A verdict on the first line: `APPROVE`, `APPROVE_WITH_FIXES` or `BLOCK`.
2. Each finding with file and line, what is wrong, a concrete failing case, the fix, and whether
   it is **blocking** (a safeguard is weakened, the text is not implemented, or the scope was
   exceeded) or not.
3. What you checked and what you did not check.
