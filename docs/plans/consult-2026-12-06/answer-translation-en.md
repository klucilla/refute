# Strategic consult of 2026-12-06: the answer, English translation

Translated by the agent from [`answer.md`](answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `cdd9fe8ddd024412b993e6701186b889bac52dde962355ff7d47ec040c89e398`). The original
prevails. Advice only: not a verdict of Refute, not a rerun. Stored in block DY of v0.5.21
(DIRECTION-2026-12-06, #218 comment 7458339152, item 1). Numbers, paths, links and code are copied
as written; decimal commas become decimal points and the thousands separator "." becomes ",".

---

VERDICT: A+C — finish v0.5.21 as approved and then open a short `refute replicate` phase on the
amateur's published claim (TYC 7188-1606-1); "Gaia DR4 × TESS" only after a feasibility census,
and not D.

## 1. Why (what I checked)

**The adviser's reading, point by point**

- **"Fresh data first": confirmed.** The ESA page lists DR4 for 2026-12-02, and his repository has
  commits of 4 and 5 December.
- **"Published methods": confirmed.** The README uses the rule of El-Badry et al. (2021) and the
  limit of Mardling and Aarseth (2001).
- **"Little process": partly false.** His repository has `selection/PREREG.md` with a checksum,
  `SHA256SUMS`, injection and recovery, a chance test, a list of limits and a command
  `dr4-multiples reproduce` (about 59 minutes, no network). The process exists, but it is
  proportional to the measurement.
- **Main difference, which the adviser did not mention:** his question is answered by
  cross-matching catalogues, without validating a detector on real noise. That is what Refute
  spent the v0.5 line on.
- **"He finds things": uncertain.** According to the README, the list of 244 is an automatic
  selection and only the two top systems were checked one by one. No one independent has verified
  anything.
- **"#224's gates almost impassable": confirmed in the record.** A perfect F1 would pass the real
  panel about 7 % of the time (`docs/plans/direction-2026-11-30/gates-review-answer-translation-en.md`).
- **"The rule forbids calling it a candidate": true, but it does not prevent publishing.** v0.5.6
  part A and v0.5.9 went public with the `exploratory` label.

**The "Gaia DR4 × TESS" opportunity is weaker than it looks**

- The number 362 checks out (arXiv:2612.03385: 448 new sources, 86 excluded).
- **The advantage of arriving first no longer exists.** The authors themselves looked at TESS for
  358 of the 362 and saw repeated dips in 155, with QLP and TGLC light curves (from full-frame
  images).
- **Today's TESS pack does not read those data.** `src/refute/packs/tess/adapter.py` reads only
  SPOC 2-minute light curves and pixels. The candidates are G<15 sources with no TOI or CTOI, which
  rarely have a 2-minute target.
- **How many would have usable coverage:** my estimate is from a few to a few dozen (not verified).
  I did not query MAST or the Gaia archive, also so as not to expose targets outside a charter.
- **Reading full-frame images** would need a new adapter in `src/` and a battery never measured at
  that cadence.
- **The periods are fragile:** only 52 candidates have an adopted period that agrees with Gaia to
  0.1 %, and the paper calls the Gaia periods preliminary.
- **The expected result is poor.** With the battery 'WEAKENED; does not meet D1, D2, D4, T2a',
  v0.5.6 part A gave 82 and 91 INCONCLUSIVE out of 120. The output would be a table that is almost
  all INCONCLUSIVE about candidates from a Gaia team.

**The other options**

- **B loses on both sides.** v0.5.21 opened today with a cap of 5 blocks, and the diagnosis of
  2026-12-05 still holds: 0 stars, 0 forks (`gh api`, today).
- **C (replicating the amateur) is what Refute already knows how to do.** `refute replicate` has
  existed since v0.3, with its own vocabulary (`REPRODUCED`, `FRAGILE`, `NOT_REPRODUCED`), and does
  not depend on the TESS battery or on #224. The author invites scrutiny, the code is MIT and the
  results CC BY 4.0. The audience is the community Refute was born from, and that brings the
  "outside person" the strategy of 2026-12-05 asked for.
- **D is not needed for C.** It would cost a blind review plus approval, and it weakens what sets
  the project apart: an unvalidated battery publishing "candidates".
- **Gaia astrometric candidates and CTOIs:** the astrometric ones cannot be tested by transit with
  what exists, and the CTOIs are not new.

## 2. Plan

| When | What |
|---|---|
| 6 to 13 December, or earlier | v0.5.21 as in the charter. If the gate is ready before the 13th, close without waiting for the deadline. |
| Same week, no tokens | The maintainer writes to the author (an issue in his repository or on Reddit) saying that Refute intends to try to break the claim. |
| About 13 to 20 December | Phase "Replicate: TYC 7188-1606-1", with caps equal to v0.5.21's: 5 blocks, 5 Codex rounds per lock, three stops (charter with the first run of third-party code on the VM; lock; report with public text). |
| About 20 to 27 December | Sealed dossier. Notice to the author before any public text, with the reply period if there is anything negative. Then the maintainer posts in the thread. |
| Later | Decision on "Gaia DR4 × TESS" with the census in hand. |

**Claims to lock before running** (suggestion):
1. The paper's 54 numbers come out of the published files on a clean VM.
2. The redone selection gives 244 systems and 501 members.
3. Pre-registered robustness: other seeds in the chance test, with a tolerance fixed beforehand.

Refute does not decide whether the seven stars are bound.

**Within the same phase, as an exploratory item:** a metadata-only census, counting how many
sources of `gaiadr4.vari_planetary_transit` have SPOC 2-minute data, reading no light curve. The
precedent is v0.5.10.

**The first three steps**
1. One line from the maintainer in #218: the next phase is the replication, Gaia × TESS only after
   the census, D does not open.
2. The maintainer's contact with the author.
3. At the close of v0.5.21: the draft charter (at most 150 lines, one Codex round) and the
   `sources/` record of the license.

## 3. Risks and containment

- **Scientific.** There is no astrometry in the project. The claims stay within numerical
  reproduction and robustness of declared choices, and `REPRODUCED` is never written as
  "confirmed".
- **The v0.3 engine.** Four of the five papers were INCONCLUSIVE because of Refute's own limits,
  and #159 to #161 are still open. Containment: a one-day rehearsal. His package is simple (venv,
  three pins, offline, numpy below 2).
