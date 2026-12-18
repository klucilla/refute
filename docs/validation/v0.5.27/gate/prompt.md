# Gate review: v0.5.27 (Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search; lock not reached)

This is a new, separate, read-only conversation. You did not build this phase. The working directory is a clean clone of `klucilla/refute` at
`70c45e902a3804cffd15535502f28ece799a3f5f`, which holds the phase's limits report (a draft). Your sandbox is read-only and may have no network; if `gh` cannot run, say so and judge
from the repository.

Phase: `v0.5.27 (Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search; lock not reached)`. Its exit criteria are those of
`docs/plans/v0.5.27-charter.md`, section 11, linked from the v0.5.27 section of `ROADMAP.md`. The maintainer decided on 2026-12-18: lock not reached, C1 paused (OPEN-V0527,
item 6). There is no lock, no execution and no package. Check these files by the SHA-256 of their bytes in git:

- `docs/reports/v0.5.27-report.md`: `6a6967a1f51bf14df297f810080e3bb52cbb9ca5dd282ad74446979e0d454e20`
- `docs/plans/v0.5.27-charter.md`: `e67bef8efa7d7aa15f11d49143d578165649dbca586ec1a5de6d6ce6dd0e8206`
- `docs/plans/v0.5.25-conditions-r2.md`: `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`
- `docs/validation/v0.5.27/open-v0527-body.md`: `08f31e7090682a1165e44ef3a6d97b4ff39c71e8fc9f346a6e51b425c79aa11a`
- `docs/validation/v0.5.27/run-log.jsonl`: `09319cc1daaee6857551fa24202fcac69c16805e5599ea51616e247d0a299264`
- `docs/validation/v0.5.27/errata.md`: `90926982499922179f7b86b211e74a9929270d0f4834f68ea7f62ce03b48d9b7`
- `docs/validation/v0.5.27/freeze/README.md`: `b845f846345a3b4e6ae6d0c3a1f680d5cf2131e0b7d8ebc6739fde72277aeea9`
- `docs/validation/v0.5.27/build-review/README.md`: `be7daac6d1772cda27d2306243ce8231b1db03ab22af46821aedfb6f8394741f`
- `docs/validation/v0.5.27/freeze-review/README.md`: `adadf103190ee81198f6471dce641346b9e274305f5d368173b5b10ec4c24b85`
- `docs/validation/v0.5.27/freeze-review/freeze-answer.md`: `ccb776421d290a6c115769dc8f9f079c70d0a5ae094c489273f29b8d92fd106d`
- `docs/validation/v0.5.27/freeze-review/evidence/evidence-receipt-V.json`: `d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068`
- `docs/validation/v0.5.27/round-review/README.md`: `4551e0ff33e39183c5810c57ea855e4f905575d408c0405db5674781e4491fc3`
- `docs/validation/v0.5.27/round-review/answer.md`: `0bd84d249ebc7738388e5e19c55fdf79b28bafb32830fbb387ec276dd7e69caf`
- `docs/backlog/v0.5.27-freeze-review-findings.md`: `335bb5e4b24d777933af88e2dfbc288e04f7db26b8e3dbe2156da0b1d5d519ee`
- `calibration/v0.5.27/evidence.json`: `1b0797d3b78e7cf254ddd81d290921384f50df8911265dbe42306ac6828ccee2`

**Private evidence** (charter, section 4), read only: the transcription of E3b, `C:/Projetos/refute/.cache/v0525/e3b-out/transcription.jsonl`, whose SHA-256 is the one under
"private" in `calibration/v0.5.27/evidence.json` (quote no more of the preprint than a row's number and a few words around it); the originals of the stored reviews, in
`C:/Projetos/refute/.cache/v0527f/` and `C:/Projetos/refute/.cache/v0527g/` (round-*).

**Limits:** do not run the author's script, fetch anything, open any file of the author's (`SHA256SUMS` included) or evaluate any expression of the real `c1_manifest.csv`. Open no
path that holds credentials or keys.

The disclosure required on every report, literally: "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's".

The protocol follows, unchanged (`.claude/commands/gate-review.md`, SHA-256 `6d8f2188216d7c62e96a03748c81a6e093e8219c735addde3e46eef91b82f498`); `$ARGUMENTS` is the phase above.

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
