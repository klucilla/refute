# Gate review: v0.5.26 (Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search; lock not reached)

This is a new, separate, read-only conversation. You did not build this phase. The working directory is a clean clone of `klucilla/refute` at `02d0be52d05078cb0acabb413f5beebea61fa23b`, the
commit that holds the phase's report (a draft at this commit). Your sandbox is read-only and may have no network; if a `gh` command cannot run, say so and judge from the repository.

Phase: `v0.5.26 (Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search; lock not reached)`. Its exit criteria are those of its charter, `docs/plans/v0.5.26-charter.md`, section 10, linked from the v0.5.26 section ("Current phase") of `ROADMAP.md`. There is no
lock, no execution, no package and no sealed record. In their place, check these files by their SHA-256 (of the file's bytes in git):

- `docs/reports/v0.5.26-report.md` (the limits report, a draft at this commit): `df3802f7f545bf4ca73bfd1b42395db7516a755dbdb9af423f27ad779b217d8f`
- `docs/plans/v0.5.26-charter.md` (the charter): `7b14b4eec1816819d2c9bdc0f221ae8f464f3d96e8741eae8d4886acfc2fb5f0`
- `docs/plans/v0.5.25-conditions-r2.md` (the 36 conditions it is read with): `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`
- `docs/validation/v0.5.26/open-v0526-body.md` (the maintainer's opening): `3510f1971b9ea4e68dfce69cfe7fc55e53a14c7db03dd6cfbdd5f4bac70e3af8`
- `docs/validation/v0.5.26/run-log.jsonl` (the run log, empty): `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `docs/validation/v0.5.26/errata.md` (the errata): `5e90dcc1b6d2f90911e47d163f205e263a37bd21901e2f2f52fcb7bbd37bdc63`
- `docs/validation/v0.5.26/freeze/README.md` (where the proof of each condition was at the freeze): `ed2d168f1ba1156f5d13d0dc9324475d92cb51971d05197397eeedfb8c6b8ebf`
- `docs/validation/v0.5.26/freeze-review/README.md` (the freeze review and its delta round: the index of the prompts, the answers and the evidence): `814552e03dce34520097a4a1c58faf0c6986562bdbe22036e6cfaad966fc99ff`
- `docs/validation/v0.5.26/freeze-review/freeze-answer.md` (the freeze review): `104f499749667163fbff64da9621391552de6d5baa59e1ab0577fa067b2d6b0d`
- `docs/validation/v0.5.26/freeze-review/delta-answer.md` (the delta round): `2030479e20e03a6648f56583990595d434d072a32842dcb57d5c596bc99a40d5`
- `docs/validation/v0.5.26/freeze-review/evidence/evidence-check.json` (the receipt of the charter's section 4 check): `d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068`
- `docs/validation/v0.5.26/freeze-review/evidence/f1-f8-cases.csv` (the 66 cases of F1 to F8, before and after): `69c2048d26a8cb706a173c46bd32c9125c0c739bca96fce5513232bf5329cd00`
- `docs/validation/v0.5.26/round-review-1/README.md` (the round's final review of block 1): `4549bb69bfe65fefd457717d9be034814b029e779eb79935dce05bdeb6228282`
- `docs/validation/v0.5.26/round-review-1/answer.md` (its answer): `5feb111eb074ff6f1c64bb27dc216369066250613817bda360ea34255a04ad7c`
- `docs/validation/v0.5.26/round-review-2/README.md` (the round's final review of block 2): `5b275b44e6626b56a17bed4fa345ccc45a8fb4928ce61e7268d6ec142f1f5619`
- `docs/backlog/v0.5.26-freeze-review-findings.md` (what is open): `1e4af45a0d060d909009678aae0c5fcad53834559bcb605cb17787d9016a306b`
- `calibration/v0.5.26/evidence.json` (the binding of the reused evidence): `1b0797d3b78e7cf254ddd81d290921384f50df8911265dbe42306ac6828ccee2`

**Private evidence** (charter, section 4: "The freeze reviewer and the gate can read all of this, the transcription included"), readable from this machine, read only:
- the transcription of E3b, `C:/Projetos/refute/.cache/v0525/e3b-out/transcription.jsonl`, whose SHA-256 is the one under "private" in `calibration/v0.5.26/evidence.json`. Do not
  quote more of the preprint's text than a row's printed number and the few words around it;
- the originals of the stored reviews and evidence, in `C:/Projetos/refute/.cache/hp/` (freeze26-*, freeze26d-*, round26-*, round26b-*) and
  `C:/Projetos/refute/.cache/v0526/delta-evidence/`.

**Limits of this review:** do not run the author's script, do not fetch anything, do not open any file of the author's (`SHA256SUMS` included), and do not evaluate any expression of the real
`c1_manifest.csv`: no value or status of a row may be computed. Open no path that holds credentials or keys.

The disclosure that OPEN-V0526 requires on every report, a limits report included, literally: "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values
are the author's".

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
