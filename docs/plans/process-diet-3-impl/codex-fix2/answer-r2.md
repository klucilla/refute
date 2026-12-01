BLOCK

## Round-one findings

1. **Blocking (inside the model) | Activation is partly fixed.** An activation commit with an extra staged file now fails at the tip and in step 6b. I reproduced both failures and confirmed that `257266e3` passes the same cases. The new regressions cover them. A staged `ROADMAP.md` containing the marker and an invalid UTF-8 byte still fails during snapshot loading, before marker validation. I reproduced step 6b reporting “the lanes are not in force” and allowing the commit to proceed. Make an unreadable staged activation record a refusal, even when HEAD is still inactive. `scripts/lane.py:839–869,915–947`, `scripts/commit_checked.py:185–199`, `tests/test_lane.py:694–738`.

2. **Blocking (inside the model) | Fatal HEAD errors now refuse, but the probe still conflates statuses.** I confirmed that exit 128 raises. The new fixture covers ordinary, unborn and corrupt refs through a helper absent from `257266e3`. It does not exercise the old step 6b failure directly. The helper decodes `symbolic-ref` output before checking its status, contrary to FIX-2 item 4. It also treats `show-ref --verify -q` exit 1 as absence. That exit also covers lookup failures. If the ref becomes unreadable between probes, step 6b can infer an unborn branch. Check status before decoding and use an existence probe that distinguishes absence from lookup errors. `scripts/lane.py:872–893`, `tests/test_lane.py:718–727`. [Git’s status handling](https://raw.githubusercontent.com/git/git/v2.55.0/builtin/show-ref.c)

3. **Blocking (inside the model) | The original closing case is fixed.** The regression rejects `STOP-V0514` and fails on `257266e3`. A direct switch from open `v0.5.14` to open `v0.5.15` still passes with only the new phase’s opening comment. I reproduced it in memory. Require the existing phase’s approved close before accepting a different phase ID. `scripts/lane.py:553–574,598–600`, `ROADMAP.md:8–16`, `tests/test_lane.py:439–452`.

4. **Fixed | Wildcard import.** `from helper import *` now invalidates the recorded-value tuple. I confirmed the updated regression fails on `257266e3`. `scripts/lane.py:285–338`, `tests/test_lane.py:163–193`.

5. **Blocking (inside the model) | Branch coverage introduces a CI evidence regression.** The branch trigger test fails on `257266e3`, and the new `plan` condition preserves the job path for main pushes, PRs, tag `create`, schedules and dispatches. Bare `push` also enables **tag pushes**, adding a second run alongside `create`. Even with `branches: ['**']`, pushing a feature tip and later fast-forwarding main to it produces two push runs for the same SHA. I reproduced the existing order-proof reader rejecting those two runs. The publication reader can also select the feature run’s earlier timestamp. Exclude tag pushes and preserve the main-only evidence stream. Isolating branch lane runs in another workflow or changing the evidence readers requires scope authorization. `.github/workflows/ci.yml:22–36,49–53`, `src/refute/packs/tess/discover/pilot.py:768–781`, `src/refute/selection/publication.py:133–150`, `tests/test_lane.py:455–464`. [GitHub push-filter semantics](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpushbranchestagsbranches-ignoretags-ignore)

6. **Blocking (inside the model) | Positional imports are fixed.** The new assertions catch the original form that `257266e3` misses. The detector still accepts the ordinary literal call `import_module(name="refute.experimental.probe")`. I reproduced it. Inspect the `name=` argument and resolve literal relative names with their package. `tests/test_lane_experimental_imports.py:52–75,128–152`.

## Limits, scope and verification

- **Non-blocking.** The changelog names the correct job. The unknown-PR-head wrapper test reaches the intended error path, but `257266e3` already rejects it. `CHANGELOG.md:9–13`, `tests/test_lane.py:1015–1040`.
- **Outside the model (for `limits.md`).** L3 correctly records deliberate computed-name evasion. Its wording should distinguish that from ordinary literal calls still missed. L1’s approval distinction is accurate. L2 should qualify its trigger coverage, and L4 should acknowledge the branch-run impact on main’s SHA-based evidence. `limits.md:25–44,68–88`.
- **Scope.** The fix and review records stay within the authorized files. No dependency pin changed. `src/refute/experimental/` is absent and the lanes remain inactive.

I verified the clean detached checkout at `5826f476`, ran 40 read-only test bodies, and compared the prior blobs with in-memory probes. I did not run write-producing fixtures, the full wrapper, live Actions, the approval API or exact-SHA full CI.

