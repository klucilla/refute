# Strategic consult, 2026-12-06: where should Refute advance?

You are an independent, read-only strategic reviewer for Refute, an open-source falsification
framework ("agents propose, deterministic tests decide"). The maintainer (Klauber Lucilla, a
software engineer, not an astronomer, working alone with AI agents) asked: "it would be good for
Fable and you to decide where to advance". You are Fable. Your answer goes to the maintainer's
adviser, who will combine it with his own view and tell the maintainer.

## Material (read it yourself; do not trust this summary over the sources)

- The repository, read-only, at `/home/claude/refute` (detached at `47fed663`, the tip of `main`).
  Start with `ROADMAP.md` ("Current phase"), `CLAUDE.md`, `docs/STATUS.md`,
  `docs/plans/v0.5.21-charter.md`, `docs/plans/strategy-2026-12-05/` (the last strategic consult,
  2026-12-05), `docs/plans/direction-2026-11-30/`, `README.md`, and the TESS pack under
  `src/refute/packs/tess/`. Do not modify anything. Do not run anything that writes outside
  `/tmp`. No network from the shell is needed.
- The approval that opened the current phase: #218 comment 7456706960 (OPEN-V0521, 2026-12-06
  11:35 UTC). You can read it with `gh api repos/klucilla/refute/issues/comments/7456706960 --jq .body`.
  v0.5.21 "The visual side of `refute demo`": a self-contained HTML report and a six-scene
  animation from a real synthetic demo run, in English and Brazilian Portuguese; 7-day time box to
  2026-12-13 11:35 UTC; no real data.
- `/home/claude/consult-2026-12-06/reddit-post-pt.txt`: a Portuguese translation of a new
  r/ClaudeAI post (early December 2026) by the amateur whose earlier post (a TESS planet candidate
  found with Claude Code) inspired Refute. He reports a candidate seven-star system,
  TYC 7188-1606-1, and 244 systems of four or more stars, found by crossing his TESS multiple-star
  list with Gaia DR4 and the WDS; he lists the checks he ran to try to break it, publishes code
  (MIT) and a Zenodo preprint, and still calls it a candidate.
- The web: you may search and read freely. Every external fact you use must carry its URL and the
  date you read it.

## Context the maintainer gave

- He asked: "How does he manage to find things and we don't?" He wants the project to have a
  future, visibility, fewer approval stops, and to enter the scientific field as a reference in
  open source. He does not want to spend money (no paid cloud).
- The adviser's first reading (check it, do not adopt it): the amateur works on fresh data
  first (Gaia DR4 was released on 2026-12-02), uses established published methods instead of
  validating his own test, publishes candidates with stated limits (Refute's rules forbid calling
  exploratory output a candidate in public), and runs little process. Refute spent v0.5.13 to
  v0.5.19 calibrating its own odd/even test (#224) against gates that an independent review
  found almost unpassable even for a perfect test; #224 is paused.
- The adviser's proposed opportunity (check it): a phase "Gaia DR4 × TESS" in which Refute's TESS
  pack attacks the new Gaia DR4 transit-like candidates (reported as 362 new candidates in
  arXiv:2612.03385, per a 2026-12-04 summary) with dense TESS light curves, publishing which
  held and which broke as exploratory with declared limits, then confirming a part under a lock
  on candidates not used to choose the method. Cautions raised: Gaia data licence terms in
  `CLAUDE.md` (no redistribution in Zenodo records), the right-of-reply rule for negative
  results on papers, the TESS battery's limits label ('WEAKENED; does not meet D1, D2, D4, T2a'),
  and the phase rule (finish v0.5.21 first).

## The question

Where should Refute advance next, and in what order? Consider at least these paths, and add any
better one you find:

- **A.** Finish v0.5.21 (to 2026-12-13), then open "Gaia DR4 × TESS".
- **B.** Shorten or close v0.5.21 early and start "Gaia DR4 × TESS" now (first-mover value of
  fresh data vs. the cost of abandoning the showcase and the rules on closing a phase).
- **C.** Another target: for example replicating and attacking the amateur's own published
  claim (his code is public), Gaia DR4 astrometric exoplanet candidates, ExoFOP CTOIs, or
  something else that Refute can do with what it already has.
- **D.** A rule change that lets exploratory output be published as labelled candidates with
  stated limits (what it would cost under the rules, and what it would risk).

For the path you recommend, check feasibility against the repository and the web: what the TESS
pack can do today on real targets, what the candidates' public data and licences allow, how many
candidates plausibly have usable TESS coverage (an estimate with its basis is fine), what the
rules require (phase, charter, stops, right of reply, licence statements with sources), and what
a first visible result could be within about two weeks of agent work on one home PC.

## Required answer (in Brazilian Portuguese, at most about 1,300 words)

1. First line: `VERDICT: A`, `B`, `C`, `D` or a combination such as `A+D`, then one sentence.
2. Why, in short points, including what you checked and found false or uncertain in the
   adviser's reading.
3. The recommended plan: order, a rough schedule, and the first three concrete steps.
4. Risks and how to contain them (scientific, licence, reputation, process).
5. What would make you change the verdict.
6. Sources: each external fact with URL and date read.

Do not invent facts, identifiers, counts or dates; mark anything you could not verify as
unverified. Never describe any result as a confirmed discovery.
