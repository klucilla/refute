# AY2: the declared exception to revision 4, line 633, for commit 774ce6e8 and run 46256318246

Written under the maintainer's decision AZ1 (#218, block AZ, recorded in comment 7256408666).
Labels: `exploratory`, `method_status: not_validated`.

## The decision

Revision 4, section 8, test 9, line 633 ("After the source change, the full suite runs. Only the
listed IDs differ from before, each replaced, and none is excluded.") is met for commit
`774ce6e8a76d3d48b18a9c88b8b7bc767041359f`, with one declared exception: the 13 digest tests of
`tests/test_rednoise_propagation.py` skipped in the job `windows-2025 / Python 3.13.16 / heavy-e`
of run 46256318246.

- **It changes neither revision 4 nor any rule.** It holds for this commit and this run only.
- **Codex's verdict stays as recorded:** `REFUTED`, in
  `docs/validation/v0.5.13/step3/s2/codex-ay2-r1-answer.md` (commit `1c439e6e`), unedited.

## The 13 IDs

Each is `tests/test_rednoise_propagation.py::test_p1_with_the_switch_off_every_analysis_is_unchanged[<key>]`, with `<key>`:

1. `blend|0|white`
2. `blend|1|white`
3. `eb_odd_even|0|white`
4. `eb_odd_even|1|white`
5. `eb_secondary|0|white`
6. `eb_secondary|1|white`
7. `noise|0|white`
8. `noise|1|white`
9. `planet|0|correlated`
10. `planet|0|white`
11. `planet|1|white`
12. `vanishing|0|white`
13. `vanishing|1|white`

- In that shard, the job's `skipped=13` can only come from this test: it is the only skip
  marker in the shard's four files (`test_capacity_plan.py`, `test_rednoise_propagation.py`,
  `test_rmin_derivation.py`, `test_v05_paired.py`).
- The shard holds the file's 27 IDs, 13 of them this parametrized test.

## The logs (GitHub job logs, saved by the unit `ay2-ci-evidence`; SHA-256 in `step3/s2/ay2-ci-evidence.json`)

**After:** run 46256318246 (`774ce6e8`), job 141325680763, log SHA-256
`4e9808f798fc1c388ea1540fd19e7d612248e8e8543d93dc58fe97a2a5b9d189`:

```
2026-11-29T11:33:37.7010010Z ..........................sssssssssssss................................. [ 85%]
2026-11-29T11:34:08.3457964Z 71 passed, 13 skipped in 435.25s (0:07:15)
2026-11-29T11:34:08.5560068Z tests=84 failures=0 errors=0 skipped=13
```

**Before:** run 46226152476 (`9870b6d9`), job 141231640474, log SHA-256
`01c1a3098cd60559e693f05fe39948e306ee2001cca76f9bcb89bb74abd88938`:

```
2026-11-29T05:15:50.5556279Z 84 passed in 1041.51s (0:17:21)
2026-11-29T05:15:50.8444375Z tests=84 failures=0 errors=0 skipped=0
```

## The guard (`tests/test_rednoise_propagation.py`, lines 63 to 89)

- **The reference** (lines 63 to 68): Python 3.13 and numpy's enabled CPU features on the
  reference machine.
- **`SAME_PLATFORM`** (lines 79 to 84) is the conjunction of four facts about the machine:
  - `sys.platform`;
  - the numpy version;
  - the Python minor version;
  - `_cpu_features()`, numpy's enabled CPU features (lines 71 to 76).
- **The marker** (line 87): `@pytest.mark.skipif(not SAME_PLATFORM, reason="the analysis digests are bound to their platform")`.

Commit `774ce6e8` changes only `src/refute/packs/tess/screen_d5.py`. It touches none of the four
inputs of the guard. That the two Windows runners differed in CPU features is an inference: the
logs do not print them.

## Why these tests are outside the change

- **The fixture:** these tests analyse `synthetic.scenario_data(...)` with `_plan()`, built from
  `synthetic.fast_plan_dict()` (`{"search": ...}`). That plan has no `discovery` section.
- **No screen:** `pipeline.is_v5` is false, so `screen_d5.compute_screen` is never called
  (`pipeline.py`, `if is_v5(plan): extras["screen"] = screen_record(...)`).

## The local run on the reference machine

The maintainer's machine is the reference machine, where `SAME_PLATFORM` holds.

**The run:** `tests/test_rednoise_propagation.py` through `scripts/run_tests_affinity.ps1` (the
meter's unit `pytest`, run `.cache/v0513/runs/pytest__c1dd76927156`). By JUnit: **27 tests,
0 failures, 0 errors, 0 skipped.** The 13 IDs above passed.

**Its `src/`:** `git diff 774ce6e8..HEAD -- src/ tests/` was empty when it ran (unit `git-read`),
so `src/` was the commit's.

**The JUnit, stored byte for byte:** `docs/validation/v0.5.13/step3/ay2-exception-junit.xml`
(4,073 bytes, SHA-256 `e6382535bc8e3400b78dd0d23ccd2de1b6f611086d8fc48ffff1ae33cbc59a27`).
