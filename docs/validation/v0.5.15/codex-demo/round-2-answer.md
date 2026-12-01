FIX_REQUIRED

1. **Search vs. refit — fixed.** Both reports show the search candidate and the refitted candidate separately. The figure still uses the refit. (`src/refute/demo/__init__.py:134–143,156–165,264–267,313–316`)

2. **Zero coverage — fixed.** Both reports show zero or undeclared coverage as `INCONCLUSIVE` while preserving the pipeline result. Tests check all ten names in both reports and compare one scenario’s rows against an independent analysis. (`src/refute/demo/__init__.py:104–112,275–276,321–324`, `tests/test_demo.py:125–166`)

3. **Labels — fixed.** Both headers identify the noise control as having no injected signal. Stdout names the executed plan and its module. (`src/refute/demo/__init__.py:59–65,299–304,336–343`)

4. **Output boundary and run log — partially fixed, blocking.** Missing parents and pre-existing logged output folders are refused. Fresh CLI workers inherit the scoped Matplotlib directory, but an in-process run can still use a previously memoized cache path. The interruption handler records the failure but skips coverage, report hashes and any outcomes already emitted. A read-only simulation reproduced the missing outcome. (`src/refute/demo/__init__.py:176–198`, `.venv/Lib/site-packages/matplotlib/__init__.py:322–333,625–634`, `docs/validation/v0.5.15/tools/run.py:106–110,125–145`)

5. **Seed, expectations and forbidden words — partially fixed, blocking.** Negative seeds and mismatched expectation metadata exit 2. Tests now cover stderr and mismatch output, but a valid `--out discovery` still prints a forbidden word in the report path. I reproduced the rendered line without running the demo. (`src/refute/cli.py:445–462`, `src/refute/demo/__init__.py:174–183,354`, `tests/test_demo.py:78–82,221–226`, `docs/plans/refute-demo-proposal.md:68–69`)