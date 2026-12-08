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

**Refute tries to break a scientific claim before anyone believes it.** An agent may propose a
signal; deterministic, versioned tests attack it, after the claim and its code are locked. Only
what survives is kept, and even that is a candidate, never a discovery.

> [!IMPORTANT]
> **Status, honestly.** No method of Refute is validated (`method_status: not_validated`). Which
> phase is open, and why, is in [ROADMAP.md](https://github.com/klucilla/refute/blob/main/ROADMAP.md) ("Current phase").
> - The last closed phase, v0.5.19, closed on 2026-12-05 **with declared limits** (gate
>   `REFUTED`): its measurement was not run.
> - [#224](https://github.com/klucilla/refute/issues/224) (the odd-even test F1 under correlated
>   noise) is paused after its three correction rounds: one failed at derivation and two ended
>   without a measurement; F1 stays off real data.
> - The TESS battery's results carry the label 'WEAKENED; does not meet D1, D2, D4, T2a'.
> - The v0.1 and v0.2 self-claims **failed**, and their post-mortems are published.
>
> Every phase, with every failure, is in [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md). The plan is in
> [ROADMAP.md](https://github.com/klucilla/refute/blob/main/ROADMAP.md).

## The problem it works on today

The TESS satellite produces thousands of transit-like signals: a star dims a little, at regular
intervals. Many are planets. Many others are look-alikes:
- two stars eclipsing each other;
- a neighbouring star leaking into the aperture;
- instrument systematics;
- noise.

Refute's current job is **auditable falsification of TESS transit candidates**:

1. **Claim.** The hypothesis, the targets and the pass/fail criteria are written to `claim.yaml`
   ([spec](https://github.com/klucilla/refute/blob/main/docs/claim-spec.md)).
2. **Lock.** The claim, its attachments and the source tree are hashed (SHA-256) before the data
   are read. Any later edit makes `refute verify` return `TAMPERED` ([lock format](https://github.com/klucilla/refute/blob/main/docs/lock-format.md)).
3. **Gauntlet.** Deterministic tests try to explain the signal away: odd and even depths, a
   secondary eclipse, centroid shifts, aliases, systematics, red noise.
   - A test that could not have failed says so: zero coverage is `INCONCLUSIVE`, never a pass.
4. **Blind holdout.** A year of data is hidden. The transits are predicted from the other years,
   and the hidden year is read only inside the predicted windows. Every read is logged.
   - In the current TESS battery (v0.5 line), the blind holdout and the centroid-shift test are
     diagnostics: they are recorded in the dossier but do not change the verdict.
5. **Dossier and verdict.** The dossier holds the data hashes, the plots, the environment and the
   commands to reproduce it. The verdict is one of `SURVIVED`, `WEAKENED`, `REFUTED` and
   `INCONCLUSIVE` ([verdicts](https://github.com/klucilla/refute/blob/main/docs/verdicts.md)).

**Agents propose. Deterministic tests decide.** No language-model output is ever a verdict.

## v0.5.6 part B: a locked confirmation on public TOIs

In phase v0.5.6 Refute locked one claim, drew its 300 targets from one frame's confirmation half
with a public random beacon after the lock, and ran once. On those TESS Objects of Interest, the
battery recorded matched `REFUTED` events (on the TOI's own signal) for 17 of 150 TOIs
dispositioned false positive by the TFOPWG and for 1 of 150 TOIs matched to confirmed planets
(one-sided Fisher exact p = 4.7e-05). The claim, an aggregate statement about that sample,
**survived**; it says nothing about any single TOI.

Read it with its limits: it is **agreement** with the TFOPWG on overlapping photometry, not an
independent finding of false positives; the two strata differ in depth and period; 108 of 150 in
the planet stratum and 93 of 150 in the FP stratum ended `INCONCLUSIVE`; the rates describe a
sample, not the TOI population; and the battery carries the label 'WEAKENED; does not meet D1, D2,
D4, T2a' with `method_status: not_validated`. The full page, with every number's source:
[docs/showcase/v0.5.6.md](https://github.com/klucilla/refute/blob/main/docs/showcase/v0.5.6.md).

## Quick start

From a clean clone, after `uv sync --frozen`, see the idea work on synthetic data, offline, in
about 20 seconds (18.2 s on CI's ubuntu job and 20.3 s on the maintainer's PC, with two workers):

```bash
uv run refute demo        # five synthetic scenarios; writes ./refute-demo/report.md and report.html
```

It generates five light curves: four with a known injected signal (a transit-like dip, two
eclipsing binaries, a blended neighbour) and one control with noise and a slow trend only. It runs
the search and the tests on each and shows every test with its status and its coverage. It is a
synthetic demonstration (`exploratory`, `method_status: not_validated`), not a verdict on any real
star. It prints `DEMO MISMATCH` and exits 1 if a class differs from the committed expectation.

To try the released package from [PyPI](https://pypi.org/project/refute/) (Python 3.12 or later):

```bash
pip install refute
refute demo         # the same five synthetic scenarios (from 0.5.20 on)
refute packs        # the installed domain packs: tess and ml
```

The examples below read claims and dossiers kept in the repository, so they need a clone.

Refute uses [uv](https://docs.astral.sh/uv/) 0.12.24 and Python 3.12 or later; CI tests 3.12 and
3.13. `pyproject.toml` pins that uv version, and any other version exits with an error
([uv settings](https://docs.astral.sh/uv/reference/settings/#required-version), read 2026-11-03).
To install it ([uv installation](https://docs.astral.sh/uv/getting-started/installation/), read
2026-11-03):

```bash
curl -LsSf https://astral.sh/uv/0.12.24/install.sh | sh    # macOS and Linux
```

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.12.24/install.ps1 | iex"    # Windows
```

Then, from a clean clone:

```bash
git clone https://github.com/klucilla/refute.git
cd refute
uv sync --frozen                     # install exactly what uv.lock pins
uv run refute packs                  # the installed domain packs: tess and ml
uv run refute verify calibration/v0.5.6/claim.yaml
uv run refute check-dossier calibration/v0.3/main/dossiers/2302.12465/dossier
```

**What you should see:**

- **`refute verify` returns `TAMPERED` (exit code 2) on `main`.** That is the lock doing its job.
  - The claim was locked with the code of tag `v0.5.6-partb-lock`, and the code changed later.
  - The output says that only the code component differs, and names the changed files.
  - At the tag, the same claim returns `PASS`:

    ```bash
    git checkout v0.5.6-partb-lock && uv sync --frozen
    uv run refute verify calibration/v0.5.6/claim.yaml    # PASS (exit code 0)
    git checkout main && uv sync --frozen
    ```

- **`refute check-dossier`** checks a published, sealed dossier against its manifest and seal, and
  ends with `OK: manifest intact`. This dossier comes from the v0.3 paper-replication pack, and it
  is in the repository. The TESS dossiers of v0.4 are on Zenodo
  ([10.5281/zenodo.23898648](https://doi.org/10.5281/zenodo.23898648)), so checking one needs a
  download.
- **The timing.** On a clean local clone, with uv's package cache already filled and no network
  (`UV_OFFLINE=1`), every command above took 20 s in total on 2026-11-26, and the check at the
  tag took 3 s. A first install downloads about 100 packages.
- **The tests:** `uv run pytest`. They use synthetic data only, never the network.
- **Every command** is documented in [docs/cli.md](https://github.com/klucilla/refute/blob/main/docs/cli.md).

## See the demo as pages (no astronomy or Python needed)

`refute demo` also writes four web pages that tell, in pictures, what happened to five made-up
stars. You open them in your browser like any file; they need no internet and load nothing.

**What the pages are, and what they are not.** Every star in them is **synthetic**: the computer
made each light curve. Four carry a signal put there on purpose, so the answer is known (in one,
the dimming comes from a neighbouring star); the fifth holds only noise and a slow trend. The
classes the default run should give are written in advance in `expected.json`, and the demo checks
its classes against that file. The output is
`exploratory`, and Refute's methods are not validated (`method_status: not_validated`). It is
**not a verdict on any real star**. The tests run with `fast_plan_dict()`, the test suite's fast
plan, **not a v0.5-line battery**. Each page repeats these labels.

### 1. Install uv (once, needs internet)

[uv](https://docs.astral.sh/uv/) installs the right Python and everything else for you. Open a
terminal (on Windows: the Start menu, type "PowerShell"; on a Mac: the Terminal app) and paste the
line for your system:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.12.24/install.ps1 | iex"    # Windows
```

```bash
curl -LsSf https://astral.sh/uv/0.12.24/install.sh | sh    # macOS and Linux
```

Close the terminal and open a new one, so it finds `uv`.

### 2. Get Refute (once, needs internet)

Download [this ZIP file](https://github.com/klucilla/refute/archive/refs/heads/main.zip) into
your Downloads folder and unzip it there. Inside you will find a folder named `refute-main`; the
right one is the folder that holds the file `uv.lock`. (On Windows, "Extract All" may put it one
level deeper: `Downloads\refute-main\refute-main`.)

If you use git instead: `git clone https://github.com/klucilla/refute.git` (the folder is then
`refute`).

### 3. Go into that folder

In the terminal, type `cd`, a space, and the folder's full path. For a ZIP unzipped in Downloads:

```powershell
cd "$HOME\Downloads\refute-main"    # Windows (or ...\refute-main\refute-main, see above)
```

```bash
cd ~/Downloads/refute-main    # macOS and Linux
```

If your path has spaces, keep it inside quotes, as in the Windows line. Check that you are in the
right place: `ls` must list `uv.lock`.

### 4. Install, once (needs internet)

```bash
uv sync --frozen
```

This downloads and installs Refute with the dependencies that `uv.lock` pins (about 100
packages); building Refute itself may also download its build tool. It is the last step that uses
the internet: after it, running the demo and opening the pages work offline.

### 5. Run the demo (offline)

```bash
uv run --offline --no-sync refute demo
```

`--offline --no-sync` makes uv use what step 4 installed and download nothing. The demo itself
took about 21 seconds on our Windows test computer (installation not included); a slower computer
takes longer. The last lines should say `DEMO OK: 5 of 5 classes as expected`.

The demo refuses to write into a folder that is not empty. To run it again, give a new folder:
`uv run --offline --no-sync refute demo --out refute-demo-2`.

### 6. Open the pages

The demo writes a new folder, `refute-demo`, inside the one you are in. Open it and double-click
a page:

| Page | Language | What it shows |
|---|---|---|
| `refute-demo/animation.html` | English | the story in six scenes, one star at a time |
| `refute-demo/animation.pt-BR.html` | Portuguese (Brazil) | the same six scenes |
| `refute-demo/report.html` | English | every scenario's summary, each test's result and the plots, on one page |
| `refute-demo/report.pt-BR.html` | Portuguese (Brazil) | the same report |

On the animation, **Pause**, **Next scene** and **Restart** move through the scenes, and
**Scenario** chooses one of the five stars (on the Portuguese page: **Pausar**, **Próxima cena**,
**Recomeçar** and **Cenário**). The six scenes:

1. **The star.** Its brightness, measured over time.
2. **The light that dims.** Where the search code finds the light dropping.
3. **The guess, written before the tests.** "AI proposes": here the proposer is the search
   code (no AI agent runs). This demo locks nothing, so the vault is drawn open and empty.
4. **The tests attack, one by one.** Each test is a shield with a plain question, such as "Two
   stars dancing?" or "Did the camera blink?". It lights up **held** or **broke**, or says
   **could not decide** (`INCONCLUSIVE`), which never counts as held; a test that examined no
   data always ends there. A test the code did not run (there was no candidate to attack) is
   marked **not run**.
5. **The curtain of hidden data.** One observing year at a time stays hidden. From the other
   years the code tries to predict where the dips should fall in it, and it looks behind the
   curtain only if its checks pass; then it measures only the predicted places, the bands around
   them and some control places. If the checks do not pass, it never looks (for the noise-only
   star it stops before predicting anything).
6. **The seal.** The class the test code gave (`SURVIVED`, `REFUTED`, `WEAKENED` or
   `INCONCLUSIVE`; in Portuguese SOBREVIVEU, REFUTADO, ENFRAQUECIDO or INCONCLUSIVO), compared
   with the class written in advance in `expected.json`.

Every result on the pages (each test's status and coverage, each class and its reason) is read
from `refute-demo/run.json`, which the same run wrote; the drawings and the scene numbers are only
presentation. A closed "Technical details" section on each page holds the plan, the seed, the
expectation check and each class's reason as the code writes it (on the animation, also the run's
list of events).

These pages come with Refute from this repository's `main`. The package on PyPI (0.5.20) already
has `refute demo`, but it writes the older `report.html`, which links its plots as separate PNG
files; it does not have the self-contained report, the animations or the Portuguese pages.

## What Refute is, and what it is not

| Refute is | Refute is not |
|---|---|
| A **falsification engine**: it attacks a claim instead of confirming it. | A discovery machine. It produces candidates and verdicts, never confirmed discoveries. |
| **Pre-registration with teeth**: the claim, its targets and the code are hashed before any hidden data is seen. Any later edit is `TAMPERED`. | An AI oracle. No language-model output ever decides a verdict. |
| **Reproducible**: every verdict ships in a dossier with data hashes, plots, the environment and the commands to rerun it. | A submission bot. Refute never submits anything to a scientific body; any submission is made by a human. |
| **Domain-agnostic**: the engine knows no science; domain packs do. | A judge of people. Verdicts are about claims, never about their authors. |
| **Honest about its limits**: a failed self-claim is published, not tuned away. | Validated. Every result so far is labelled `method_status: not_validated`. |

The verdicts for paper claims are `REPRODUCED`, `FRAGILE`, `NOT_REPRODUCED`, `NOT_REPRODUCIBLE` and
`INCONCLUSIVE`. There is no `TRUE`.

## Horizon

These are plans, and none of them exists yet. The order and the rules are in
[ROADMAP.md](https://github.com/klucilla/refute/blob/main/ROADMAP.md).

- **Other domains.** The engine knows no science; a domain pack brings the data, the attacks and
  the holdout. The planned packs:
  - variable stars in TESS data;
  - mathematics, by counterexample search with verifiable certificates;
  - in time, any field with public data and falsifiable claims, through a pack SDK.
- **Refute@Home.** Volunteer computing, in the tradition of SETI@home and Einstein@Home. Each work
  unit would be computed by two independent workers whose results must agree. It is meant for
  people who never open a terminal.

## How AI is used here

- **AI agents** write code, tests and documents, and run checks, in sessions the maintainer
  approves. Commits written with an agent say so in a `Co-Authored-By` trailer.
- **Reviews:** fresh, read-only agent sessions review dossiers and phase gates. A second model
  family (Codex) reviews plans.
- **What agents never do:**
  - decide a verdict;
  - send a message to a paper's authors;
  - submit anything to a scientific body.

The full text is in [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md), part 2.

## Contributing, conduct and citation

- **Attacks on Refute itself** are as welcome as features: lock bypasses, holdout leaks, verdicts
  that should not survive. Open an issue, or report security problems privately
  ([SECURITY.md](https://github.com/klucilla/refute/blob/main/SECURITY.md)).
- Start with [CONTRIBUTING.md](https://github.com/klucilla/refute/blob/main/CONTRIBUTING.md). Community participation follows the
  [Contributor Covenant](https://github.com/klucilla/refute/blob/main/CODE_OF_CONDUCT.md).
- **Verdicts are about claims, never about authors.** A negative result on a paper is published
  only after a right-of-reply period. Medical or diagnostic claims and dual-use biology or
  chemistry are out of scope.
- **To cite Refute,** see [CITATION.cff](https://github.com/klucilla/refute/blob/main/CITATION.cff) and the concept DOI
  [10.5281/zenodo.23301000](https://doi.org/10.5281/zenodo.23301000).
- **Data and acknowledgments,** with the licence of each source and where each statement comes
  from: [docs/STATUS.md](https://github.com/klucilla/refute/blob/main/docs/STATUS.md), part 2, "Data and acknowledgments".

## License

Apache-2.0 ([LICENSE](https://github.com/klucilla/refute/blob/main/LICENSE)).

<!-- The v0.1 calibration tool (calibration/update_readme.py) writes between these markers. -->
<!-- CALIBRATION:START -->
<!-- CALIBRATION:END -->
