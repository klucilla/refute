VERDICT: FIX_REQUIRED

## Blocking findings

1. **Lines 23–25 and 117–120: the noise control is described incorrectly.** Four scenarios contain known signals, including the one from a neighbouring star. The fifth contains only noise and a slow trend. Its holdout rounds also stopped before producing predictions. Say the test *tries* to predict dips from the other years and reads the hidden year only if the checks pass. [Synthetic generator](/C:/Projetos/refute/src/refute/packs/tess/synthetic.py:792) · [Saved run](/C:/Projetos/refute/.cache/v0521/prototype-b/run.json)

2. **Lines 76–77: the installation claim is too broad.** `uv sync --frozen` uses `uv.lock` for project dependencies. A clean install can also fetch the declared Hatchling build dependency, which is outside that lock. Say it installs the project and its locked dependencies, then state that running the demo and opening the pages work offline after setup. [Build requirements](/C:/Projetos/refute/pyproject.toml:64) · [uv build isolation](https://docs.astral.sh/uv/concepts/projects/config/#build-isolation)

3. **Lines 12–15, handoff comment: the outsider ZIP points to the wrong SHA.** The recorded full CI run tested `64cee073`, while the ZIP points to `3eb997a3`. Pin the trial ZIP and its extracted folder name to `64cee073c881099ea458c89581a8ede56a80c5d7`, the SHA supported by the supplied CI evidence. [CI timing record](/C:/Projetos/refute/docs/validation/v0.5.21/ci-demo-time-64cee073.txt:1) · [Charter criterion 4](/C:/Projetos/refute/docs/plans/v0.5.21-charter.md:97)

## Non-blocking

- The folder instructions resolve the original ZIP issue. Tell readers to quote custom paths containing spaces.
- I verified the offline flags in uv 0.12.24, the Windows timing, filenames, bilingual controls, Technical details, labels, and the PyPI 0.5.20 distinction. The draft contains no forbidden wording. I checked the saved pages and command help without performing a fresh installation.

