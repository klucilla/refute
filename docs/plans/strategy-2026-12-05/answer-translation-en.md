# English translation of the strategic consult of 2026-12-05

Translated in block DT from [`answer.md`](answer.md) (14,869 bytes, SHA-256
`d6e50404225a01a85c254f7fec518554bc25ae02d6ac9aec4530799760a1086b`), which is written in Brazilian
Portuguese. Where they differ, the original prevails. Advice, not a verdict
([`RECORD.md`](RECORD.md)). Quoted titles, URLs, names and figures are kept as in the original.

---

Recommendation: release 0.5.20 this week (fixed demo, PyPI and Zenodo), leave #224 paused, do not
open v0.6, and spend the following weeks on: a one-page proportionality rule, the visual side of
the demo, and a small mathematics pilot by re-verification of certificates.

## Summary

Refute has two months of public life (repository created on 2026-10-07), 20 phases in the v0.5
line and **one** confirmatory result that survived (v0.5.6, Part B). Since then, seven phases in a
row (v0.5.13 to v0.5.19) produced records, not results; the last one spent 27 Codex rounds and
about 1.16 million Fable tokens to **not** run a measurement of 4 CPU-minutes. What a visitor finds
today is worse than the project deserves: `pip install refute` delivers 0.5.12 without the
`refute demo` that the README announces, and the README's status box still says that the last
phase was v0.5.12. No outside human has read or run anything (0 stars, 0 forks, 0 watchers). My
frank opinion: the bottleneck is no longer science or more rigor; it is that nobody can see what
already exists, and the confirmatory process costs a hundred times what it measures. So the order is
A, then F (short), then B, then a pilot of E in a format that does not allow the v0.5 pattern to
repeat. C and D stay out of this period.

## Comparison

| Option | Value for the goals | Time to something visible | Estimated cost | Risk | Success would be |
|---|---|---|---|---|---|
| **A.** Release 0.5.20 | High and immediate: fixes the README's broken promise | 2 to 3 days | 1 to 2 sessions, 2 Codex rounds, 1 comment of yours, 2 clicks (PyPI, Zenodo), negligible CPU | Low. Only risk: turning into a "phase" with a gate | `pip install refute && refute demo` works on a clean machine; README with current status |
| **B.** Visual side | High for outreach and YouTube; it is what sets it apart from LEO-Vetter and tess-vetter for lay people | 1 to 2 weeks | 4 to 6 sessions, 3 Codex rounds, 2 comments of yours | Medium: looking like marketing if the labels disappear | A single HTML report and a 6-scene animation generated from a real run of the demo, in PT and EN |
| **C.** Reopen #224 with LEO-Vetter | Low now. Does not solve #224 as written | 2 to 4 weeks | Dozens of rounds, a new dependency, first execution of third-party code, many stops | High: fourth attempt at the same point; GPLv3+ licence against Apache-2.0 | I do not see likely success in this format |
| **D.** v0.6 variable stars | Low to medium. Crowded field, requires calibration on real noise, no astronomer | 4 to 8 weeks | Similar to the v0.5 line | High: repeating v0.5 on another target | A calibrated classifier, which v0.5 did not achieve |
| **E.** Mathematics first | Medium to high if small: proves the engine is agnostic, with no noise and no exposure inventory | 1 week (pilot) | 3 to 5 sessions, 3 Codex rounds, 3 comments of yours, minutes of CPU | Medium: modest novelty; a field with strong players | N public certificates re-verified by Refute's own code, with a dossier |
| **F.** Process reform | High, but only if it fits on one page | 2 days | 1 session, 1 blind review (about 250 thousand tokens), 1 comment of yours | Medium: becoming "diet 5" with rounds of its own | A small confirmatory phase with 3 stops of yours and a cap of 5 Codex rounds |
| **G.** One human reader from the field | The highest credibility value per cost | 1 e-mail of yours | Zero tokens | Low: silence | An astronomer reads the F1 note (already done, DOI 10.5281/zenodo.24697706) and replies |

## Why this order

**A first.** Bangerth and Heister, in the classic study on open scientific libraries, say that
installation is the first contact and that packages that are hard to install lose a good part of
their users there; and that the software must at least "work", that is, do what it announces. Today
Refute fails this basic test because of a packaging detail. This also respects your preference for
fixing before moving on: the failure to fix is the demo, not #224.

**#224 stays paused, and C does not unblock it.** LEO-Vetter exists on PyPI (1.2.0, of 2026-07-29),
but it is GPLv3+ and Refute is Apache-2.0. More importantly: #224 requires the odd-even test, on its
own, to have a nominal false-alarm rate on real light curves. LEO-Vetter does not promise that; it
tunes the thresholds of the set on injected transits and scrambled light curves, as Kepler's
Robovetter did (completeness above 85 % and reliability above 98 % measured on simulated data).
Switching the engine would require changing the rule after the results are known. It is a legitimate
decision, but it is another question, and it does not fit in four weeks. The uncomfortable
conclusion: three rounds failed and Part B of v0.5.13 will probably never run as it was registered.
A short "change of question" record in the future is more honest than a fourth round.

