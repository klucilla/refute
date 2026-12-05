# Codex review of release 0.5.20, round 2 of at most 3 (same conversation)

The working folder is now checked out at `d13365958eb4b1559f94e4fa5eb5db2e7d5d0627` (detached), the commit after `0d54657c` that
applies your round-1 findings. Same rules: read only, no network, no writing, no Python that
writes files (do not run the demo or its test).

What changed, finding by finding:

1. `src/refute/__init__.py`: your replacement (`_runs_demo(args)` on the arguments after the
   program name, `_disable_demo_bytecode()`, `main()`, and the `-m refute.cli` check through
   `sys.argv[0] == "-m"` and `sys.orig_argv`); `pyproject.toml`: `refute = "refute:main"`;
   `src/refute/cli.py` keeps its in-process setting (comment updated). `uv lock --check --offline`
   passes (the lock records no entry points); the local environment was re-synced with
   `uv sync --frozen --offline` (only the project itself reinstalled).
2. `tests/test_demo.py`: the test is parameterised (`module`, `console`), uses the launcher in
   `sysconfig.get_path("scripts")`, `REFUTE_WORKERS=2`, drops `PYTHONOPTIMIZE`, and subtracts only
   this package's own `cache_from_source` path. One deviation from your text: the console
   baseline is `import runpy, importlib.util, importlib.machinery` on Windows (`import sys`
   elsewhere), because uv's Windows launcher is an executable that runs a zip archive's
   `__main__.py` through runpy; with `pass` (or `import sys`) the console case wrote
   `Lib/importlib/__init__` and `Lib/importlib/_abc` bytecode of the base interpreter, before any
   code of Refute. The detector test now covers the argument lists; a new subprocess test runs
   `python -B -c "import os; import refute; assert ..." demo` without the variable.
   Result on Windows / Python 3.13.16 (JUnit): 20 tests, 0 failures (module 21.3 s, console 21.2
   s).
3. `docs/releases/v0.5.20.md` and `CHANGELOG.md`: the bytecode bullet rewritten along your text.
4. The three precision edits in the notes (backticks on two labels, now said to be quoted from the
   ROADMAP table; "at the default seed"; "production code has no caller for `f1_c5`").
5. `.zenodo.json`: the six `/blob/v0.5.0/` links in `notes` now `/blob/v0.5.20/`; each target
   exists at this commit.

Check that each fix is correct and complete, that nothing else changed, and whether the Windows
baseline deviation is sound or masks a write that Refute causes. Begin with one verdict line,
`APPROVABLE` or `FIX_REQUIRED`; then numbered findings with file and line and the exact
replacement text, each marked blocking or non-blocking. Under 800 words.
