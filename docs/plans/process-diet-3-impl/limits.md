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
  change, so the agent's own edits need a `LANE-APPROVAL <tree>` comment and the commit-time
  check; a deliberate edit that also removes the check is outside the threat model (item 1).

### L2. Commits forged on purpose

- **What:** a committer who crafts commits deliberately can avoid what the checks read, for
  example:
  - committing without `scripts/commit_checked.py` (a plain `git commit`), so that the
    commit-time check does not run; the `lane` job still checks the push, within L1;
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

(Findings of the new Codex conversation that fall outside the threat model are added here, each
with its source.)
