This resumes your review of `refute demo` (same conversation). Read-only; one round. Under the
charter's amendment 1 a blocking finding is fixed and comes back to you once; this is that once.
Check only whether your blocking findings are fixed and whether the fix introduces a regression.

The working folder is the same checkout. The patch you reviewed is now **staged**
(`git diff --cached`); the fixes are the **unstaged** increment (`git diff`, patch SHA-256
`b0d90359e4c56bcadf24c37b163fba982894f8eebfc6c2e4c3c553a771e419bc`); `git diff HEAD` is the whole
change (SHA-256 `e2437d7ed5fdabb7f11be1ba7425cfc8bbfba5cf90eecc8e229dbe4e21ee83b4`).

What the fixes do, by your finding:
1. **Search vs refit:** "The search found" now reports `analysis.search.candidate`; a new line,
   "The tests attacked (the candidate after its refit)", reports `analysis.gauntlet.candidate`,
   which the figure still uses.
2. **Zero coverage:** any test with zero or no declared coverage is shown
   `INCONCLUSIVE (zero coverage; recorded <status>)` (plain `INCONCLUSIVE` if it recorded that);
   the analysis's result is not changed. Tests check every row of both reports against the plan's
   ten test names (the set `tests/test_dossier.py` asserts), and one scenario (`eb_odd_even`)
   against an independent `analyze_scenario_seed` run: names, shown statuses, severities, exact
   coverage cells, the class, and the search and refitted periods.
3. **Labels:** the header says four light curves carry a known injected signal and one (noise)
   none; stdout names `fast_plan_dict()` and its module path.
4. **Writes outside `--out`:** `MPLCONFIGDIR` is set to `<out>/.matplotlib` for the run (workers
   inherit it) and restored after; the parent of `--out` must exist (no `mkdir(parents=True)`).
   `run.py` refuses an out folder that already exists before logging or launching, and logs a
   launch error or an interruption it sees as an `after` line with `failure`.
5. **Defects:** `--seed` has `min=0` at the CLI (and `run_demo` refuses a negative seed);
   `expected.json`'s `seed` and `plan` must equal the executed seed and plan, else exit 2.
   The forbidden-word check now also covers stderr and the mismatch output. (Not changed: a
   user's own `--out` path is echoed as given.)

Local run (Windows 11, CPUs 8 to 31): `tests/test_demo.py` and `tests/test_cli.py`, 21 tests,
0 failures (JUnit); the command through the CLI took 18.7 s with two workers.

## Answer format

First line exactly one of `APPROVE` or `FIX_REQUIRED` (`FIX_REQUIRED` only for a blocking finding
still open or a new blocking regression, marked **blocking**). Then one line per finding: fixed or
not, with file:line evidence. Under 500 words, in English.
