FIX_REQUIRED

### 1. Scope

The CLI calls the existing generator, fast plan and pipeline. The class comes directly from `analysis.verdict`. Search, tests, thresholds, classification, generators and lock verification are untouched. The `INJECTED` values agree with the generator for all five cases, including the secondary eclipse phase, odd/even depth ratio, and blend separation and flux ratio. (`src/refute/cli.py:440–468`, `src/refute/demo/__init__.py:37–53,107–154`, `src/refute/packs/tess/synthetic.py:98–115,250,687–690,792–848`)

- **blocking**: “The search found” reports the gauntlet’s refitted candidate. The pipeline returns the actual search candidate separately, and the refit can change period, duration, depth and SNR. Report `analysis.search.candidate` for the search and use the refitted candidate for the existing figure. (`src/refute/demo/__init__.py:115–132,235–236,284–285`, `src/refute/packs/tess/pipeline.py:243–249,560–576`)

### 2. Section 6 acceptance

The full one-worker demo runs inside pytest with sockets disabled. The separate CLI subprocess does not inherit that guard. The fixed-seed test checks all five classes, and the mismatch test exercises the actual CLI’s exit 1. The forbidden-word tests cover both reports and normal stdout, but skip stderr and the mismatch output. A valid `--out discovery` also puts a forbidden word in stdout through the echoed path. (`pyproject.toml:109–112`, `tests/test_demo.py:30–89,117–122,169–174`, `src/refute/demo/__init__.py:321`)

- **blocking**: Zero coverage never renders as `PASS`, but a zero-coverage `FAIL` still renders as `FAIL`, and the unit test requires that behavior. Section 6 requires zero coverage to display as `INCONCLUSIVE`. Apply this at render time and preserve the pipeline result. The renderer also duplicates the pipeline’s pass guard. The Markdown test compares against the demo’s own rows and accepts any nonempty coverage cell, so a dropped test or wrong coverage can escape. Check both reports against the plan’s expected test names and exact result coverage. (`docs/plans/v0.5.15-charter.md:61–66`, `src/refute/demo/__init__.py:99–104,244–245,290–294`, `src/refute/packs/tess/pipeline.py:546–557,625–636`, `tests/test_demo.py:92–114`)

### 3. Labels

Both reports carry all required labels and name `fast_plan_dict()`. Stdout carries the exploratory, synthetic, method-status and real-star disclaimer, but omits the plan name. No authored status line claims confirmation or validation. **Blocking**: both report headers say every light curve has a known injected signal, contradicting the noise control. Name the plan on stdout and make the headers accurate for that control. (`src/refute/demo/__init__.py:52–59,185–189,219–227,267–275,305–322`)

### 4. Data and records

The analysis uses in-memory synthetic inputs with no real, reserved or network data reads. **Blocking**: plotting reads or creates Matplotlib’s font cache outside `--out` on a default installation. Also, `mkdir(parents=True)` creates missing ancestors outside `--out`. Scope the plotting cache to the output directory before initialization and require an existing parent. (`src/refute/demo/__init__.py:15–17,107–123,157–168`, `src/refute/core/runner.py:88–96,134–150`)

`run.py` appends UTC, the supplied question and choices, argv and provenance before launch. On normal return it records exit, wall time, printed classes, coverage counts and report hashes. **Blocking**: a refused run against a previous output folder hashes and counts the old reports as current evidence. A launch error also leaves only a `before` row, indistinguishable from abandonment. Validate the output location and record explicit failure or interruption when observable. (`docs/validation/v0.5.15/tools/run.py:77–91,98–130`)

### 5. Defects and drift

No candidate falls back to the full light-curve plot. A nonempty directory or regular file exits 2. Another nonnegative seed skips expectations. **Blocking**: `--seed -1` reaches NumPy and raises an uncaught `ValueError`; validate it at the CLI. The expectation sources are consistent with the cited tests, but runtime ignores the file’s seed and plan metadata. Check those against the executed configuration to catch metadata drift. The existing runner uses spawn on Windows and Linux. (`src/refute/demo/__init__.py:117–123,157–181`, `src/refute/cli.py:440–461`, `src/refute/packs/tess/synthetic.py:162,800–802`, `src/refute/demo/expected.json:2–19`, `src/refute/core/runner.py:145–150`)

Verified the supplied HEAD and patch SHA-256. This was a read-only review using the supplied test evidence. Ubuntu timing remains unmeasured.