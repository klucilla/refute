> **English translation** of `strategy-review-answer.md` (Brazilian Portuguese, stored unchanged in
> this folder; SHA-256 `cf5d159cc3d7f8bce12e94ce64bdbd600e3e5d84b4bb9b87b8d0c8655f23b2f1`).
> Translated by the agent on 2026-11-30 under block BY (#218). The original is the record; where
> the two differ, the original prevails. Quoted English passages in the original are kept as
> written. Its facts are the reviewer's, as of 2026-11-30, and were not checked again here.

## 1. Executive summary

- Refute has an audit engine that works (lock, drand draw, dossier, `verify`) and **one** real
  confirmatory result (v0.5.6, Part B). It has no validated method and no external user.
- The line of battery version 5 spent 4 phases in 7 days without reaching calibration. The v0.5.14
  draft has, by its own numbers, a low chance of passing #224 (I estimate ≤ 10 %) and uses up DEV-T's
  last new stars.
- The project drifted from "an audit layer for science done by agents" to "recalibrating a TESS
  vetter alone", a field where LEO-Vetter and exoVetter already exist, calibrated by astronomers.
- **I recommend:** not opening v0.5.14; closing #224 as a published finding (a note + Zenodo);
  delivering `refute demo` and packaging v0.5.6 as a showcase; adopting the two lanes to lighten
  the process.
- The limit of this analysis: I read the records, did not run code or recompute results; I read
  phases v0.5.7, v0.5.8, v0.5.10 and v0.5.11 only through the ROADMAP table.

## 2. Where the project is

**Delivered and usable today**

| What | Evidence |
|---|---|
| A package on PyPI, version 0.5.12 (the only version published there) | pypi.org/pypi/refute/json, read on 2026-11-30 |
| 5 GitHub releases: v0.1.0, v0.2.0, v0.4.0, v0.5.0, v0.5.12 | `gh api repos/klucilla/refute/releases` |
| Zenodo: the software DOI 10.5281/zenodo.23301000; v0.4's dossiers (23898648); v0.4's reproduction files (23874043); v0.5.8's data (24485272) | `README.md`, `calibration/v0.4/results/README.md`, `docs/validation/v0.5.8/zenodo/README.md` |
| A CLI with 14 commands, among them `lock`, `verify`, `replicate`, `discover`, `calibrate`, `check-dossier` | `src/refute/cli.py` |
| `refute replicate` ran end to end on 5 ML papers (v0.3): 1 with every claim REPRODUCED, 3 only INCONCLUSIVE through a limitation of Refute, 1 with a reply period | `calibration/v0.3/main/gate/README.md` |
| `refute discover` ran end to end (v0.4): 2 controls and 3 cases with a sealed dossier; the 3 cases received "SERIOUS OBJECTIONS" from the independent review | `calibration/v0.4/results/report-4.md` |
| **One confirmatory claim that survived** (v0.5.6, Part B): 300 TOIs drawn by drand after the lock; events REFUTED on the TOI's own signal in 17 of 150 TFOPWG FPs against 1 of 150 confirmed planets, p = 4.7e-05 | `docs/reports/v0.5.6-report.md`, tag `v0.5.6-partb-lock` |

**The caveats of that best result** (same report): it is agreement with TFOPWG, not independence;
108 of 150 planets and 93 of 150 FPs were INCONCLUSIVE; the battery carries the label 'WEAKENED; does
not meet D1, D2, D4, T2a'. I found no Zenodo record of v0.5.6's own.

**Promised and not delivered**

- A validated method: everything is `method_status: not_validated`; the self-claims of v0.1 and v0.2
  failed (`README.md`).
- v0.5's targets D1, D2, D4 and T2a: not met after three correction rounds
  (`docs/reports/v0.5.6-report.md`).
- A calibrated battery version 5: it does not exist. Part B is blocked (`ROADMAP.md`, "Current
  phase").
- `refute demo` and `refute check`: a proposal only, no code (`docs/plans/refute-demo-proposal.md`).
- v0.6 (variables), v0.7 (mathematics), v0.8 (Refute@Home), v1.0: horizon only (`ROADMAP.md`).
- Community: 0 stars, 0 forks, 0 watchers (`gh api repos/klucilla/refute`, 2026-11-30).

**The public picture today** is the notice in `README.md`: the last phase "gate `REFUTED`". The
v0.5.6 result does not appear on the front page.

## 3. The cost of the current path

**What has already been spent on version 5**

- 4 phases (v0.5.10 to v0.5.13), all closed "with declared limits (gate `REFUTED`)", from
  2026-11-24 to 2026-11-30 (`ROADMAP.md`, "Closed phases"). The specification's draft came out in
  v0.5.9.
- In those 7 days: 522 commits (`git log`) and 250 comments on #218 (`gh api`).
- v0.5.13 alone: 10 charter amendments, with 8 revisions of amendment 2; 102 Codex rounds; a
  journal of 6,038 lines (`docs/reports/v0.5.13-report.md`; `docs/plans/v0.5.14-charter.md`, section
  9; `docs/validation/v0.5.13/log.jsonl`).
- Local CPU: 30,091 CPU-s, about 8.4 CPU-h. The cost is not the machine; it is your attention and
  the use of the AI plans.
- Real data read by version 5: one panel of 40 stars. No calibration.

**The whole v0.5 line:** 14 phases in 4 weeks (2026-11-03 to 2026-11-30). Gates: 1 `SURVIVED`
(v0.5.6), 3 `WEAKENED`, the rest not approved, paused or `REFUTED`.

**The repository:** 5,238 files and 390 MB in `docs/`, against 126 files in `src/` (`git ls-files`,
`du`).

**Why v0.5.14 is unlikely to pass** (the first two items are from the draft itself, section 14)

- Rule D3 (a) fails the class with a single lost slot; the chance that 40 new stars lose none is 13
  to 17 %.
- The quiet class's red control, with honest noise, sits between 897 and 950 against the minimum
  of 937.
- My calculation: with the 3-sigma threshold, the nominal rate is 2.7 per 1,000. A perfectly
  calibrated F1 gives "at most 3 of 1,000" about 71 % of the time per class, and 51 % in both,
  assuming independent cases.
- Together: below a 10 % chance of #224 passing, even if correction 5 works.
- Branch A uses DEV-T positions 121 to 287 and "there is no third walk" (section 4). If it fails,
  that pool's new stars are gone.
- Branch A's calendar "has no slack" (section 10).

**Estimate for the current path** (my judgement, from the recorded cadence)

- **Until Part B is attempted:** 3 to 6 weeks. After v0.5.14 come, in branch B, a rule change with
  a blind review and a new measurement; then Part B's charter, with #230, #225 and #195 pending.
- **Until the first real use** (a pilot, a pre-registered acceptance, a lock, an independent claim):
  6 to 10 weeks at today's pace.
- **Chance of getting there with the targets met by the end of January:** below 20 %.

**The underlying point.** F1 is LEO-Vetter's OE_box (`docs/plans/v0.5.11-spec.md`, section 4). #224
requires that this test, alone, have a nominal rate on real curves. LEO-Vetter does not do that: it
tunes the set's thresholds on about 62 thousand injected transits and 16 thousand scrambled curves.
The decision of 2026-11-23 was already to calibrate the set; #224 went back to requiring
calibration per test.

## 4. Options

| Option | What you gain | Time | Cost | Main risk |
|---|---|---|---|---|
| A. v0.5.14 as it is | At best, one calibrated test (F1); more likely, an infeasibility record | 7 days, a likely extension | Similar to v0.5.13: about 100 Codex rounds, 2 to 3 Fable reviews, dozens of approvals | Less than 10 % success; burns the last new stars |
| B. Publish the negative finding and reorient | A DOI and a short note; #224 becomes a result, not a pending item | 3 to 5 days | 1 Codex round, 1 reading by you, no new execution | Modest novelty; an author with no affiliation in the field |
| C. An end-to-end demonstration | Something a visitor runs in 30 s, plus v0.5.6 as a showcase | 1 to 2 weeks | New code in `src/` (your stop); 2 to 3 Codex rounds | Looking like marketing if the labels disappear |
| D. Simplify the process | 3 to 4 stops of yours per phase, not dozens | 2 to 3 days, with 1 blind review | 1 Fable review, about 300 thousand tokens | Loosening what protects the claims |

**A. Continue.** The design is careful and E1 is cheap. But the draft's question 1 ("are the limits
attainable together?") already has a likely answer in the records: stage A found no ν₀, and the
blind review wrote that "an honest noise level alone costs the quiet red gate". Continuing is paying
for another v0.5.13 to confirm that.

**B. Publish the negative.** The finding: OE_box read as a 3-sigma rule rejects 51 and 79 of 1,000
null cases on 40 real stars, against about 3 expected; in 50 of the 51 quiet failures the excess
appears on the detrended curve and in only 5 on the raw one (`docs/reports/v0.5.13-report.md`;
`docs/validation/v0.5.13/step3/bm/bo2-report.md`).
- It is Refute's detrender and implementation. LEO-Vetter's code was never run, so the note cannot
  state anything about it.
- The effect is known qualitatively (Pont 2006; Hippke 2019, cited in the draft). The contribution
  is the measurement, with an auditable record.
- **RNAAS:** accepts null results; up to 1,500 words and one figure or table; no peer review; no
  fee. The AAS requires declaring LLM use, and AI cannot be an author.
- Before RNAAS, ask someone in the field to read it. The note is a good reason to write to an author
  of LEO-Vetter; you are the one who sends.

**C. Demonstration.** Two pieces that already exist halfway:
- `refute demo`: a ready proposal, synthetic data, offline, 30 s, no new science.
- v0.5.6, Part B, as "what Refute does": a page, a reproduction command and a Zenodo record of its
  own.
- I do not recommend creating a new mode now, such as replicating published planet parameters:
  that is another front of 2 weeks or more.

**D. Process.** What jams is not the rigour of the claims, it is applying it to everything.
- **Keep:** deterministic verdicts; lock before revealing; order proved by a push; hidden data
  untouched; nothing tuned to pass; scientific facts with source and date; a human publishes and
  submits; never "confirmed discovery"; tests without network; zero coverage is INCONCLUSIVE; the
  deletion, privacy and machine rules; the right of reply.
- **Remove or lighten:**
  - the CPU and byte meter per `gh` and Codex call. The accounting criterion failed v0.5.13 for a
    late record, in a phase that spent 8 CPU-h;
  - the verdict vocabulary in an engineering phase: "done" or "not done", and `REFUTED` only for
    claims;
  - the blind review of a cap amendment;
  - limits labels repeated in full in every document;
  - exit criteria in conjunction with zero tolerance.
- The text already exists: `docs/plans/two-lanes-proposal.md`. Under the current rules, a rule
  change needs a blind review before it takes effect.

**Positioning.** The space "verifying what agents produce" is heating up:
- POPPER (Stanford, 2025) has agents design falsification experiments with type I error control;
- ReplicationBench measured agents replicating astrophysics papers, with about 22 % success for the
  best model;
- a 2026 position paper argues for judging agents' claims by their surviving attempts at refutation;
- NeurIPS 2026 has a workshop on verification in the era of AI scientists, on 12 December.

On the vetters' side: LEO-Vetter (91 % completeness and 97 % reliability on simulated data),
exoVetter (PASP 2026, tested on 324 thousand curves with Kepler as ground truth), TRICERATOPS (false
positive probability) and tess-vetter (21 checks, BSD licence, with a flow for agents).

Refute's differentiator is not a better test. It is the hashed pre-registration, the blind draw,
the dossier and the public history of failures.

**Where a result can appear**
- Zenodo: no barrier; you publish.
- RNAAS: the F1 note.
- Agents-and-verification workshops, in the 2027 cycle: a method report. I did not confirm
  deadlines.
- JOSS: only with at least 6 months of public history, that is, from April 2027 on, and it asks for
  evidence of use.

## 5. Recommendation (2 to 4 weeks)

**Path: B, then D and C. Not A.**

- **Week 1.** Close #224 as a finding: a note of up to 1,500 words and a Zenodo draft with the
  panel's records, only with what is already committed. No new execution. In parallel, a blind
  review of the two-lanes text.
- **Week 2.** `refute demo` through the engineering lane. The 6-scene animation comes later.
- **Weeks 3 and 4.** A page and a Zenodo record of v0.5.6, Part B, as a showcase, with the labels
  visible. A README with what works at the top. Only then decide whether to use exoVetter or
  LEO-Vetter as external comparators (your stop, with the licence recorded).

**The first step, tomorrow.** A comment of yours on #218
(https://github.com/klucilla/refute/issues/218) with four items:
1. The draft `docs/plans/v0.5.14-charter.md` is not approved and stays as a record.
2. #224 stays open and unmet. No limit changes and no rerun is authorized.
3. A one-page charter is authorized for the package "F1 note + Zenodo draft": no scientific
   execution, 1 Codex round, 1 stop (your reading before publishing).
4. 1 blind review (1 Fable agent) of the two-lanes proposal is authorized.

**On "correct first, then go on".** That preference was honoured four times in a row and each
correction opened another. Correcting, here, is declaring what was measured and taking F1 off the
critical path.

**What NOT to do**
- Do not open v0.5.14 as it is, nor spend DEV-T positions 121 to 287.
- Do not relax #224's limits silently. Any change is a new rule, declared as made after the
  results.
- Do not submit to RNAAS before a reading by someone in the field. No automatic submission.
- Do not state anything about LEO-Vetter's code, nor call v0.5.6 a validation.
- Do not open v0.6, v0.7 or Refute@Home now.
- Do not create a new meter, ledger or label.

## 6. Sources

**Web (all read on 2026-11-30)**
- LEO-Vetter, Kunimoto et al.: https://arxiv.org/abs/2509.10619 and
  https://arxiv.org/html/2509.10619v1 (OE_box > 3; thresholds tuned on injected and scrambled TCEs).
  I read about 200 thousand of the page's 334 thousand characters.
- RNAAS, preparation guide: https://journals.aas.org/research-note-preparation-guidelines
- RNAAS, scope: https://journals.aas.org/?p=321
- AAS, AI use by authors: https://journals.aas.org/author-llm-guidelines
- JOSS and generative AI: https://blog.joss.theoj.org/2026/01/preparing-joss-for-a-generative-ai-future
- POPPER: https://arxiv.org/abs/2502.09858
- "Sound Agentic Science Requires Adversarial Experiments": https://arxiv.org/abs/2604.22080
- ReplicationBench: https://arxiv.org/html/2510.24591v2
- The NeurIPS 2026 workshop: https://neurips.cc/virtual/2026/workshop/137492
- TRICERATOPS: https://arxiv.org/abs/2002.00691
- exoVetter (arXiv 2610.32949):
  https://astrobiology.com/2026/11/01/exovetter-and-a-tess-exoplanet-transit-search-of-kepler-stars-as-ground-truth/
- tess-vetter: https://pypi.org/project/tess-vetter/
- Refute on PyPI: https://pypi.org/pypi/refute/json

**Repository (commit 451e93a9)**
- `README.md`, `CLAUDE.md`, `ROADMAP.md`, `docs/STATUS.md`
- `docs/reports/v0.5.6-report.md`, `v0.5.9-report.md`, `v0.5.12-report.md`, `v0.5.13-report.md`
- `docs/plans/v0.5.14-charter.md`, `v0.5.13-charter.md`, `v0.5.11-spec.md`,
  `refute-demo-proposal.md`, `two-lanes-proposal.md`, `next-phases-2026-11-24.md`,
  `research-2026-11-23/`
- `docs/validation/v0.5.13/step3/bm/bo2-report.md`, `docs/validation/v0.5.8/zenodo/README.md`,
  `docs/data-publication.md`
- `calibration/v0.3/main/gate/README.md`, `calibration/v0.4/results/README.md` and `report-4.md`
- `src/refute/cli.py`
- Issues #218 (comments 7281328672 and 7283752079) and #224; the list of open issues and of
  releases through `gh api`.

**From the user's memory (not from the repository)**
- The goal of entering the scientific field and being a reference in open source.
- The decision of 2026-11-23 to calibrate the set, as the Robovetter and LEO-Vetter do.
- The preference "correct first".
- The plan of a demo with an animation and the RNAAS note after v0.6.
- The fact that the maintainer works solo, with no astronomer.
- I found no instruction aimed at agents in the memory.

No file was created or changed, and nothing was changed on GitHub.