**D repeats v0.5.** Variable stars mean classifying signals in real noise, with catalogues under
restricted licences (TESS-EB, Gaia) and nobody from the field in the project. It is the same
structure that consumed a month.

**E, but in a small version, different from the ROADMAP's.** Mathematics has what v0.5 lacked: an
exact verdict, no noise, no calibration, no "exposed" star. But the field changed in 2026. An OpenAI
model refuted an Erdős conjecture of 1946 in May; the Leiden Declaration calls for safeguards; and
Thomas Bloom summed up the problem: AI-generated solutions that nobody can check. There is already an
open library of counterexamples with certificates (count-ex-machina, by Suvrit Sra, 19 cases,
Apache-2.0, 8 stars in the copy I read) that invites third parties to re-run the verification. A solo
maintainer will not compete at **finding** counterexamples. But **independently re-verifying** public
certificates, with a verifier written from scratch, a lock, a dossier and a deterministic verdict,
is exactly "agents propose, deterministic tests decide", and it is cheap. It is the
`refute replicate` of mathematics. Honest limit: the novelty is modest, and I did not check whether
someone already does this systematically.

**F short, before any new confirmatory phase.** The lesson of v0.5.19 is in its own report: 92
blocking findings in 20 lock rounds for a measurement of minutes. A one-page proposal, with a single
blind review:
- The cost of preparation may not exceed a declared multiple of the cost of the measurement. If it
  does, the phase stops and you decide.
- Exposure: declared from the committed records, as a limit. No scan of the Drive, `.cache` or
  Zenodo.
- A cap of 5 Codex rounds per lock. Without convergence, there is no budget amendment: the
  measurement runs with the declared limit or does not run.
- Three stops of yours per phase: charter, lock, closing. Everything that is ready together goes in
  one comment.
- An engineering release is not a phase: no charter, no gate, no verdict label.

If this page is not approvable in one round, abandon it. The sequence below does not need any
confirmatory phase.

**B after A, before YouTube.** A large channel is a single shot. Whoever arrives needs to install in
one command, see something nice within a minute and find the limits written down. The animation
must be born from a real run of the synthetic demo, with "synthetic demonstration, method not
validated" on screen. Showing the use of AI openly is a strong point here: the section "How AI is
used here" already exists, and the AI disclosure rules of JOSS and pyOpenSci will require it anyway.

## What made similar projects credible

- **Vetters (Robovetter, LEO-Vetter):** a journal article with completeness and reliability measured
  on injections, and authors from the field. Refute does not have that and will not have it in six
  weeks.
- **Planet Hunters TESS:** more than 22 thousand volunteers, but the credibility came from the science
  team that vetted the top 500 events per sector and published 90 candidates with follow-up.
  Volunteers plus scientists, never volunteers alone.
- **Small scientific software:** usefulness, documentation written along with the code, easy
  installation and a cultivated community; and a niche not yet served.
- **JOSS:** requires more than six months of a public repository (for Refute, after 2027-04-07),
  evidence of use in research ("aspirational statements are not enough"), and a statement of AI use
  with confirmation of human review. **pyOpenSci** (draft policy of 2025-11-18) asks for code
  "reviewed by humans, that you understand, have tested and can maintain". Uncomfortable point: code
  written almost entirely by agents will have to answer to that. Start recording now what you
  yourself reviewed.

In short: what Refute lacks is not another phase, it is **an outside person**. An astronomer reading
the F1 note is worth more than any internal gate.

## Sequence for four to six weeks

| Week | What | Size | Your stops |
|---|---|---|---|
| 1 | **0.5.20** (engineering, not a phase): the bytecode fix as the v0.5.15 gate suggested, version, the README status box updated, tag, PyPI, Zenodo draft. In parallel, you send the F1 note to a reader from the field | 1 to 2 sessions | 1 comment (public text plus release); you publish |
| 1 to 2 | **Proportionality** on one page, one blind review | 1 session, a 2-day deadline | 1 comment |
| 2 to 3 | **Visual**: a self-contained `report.html` and a 6-scene animation from the demo; a Portuguese version; release 0.5.21 | 4 to 6 sessions | 2 comments (first prototype; public text plus release) |
| 4 to 5 | **Mathematics pilot**, exploratory, 7-day deadline: 3 to 5 public certificates re-verified by Refute's own verifier, read as data, without executing third-party code | 3 to 5 sessions | 3 comments (charter, report, public text) |
| 6 | **Decision**: present to the channel; choose between a full v0.7, an exploratory `refute check` or a pause of science | 1 conversation | 1 decision |

Total: about 8 approval comments in six weeks, against more than 400 comments on #218 to date.

