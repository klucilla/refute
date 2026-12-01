# Limits of the lane checks (Process diet 3)

Recorded under PD3-FIX-2 (#218, comment 7297113134; stored as
[fix2-comment-7297113134.md](fix2-comment-7297113134.md)), items 1 and 3. Block CF, step 2.

## The threat model (PD3-FIX-2, item 1, as written)

> Threat model of the lane checks: they guard against mistakes by the maintainer's own agent and against accidental bypass. They are not a security boundary against a committer who deliberately crafts commits or edits the workflow. Such bypasses are recorded as limits in docs/plans/process-diet-3-impl/limits.md, beside the review's list of rules that rest on conduct, and are not blocking.

## Limits

Each limit names the Codex finding it comes from (the round review, thread
`01a22ec2-1f41-7972-afdb-8dcf10e4d604`, rounds 1 to 3: [answer.md](codex-round/answer.md),
[answer-r2.md](codex-round/answer-r2.md), [answer-r3.md](codex-round/answer-r3.md)) and why it
stays as conduct.

### L1. The workflow is editable by the candidate

- **What:** `.github/workflows/ci.yml` is read from the commit that is pushed or proposed. A
  candidate that edits the `lane` job, its wrapper or the test jobs' `needs` changes how its own
  run checks it. The trusted checker runs from the trusted revision, but the wrapper that starts
  it is the candidate's.
