# Contributing to Refute

Thank you for helping. Refute exists to attack claims, so contributions that
find weaknesses in Refute itself are as welcome as new features.

## Where to start

To report a problem or an idea, just [open an issue](https://github.com/klucilla/refute/issues). You do
not need to read the roadmap. These are useful at any time, and none needs a change to the code:

- **Run the demo and tell us what happened.** `pip install refute`, then `refute demo`. Open an issue
  with your system, your Python version and the last lines printed, whether it worked or not.
- **Challenge a verdict.** If a published dossier or report looks wrong, open an issue that names the
  file and the line. A verdict is about a claim, never about its authors.
- **Report a weakness in Refute.** An input that makes a check pass without evidence is the most
  valuable report. A small synthetic example is enough.
- **Suggest a claim to test.** Name the publication, the exact statement, and where its data are public.

If you want to send code, open an issue first and we will tell you whether it fits the work in progress.

## Ground rules for code

- Read [ROADMAP.md](ROADMAP.md) first. Work only on the **current phase**.
  Pull requests that build future-phase features will be asked to wait.
- **Agents propose, deterministic tests decide.** No LLM output may ever be a
  verdict. Verdicts come only from deterministic, versioned code.
- **Never invent scientific facts.** Target IDs, periods and published
  parameters must come from an authoritative source (NASA Exoplanet Archive,
  ExoFOP, MAST), with the source and retrieval date recorded.
- **Never tune results to pass.** Thresholds in a locked claim are never changed
  after seeing the data. A failed pre-registered claim is reported, not hidden.
- Verdicts are about claims, never about authors.
- Out of scope: medical or diagnostic claims, dual-use biology or chemistry.
- Everything is written in English: code, comments, docs, commit messages.

## Development setup

Refute uses [uv](https://docs.astral.sh/uv/) 0.12.24 and Python 3.12 or newer.
`pyproject.toml` pins the uv version (`required-version = "==0.12.24"` in `[tool.uv]`); any other
uv exits with an error. [Step 1 of the demo page](docs/demo.md#1-install-uv-once-needs-internet) shows how to install that version.

```bash
uv sync
uv run pre-commit install
uv run ruff check . --extend-exclude "calibration/*/audit" --extend-exclude "docs/validation/v0.2.1/pre-document-runs" --extend-exclude "docs/validation/v0.2.1/population" --extend-exclude "docs/validation/v0.5.8/zenodo" --extend-exclude "docs/maintenance/cache-archive-2026-11-24/a" --extend-exclude "docs/maintenance/cache-archive-2026-11-24/b" --extend-exclude "docs/plans/v0.5.12-correction-2-blind-review" --extend-exclude "docs/plans/v0.5.12-correction-2-blind-review-result"
uv run ruff format --check . --extend-exclude "calibration/*/audit" --extend-exclude "docs/validation/v0.2.1/pre-document-runs" --extend-exclude "docs/validation/v0.2.1/population" --extend-exclude "docs/validation/v0.5.8/zenodo" --extend-exclude "docs/maintenance/cache-archive-2026-11-24/a" --extend-exclude "docs/maintenance/cache-archive-2026-11-24/b" --extend-exclude "docs/plans/v0.5.12-correction-2-blind-review" --extend-exclude "docs/plans/v0.5.12-correction-2-blind-review-result" --extend-exclude="docs/**/*codex*/**/*.md,calibration/**/*codex*/**/*.md"
uv run pytest
```

The two `ruff` commands are the ones CI runs (`.github/workflows/ci.yml`). The excluded folders hold
published records whose bytes are cited by SHA-256, so they are never linted or reformatted.

## Tests never touch the network

`pytest` runs with `--disable-socket` (pytest-socket), so any test that tries to
open a network connection fails. Tests use synthetic light curves with injected
transits and eclipsing binaries (`refute.packs.tess.synthetic`). Real data is
downloaded only by commands such as `refute fetch`, `refute prepare-inputs`,
`refute replicate`, `refute calibrate` and `refute discover`, and by the run
scripts of a phase, never by the test suite or CI.

Every new falsification test needs at least one synthetic case that passes and
one that fails.

## CPU-heavy work

Analyses run in parallel with `ProcessPoolExecutor`. The default worker count is the number of CPUs
the process may use (its affinity mask) minus 2, configurable with `--workers` or the environment
variable `REFUTE_WORKERS`. Worker functions must be
top-level and take picklable arguments, because Windows uses the spawn start
method.

## Writing a domain pack

The engine knows nothing about any science. A pack is a Python package that
exposes a `DomainPack` object through the `refute.packs` entry-point group:

```toml
[project.entry-points."refute.packs"]
mypack = "my_package.refute_pack:PACK"
```

A pack provides a data adapter, a search, a gauntlet, a holdout strategy and an
exporter, plus pydantic models that validate its part of `claim.yaml`. See
`src/refute/core/pack.py` for the interface and `src/refute/packs/tess/` for a
complete example. Packs can live in their own repositories.

## Locks and the code hash

`refute lock` hashes the claim, its attachments **and** the source tree
(`src/`, `pyproject.toml`, `uv.lock`). Any code change after a claim is locked
makes `refute verify` report `TAMPERED`. Re-locking requires `--force` with a
`--reason`, and is recorded in the append-only `LOCK_HISTORY.md` next to the
claim. Calibration and discover claims can only be locked from a clean,
committed git tree.
See [docs/lock-format.md](docs/lock-format.md).

## Pull requests

- Keep pull requests focused. Include tests.
- `ruff check`, `ruff format --check` and `pytest` must pass.
- Do not commit data caches (`.cache/`) or run outputs (`dossiers/`).
- By contributing you agree that your contribution is licensed under
  Apache-2.0.
