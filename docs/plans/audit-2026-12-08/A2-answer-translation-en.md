# General audit of 2026-12-08, A2 (engineering): the answer, English translation

Translated by the agent from [`A2-answer.md`](A2-answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `51009add49551e68627729396e2e6cbeac2dda68e251479a57b3ee3e299c38df`). The original
prevails. Findings are inputs, not decisions (DECISIONS-2026-12-08, #218 comment 7505499448,
item 1); not a verdict of Refute, not a rerun. Numbers, paths, links and code are copied as written;
decimal commas become decimal points and the thousands separator "." becomes ",".

---

VERDICT: the core (lock, hash, verdict, zero coverage) and the 0.5.20 release are solid; the risk
lies in the volume of phase code outside `src/`, in a suite I did not run here, and in promises of
reproduction and installation broader than what the code delivers.

I found no P0 in my scope.

## Findings

**P1-1. "One command" does not hold for someone coming from outside.**
- `pyproject.toml` pins `required-version = "==0.12.24"`. With uv 0.11.32, `uv sync --frozen`
  stopped with "Required uv version `==0.12.24` does not match" (reproduced in a copy in `/tmp`).
- The ZIP of `main` that the README tells people to download is 89.4 MB (`git archive`); the demo
  needs 0.85 MB.
- The PyPI wheel does not yet have the four pages (the README itself says so).
- CI has no macOS (allowlist in `ci.yml`: only ubuntu-24.04 and windows-2025), but the README gives
  instructions for Mac.
- It matters because criterion 4 of v0.5.21 depends exactly on this path.

**P1-2. `refute replicate` is not the paper-replication path, and the next phase is a replicate
with third-party code.**
- In the `ml` pack, every role raises `NotImplementedError`
  (`src/refute/packs/ml/__init__.py:27-76`); the paper runs through `refute.packs.ml.production` on
  the VM.
- That entry point reads `--claim` and executes without requiring a verified lock
  (`production.py:1405-1433`). It is item A3 of #59 (comment 6385382082), still open.
- There is no pack for Gaia.

**P1-3. Reproduction across machines is not demonstrated.**
- #212 is still open: the BLS peaks swap order between machines, and `check-dossier --against`
  requires 1e-6.
- #213: old claims are reinterpreted with new defaults.
- #170: the code hash exists only in a checkout (`core/codehash.py:46-60`), so
  `pip install refute` cannot do `lock` or `verify`.
- The README states "Reproducible" without these limits.

**P1-4. The phase code is larger than the engine and drives the cost of CI.**
- Versioned Python: `src` 47,766 lines (129 files), `tests` 75,133 (254 files, 3,580 test
  functions), `docs/` 152,946 (611 files, phase tools), `calibration` 13,609.
- 125 test files reference `docs/`; 49 do not import `refute` (regex heuristic).
- 36 modules (12,441 lines) of `src` are not reachable from the CLI or the entry points (static
  import analysis); among them `calib05/`, `calib051/` and almost the whole `ml` pack.
- One "fast" push cost 20 jobs, 297 job-minutes and 37 min of wall clock (run 47686906196); the
  nightly, 35 jobs and about 600 job-minutes (run 47904637981).

**P1-5. The lanes checker is dormant, but `CLAUDE.md` describes it as a rule.**
- `ROADMAP.md:139-142` says "on hold and not in force", "report only".
- There are 1,192 lines in `scripts/lane.py` and 1,346 in `tests/test_lane.py`, and
  `src/refute/experimental/` does not exist.
