VERDICT: FIX_REQUIRED

## Blocking findings

1. **The ZIP path is incomplete.** `cd refute-main` works only if the terminal is already in the extracted folder’s parent. A reader who extracts into Downloads and opens a fresh terminal can get stuck. Show how to enter the folder containing `uv.lock` using its full path on Windows and macOS/Linux. For the outsider trial, give the reader a ZIP or checkout pinned to the tested SHA. [Draft:39](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:39) · [Charter:97](/C:/Projetos/refute/docs/plans/v0.5.21-charter.md:97)

2. **Separate online setup from offline execution.** `uv sync --frozen` downloads dependencies on a fresh install, and plain `uv run` can sync the environment again. After setup succeeds, document `uv run --offline --no-sync refute demo`. Tie “about 20 seconds” to the measured Windows demo run, excluding installation. [Draft:52](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:52) · [uv command reference](https://docs.astral.sh/uv/reference/cli/#uv-run)

3. **Restore the exact plan label and distinguish injected truth from expected classes.** Say that the injected signals are known and the default run’s classes are checked against `expected.json`. Replace “the test battery used on real TESS data” with the required wording, “a quick test-suite plan, not a v0.5-line battery.” [Draft:15](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:15) · [Draft:85](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:85)

4. **Describe the report and the PyPI difference precisely.** The report shows scenario summaries, test results, and plots. Run-specific results come from `run.json`; scene numbers and axis ticks are presentation elements. PyPI 0.5.20 already generates the older PNG-linked `report.html`. Specify that it lacks the self-contained report, animations, and Portuguese pages. [Draft:67](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:67) · [Draft:89](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:89) · [PyPI publication record](/C:/Projetos/refute/docs/releases/v0.5.20-publication.md:62)

## Non-blocking findings

- The installation syntax matches Astral’s guidance, and the lock resolves about 100 packages on all three platforms. The filenames, vault, curtain, seal, and Technical details match the saved pages. I found no forbidden wording. [Astral installation guide](https://docs.astral.sh/uv/getting-started/installation/)
- Add the Portuguese control labels and mention the shields’ **not run** state. For repeat runs, show `--out refute-demo-2`, since the default command refuses a nonempty output folder. [Draft:70](/C:/Projetos/refute/.cache/v0521dy/codex-dy6/public-text-draft.md:70) · [Folder check](/C:/Projetos/refute/src/refute/demo/__init__.py:308)