- **From:** round 1, finding 4 ("CI trusts the change it checks"); round 2, finding 4 ("The
  workflow itself is candidate-editable"); round 3, finding 4 ("Repository setting required for
  D2 ... Enforce the lane check as a protected required workflow").
- **Why it stays as conduct:** PD3-FIX-2, item 3: the lane job is not configured as a protected
  required workflow (a repository setting, the maintainer's). Editing `.github/**` is a `guarded`
  change, so the agent's own edits need a `Lane-Approval` trailer at commit time and, in the lane
  job, an approval comment: outside an open phase `LANE-APPROVAL <tree>` for the exact tree; in
  an open phase a token line in the phase's issue, not bound to the tree. A deliberate edit that
  also removes the check is outside the threat model (item 1).

### L2. Commits forged on purpose

- **What:** a committer who crafts commits deliberately can avoid what the checks read, for
  example:
  - committing without `scripts/commit_checked.py` (a plain `git commit`), so that the
    commit-time check does not run; the `lane` job still checks the events the workflow is
    triggered by (since PD3-FIX-3: every push to `main` and every pull request; see L5), within
    L1;
  - shaping a change so that Git's rename detection (`-M`, a similarity heuristic) pairs or
    splits paths differently;
  - writing a ROADMAP.md, a trailer block or a recorded-value list that is well formed but false
    in substance (the checks read form and the cited comment, not intent).
- **From:** round 1, findings 2, 3 and 5 (approvals, activation and phase state,
  classification); round 2, findings 2, 3 and 5; round 3, findings 2, 3 and 5. The forms those
  rounds reproduced are fixed and have regression tests; what remains is deliberate crafting.
- **Why it stays as conduct:** PD3-FIX-2, item 1. The agent commits only through
  `scripts/commit_checked.py` (the command guard refuses a direct `git commit`), and the gate
  review reads the records.

## Beside: the rules that rest on conduct (the confirmation review, section 6)

From [the confirmation blind review](../process-diet-3-confirmation-review/answer.md), section 6,
as written:

> - an engineering run reads no hidden or unexposed data;
> - no public text cites an engineering number;
> - the approval's author (one GitHub account);
> - what counts as a "scientific execution" (S1);
> - which fixes go back to Codex (S5);
> - whether an approval "covers" a `ROADMAP.md` edit (K3).

## Added by the review of PD3-FIX-2

Findings of the new Codex conversation (thread `01a22f2d-2be4-7d11-9d81-9fa80df0c9bc`;
[codex-fix2/answer.md](codex-fix2/answer.md)) that fall outside the threat model.

### L3. A computed import name

- **What:** `tests/test_lane_experimental_imports.py` reads imports statically: `import`,
  `from ... import` (relative ones resolved), and calls of `importlib.import_module` or
  `__import__` (also when `import_module` is imported by name or under an alias) with a literal
  name. A module name computed at run time (joined strings, a variable) is not seen. This limit
  is the deliberate case only: an ordinary literal call the detector still misses (round 2,
  finding 6: `import_module(name="refute.experimental.probe")`, a keyword argument, and literal
  relative names) is a blocking finding inside the model, not a limit, and is not fixed.
- **From:** the review of PD3-FIX-2, round 1, "Limits, scope and verification" ("A deliberately
  computed import name can evade the static scanner"); the ordinary form it named (finding 6,
  `from importlib import import_module`) is caught and has a regression test.
- **Why it stays as conduct:** PD3-FIX-2, item 1: computing the name to avoid the scanner is a
  deliberate act, not a mistake.

### L4. The first push of a new branch fails the lane job (closed)

- **What:** a push that creates a branch has an all-zero `before`; PD3-FIX-1, D2, makes such a push
  fail the `lane` job. The branch's later pushes and its pull request are checked normally.
- **From:** the review of PD3-FIX-2, round 1, finding 5 (branch pushes must run the lane check),
  together with D2.
- **Why it is recorded:** it is the written rule (D2), not a bypass; the failure is visible and
  blocks nothing that lands on `main`, which is reached only by a checked push or a checked pull
  request.
- **Round 2's finding on the same trigger** (the review of PD3-FIX-2, round 2, finding 5): the
  bare `push` trigger at `5826f476` also started a run for a **tag** push, and a feature branch's
  push of a SHA that later reaches `main` gave that SHA a second push run, which the order-proof
  and publication readers (`src/refute/selection/publication.py`,
  `src/refute/packs/tess/discover/pilot.py`) do not expect.
- **Closed** by PD3-FIX-3 (#218, comment 7298829906), item 1, option (a): the push trigger is
  `branches: [main]` again, in the round's first commit, so each commit again gets one push run.
  This limit, and its interim caution, no longer apply; L5 records what the revert leaves.

### L6. `__import__` with a `fromlist` (for the next phase gate)

- **What:** `__import__("", globals(), fromlist=["experimental"], level=1)` in a module of the
  `refute` package imports `refute.experimental`, but the detector resolves only the base
  package and does not read `fromlist`.
- **From:** the scoped review of PD3-FIX-3 (thread `01a22f2d-2be4-7d11-9d81-9fa80df0c9bc`,
  [codex-fix2/answer-r3.md](codex-fix2/answer-r3.md)), "Other findings (for limits.md, next
  gate)"; present before and after the round.
- **Status:** a new finding outside the round's questions, recorded under PD3-FIX-3, item 3;
  **marked for the next phase gate**; not blocking.

### L7. The lists name root-level test files only (for the next blind review of the lists)

- **What:** the adopted lists name `tests/conftest.py`, `tests/test_holdout*.py`,
  `tests/test_lane*.py` and the other test files at the root of `tests/`; a pattern matches one
  path segment, so `tests/v059/conftest.py`, `tests/packs/test_holdout_tess.py` or
  `tests/sub/test_lane_x.py` (added or modified) are `free`. The folders `tests/v053/` to
  `tests/v059/` exist; none holds such a file today. `scripts/lane.py` matches the text as
  written.
- **From:** the Fable audit, agent B, note N1
  ([fable-audit/agentB.md](fable-audit/agentB.md)).
- **Status:** a gap of the adopted rule text, not of the checker; changing the lists needs a
  blind review (CLAUDE.md, Two lanes, section 2.1). PD3-FIX-5 (#218, comment 7302353362),
  item 2, records it here **for the next blind review of the lists**.

### L8. A harmless string naming the package is reported (fail-closed; for the next phase gate)

- **What:** since PD3-FIX-5, item 2 (B1), the import scanner reports any string constant naming
  `refute.experimental`, so a module that only names it (for example
  `BLOCKED_MODULE = "refute.experimental"`) and imports nothing is refused.
- **From:** the scoped review of PD3-FIX-5 (thread `01a22f2d-2be4-7d11-9d81-9fa80df0c9bc`,
  [codex-fix2/answer-r5.md](codex-fix2/answer-r5.md)), classified fail-closed.
- **Status:** fail-closed, as the adopted literal-string rule intends; recorded under PD3-FIX-5,
  item 4, **marked for the next phase gate**; not blocking.

### L5. A push to another branch runs no lane job

- **What:** with the push trigger on `main` only, a push to any other branch starts no run of
  `ci.yml`, so no `lane` job checks it. Pull requests keep the `lane` job, and every push to
  `main` is checked.
- **From:** PD3-FIX-3, item 1, option (a), which reverts the fix of the review of PD3-FIX-2,
  round 1, finding 5 (branch pushes must run the lane check) because of round 2, finding 5 (the
  extra push runs).
- **Why it stays as conduct:** nothing reaches `main` without a checked push to `main` or a
  checked pull request; a branch is checked when it is proposed. The agent pushes no other branch
  unless a block asks for it.
