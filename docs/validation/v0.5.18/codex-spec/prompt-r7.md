Round 7 of 10 (block CY, the same thread). Read only. The checkout is moved to
`41f1c97ed9af9db9db11e3e80c1b22807d6871a5`; the new commits since your round 6 (`0e099858`, applied
at `8ae6578b`) are `edbc12cd` (timing-1's output and run-log seq 4) and `41f1c97e` (`d1/frozen.json`,
the D1 record's section 10, an errata entry). No tool changed.

Result known: the frozen projection puts §4's binding measurement at 181.32 CPU-h (199.45 with the
reserve), above the 150 CPU-h cap; R6-dt is trimmed to nothing; NR-R5 is 0.99 CPU-h and fits one
batch (`nrr5_fits_one_batch`: true).

One question. Read the literal texts: OPEN-V0518 item 4 (as quoted in the D1 record, sections 3
and 7), `docs/plans/v0.5.18-charter.md` section 9, `docs/plans/v0.5.18-charter-amendment-1.md`
items 2 and 3, and the D1 record's section 9 ("Stop and report to the maintainer on: ... a
projection that does not fit") and section 10.

Does the binding projection above the cap stop NR-R5 (`nrr5-1`) now, or only §4's binding run,
with NR-R5 running once and the stop of AMEND-V0518-1 item 3 carrying the projection? Check also
that section 10 restates the frozen numbers exactly (`d1/frozen.json`, `d1/timing-1.json`,
run-log seq 4) and that `runlog18.py`'s `nrr5-1` path refuses before writing its `before` line on
every check, with no check keyed on `fits` or `binding_above_cap`.

Answer: `PROCEED_NRR5` or `STOP_NOW`, with the governing sentence, and any exact text to replace.
This round changes no rule, threshold or case list; there is no further round on it unless you
name a rule defect.
