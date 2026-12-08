# General audit of Refute, 2026-12-08 — common brief (read first)

You are one of five independent, read-only auditors of Refute, an open-source falsification
framework ("agents propose, deterministic tests decide"), maintained by Klauber Lucilla, a software
engineer (not an astronomer) working alone with AI agents (Claude Code sessions, Codex as second
reviewer). The maintainer asked for "a general audit, next steps, validate phase by phase, design
and report improvements, including the site". Your answer goes to his adviser, who merges the five
reports and tells the maintainer. Each auditor has its own scope (below in your own prompt); stay in
it, and mention anything important outside it in one line only.

## Material
- Main repository, read-only: `/home/claude/refute` (detached at `71b0a1a2`, tip of `main`). Start
  with `ROADMAP.md`, `CLAUDE.md`, `docs/STATUS.md`, `README.md`, `docs/reports/`, `docs/gates/`,
  `docs/plans/` (latest: `v0.5.21-charter.md`, `consult-2026-12-06/`, `strategy-2026-12-05/`,
  `direction-2026-11-30/`), `src/`, `tests/`, `.github/workflows/`, `pyproject.toml`.
- Site repository, read-only: `/home/claude/refute-site` (shallow clone at `446e965`), and the live
  site https://refute.science (read with your web tools).
- GitHub issues through the REST API only (GraphQL is blocked here), for example
  `gh api repos/klucilla/refute/issues/218/comments --paginate --jq '.[-20:][]|{id,created_at,body}'`
  and issue #59 (the backlog). Never post, comment, edit or create anything on GitHub.
- The web, freely; every external fact you use carries its URL and the date you read it.

## Current state, in short (verify; do not trust this summary over the sources)
- Phase v0.5.21 "The visual side of `refute demo`" is open (time box to 2026-12-13 11:35 UTC):
  four self-contained pages (report and six-scene animation, English and Brazilian Portuguese)
  committed at `3eb997a3`; README section committed at `2c5b0051`; criteria 1–3 met, criterion 4
  (an outside person runs the demo from the README) pending; Codex 7 of 8 rounds used.
- Decided next (DIRECTION-2026-12-06, #218): a short `refute replicate` phase on the amateur's
  Gaia DR4 claim TYC 7188-1606-1 (repository ipaulsmith/tyc7188-gaia-dr4-search, MIT; the author
  consented in its issue #1 and asked whether his binding test can decide; he will publish the
  script `check1/`); a metadata-only census of Gaia DR4 transit candidates with SPOC 2-min TESS
  data; no rule change to publish exploratory candidates. #224 (F1 under red noise) is paused.
  Release 0.5.20 is on PyPI and Zenodo (10.5281/zenodo.24882631). The repository has 0 stars.

## Rules for you
- Read-only. Do not modify either repository or any file outside `/tmp`. Do not run anything that
  downloads data or writes outside `/tmp`; running the existing test suite or `refute demo --out
  /tmp/...` from the project's `.venv` is allowed if it exists and helps your scope (it may not
  exist here; then say so). Never print secrets.
- Do not invent facts, identifiers, counts, SHAs or dates; mark what you could not verify as
  unverified. Never describe any Refute result as a confirmed discovery.
- Be concrete: every finding cites a path and line, a commit, an issue comment id, or a URL.
- Severity: **P0** (wrong, misleading or risky now; fix before anything else), **P1** (important,
  fix in the next phase or two), **P2** (worth doing later).

## Required answer (in Brazilian Portuguese, at most about 1,500 words)
1. First line: `VEREDITO: <one short sentence on the health of your scope>`.
2. **Achados**, ordered by severity, each with: severity, what, evidence, why it matters.
3. **Melhorias desenhadas**: for the top items, the concrete change (what file, what text or
   design, what test or check), sized (hours or agent blocks).
4. **Próximos passos**: an ordered list for the next two to four weeks, within your scope.
5. **O que não verifiquei.**
6. **Fontes**: repository paths and external URLs with the date read.
