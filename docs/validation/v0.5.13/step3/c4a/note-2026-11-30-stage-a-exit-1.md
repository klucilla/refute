# Stage A of correction 4's calibration: exit 1 (note of 2026-11-30)

Labels: `exploratory`, `post hoc`, `method_status: not_validated`.

This note records stage A's outcome under the maintainer's block BR, item 2 (#218, block recorded
in comment 7266310897). It changes no record: the plan, the tool, the approval record and the
result stay as committed.

## The run and its record

- **The approval:** the maintainer's #218 comment
  [7265818771](https://github.com/klucilla/refute/issues/218#issuecomment-7265818771), recorded
  by the unit `c4a-approval` in `rerun-approval.json` (SHA-256
  `9c8cc0bf8149eafe0c4144b7aefa859d2dc6c895f863176b6d47b654e3652c11`).
- **The run:** once, as the unit `c4a-stage-a`, through `launch_v9.py`, with no argument,
  approval or retry. It exited 0 after 988.938 CPU-s, with 0 bytes downloaded.
- **The record:** `c4a-stage-a.json`, 1,658,691 bytes, SHA-256
  `44005540960c5f3b54c82a9bb98d049cdacff12b4fc7b468a9a296b77f5bdf4b`, committed in
  `dec864a293950d8bbe1a93bfe615df3d3440100d`, with the single-use marker
  `c4a-stage-a-consumed.json`.
- **The plan:** `plan.md`, SHA-256
  `e77474dae24232cfbb90a0026860ac0c76e4cbd7b8584a601a765a4916a3df11`.

## Exit 1

No value of the grid {2, 4, 8, 16, 32, 64} meets every gate in both classes.
- **The gates, per class:** null fails at most 3 and red fails at least 937, with zero
  `not_assessed`.
- **The denominators** follow correction 4's calibration-only exception for the 23 non-evaluable
  (TIC, slot) pairs: 998 quiet and 979 active.

| ν₀ | quiet null fail / n.a. | quiet red fail / n.a. | active null fail / n.a. | active red fail / n.a. | meets every gate |
| --- | --- | --- | --- | --- | --- |
| 2 | 6 / 0 | 848 / 0 | 9 / 0 | 957 / 0 | no |
| 4 | 8 / 0 | 866 / 0 | 9 / 0 | 961 / 0 | no |
| 8 | 8 / 0 | 891 / 0 | 13 / 0 | 962 / 0 | no |
| 16 | 9 / 0 | 917 / 0 | 17 / 0 | 966 / 0 | no |
| 32 | 16 / 0 | 933 / 0 | 28 / 0 | 970 / 0 | no |
| 64 | 24 / 0 | 949 / 0 | 35 / 0 | 973 / 0 | no |

"n.a." is `not_assessed`. In every row, both classes miss the null gate. The quiet class also
misses the red gate from ν₀ = 2 to 32.

## The oracle's self-test

7,908 cases were compared with the independent oracle: **0 mismatches**.

## The recount that reproduces the panel

The read-only unit `br-recount` recounted the record. Its output is
[`br-recount.json`](br-recount.json); this is verification, not a rerun.
- **Correction 3 against the panel:** the correction 3 fail and `not_assessed` counts that stage A
  recomputed match the panel's recorded result in every class and arm (`step3/s3-result-r.json`,
  SHA-256 `69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da`):

  | Class | Null fail / n.a. | Red fail / n.a. | White fail / n.a. | Alternating fail / n.a. |
  | --- | --- | --- | --- | --- |
  | quiet | 51 / 2 | 972 / 2 | 931 / 2 | 895 / 2 |
  | active | 79 / 21 | 976 / 21 | 368 / 21 | 967 / 21 |

- **Correction 3 against rule 3:** no case that passes under correction 3 fails under rule 3 at
  any ν₀ (0 cases).
- **The gate table.** It was recomputed from the rows' state strings alone, and it equals the
  record's table at every grid value. That covers every arm's rows, scored denominators, fails
  and `not_assessed`, the gate booleans, the qualifying values (none) and the exit (exit 1).
- **The adviser's check:** the maintainer's adviser reported the same checks in block BR's
  preamble.

## The plan's commitment

The plan's exit 1 applies (`plan.md`, section "The exits"). Stage A ends, and this table is committed as an
exploratory, post hoc record. **No other grid, rule or subset is tried in this phase.**
- **Correction 4 and amendment 10 revision 2:** neither is adopted. Their status is recorded in
  [`docs/plans/v0.5.13-spec-correction-4-status-2026-11-30.md`](../../../../plans/v0.5.13-spec-correction-4-status-2026-11-30.md).
- **#224 is not met in this phase.**

The result is not a validation of F1 or of rule 3, and it is not a verdict on any claim.