- **License.** His repository carries cached Gaia archive responses. The Gaia license page says
  CC BY-NC 3.0 IGO and does not mention DR4, so its application to DR4 stays unconfirmed. The
  dossier keeps hashes, and no Gaia row goes to Zenodo.
- **Reputation.** The risk is looking like an attack on an amateur. Containment: contact first, a
  verdict about the claim and not about the author, right of reply.
- **Process.** The risk is repeating v0.5.19. Caps reached are a stop, with no budget amendment.

## 4. What would change the verdict

- The census showing about 30 or more candidates with SPOC 2-minute data: Gaia × TESS becomes the
  next phase.
- The author refusing or withdrawing the claim, or a professional replication coming out first: I
  swap C for the mathematics pilot of the 2026-12-05 strategy.
- The v0.5.21 prototype (the stop of day 2) showing that it does not fit the caps: close with
  limits, without extending.
- The rehearsal showing that `replicate` does not build his environment: the phase first becomes an
  engineering fix.

## 5. What I did not verify

- I ran no code, neither his nor Refute's.
- I read the Reddit post only through the translation provided.
- I did not read the preprint on Zenodo.
- I did not confirm whether his `--live` redoes the whole selection.

## 6. Sources

**Repository `47fed663`, read on 2026-12-06:** `ROADMAP.md`, `CLAUDE.md`, `docs/STATUS.md`,
`docs/plans/v0.5.21-charter.md`, `docs/plans/strategy-2026-12-05/`,
`docs/plans/direction-2026-11-30/`, `docs/reports/v0.5.6-report.md`,
`docs/reports/v0.5.9-report.md`, `calibration/v0.3/main/gate/README.md`,
`src/refute/packs/tess/adapter.py`, and comment 7456706960 of #218.

**Web, read on 2026-12-06:**
- https://arxiv.org/abs/2612.03385 and https://arxiv.org/html/2612.03385v1 (copy of 2026-12-04;
  page truncated): submission on 2026-12-02; 448, 86 and 362; 358 inspected in TESS; 155 with
  dips; QLP and TGLC; G<15; 52 periods; table `gaiadr4.vari_planetary_transit`.
- https://www.cosmos.esa.int/web/gaia/dr4-exoplanets (live reading): about 9,600 candidates, 1,007
  in transit.
- https://www.cosmos.esa.int/web/gaia/release (undated copy): DR4 on 2026-12-02.
- https://www.cosmos.esa.int/web/gaia-users/license: CC BY-NC 3.0 IGO.
- https://github.com/ipaulsmith/tyc7188-gaia-dr4-search (live reading): MIT and CC BY 4.0; 244
  systems and 501 members; `PREREG.md`; `reproduce` in about 59 minutes; DOIs
  10.5281/zenodo.24843857 and 10.5281/zenodo.24843286.

Nothing was written to the repository or to GitHub.
