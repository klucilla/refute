You are reviewing a code diff for the Refute project, read-only. Answer in English only. This is the single review pass that
CLAUDE.md (Process diet 2, item 2) requires before the first commit in `src/` of phase v0.5.25.

Repository: the working directory, a clean clone. The diff under review is `docs/validation/v0.5.25/pack/replicate-pack.diff`
(SHA-256 25d1a0321a71e65ebeb275ed9f63e3e7042edae5efa6fc350d480a9bc9d4d95c, 437 lines). It is NOT applied in this clone. Compare it with
the current `pyproject.toml`, `src/refute/core/` (`claim.py`, `pack.py`, `lock.py`) and the pack it comes from,
`calibration/v0.5.24/replicate-pack.diff`, whose review is `docs/plans/v0.5.24-lock-spec-review/pack-review/r1-answer.md`.

What the diff must do (condition C-10 of `docs/plans/v0.5.25-conditions-r2.md`; charter `docs/plans/v0.5.25-charter-r2.md`,
sections 5 and 10):
- `src/refute/packs/replicate/__init__.py`: a pack that only resolves and validates a replicate claim. The test plan is closed and
  typed: `runner: local`, `inputs`, `comparator`, `pins`, `author_commit`; each named file is an attachment; no default.
  v0.5.24's `launcher` and `lock_spec` are dropped (this phase has neither), nothing is added, and any other field is refused.
  No run-time component runs. Verdicts only from the paper vocabulary.
- `tests/test_replicate_pack.py`: synthetic, offline. `pyproject.toml`: exactly one entry point. No dependency change, `uv.lock` unchanged.
- One change of behaviour against v0.5.24's pack: it no longer looks at the attached files. A missing file made claim loading
  fail, so `refute verify` answered FAIL before the scan that would have reported another, changed attachment as TAMPERED. Now the
  lock and verify scans alone examine the files.

Context that is not a defect: `calibration/v0.5.25/` has no claim.yaml and no run script yet; they come in later steps, and the
freeze review covers them. v0.5.24's claim was never locked, and no longer loads under this pack.

Evidence: a disposable clone at 3c180bec9aa6b99d19fb261af816ab23833a3cbd with the diff applied and its own environment
(`uv sync --locked --offline`): the pack's tests with discovery, the experimental-import guard, the v0.5.22, v0.5.24 and v0.5.25
bundles, the lock format and the verify exception paths: JUnit 747 tests, 744 passed, 3 skipped (a FIFO and symbolic links on Windows),
0 failed. `uv lock --locked --offline` exits 0 before and after the diff, and `uv.lock` keeps SHA-256
2904ed3fe90dce932fc9b40e0db780bd1b0e9251a1a8590c410501112da78d24. With each old defect put back, the pack's tests fail for it: B1 (fields not
required) 6 of 59, B2 (trailing newline) 2, B3 (a stat error escapes) 4, v0.5.24's file check 3.

Classify every finding with this rule (CLAUDE.md, Convergent reviews, item 1):

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular: a claim field that would let a run, a download or a verdict rule enter through the claim; a field that is not
typed or not resolved to an attachment; anything that runs code at load time; whether the removed file check opens any path to a
PASS or to a lock that should not exist; the three findings of the v0.5.24 review on this diff; the entry point and the dependency
rule; whether the tests test what they say; whether the diff applies cleanly here.

Output: the verdict on the first line, `APPROVABLE` or `NOT APPROVABLE`; then blocking findings B1, B2, ... (file and line,
the scenario, the smallest edit); then non-blocking findings N1, N2, ... in one or two lines each. Do not modify any file. Do not use
the network.
