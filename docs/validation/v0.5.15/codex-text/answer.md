FIX_REQUIRED

### 1. Fidelity

- **Blocking.** Both titles say “one locked result so far.” That is broader than the charter’s scope. Refute also published results from earlier locked work, including the v0.5 calibration. Use “v0.5.6 Part B” or qualify the result as the locked confirmation on public TOIs. (`docs/showcase/v0.5.6.md:1`, `docs/showcase/readme-section-draft.md:29`, `docs/plans/v0.5.15-charter.md:13–15`, `docs/STATUS.md:302–308,330–342`)
- **Blocking.** The page states the locked hypothesis as “among public TOIs.” The claim specifies TOIs **in the frame’s confirmation half**, with previously exposed targets excluded from the draw. State that scope where the hypothesis is introduced. (`docs/showcase/v0.5.6.md:15–18`, `calibration/v0.5.6/claim.yaml:13–19,23–29`)
- The scientific counts, rates, verdict, rounded p-value, strata medians, lock and draw timestamps, and addendum counts match the records. “No failure” refers to the completed execution, which included five target-level `ERROR`s. (`docs/reports/v0.5.6-report.md:95–124,135–152,159–195`, `docs/gates/v0.5.6-review.md:97–108`, `docs/reports/v0.5.6-report-addendum-2026-11-23.md:11–19`)

### 2. Caveats

- The page gives the limits label and sample boundary upfront, pairs the verdict with agreement on overlapping data, and gives all five required caveats dedicated treatment. The exact `INCONCLUSIVE` counts appear beside the verdict in the outcomes table. (`docs/showcase/v0.5.6.md:8–21,43–80`)
- **Blocking.** The README gives “108 and 93” without naming the strata. Its preceding result lists FP first and planets second, which invites the reverse reading. Write **108 of 150 in the planet stratum and 93 of 150 in the FP stratum**. The README’s matched-signal, agreement, stratum-difference and sample caveats are adjacent to the verdict. (`docs/showcase/readme-section-draft.md:31–40`, `docs/reports/v0.5.6-report.md:115–118,135–154`)
- **Blocking.** The README says the battery “refuted … TOIs” and omits the explicit per-TOI boundary. Say it **recorded matched `REFUTED` events** and that `SURVIVED` applies to the aggregate claim. The page already states that boundary. Neither draft claims a discovery or method validation. (`docs/showcase/readme-section-draft.md:31–40`, `docs/showcase/v0.5.6.md:74–80`, `docs/reports/v0.5.6-report.md:153–157`)

### 3. SHA-256 table

All **10 of 10** entries match SHA-256 computed over the raw `git show 873c76ed:<path>` bytes. All ten source blobs are identical at the reviewed checkout. (`docs/showcase/v0.5.6.md:99–113`)

### 4. Demo lines

- **Blocking.** “Five light curves with known injected signals” and “pure noise” misdescribe the control. Four curves carry an injected signal. The fifth has noise and a slow sinusoidal trend, with no injected transit or eclipse. (`docs/showcase/readme-section-draft.md:21–22`, `src/refute/demo/__init__.py:42–65`, `src/refute/packs/tess/synthetic.py:170–175,799–806`)
- The default HTML path, offline analysis, test status and coverage, labels, and mismatch exit code are accurate for the shown default command. It also writes `report.md`. The measured local run took **20.3 s**. Qualify the timing as local, and keep README inclusion conditional on the Ubuntu CI measurement. (`src/refute/cli.py:440–469`, `src/refute/demo/__init__.py:211–222,348–366`, `tests/test_demo.py:85–97`, `docs/validation/v0.5.15/run-log.jsonl:1–2`, `docs/plans/v0.5.15-charter.md:61–72`)

### 5. Newcomer clarity

Spell out TFOPWG on first use. Tell readers to return to `main` before running the draw check. I checked that the verifier and draw JSON are both absent at the lock tag. The default draw check contacts GitHub and drand. This review used committed text, Git objects and source inspection. (`docs/showcase/v0.5.6.md:15–20,84–95`, `docs/validation/v0.5.6/verify_part_b_draw.py:10–18,39–52`)