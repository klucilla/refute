# Strategic consult, 2026-12-05: what should Refute do next?

You are a fresh, independent, read-only adviser for Refute, an open-source falsification framework
("Find signals. Try to kill them. Keep what survives."; "agents propose, deterministic tests
decide"). The maintainer asked for an honest strategic opinion, in chat, on 2026-12-05. You may
research the internet freely.

## Inputs and limits

- A clean checkout of `main` at `2ca997d3d9335a11decfde36595c37ffff67af72`:
  `/home/claude/strat1205/repo`. Read anything in it. Never write there and run nothing that writes
  there. Your only writable places: `/home/claude/strat1205/scratch/` and
  `/home/claude/strat1205/out/`. Do not read other directories under `/home/claude`.
- Read-only `gh api` calls on `repos/klucilla/refute` are allowed (issues, comments, traffic is
  not needed). No GraphQL.
- Internet research is encouraged: comparable projects (TESS/Kepler vetters such as LEO-Vetter,
  DAVE, TRICERATOPS, the Kepler Robovetter; citizen-science projects such as Planet Hunters TESS;
  automated counterexample search and verified-certificate projects in mathematics; reproducibility
  and pre-registration tooling; how small open-source science projects gain users, citations and
  credibility; JOSS, pyOpenSci, RNAAS, Zenodo). Each external fact you rely on carries its URL and
  the date you read it.
- Do not download or read TESS/MAST products, light curves, target lists or catalogs.
- Stay well under 350,000 tokens. Never call anything "confirmed" or a "discovery".

## The situation (verify it in the repository)

- Read `CLAUDE.md`, `ROADMAP.md` (current phase: none open; the v0.5.13 to v0.5.19 records; the
  Proposals and Horizon sections: v0.6 Variable stars pack, v0.7 Mathematics pack, v0.8 Swarm),
  `docs/STATUS.md`, the reports `docs/reports/v0.5.6-report.md` and `docs/reports/v0.5.13-report.md`
  to `docs/reports/v0.5.19-report.md`, `docs/plans/direction-2026-11-30/` (an earlier strategy
  review of 2026-11-30 and its translation), `docs/plans/refute-demo-proposal.md`,
  `docs/plans/two-lanes-proposal.md`, `README.md`.
- The v0.5 line ran from v0.5.0 to v0.5.19. One confirmatory claim survived (v0.5.6 Part B). #224
  (the odd-even test F1 under correlated noise) failed three correction rounds and is paused; Part B
  of v0.5.13 stays blocked. v0.5.19's measurement never ran: its lock preparation took 20 Codex
  rounds and still did not converge (exposure inventory, release dating), for a measurement of about
  4 CPU-minutes.
- The advance rule now allows the next line (the v0.5 line closed with declared limits).
- Traction (2026-12-05): 0 GitHub stars, 0 forks, 34 page views in 14 days. Last PyPI release 0.5.12
  (2026-11-27), which lacks `refute demo` although the README advertises it; `refute demo` has a
  known defect (it can write Python bytecode outside `--out`).
- The maintainer works alone, at no monetary cost (his own PC: 16 cores / 32 threads), with Claude
  Code sessions and Codex as second agent. He finds posting approval comments slow and wants fewer
  per phase. His stated goals: to enter the scientific field and to become a reference open-source
  project; he wants a public-facing, visual side (a visual dossier report and a six-scene animation
  of a run that a child could follow, prototyped on 2026-11-28); he may present the project to a
  large Portuguese-language astronomy YouTube channel; he wants the project to show its use of AI
  openly. He prefers fixing a failure before moving on.

## Options to compare

- **A.** A short release (0.5.20): fix `refute demo`'s defect and publish it on PyPI and Zenodo.
- **B.** The graphical side of the demo (visual dossier report, live terminal view, the animation).
- **C.** Reopen #224 with a change of approach, e.g. adopt a published, calibrated vetter (such as
  LEO-Vetter) as the engine for the odd-even test, to unblock Part B.
- **D.** Advance to v0.6, the variable stars pack, as written in the ROADMAP.
- **E.** Bring v0.7, the mathematics pack (counterexample search with machine-checkable
  certificates), forward before v0.6.
- **F.** A process reform first: make the confirmatory machinery proportional to the size of the
  claim (the main lesson of v0.5.19), fewer stops and Codex rounds per phase.
- **G.** Any other option you find better (for example a paper-replication line, `refute check` on
  external claims, a JOSS/pyOpenSci submission, or pausing new science for outreach).

For each: value toward the stated goals, time to a visible result, cost (sessions, approvals,
tokens, CPU), risk (credibility, repeating the v0.5 pattern), and what success would look like.
Be concrete about what has actually made comparable small projects credible and used.

## Your answer

Write it in **Brazilian Portuguese** (plain language, short paragraphs, no em dashes) to
`/home/claude/strat1205/out/answer.md`. Start with a line `Recommendation: <one short sentence>`,
then a one-paragraph summary, a comparison table, the recommended sequence for the next four to
six weeks (phases, their size, the maintainer's stops), what to stop doing, the smallest next step,
what you could not check, and the sources (URL and date read). Be candid, including about
uncomfortable conclusions. Keep it under about 2,500 words.

When done, reply with only: the path of the answer, its size in bytes, its SHA-256 and the
recommendation line.
