# Codex review, one round: the plan of v0.5.13 Part A, step 2 (#227)

You are a read-only reviewer. You must not edit any file and must not run anything that writes or
that uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.

**The task.** The maintainer asked (decision AB2) for a plan for step 2 of Part A: what the
branch-to-assertion manifest must fix, what runs, what decides, and how the fact that the agent
already saw part of the v0.5.12 oracle values affects independence (declared as a limit, with no
target changed). The manifest is not written yet.

**Read:**
- the plan: `C:\Projetos\refute\.cache\v0513\ab\step2-plan.md`;
- the charter: `C:\Projetos\refute\docs\plans\v0.5.13-charter.md` (section 3, step 2 and the exit
  criteria; section 8, the order-proof rule; section 9, the stops);
- amendment 4 (`docs/plans/v0.5.13-charter-amendment-4-checkpoints.md`);
- the generator `tests/v0512_fixtures.py`, the case builder
  `docs/validation/v0.5.12/step2/cases_build.py`, and the spec's section 5
  (`docs/plans/v0.5.11-spec.md`, lines 180 to 300);
- for context only: `docs/gates/v0.5.12-review.md` (section 3, row 4).

**Do not open `docs/validation/v0.5.12/step2/cases.json` or `tests/v0512_oracles.py`:** the point
is to judge the plan's independence from the oracle values, and your reading them adds nothing to
that.

**Questions:**
1. Does the plan meet the charter's step 2 text, item by item, and the order-proof rule?
2. Are the closed-form expectations sound against the generator and the spec's definitions (δ(φ),
   the grid, σ_tr, the events, the trapezoid's data window)? Is any field classified wrongly as
   determined or not determined?
3. Is the generic tolerance rule (k = 5 SE, one grid step, exact counts) sound and fixed early
   enough? Is any SE formula wrong, for example the baseline contamination by the secondary, or the
   σ_tr estimation error?
4. Is the declared limit about the oracle values seen honest and sufficient? What else would
   reduce the dependence without changing a target?
5. Is the calendar realistic, with its stops in the right places?

**Answer:**
- one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`;
- then the findings, numbered, each with the plan's section, the evidence, and the exact
  replacement text.

Short.
