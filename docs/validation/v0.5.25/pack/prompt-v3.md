You are reviewing a code diff for the Refute project, read-only. Answer in English only. One pass, authorized by the maintainer.

Repository: the working directory, a clean clone at 9ab20d5060b65a38796b6fd346b74bf592b985fa. The diff under review is
`docs/validation/v0.5.25/pack/replicate-pack-v3.diff` (SHA-256 79087d6236041f99f4b95ab92b9ed0baf74afc15e71c7528b5e7c3682117cab1, 659 lines). It is NOT applied here.

**The question: is this diff ready for the first commit in `src/` of phase v0.5.25?**

What it must do: condition C-10 of `docs/plans/v0.5.25-conditions-r2.md`; charter `docs/plans/v0.5.25-charter-r2.md`, sections 5 and 10. In short: a `replicate`
pack that only resolves and validates a claim (closed, typed test plan: `runner: local`, `inputs`, `comparator`, `pins`, `author_commit`), one entry point in
`pyproject.toml`, no dependency change, synthetic offline tests; an unreadable attachment fails managed and never passes.

Give particular attention to `src/refute/core/lock.py` and `src/refute/core/claim.py`: these changes hold for every pack (tess and ml included) and for locks that already exist.
Compare them with the current files, with `docs/lock-format.md`, with the callers of `verify_claim` and `create_lock` (`src/refute/cli.py`, `src/refute/core/run.py`,
`src/refute/packs/tess/calib05/steps.py`), and with `code_only_note` in `lock.py`.

History: two earlier versions were reviewed (`docs/validation/v0.5.25/pack/codex-answer.md`, `docs/validation/v0.5.25/round-review-hp-2/codex-answer.md`); the record of the
fixes and of the evidence is `docs/validation/v0.5.25/pack/README.md`, with per-case outcomes in `pack/junit-outcomes.csv` and per-file ones in `pack/junit-suite.csv`. No review
has read version 3. Further evidence, not in the repository: `refute verify` gives the same status and the same tampered components with and without the diff for the 10 locks of
the repository (all `TAMPERED`, code only, as expected at a later commit).

Context that is not a defect: `calibration/v0.5.25/` has no claim.yaml and no run script yet; the freeze review covers them, and it covers the whole frozen commit.

Classify every finding with this rule (CLAUDE.md, Convergent reviews, item 1):

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Output: the verdict on the first line, `READY` or `NOT READY`; then blocking findings B1, B2, ... (file and line, the scenario, the smallest edit); then non-blocking findings
N1, N2, ... in one or two lines each. Report in this one pass every blocking finding you can see. Do not modify any file. Do not use the network.
