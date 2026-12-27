<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/klucilla/refute/main/docs/assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/klucilla/refute/main/docs/assets/banner-light.svg">
    <img alt="Refute banner: a star crossed by a small planet above a light curve whose brightness dips during the transit. Tagline: Find signals. Try to kill them. Keep what survives. Pipeline: claim, lock, gauntlet, blind holdout, dossier, verdict." src="https://raw.githubusercontent.com/klucilla/refute/main/docs/assets/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/klucilla/refute/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/klucilla/refute/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://doi.org/10.5281/zenodo.23301000"><img alt="DOI 10.5281/zenodo.23301000 (all versions of the software)" src="https://zenodo.org/badge/DOI/10.5281/zenodo.23301000.svg"></a>
  <a href="https://github.com/klucilla/refute/blob/main/LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-blue.svg"></a>
  <a href="https://github.com/klucilla/refute/blob/main/pyproject.toml"><img alt="Python 3.12 | 3.13 (tested in CI)" src="https://img.shields.io/badge/python-3.12%20%7C%203.13-3776AB.svg"></a>
  <a href="https://github.com/klucilla/refute/blob/main/docs/STATUS.md"><img alt="method_status: not_validated" src="https://img.shields.io/badge/method__status-not__validated-orange.svg"></a>
</p>

**Refute tries to break a scientific claim before anyone believes it.** The claim and the code are
locked first. Then fixed, versioned tests attack the claim, and the result is published whether it is
good or bad.

Today it works on data from TESS, NASA's planet-hunting satellite. A planet that passes in front of its
star dims it a little, at regular intervals: this is a transit, and the record of the star's brightness
is its light curve. Two stars that eclipse each other (an eclipsing binary), a neighbouring star or plain
noise can look the same.

