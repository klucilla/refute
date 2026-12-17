# v0.5.27: the round's final review of the build, before the freeze (one pass)

You are an independent, read-only reviewer. Work only in this folder, a clone of `main` at
`c29513ad` (the opening commit of v0.5.27) to which the untracked build has been added:
`calibration/v0.5.27/` (all files) and `tests/test_v0527_run.py`. Nothing here is committed yet.

**Do not run anything** but read commands (`git log/show/diff`, `rg`, `type`/`cat`, listing). Do not
run Python, pytest or any program of the bundle; do not write any file. There is no author data
here, and you must not look for it.

## What to review

The whole build, against:

- the approved charter `docs/plans/v0.5.27-charter.md`, sections 4 to 11 (the bundle, what is
  removed, 5.1 to 5.7, the evidence, the executions, the 36 conditions, the freeze, the caps, the
  stops);
- `docs/plans/v0.5.25-conditions-r2.md`, as the charter's section 8 reads it;
- the 12 non-blocking findings of the charter review, `docs/backlog/v0.5.27-charter-review-findings.md`
  (N1 to N12), which the charter asks the build to resolve;
- `CLAUDE.md` (the non-negotiable rules, paper verdict vocabulary, zero coverage is `INCONCLUSIVE`).

For comparison: `calibration/v0.5.26/` and `tests/test_v0526_run.py` (the previous bundle and its
tests), and `src/refute/core/seal.py` (the seal and annexes the charter's 5.4 uses).

Look in particular at:

1. **5.2 / 5.3 / 5.4 / 5.5 / 5.6**: whether the logger (`logger.py`) only appends to the log and no
   code reads the log to admit, classify or decide; the public after-entry fields (`PUBLIC`); what
   "complete" means and that anything else is `INCONCLUSIVE` with no core; the core and its seal;
   V1's annex and its byte equality; the recount (`dossier.py`).
2. **5.7 (D1)**: `check_bundle.raw_bundle` and `bundle.listing`: nothing opened through a link.
3. **Removed mechanisms** (charter, section 5): recorder, admission, `state_of_run`, reconstruction
   of an interrupted execution; and the C-04 table in `calibration/v0.5.27/README.md`.
4. **Carried files** byte for byte (charter, section 4), and `evidence.json`.
5. **Caps** (section 10, N4, N5) as the README states them.
6. **Tests**: whether each claim of the README's C-04 table and each N1 to N12 answer is backed by a
   test that would fail if the property were broken.

## What counts as blocking

A finding blocks if it identifies an established breach, a missing prerequisite, missing, invalid
or unverifiable required evidence, or a concrete, plausible scenario in which the build as written
would produce a wrong verdict or criterion status or breach an applicable rule. Identify the
relevant state, step and consequence where needed to establish the finding. Anything else is
non-blocking.

## Answer

In English, in this form:

```
VERDICT: APPROVABLE | NOT APPROVABLE
BLOCKING:
B1. <file:line> — <finding> — <state, step, consequence> — <the smallest fix>
...
NON-BLOCKING:
N1. <file:line> — <finding>
...
N1-N12 OF THE CHARTER REVIEW: <one line each: resolved / not resolved, where>
```

Prefer removing code to adding it. Do not reopen decisions the charter already took.