If the pilot finds a discrepancy in a certificate, the right-of-reply rule applies: the author is
told privately before any public text.

## What to stop doing

- Rounds on #224 and any exposure inventory on the Drive or `.cache`.
- Numbering everything as v0.5.x with a gate and a label. Engineering goes out as a simple release.
- Amendments that raise the Codex budget in the middle of a phase. A blown cap is a stop.
- Fable gates for work with no scientific verdict.
- New process documents beyond the single page.
- Opening v0.6 or Refute@Home.
- Measuring success by stars. The six-week goal is: one outside person ran the demo and one person
  from the field read the note.
- Submitting to JOSS, pyOpenSci or RNAAS in this period.

## The smallest next step

A comment of yours on https://github.com/klucilla/refute/issues/218 with three items:

1. `RELEASE-0520`: authorized as engineering work outside a phase: the bytecode fix tracked in #59,
   version 0.5.20, the README status box updated, one stop for the public text and the release.
2. #224 stays paused; v0.6 is not opened; no confirmatory phase opens before item 3 is decided.
3. A one-page proportionality draft is authorized, with one blind review (purpose, 1 session, about
   250,000 tokens).

And, outside GitHub, choose a name from the field to receive the F1 note.

## What I could not check

- I did not run code, tests or the demo; I read records.
- I read in full the v0.5.15 and v0.5.19 reports; of v0.5.6, v0.5.13, v0.5.14, v0.5.16, v0.5.17 and
  v0.5.18 I read the ROADMAP records and excerpts. Of `two-lanes-proposal.md` I read only the state
  (lanes on hold, PD3-HOLD).
- I did not find the animation prototype of 2026-11-28 in the repository.
- The 34 views in 14 days and the YouTube channel came from the prompt.
- Whether the current rules allow a release outside a phase with the lanes on hold: I understand
  they do under working mode v0.3, but the decision is yours.
- The compatibility of GPLv3+ with Apache-2.0 in the case of an optional dependency was not analysed
  legally.
- Several web pages came as copies stored by the tool, dated before today; I give each one below. The
  current state may have changed.
- I did not confirm whether a systematic service of independent re-verification of counterexamples
  already exists.
- The costs in sessions and tokens are my estimates, from the recorded cadence.

## Sources

**Repository** (`2ca997d3`, read on 2026-12-05): `ROADMAP.md`, `CLAUDE.md`, `README.md`,
`docs/STATUS.md` (part 1), `docs/reports/v0.5.15-report.md`, `docs/reports/v0.5.19-report.md`,
excerpts of the other reports, `docs/gates/v0.5.15-review.md`, `docs/plans/direction-2026-11-30/`
(strategy review and record), `docs/plans/refute-demo-proposal.md`,
`docs/plans/process-diet-3-impl/` (limits and hold), `pyproject.toml`.

**GitHub and PyPI** (2026-12-05): `gh api repos/klucilla/refute` (0 stars, 0 forks, 0 watchers,
created on 2026-10-07, 40 open issues, #218 with 406 comments; 5 releases);
https://pypi.org/pypi/refute/json (only 0.5.12, of 2026-11-27).

**Web** (consulted on 2026-12-05; in parentheses, the date of the copy when the tool gave it):
- JOSS, submission: https://joss.readthedocs.io/en/latest/submitting.html (copy of 2026-12-04)
- pyOpenSci, AI policy (draft of 2025-11-18):
  https://deploy-preview-893--pyos-website.netlify.app/blog/generative-ai-peer-review-policy (copy
  date not given)
- LEO-Vetter on PyPI: https://pypi.org/project/leo-vetter/ (copy of 2026-11-26)
- tess-vetter on PyPI: https://pypi.org/project/tess-vetter/ (copy of 2026-11-10)
- Kepler's Robovetter, Thompson et al.: https://arxiv.org/abs/1710.06758 (copy of 2026-10-07)
- Planet Hunters TESS II, Eisner et al.: https://arxiv.org/abs/2011.13944 (copy of 2026-10-07)
- Bangerth and Heister, "What makes computational open source software libraries successful?":
  https://www.math.colostate.edu/~bangerth/publications/2013-software.pdf (copy of 2026-09-24)
- "GPT, the Counterexample Machine", S. Sra: https://arxiv.org/abs/2608.29595 (copy of 2026-10-25)
- count-ex-machina: https://github.com/suvrit/count-ex-machina (copy of 2026-10-15)
- Science News, Erdős conjecture and the Leiden Declaration (2026-06-08):
  https://www.sciencenews.org/article/ai-guardrails-erdos-math-problem
- On LEO-Vetter tuning its thresholds on injections and scrambled light curves, I used the review of
  2026-11-30 stored in the repository, which cites https://arxiv.org/abs/2509.10619; I did not
  re-read the article today.

Nothing was written to the repository or to GitHub.
