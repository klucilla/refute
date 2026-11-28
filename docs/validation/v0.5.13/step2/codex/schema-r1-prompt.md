# Codex review, one round: the schema unit of step 2 (#227), before its first run (block AE)

You are a read-only reviewer. You must not edit any file and must not run anything that writes or
that uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`. **Do not open `src/`,
`tests/v0512_oracles.py` or `docs/validation/v0.5.12/step2/cases.json`.**

**The maintainer's conditions (AE1):**
- a unit that discovers the names and types of the fields the screen's records emit;
- the question, fixtures and seeds logged before the run;
- the unit committed before its first run;
- the fixtures are new recipes, with seeds no case uses (checked against `step2/recipes.json`), as
  many as needed to cover the branches that emit different fields, one each, each with its branch
  named;
- the output is only each key's path and type (number, text, list, null);
- a guard refuses any numeric value or value text, including in error messages and the log;
- a test proves the guard before the run;
- none of the 47 cases runs, and no recorded result is replaced;
- the output is labelled "exploratory, post hoc schema discovery".

**Read:**
- `C:\Projetos\refute\docs\validation\v0.5.13\tools\m227_schema.py`;
- `C:\Projetos\refute\docs\validation\v0.5.13\units\m227-schema.json`;
- `C:\Projetos\refute\tests\test_v0513_m227_schema_guard.py`;
- `C:\Projetos\refute\tests\v0512_case_eval.py`: the entry points the unit calls, `records()`;
- `C:\Projetos\refute\tests\v0512_fixtures.py`;
- `C:\Projetos\refute\docs\validation\v0.5.13\step2\recipes.json`: the cases' recipes, for the
  seed and overlap check;
- the spec, `C:\Projetos\refute\docs\plans\v0.5.11-spec.md`, sections 5 and 6: what each record
  should hold;
- the launcher, `C:\Projetos\refute\docs\validation\v0.5.13\tools\launch_v1.py`: how stdout,
  stderr and the journal are recorded.

**Questions:**
1. Can any number or value text reach the output, stdout, stderr or the journal? Consider:
   - exceptions raised outside `run()`, for example on import;
   - numpy or scipy warnings printed at import time;
   - dict keys that carry values;
   - the `object:` class names;
   - the launcher's own records.
2. Do the six fixtures cover every branch that emits a different set of fields for F1, F1_trap,
   F2, U1, F3, F4 and the compute_screen extras? Is a branch missing, for example F4 computed
   versus unavailable, or F1 `pass` versus `fail`? Do the stated aims follow from the recipes and
   the spec?
3. Is the seed and overlap check sound, and does any fixture coincide with a case?
4. Does the guard test prove what it claims?

**Answer:**
- one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`;
- then the findings, numbered, each with file and line, the evidence, and the exact fix.

Short.
