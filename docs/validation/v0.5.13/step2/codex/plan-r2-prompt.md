# Codex review, round 2 (same thread): revision 2 of the step 2 plan (block AC)

Same rules: read-only, no network, no writes. Do not open `K:\Meu Drive\Pessoal\Segurança`.
**Do not open `src/`, `tests/v0512_oracles.py` or `docs/validation/v0.5.12/step2/cases.json`:**
the maintainer's rule for this work is that everything comes from the recipes, the fixtures and the
spec.

The maintainer did not approve revision 1. Their review AC asks for two changes:
- **AC1:**
  - cite the spec's exact text that defines the MES cells' reference set, and say whether it
    excludes the primary's window;
  - recompute C04;
  - if the text is ambiguous, give both readings with C04's value in each, without choosing.
- **AC2:** add the rules for classifying a failure. A correction of an expected value is valid only
  if it cites a derivation error in the recipe or the spec, shown without the probe's result. Each
  classification needs one Codex round and the maintainer's approval. A corrected manifest changes
  no tolerance, field or class. The report counts the corrections.

**Read:**
- revision 2: `C:\Projetos\refute\.cache\v0513\ac\plan-r2.md`;
- revision 1: `C:\Projetos\refute\docs\validation\v0.5.13\step2\plan-proposed.md`;
- the spec: `C:\Projetos\refute\docs\plans\v0.5.11-spec.md`, lines 160 to 225;
- the unit's tool and its output:
  - `C:\Projetos\refute\docs\validation\v0.5.13\tools\c04_readings.py`;
  - `C:\Projetos\refute\.cache\v0513\runs\c04-readings__9a06fa7083a9\stdout.txt`;
- the fixtures: `C:\Projetos\refute\tests\v0512_fixtures.py`;
- the recipes: `C:\Projetos\refute\docs\validation\v0.5.12\step2\cases_build.py`, lines 72 to 140
  only.

**Questions:**
1. Is the quoted spec text exact and complete for the reference set? Is any other line relevant,
   for example a mask applied earlier?
2. Is the text ambiguous between readings A and B, as revision 2 says? Is revision 2's statement
   that "the text supports A" fair, while it still leaves the choice to the maintainer?
3. Does `c04_readings.py` compute both readings correctly from the spec and the recipes: the grid,
   the eligibility, the event selection and the noiseless MES? Are the C04 and C03 values right?
4. Are AC2's rules complete and consistent with the charter (the exact-diff stop, the rerun
   approval, preserving the original)?
5. Did revision 2 change anything else, or break the calendar or the stops?

**Answer:**
- one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`;
- then only the findings, numbered, each with the section, the evidence, and the exact
  replacement text.

Short.
