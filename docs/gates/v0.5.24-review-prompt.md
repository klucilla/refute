# Gate review: v0.5.24 (Replicate C1 only, second attempt: the TYC 7188-1606-1 printed numbers; lock not reached)

This is a new, separate, read-only conversation. You did not build this phase. The working
directory is a clean clone of `klucilla/refute` at `0b7990bbb38983fb81106813a72a67b4ca26b0e8`, the
commit that holds the phase report (a draft at this commit). Your sandbox is read-only and may have
no network; if a `gh` command cannot run, say so and judge from the repository.

Phase: `v0.5.24 (Replicate C1 only, second attempt: the TYC 7188-1606-1 printed numbers; lock not
reached)`. Its exit criteria are those of its charter, `docs/plans/v0.5.24-charter.md`, section 7,
linked from the v0.5.24 section ("Current phase") of `ROADMAP.md`. The lock was not reached (the
lock-spec's budget of 3 Codex rounds was spent, all `NOT APPROVABLE`), so there is no lock, no run, no
package and no sealed record. In their place, check these files by their SHA-256 (of the file's
bytes; for the log, also of its line 7's bytes without the newline):

- `docs/reports/v0.5.24-report.md`: `e5fac3e3c03a256ade31cb5d0e39466c8be6924909ea81f4e4d1be6ca910db40`
- `docs/validation/v0.5.24/run-log.jsonl`: `cd035267f7c510423d4e7802683a2b82f60341536c50ca2216d22dda87c1c561`;
  its line 7 (`lock_not_reached`): `f5269c2d695a7156e30ef8efb2081ae555cf34b0dbd72f59a906cc82b2a83fb2`
- `docs/backlog/v0.5.24-lock-spec-findings.md` (the lock-spec's round 3 findings, recorded, not
  applied): `7de0dfafab2f74a53ed9860a266a921b7d79859e40388dd68e02a67cc2bc6268`
- `docs/validation/v0.5.24/open-v0524-body.md` (the maintainer's opening, with item 0, branch (a)):
  `db8fa4381f40c57090d3e5f7e29cb895e1765827f320ad8c5692a69602675bb6`
- `docs/validation/v0.5.24/decide-v0524-r1-body.md` (the maintainer's decisions after the lock-spec's
  round 1): `6e54f6e383d2929786e0405e9f7ba2918c81a7c97a5ab7f558b7dccb73e47ed3`

The disclosure that OPEN-V0524, item 0, requires on the report: the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's.

The protocol follows, unchanged (`.claude/commands/gate-review.md`, SHA-256
`6d8f2188216d7c62e96a03748c81a6e093e8219c735addde3e46eef91b82f498`); `$ARGUMENTS` is the phase above.

---

---
description: Independent, read-only review of the current phase gate (reports in Brazilian Portuguese)
argument-hint: "[phase, e.g. v0.1] (default: the current phase in ROADMAP.md)"
---

# Gate review

You are the **independent reviewer** of a phase gate in this repository. Your job is
to try to **refute** the claim that the phase is complete. Judge only the evidence
in the repository and on GitHub, never what another session says about it.

## Before you start

- This review must run in a **fresh session** that did not build the phase. If this
  conversation already contains the work of building it, stop and ask the
  maintainer to open a new session and run `/gate-review` there.
- Phase to review: `$ARGUMENTS` if given, otherwise the phase under
  "Current phase" in `ROADMAP.md`.

## Hard rules

- **Read-only.** Do not create, edit, move or delete files. Do not commit, push,
  tag, open or edit issues, or change anything on GitHub. Do not run commands that
  change state: no installs, no `uv sync` without `--frozen`, no `refute lock`, no
  `refute calibrate`, `refute replicate` or `refute fetch`, no downloads.
- Allowed: reading and searching files; `git log`, `git show`, `git diff`,
  `git status`; read-only `gh` commands (`gh run list/view`, `gh issue list/view`);
  and these checks: `uv run --frozen ruff check .`,
  `uv run --frozen ruff format --check .`, `uv run --frozen pytest`,
  `uv run --frozen refute verify <claim>`,
  `uv run --frozen refute check-dossier <dir> [--against <dir>]`.
- Talk to the maintainer in **Brazilian Portuguese**. Keep file names, code and
  quotes in their original language.
- Every statement in the report points to evidence (file and line, commit, CI run or
  command output). If you cannot find evidence, say so.

## Checks

1. **Exit criteria.** For each exit criterion of the phase in `ROADMAP.md`, find
   concrete evidence and mark it MET, NOT MET or UNVERIFIABLE.
2. **Lock integrity.** For every locked claim of the phase: `refute verify` returns
   PASS; every `LOCK_HISTORY.md` entry matches its lock file; the recorded commit
   exists, was locked from a clean tree, contains the locked claim and attachments,
   and is an ancestor of the run commits; the code hash in the lock equals the code
   at that commit; every re-lock has a reason and happened before the results it
   could affect.
3. **No tuning after the lock.** Diff the locked commit against the run commits and
   `HEAD`: thresholds, targets, data selection and pass criteria are unchanged, and
   every rerun is recorded with its reason and approval.
4. **Blind holdout.** Look for any path by which information from the hidden data,
   or from the candidate found on all data, reaches the holdout (signatures, shared
   state, caches, globals, plots, logs). Check that the isolation tests exist and
   pass, and inspect the access logs in the published dossiers.
5. **Tests without network.** The suite runs with sockets disabled, CI has no
   network-dependent step, tests use synthetic data, and every gauntlet test has a
   passing and a failing case.
6. **Reproducibility.** Dossier manifests are intact, and the evidence that dossiers
   can be reproduced with their own commands is recorded.
7. **CLAUDE.md compliance.** No invented scientific facts (sources and retrieval
   dates recorded), no automatic submissions, no claim of a confirmed discovery, no
   forbidden deletion roots, English in the repository, network-free tests, and git
   and GitHub operations approved by the maintainer.
8. **Honesty of published text.** README, docs, post-mortems, run records, issues
   and release notes do not overstate results, present post-hoc diagnoses as facts,
   hide failures or promise what does not exist.

## Report (in Brazilian Portuguese)

1. **Resumo**: two or three sentences, including the verdict.
2. **Critérios de saída**: table with criterion, status (MET / NOT MET /
   UNVERIFIABLE) and evidence.
3. **Achados**: table with severity (crítico / importante / menor), file and line,
   problem, why it matters and suggested fix.
4. **Verificações executadas**: the commands you ran and their results.
5. **Veredito do portão**: exactly one of `SURVIVED`, `WEAKENED`, `REFUTED`.
   - `SURVIVED`: every exit criterion MET, no critical or important finding.
   - `WEAKENED`: every exit criterion MET, no critical finding, at least one
     important finding. Each important finding must become an open GitHub issue
     before the next phase starts.
   - `REFUTED`: any exit criterion NOT MET or UNVERIFIABLE, or any critical finding.

Do not save the report yourself. End by telling the maintainer that a session with
write access must save it, with the maintainer's approval, to
`docs/gates/<phase>-review.md` (for example `docs/gates/v0.1-review.md`), so that
`/next-phase` can find it.