> [!IMPORTANT]
> **This is research software, and its method is not validated** (`method_status: not_validated`).
> It failed four of the targets set for it in advance, and every result of its current tests carries
> the label `WEAKENED; does not meet D1, D2, D4, T2a` ([what that
> means](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#the-targets-fixed-in-advance)). No astronomer has reviewed
> it yet. Do not use it to accept or reject a planet candidate. We are looking for people who can
> [show us where it is wrong](#how-you-can-help).

**Who it is for.** People who build or study tests for planet signals, and anyone curious about how a
claim can be locked and then attacked in public. It cannot yet check a candidate that you bring. If you
need that today, use one of [these tools](#how-it-relates-to-other-tools).

## The idea: a test that could not have failed is not a pass

A vetting tool checks a signal against a list of tests. In our own older set of tests, some passes
meant nothing: the data were too weak for the test to fail. From version 0.5 on, when a test that
measures an effect passes, Refute asks whether it could have failed. If it could not, the answer is
"undecided". The question is about one large effect, so a smaller one can still pass: most of the
synthetic binaries that survive do so in this way ([report, section
4](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#4-a-pass-must-have-been-able-to-fail)).

We ran the older and the newer set of tests on the same signals:

![Outcomes of the two sets of tests on the same signals. With the newer set no false signal from noise survives, fewer binaries do, and nearly half of the synthetic planets become undecided](https://raw.githubusercontent.com/klucilla/refute/main/docs/technical-report/figures/fig1-power-to-fail.svg)

`SURVIVED`: every required test was decided and none failed. `WEAKENED`: a warning test failed.
`REFUTED`: a fatal test failed. `INCONCLUSIVE`: undecided. A "battery" is a set of tests, and a signal is
"kept" when it ends `SURVIVED` or `WEAKENED`.

- **The gain:** false signals from noise, variable stars (simulated with sine waves only) and
  instruments that survive went from 9 to 0 of 457, and binaries from 182 to 75 of 376. (Counting the
  weakened ones too, 116 of those binaries are still kept.)
- **The price:** the share of synthetic planets kept fell from 96.8 % to 53.8 %. Almost all the
  others became undecided.
- **The surprise,** in a recount made after the results were known: at the same number of planets
  kept, the older set with a [plain, higher
  threshold](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#would-a-plain-higher-threshold-do-the-same) on the
  strength of the signal lets through about as many binaries, and no noise signal either. The newer
  set is ahead only if a warning counts as a catch. What the rule adds is to say which test could
  not decide.
- **The caution:** the newer set has other new tests too, so the figure shows the whole change, not
  this rule alone.

The [technical report](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md) tells the whole story, failures included. It
also shows an odd-even test that met its limits on synthetic noise, with [four declared
limits](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#7-an-odd-even-test-that-held-on-synthetic-noise-and-failed-on-real-light-curves),
and then failed on real light curves, and part of the reason.

## Try it

With Python 3.12 or later:

```bash
pip install refute
```

```bash
refute demo
```

The demo attacks five made-up stars, offline, in under a minute. It shows every test with its result and
how much data it examined, and compares the outcomes with answers written in advance.

![One scene of the demo: a made-up pair of eclipsing stars. Five of the six tests in view held, and the test that looks for a second dip halfway broke](https://raw.githubusercontent.com/klucilla/refute/main/docs/assets/demo-tests.png)

The version on PyPI (0.5.20) writes one report. The [step-by-step page](https://github.com/klucilla/refute/blob/main/docs/demo.md) installs the
newer code from GitHub, which also draws the story in pictures like the one above, in English and
Portuguese. It is written for people who never opened a terminal. The demo uses an earlier and
faster set of tests, without the rule above, and locks nothing. In the current set, the test for a
second dip only warns, so by itself it would not refute the pair above.

**To check a real, locked claim** you need the repository and [uv](https://docs.astral.sh/uv/) 0.12.24.
Any other version of uv stops with an error;
[step 1 of the demo page](https://github.com/klucilla/refute/blob/main/docs/demo.md#1-install-uv-once-needs-internet) installs the right one.

```bash
git clone https://github.com/klucilla/refute.git
cd refute
git checkout v0.5.6-partb-lock
uv sync --frozen
uv run --frozen refute verify calibration/v0.5.6/claim.yaml
```

It should answer `PASS`: the claim and the code are the ones that were locked. This checks the lock, not
the result. On `main` the same command answers `TAMPERED`, because the code has moved on since then. That
is the lock doing its job. To return to the current code, run `git checkout main` and then
`uv sync --frozen`. Every command is in [docs/cli.md](https://github.com/klucilla/refute/blob/main/docs/cli.md).

## How well it works, in numbers

This is the current set of tests, and its results carry the label
`WEAKENED; does not meet D1, D2, D4, T2a`.

| Question | Result | Target set in advance | Met |
|---|---|---|---|
| 200 synthetic planets were made and the search found 186. How many of those are kept? | 53.8 % | at least the older set's share minus 10 points, which is 86.8 % | **no** |
| 870 transits were injected into the real light curves of 87 stars where the search had found nothing, and the search found 637. How many of those are kept? (light-curve tests only) | 42.4 % | the same rule, which here is 89.7 % | **no** |
| Of 147 strong synthetic planets (expected signal-to-noise ratio of 15 or more), how many stay undecided? | 32.7 % | at most 30 % | **no** |
| How many synthetic eclipsing binaries survive? | 35 of 190, and 40 of 186 designed to be found at half the period | upper end of the 95 % interval at most 10 % | **no** |
| How many false signals from noise, variable stars (simulated with sine waves only) and instruments survive? | 0 of 457 | upper end of the 95 % interval at most 10 %, in each of five families | yes |
| How many eclipses of a neighbouring star, placed 1.5 to 3 pixels away, are refuted? (Closer ones were not tested.) | 90 of 93 | at least 80 % | yes |

Counted as the planets are, with the weakened ones, 72 and 44 of those binaries are kept.

**On real objects,** we locked one claim about Refute itself: that it rejects the listed signal of
known false positives more often than that of known planets, and rejects few planets. A public
source of random numbers then chose 300 TESS Objects of Interest, and we ran once. The claim
survived. Refute rejected the listed signal of 17 of 150 objects that astronomers had marked as
false positives, and of 1 of 150 known planets (one-sided Fisher exact p = 4.7e-5). Here a known
planet is one that TESS discovered and that the NASA archive lists as confirmed. Most objects ended
undecided: 93 of the 150 false positives and 108 of the 150 planets. Another 3 and 2 ended in a
software error, and count as not rejected.

This is agreement with existing labels, which rest in part on the same data. It is not independent
detection, and it says nothing about any single object. Counting any signal in the light curve, 13
of the 150 planets were rejected; in 5 of them the search had found a fraction of the listed period
(a recount made after the results).

In an exploratory comparison, also made after the results, we ranked these 300 objects by four listed
numbers (period, depth, duration and the star's brightness). The ranking learned from their labels, but
each object was scored by a fit that did not see it. With each cut placed after the fact so that no
planet was lost, it caught 16 of the 150 false positives, and depth alone caught 3. This does not say
whether a ranking is better than Refute ([the whole
comparison](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#added-later-what-the-catalogues-own-numbers-would-have-done)).

We have not compared Refute with another tool on the same objects. The [page of that result](https://github.com/klucilla/refute/blob/main/docs/showcase/v0.5.6.md) has the caveats and the commands to
check it.

## What it can and cannot do today

- **It can** search a star's two-minute TESS light curves (SPOC) for a transit-like signal, attack that
  signal, and leave a dossier with data hashes, plots, environment and the commands to repeat the run. To
  do this you first write and lock a [claim file](https://github.com/klucilla/refute/blob/main/docs/claim-spec.md). There is no beginner's guide for
  that yet.
- **It cannot yet vet a candidate that you bring.** There is no supported way to give it a star with
  your own period and epoch: it attacks the signal that its own search finds.
- **It is blind to** eclipses away from phase 0.5 (eccentric binaries), and it has no radial
  velocities. A neighbour within about one pixel can only be flagged, and between about 1 and 1.5 pixels
  it may not even be flagged. A signal with a period of 10 days or more can be refuted or left undecided,
  but never survive.
- **It gives no probability** of being a planet, and `SURVIVED` does not mean "planet".

The [methods page](https://github.com/klucilla/refute/blob/main/docs/methods-tess.md) says what each test asks, when it fails and what it does not
see.

## How it works

1. **Claim.** The hypothesis, the targets and the pass/fail criteria are written in one file
   ([format](https://github.com/klucilla/refute/blob/main/docs/claim-spec.md)).
2. **Lock.** The claim and the source code are hashed (SHA-256) and published before the data that
   decide are read. Any later change to a value in the claim, or to the code, shows ([lock
   format](https://github.com/klucilla/refute/blob/main/docs/lock-format.md)). One gap is known and [not fixed
   yet](https://github.com/klucilla/refute/blob/main/docs/backlog/triage-2026-12.md#r11-high-priority-a-merged-key-and-a-written-key-one-name-after-nfc):
   a YAML merge that holds one key in two Unicode spellings. No claim here uses a merge.
3. **Draw.** When targets are sampled, a [public random
   beacon](https://docs.drand.love/docs/specification/) that comes out after the lock chooses them.
   Nobody can know them early, unless enough of the beacon's operators work together.
4. **Attack.** Deterministic tests try to explain the signal away. Each one reports how much data it
   examined.
5. **Verdict and dossier.** One of the four words above ([definitions](https://github.com/klucilla/refute/blob/main/docs/verdicts.md)). There is
   no `TRUE`.

There is also a test that hides a year of data and predicts it from the others. In the current set of
tests it does not decide, and it was not run on the 300 objects above. It is not perfectly blind
either: the hidden year goes through detrending before the predicted windows are read
([details](https://github.com/klucilla/refute/blob/main/docs/gauntlet-tess-v0.2.1.md#how-blind-the-holdout-is-issue-23)).

**Agents propose. Deterministic tests decide.** No language-model output sets the verdict on a scientific
claim. (AI sessions also review the project's own work and use the same words, such as `SURVIVED`. Those
reviews judge the work, not a claim about the sky.)

## How it relates to other tools

If you need to vet TESS candidates today, use a published tool:
[LEO-Vetter](https://github.com/mkunimoto/LEO-Vetter),
[exoVetter](https://github.com/spacetelescope/exovetter),
[TRICERATOPS](https://github.com/stevengiacalone/triceratops),
[RAVEN](https://doi.org/10.1093/rasti/rzag080),
[DAVE](https://github.com/exoplanetvetting/DAVE) or
[WATSON](https://github.com/PlanetHunters/watson). Several have measured performance in
peer-reviewed papers; Refute has no comparable figures.
[tess-vetter](https://github.com/bittr-ai/tess-vetter) is the closest library we know.

What Refute tries is a procedure around the tests: a public lock on the claim and the code, targets drawn
by a public beacon, a rule on power, and a public record of its own failures. Parts of that procedure are
not specific to Refute: [two other projects](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md#9-where-other-tools-are-ahead),
like Refute with no peer review that we know of, have also run tests on TESS data with goals and files
fixed in advance. We have not searched the literature well enough to say that any part of it is new.

## How you can help

- **If you know transit vetting:** read the [methods page](https://github.com/klucilla/refute/blob/main/docs/methods-tess.md) or the
  [technical report](https://github.com/klucilla/refute/blob/main/docs/technical-report/README.md) and tell us what is wrong. The odd-even result
  (section 7) and the eclipsing binaries that survive (section 4) are where help matters most.
- **If you like breaking things:** find an input that makes a check pass without evidence, a way
  around the lock, or a leak in the hidden data. Such a report is the most useful one we can get.
- **If you are curious:** run the demo and tell us what happened on your computer.

[Open an issue](https://github.com/klucilla/refute/issues); you do not need to read anything else first.
[CONTRIBUTING.md](https://github.com/klucilla/refute/blob/main/CONTRIBUTING.md) is for those who want to send code, and [SECURITY.md](https://github.com/klucilla/refute/blob/main/SECURITY.md) is
for security problems. Taking part follows the [Contributor Covenant](https://github.com/klucilla/refute/blob/main/CODE_OF_CONDUCT.md).

## Who is behind it, and how AI is used

Refute is written and maintained by Klauber Lucilla
([ORCID](https://orcid.org/0009-0002-4519-5457)). AI agents write most of the code, tests and
documents, in sessions the maintainer approves, and a second model family reviews plans and code. The
internal reviews are made by separate AI sessions, not by human referees. The maintainer decides every
message to a paper's authors, and nothing is ever submitted to a scientific body by an agent. The full
statement is in [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md), part 2.

Verdicts are about claims, never about authors. A negative result on a paper is published only after
its authors have had [time to reply](https://github.com/klucilla/refute/blob/main/docs/right-of-reply.md). Medical claims and dual-use biology or
chemistry are out of scope.

## Citation, data and licence

To cite the software (this DOI covers all versions; [CITATION.cff](https://github.com/klucilla/refute/blob/main/CITATION.cff) has the current one):

```bibtex
@software{lucilla_refute,
  author = {Lucilla, Klauber},
  title  = {Refute},
  doi    = {10.5281/zenodo.23301000},
  url    = {https://github.com/klucilla/refute}
}
```

- **Data credits:** [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md), part 2, "Data and acknowledgments".
- **Licence:** the code is Apache-2.0 ([LICENSE](https://github.com/klucilla/refute/blob/main/LICENSE)). Some data files keep the terms of their
  sources, and some of those do not allow commercial use. The list is in
  [third-party data](https://github.com/klucilla/refute/blob/main/docs/third-party-data.md).
- **Project log:** what is being worked on, and every past phase with its failures, is in
  [ROADMAP.md](https://github.com/klucilla/refute/blob/main/ROADMAP.md) and [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md). They are internal records; you do not
  need them to use Refute.

<!-- The v0.1 calibration tool (calibration/update_readme.py) writes between these markers. -->
<!-- CALIBRATION:START -->
<!-- CALIBRATION:END -->
