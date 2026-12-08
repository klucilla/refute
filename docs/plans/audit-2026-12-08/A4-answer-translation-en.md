# General audit of 2026-12-08, A4 (strategy): the answer, English translation

Translated by the agent from [`A4-answer.md`](A4-answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `e88489465b7edc7a6e660fd42b25c1eca617e21c166f52f449b7c80848508a42`). The original
prevails. Findings are inputs, not decisions (DECISIONS-2026-12-08, #218 comment 7505499448,
item 1); not a verdict of Refute, not a rerun. Numbers, paths, links and code are copied as written;
decimal commas become decimal points and the thousands separator "." becomes ","; the unit "ua"
becomes "au".

---

VERDICT: the chosen direction (replicating TYC 7188-1606-1) is right and is the best chance of
winning the first outside reader, but the plan has two concrete holes: the place where the
third-party code would run no longer exists, and the public promise about "gravitational binding"
depends on a script not yet published.

## Findings

**P0-1. The plan's VM has been decommissioned.** The consult of 06/12 foresees a "clean VM"
(`docs/plans/consult-2026-12-06/answer-translation-en.md`, section 2). Issue #135 ("Decommission the
Refute VM") closed on 2026-11-28. `src/refute/packs/ml/sandbox.py` (header) refuses third-party
code, and `docker_backend.py` only runs on the VM. Without deciding this, the phase stops at the
first stop.