- The test `test_this_repository_roadmap_parses` has already turned CI red because of a sentence in
  the ROADMAP (G19-1, #59 comment 7429542385).

**P1-6. #59 has stopped working as a backlog.**
- There are 82 comments, with 39 boxes open and 5 ticked.
- There is an item already done in the code and still open there: the identity of the publication
  proof (`selection/publication.py:68-79`, comment 6198769718).
- Items that matter: A3 (above); `metric_recompute` outside the verifier container (6243560243);
  A2, CSV/JSONL with repeated names (6385382082); the findings of `runner19` only if that path comes
  back; D21-1 and D21-2 (7462183945).

**P2**
- **Dependencies:** `pip install refute` installs 85 packages; 74 come from `lightkurve` (bokeh,
  scikit-learn, s3fs, aiobotocore), which is imported only to download from MAST. The core needs 15
  (#168).
- **Alerts:** 30 open Dependabot alerts, all on `filelock` 4.2.4 (5 medium, created on
  2026-12-05). It arrives only through `pre-commit` → `virtualenv`, it does not reach the user.
- **Code outside the hash:** `packs/tess/adapter.py:174` loads `scripts/cache_guard.py` through
  `parents[4]`, outside the code hash and outside the wheel. It fails closed, but it is code executed
  without a lock.
- **sdist:** includes `/tests`, but not `docs/` or `calibration/`, on which most tests depend.
- **Signatures:** tags and commits are not signed; the anchor of the lock is only GitHub's history.
  The active rulesets block force-push and deletion.
- **CI:** lint and format run in each of the 16 to 32 jobs, and about 60 lines of steps are
  duplicated between `test` and `recorded-values`. There is no coverage measurement.
- **Script with a side effect:** `scripts/make_pypi_readme.py` writes the file with any argument,
  including `--help`.

**Good, verified**
- The PyPI 0.5.20 wheel has 128 files identical to the tag `v0.5.20` (`5b3eddf4`).
- Publication by OIDC, without a secret; actions pinned by SHA; secret scanning and push protection
  on.
- YAML always through `safe_load`, with one exception: `yaml.load` with `_DecimalLoader` in
  `packs/ml/schema.py:2214`, whose base class I did not check. `np.load` always with
  `allow_pickle=False`.
- Docker backend with `--network none`, `--cap-drop ALL` and image by digest.
- `enforce_coverage` runs inside `aggregate`, and every caller passes `expected`.

## Improvements designed

1. **Demo in one command (after v0.5.21 closes; 1 block).** Publish 0.5.21 on PyPI and put in the
   README, as the first path, `uvx refute demo` (or `pipx run refute demo`); the ZIP path becomes
   the secondary one. Add the sentence: "if `uv` complains about the version, run
   `uv self update 0.12.24`". Check: a `macos-15` job that only does `uv sync --frozen` and
   `pytest tests/test_demo.py tests/test_demo_pages.py` (change in `.github/` and in the allowlist;
   about 2 h).
2. **Charter of the replicate (2 to 3 h, before the lock).** Decide in writing which entry point
   runs the author's `check1/` script. I recommend the existing docker backend, with commit and
   digest pinned. Close A3: `production.main` refuses when `verify_claim` does not give `PASS`, with
   a new test in `tests/test_ml_production.py`.
3. **Suite in two layers (1 block, `scripts/ci_shard.py` and `ci_plan.py`).** An "engine" layer
   (tests that import only `refute`) runs on every push. The "records" layer (tests of tools in
   `docs/validation/**`) runs nightly, on a tag and when the path is touched. Move lint to a single
   job. Target: push under 15 min, without losing the `--level full` evidence.
4. **Lanes: decide (30 min of the maintainer, 2 h of agent).** Either activate them, or move them
   out of `CLAUDE.md` to `docs/plans/` with a "not in force" line and remove from the critical path
   the test that reads the ROADMAP prose. A rule change calls for the blind review provided for.
5. **Backlog (2 h).** Close #59 and open 6 to 8 labelled issues (`security`, `repro`, `ml-pack`,
   `demo`), each with the id of the originating comment. Mark what is already done.
6. **Extras per pack (#168; 1 block in a dependency window).** `refute` core plus `refute[tess]`;
   the demo would need about 25 packages. In the same window, `filelock` ≥ 4.3.0.
7. **README, "Reproducible" (30 min, public text).** Cite #212 and #170 as limits.

## Next steps (2 to 4 weeks)

1. Now, within v0.5.21: the `uv self update` sentence and the criterion 4 test on a clean Mac or
   Windows, noting the person's uv version.
2. At the close: release 0.5.21 and `uvx refute demo` in the README; a macOS job for the demo only.
3. In the replicate charter: close A3 and choose the execution entry point; first execution of
   third-party code only on the VM.
4. The following week: suite in two layers and a single lint job.
5. Decision on the lanes and triage of #59.
6. Dependency window: extras and `filelock`.
7. Later: the rerun proposed in #212 (needs approval) and tag signing.

## What I did not verify

- **I did not run the suite validly.** There is no `.venv`; the local uv is 0.11.32; `lightkurve`,
  `typer` and `pytest-socket` are missing. A partial attempt in a copy in `/tmp` failed because of
  the environment (packs not installed, no `calibration/`) and does not count as evidence. I only
  read CI's green through the API.
- I did not run `refute demo` or install the wheel; I only inspected its content.
- I did not read in depth `holdout.py` (1,998 lines), `pipeline.py` or the VM's PowerShell scripts.
- I did not check the current version of uv, the PyPI attestations or the Zenodo record.
- **My slip:** I ran `scripts/make_pypi_readme.py --help` in the repository. It rewrote
  `README-pypi.md` with identical bytes and created
  `scripts/__pycache__/md_links.cpython-313.pyc`. I deleted only that file and the empty folder;
  `git status` is clean and HEAD is still at `71b0a1a2`.
- Out of scope, one line: `README.md` (lines 22-23) and `README-pypi.md` say "No phase is open",
  but v0.5.21 is open (`ROADMAP.md:88`).

## Sources

Repository at `71b0a1a2`:
- `pyproject.toml`, `uv.lock`, `README.md`, `README-pypi.md`, `ROADMAP.md`, `CLAUDE.md`
- `.github/workflows/ci.yml`, `.github/workflows/release.yml`
- `scripts/ci_plan.py`, `scripts/ci_shard.py`, `scripts/lane.py`, `scripts/make_pypi_readme.py`
- `src/refute/core/{verdict,lock,codehash,canonical,hashing,claim}.py`, `src/refute/cli.py`,
  `src/refute/demo/__init__.py`
- `src/refute/packs/ml/{__init__,production,sandbox,docker_backend}.py`,
  `src/refute/packs/tess/adapter.py`, `src/refute/selection/publication.py`
- `docs/plans/process-diet-3-impl/limits.md`, `docs/plans/consult-2026-12-06/`

External, read on 2026-12-08:
- https://pypi.org/pypi/refute/json and the 0.5.20 wheel (sha256 `1074208a…fedf`)
- REST API of github.com/klucilla/refute: issues #59 (82 comments), #212, #213, #170, #168; runs
  47686906196 and 47904637981; Dependabot alerts; rulesets; `security_and_analysis`

Nothing in this report came from the user's memory.
