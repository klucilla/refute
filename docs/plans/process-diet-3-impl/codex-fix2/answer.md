BLOCK

## Blocking findings

1. **Blocking (inside the model) | The activation commit can pass with extra changes.** `scripts/lane.py:804–835,967–970` checks activation in the candidate’s **parent** history. If commit 3 accidentally includes a staged `README.md` edit, the lane job exits successfully when that commit is the tip. The next commit discovers the invalid transition. I reproduced the inactive result with mocked Git inputs. Validate the candidate’s activation transition before applying the bootstrap exemption, and test a one-commit push with an invalid marker or an extra staged path.

2. **Blocking (inside the model) | A Git error disables the local check.** `scripts/lane.py:858–875` and `scripts/commit_checked.py:187–199` treat every nonzero `rev-parse --verify -q HEAD` status as an unborn repository. Injecting exit 128 made step 6b report “the lanes are not in force,” including on its exception fallback. Recognize an unborn branch explicitly and refuse other lookup failures.

3. **Blocking (inside the model) | A stop comment can close a phase.** `scripts/lane.py:543–591` verifies opening transitions but uses generic phase approval for closing. Changing `Current phase` to closed and accidentally citing a same-issue `STOP-V0514 <sha>` comment passed in memory. PD3-FIX-2 item 2 retains `CLOSE-<PHASE-ID> <sha>`. On an open-to-closed transition, verify the cited close comment and bind its token to the phase being closed.

4. **Blocking (inside the model) | A wildcard import can rebind `RECORDED_VALUE_TESTS`.** `scripts/lane.py:285–338` accepts a literal tuple followed by `from helper import *`, even when `helper` exports a replacement tuple. I confirmed the parser returns the original tuple. An agent moving the list into a shared helper could leave newly recorded tests classified as free. Reject wildcard imports in `ci_plan.py` and add a regression for this case.

5. **Blocking (inside the model) | Branch pushes miss the lane check.** `.github/workflows/ci.yml:26–29` triggers push CI only on `main`, while `CLAUDE.md:355–360` says every push and pull request. An agent can push a branch with an unapproved guarded edit and get no lane result until it opens a PR. Run the lane check on branch pushes, or obtain an explicit amendment narrowing the rule.

6. **Blocking (inside the model) | The import test misses a normal import form.** `tests/test_lane_experimental_imports.py:39–54` detects `importlib.import_module(...)` but misses `from importlib import import_module` followed by `import_module("refute.experimental.probe")`. The detector returned no violations in memory. Resolve direct and aliased imports of `import_module` and test this form.

## Decisions and regressions

`--no-divider`, per-commit ROADMAP scanning, the opening token’s phase and charter binding, and the runner-temp worktree bootstrap are present. D1’s final-trailer and conditional lookup rules are implemented, including the linked charter comment at the opening instant. D2’s trusted revision, permissions and range checks are wired, and both matrices depend on `lane`. D3 requires regular, parseable registries and removal trailers, with the empty assertion pinned to adoption. The exceptions are listed above.

**Non-blocking test gaps.** At `tests/test_lane.py:647–697`, the activation regressions detect invalid history on a successor and leave the bad tip untested. The actual-old-checker bootstrap test at line 928 would fail with the prior wrapper’s temp-file layout. The refusal cases at line 948 already had equivalent guards in the prior wrapper and assert only nonzero status. Inject a failed merge `rev-list` with empty stdout to exercise the exit-status fix itself. The fork fixture at line 808 simulates the Python range check. I confirmed that the divider, opening and tuple regression tests fail against `5245bd03`.

## Limits, scope and verification

- **Outside the model (for `limits.md`).** A deliberately computed import name can evade the static scanner. Record that limit alongside the ordinary import form that should be caught. L1 and L2 cite the relevant prior findings, and the conduct list matches the confirmation review. Narrow L1’s exact-tree rationale to approvals outside an open phase and L2’s push coverage to the workflow’s actual triggers.
- **Non-blocking.** `CHANGELOG.md:9–11` still attributes the lane check to `plan`. Name the separate `lane` job.
- **Scope.** The only changed file outside the allowlist and implementation records was the v0.5.14 run log, retroactively authorized by PD3-FIX-1 item 1. No dependency pin changed, `src/refute/experimental/` is absent, and the lanes remain inactive.

I verified the clean detached checkout at `257266e3`, reviewed the authority and implementation diffs, and ran 38 read-only test bodies plus in-memory probes. I did not run write-producing fixtures, live Actions, the GitHub approval API, or exact-SHA full CI.

