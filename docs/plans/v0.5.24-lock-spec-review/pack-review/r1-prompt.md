You are reviewing a code diff for the Refute project, read-only. Answer in English only.

Repository: the working directory, a clean clone at commit 72e6b54732bc9b495f25f7ea9bb630f07a6cce5b. The diff under review is
`calibration/v0.5.24/replicate-pack.diff` (SHA-256 ea7c12c0f1dde4733d44071c4d8c9487a46af4f1326615566efb4b159117b544). It is NOT applied in this clone: it is
the content of decision (0) of phase v0.5.24 (OPEN-V0524, item 6: the maintainer approves the diff,
with this review, before the first commit in `src/`). Read the diff file; compare it with the current
`pyproject.toml`, `src/refute/core/` (claim loading, `pack.py`, `lock.py`) and the earlier attempt's pack
as described in `docs/plans/v0.5.23-lock-spec.md` and `calibration/v0.5.23/replicate-pack.diff`.

What the diff must do (lock-spec `docs/plans/v0.5.24-lock-spec.md`, section 10; charter
`docs/plans/v0.5.24-charter.md`, section 4):
- add `src/refute/packs/replicate/__init__.py`: a domain pack that only resolves and validates a
  replicate claim; its test plan is a closed, typed set of fields (`runner: local`, `launcher`,
  `inputs`, `comparator`, `pins`, `lock_spec`, `author_commit`), each named file an attachment; no
  run-time component runs; v0.5.23's `fetch` field and v0.5.22's `workflow` field are refused;
  verdicts only from the paper vocabulary (REPRODUCED, FRAGILE, NOT_REPRODUCED, NOT_REPRODUCIBLE,
  INCONCLUSIVE);
- add `tests/test_replicate_pack.py` (synthetic, no network);
- add exactly one entry point in `pyproject.toml` (`[project.entry-points."refute.packs"]`); no
  third-party package, version, hash or marker changes; `uv.lock` unchanged.
The bundle's claim, `calibration/v0.5.24/claim.yaml`, must load and lock under it.

Evidence already gathered (block IE): on a scratch clone at `34d8e9bb` with the diff applied and its
own environment, the pack's tests with discovery, the experimental-import guard, the v0.5.22 and v0.5.24
bundles and the lock-format tests: JUnit 282 tests, 279 passed, 3 skipped (Windows: FIFO, symbolic
links), 0 failed; `uv lock --locked --offline` passes at `463d9ce1` with the diff applied.

Classify every finding with this rule (CLAUDE.md, Convergent reviews, item 1):

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular: a claim field that would let a run, a download or a verdict rule enter through
the claim; a test-plan field that is not typed or not resolved to an attachment; anything that lets the
pack import or run code at load time; the entry point and the dependency rule; whether the tests test
what they say; whether the diff applies cleanly to this commit.

Output format: the verdict on the first line, `APPROVABLE` or `NOT APPROVABLE`; then blocking
findings B1, B2, ... (file and line, the scenario, the smallest edit); then non-blocking findings N1,
N2, ... in one or two lines each. Do not modify any file. Do not use the network.