**P0-2. A public promise outside the record and dependent on the author.** In the author's issue #1
(07/12), the maintainer promised a test of "whether the published test can decide the binding" and a
result "before the end of December". DIRECTION-2026-12-06 (#218, comment 7458339152, item 3) says
only "never whether the stars are bound". The last comment of #218 is of 06/12 18:36Z, so the
widening is not recorded.
- The author's README lists 0.17 km/s, the masses and the cases 1.3 and 0.6 km/s as coming from
  "a run whose script is missing".
- On 08/12 there is no `check1/` folder in their repository.

**P1-3. The byte-identity trap.** The author reports 55 identical files on their laptop. On another
CPU, numpy and scipy may differ in the last digits. Refute itself has already seen this (finding F-1
of v0.5.11, #218, comment 7149778857, item 3). Locking "equal bytes" may produce a false
`NOT_REPRODUCED` against an amateur.

**P1-4. Circularity.** `dr4-multiples check` and `reproduce` are the author's self-checks. If Refute
only runs these commands, `REPRODUCED` will mean only "their script says OK".

**P1-5. Ambiguous statistic of the chance test.** The post says "no similar system in 16 repeats"
(`reddit-post-pt.txt`). The README says "5 strangers passed in 16 runs, about 0.3 per search". They
may be different quantities; I did not check. `selection/PREREG.md` is in Russian, with a summary in
English. A seed tolerance cannot be fixed without fixing which statistic.

**P1-6. The papers engine does not serve as it is.** `packs/ml` was made for ML papers. Issues #159,
#160 and #161 are still open, and 4 of 5 papers of v0.3 gave `INCONCLUSIVE` because of Refute's own
limits.

**P1-7. Still zero outside readers.** 0 stars, 0 forks, 0 watchers (API, 08/12). Criterion 4 of
v0.5.21 is pending. The F1 note waits for "a reader from the field" (`ROADMAP.md:426`). Pavel is
today the only outside person engaged.

**P2-8. Gaia DR4 × TESS is still weak.** The authors of arXiv:2612.03385 have already used TESS and
saw repeated dips in 155 of the 362 candidates. The metadata census is cheap and should decide.

**P2-9. #224 "paused" with no date.** The strategy of 05/12 already suggested a short "change of
question" record.

## Improvements designed

**(a) Phase "Replicate: TYC 7188-1606-1"**: a charter of up to 150 lines, 5 blocks, 5 Codex rounds,
3 stops.

Claims to lock, on the author's commit pinned by SHA and the Zenodo DOI:

1. **C1, numbers.** A Refute comparator, written from scratch, re-reads the 54 numbers from the
   published files. Tolerance: the precision printed in the preprint.
2. **C2, re-execution.** `reproduce` in a clean environment. Non-figure files compared numerically
   (integers, texts and counts exact; floats with a relative tolerance fixed beforehand, for example
   1e-9). Byte identity only as information. Figures are left out.
3. **C3, selection.** 244 systems and 501 members from the offline cache. `--fresh` is left out (it
   queries the live Gaia archive).
4. **C4, robustness.** K new seeds, list committed beforehand, statistic copied from their PREREG,
   tolerance fixed beforehand.
5. **C5, decidability**: only if `check1/` exists on the lock date. If it does not exist, "not
   assessed: artifact missing" is recorded, with no verdict.

How to treat the binding without deciding it (C5):
- **Deterministic grid, no probability.** The light fraction of D was never measured, so any "how
  often it flips" depends on an invented prior.
- **Outputs:** the cases 0.6 and 1.3 km/s reproduced; the critical value of D's light fraction at
  which the velocity difference equals the escape velocity; the ranking of the inputs by finite
  difference.
- **Allowed sentence:** "the published comparison does or does not change sign within the published
  ranges". **Forbidden:** "bound", "not bound", probability of binding.
- **Structural limit to declare:** the escape velocity with projected separation is an upper limit,
  and the velocity in the plane of the sky is a lower limit. The test can at most exclude, never
  demonstrate. The distance error (0.33 pc) is about ten times the separation (0.03 pc), according
  to their README.
- **Honest pre-registration:** the author already says that 0.89 lies between 0.6 and 1.3. The
  expected result is known and must be stated in the lock.
- I checked by hand: √(2·GM☉·2.9/6450 au) gives 0.89 km/s, and GM₁M₂/s gives about 4.6e35 J (they
  publish 5e35).

Where to run the third-party code: I recommend a GitHub-hosted runner:
- A separate, disposable public repository, `workflow_dispatch`, `permissions: {}`, no secret.
- Installation with network; execution in `docker run --network none`.
- Artifacts: only hashes, the comparison JSON and logs. No Gaia row (CC BY-NC 3.0 IGO).
- It is an ephemeral, free VM, outside the maintainer's PC and outside Refute's CI.
- Alternative: rebuild the Hyper-V VM. It requires Administrator steps by the maintainer; by the
  history of WP6, days.
- In both cases the stop of "first execution of third-party code" applies.

Risks:
- The author changing the repository (pin SHA and DOI).
- Holidays.
- Looking like an attack on an amateur (the result goes to them first; right of reply).
- Runner image not pinned (record the version; the numerical tolerance covers it).

**Size:** charter 1 block; trial with a synthetic fixture and comparator 1; execution 1; report and
dossier 1; slack 1.

**(b) Afterwards.**
1. A second replication by invitation: an issue template "replicate my claim", for AI-assisted
   amateur work with a `reproduce` command. It is the niche in which Refute has an audience and an
   engine.
2. Gaia × TESS decision by the census (the consult's threshold: about 30 with SPOC 2 min).
3. Reserve: the mathematics pilot of 05/12.

Do not reopen #224 nor open v0.6.

**(c) Publication and community.**
- **End of December:** sealed dossier and a Zenodo draft (without Gaia data). Answer on issue #1 and
  in the Reddit thread, after the author has seen it.
- **January:** a post in the "Showcase" category of the OpenAstronomy forum (it exists, 9 topics;
  activity not checked).
- **RNAAS:** only as a joint note with the author, and after a reader from the field. Up to 1,500
  words, one figure or table, no peer review, no fee, with a declaration of AI use.
- **JOSS:** not before 2027-04-07 (six months public), and it requires evidence of use in research.
  This replication, cited by the author, would be the first.
- **ReScience C:** free and of the right kind ("reproduction"), but it does not say whether it
  accepts an unreviewed original.

**(d) Stop doing.**
- Rounds in #224.
- Forcing `packs/ml` in this phase.
- Promising dates in public before the charter.
- Any sentence about binding.
- `--fresh` on the Gaia archive.
- Budget amendments.
- Measuring success by stars.
- Submitting to a journal in December.

## Next steps

1. **Today:** one line in #218 recording the widening agreed in issue #1 (C5 conditional on
   `check1/`) and the choice of the execution place.
2. **By 13/12:** close v0.5.21. Invite Pavel or a reader of the thread for criterion 4.
3. **13 to 15/12:** charter, license record in `sources/`, reading of the PREREG (which statistic)
   and trial of the comparator.
4. **15 to 20/12:** lock (C1 to C4; C5 if the script exists), stop of first execution, single
   execution.
5. **20 to 27/12:** report. Result to the author before any public text. Metadata census as an
   exploratory item.
6. **Early January:** dossier on Zenodo (the maintainer publishes), public answer, OpenAstronomy
   post, decision on step (b) and a short record closing #224 as "change of question".

## What I did not verify

- I did not run any code; the `.venv` does not exist here.
- Issue #1 was read through the tool's summary, not literally. I did not read the Zenodo preprint,
  the `PREREG.md` or the author's `docs/USAGE.md`.
- The main page of their repository (stars, commits) was blocked by a limit of the reading tool. I
  used the raw README and the API listing.
- Size of the raw cache and whether it fits on a hosted runner.
- GitHub Actions terms for this use.
- Whether RNAAS accepts an author without affiliation and the replication of a preprint.
- Recent activity of the OpenAstronomy forum.
- Release of DR4: the ESA pages came as an old copy or with text in the future. I confirmed 02/12
  only through news titles (CNES, Observatoire de Paris) and through arXiv:2612.03385.

## Sources

**Repository `71b0a1a2` (read on 2026-12-08):**
- `docs/plans/strategy-2026-12-05/`
- `docs/plans/consult-2026-12-06/` (answer, record, `reddit-post-pt.txt`, `sources/licenses.md`)
- `docs/plans/v0.5.21-charter.md`
- `docs/reports/v0.5.6-report.md` (Part B: `SURVIVED`, p = 4.7e-05, under the limits label)
- `src/refute/packs/ml/sandbox.py` and `docker_backend.py`
- `docs/validation/v0.5.13/triage-2026-11-27/README.md`
- `ROADMAP.md:426`
- `docs/cli.md`

**GitHub API (2026-12-08):**
- #218, 415 comments: 7458339152, 7442130282, 7448410810, 7456706960, 7462633014, 7149778857
- Issues #135, #159, #160, #161, #224
- `repos/klucilla/refute`

**Web (read on 2026-12-08, unless stated):**
- https://github.com/ipaulsmith/tyc7188-gaia-dr4-search/issues/1
- https://raw.githubusercontent.com/ipaulsmith/tyc7188-gaia-dr4-search/main/README.md
- https://api.github.com/repos/ipaulsmith/tyc7188-gaia-dr4-search/contents/
- https://arxiv.org/abs/2612.03385 (copy of 2026-12-04)
- https://www.cosmos.esa.int/web/gaia/release (copy of 2026-10-26)
- https://www.cosmos.esa.int/web/gaia/data-release-4
- https://cnes.fr/en/node/2995 and https://observatoiredeparis.psl.eu/gaia-dr4-66-months-of.html
  (search titles only)
- https://journals.aas.org/research-notes/
- https://journals.aas.org/article-charges-and-copyright
- https://journals.aas.org/author-llm-guidelines (copy of 2026-12-07)
- https://joss.readthedocs.io/en/latest/submitting.html (copy of 2026-12-07)
- https://rescience.github.io/faq/ (copy of 2026-12-07)
- https://community.openastronomy.org/

Nothing was written in the repositories or on GitHub.
