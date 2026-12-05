# v0.5.19 block DR: Codex's check of the closing

Labels: `exploratory`, `method_status: not_validated`.

This is block DR, step 4 (CLOSE-V0519,
[#218, comment 7429470983](https://github.com/klucilla/refute/issues/218#issuecomment-7429470983),
items 3 and 5): one Codex check round on the dated correction file and the closing. It is budget
round 27 of 30 (charter amendment 1), leaving 3.

- **How it ran:** read only (sandbox read-only), on CPUs 8 to 31, through
  `.cache/v04/tools/codex_affinity.ps1 -Workdir`, in a new thread.
- **What it reviewed:** a clean detached checkout of `92421fe5` (the closing commit) and its parent
  `3aa70e69` (the gate, correction, errata, translation and CI records).

| Round | Reviewed | Prompt | Answer, unchanged | Verdict |
| --- | --- | --- | --- | --- |
| 1 (budget 27) | `3aa70e69`, `92421fe531ff90eb7c2e47f6341744725fd302ec` | [`prompt-r1.md`](prompt-r1.md), 6,336 bytes, SHA-256 `a01fe62d439e9fc48e68dcb3f5f05acaf34c99a1109c39b6e7b3116ccb202e05` | [`answer-r1.md`](answer-r1.md), 4,703 bytes, SHA-256 `40ea2c363808ad36ec8d640838b8fab382cd2bfcddef1561f5bd6b78fbc3cae0` | `FIX_REQUIRED` (6 fixes) |

- **Thread:** `01a243e6-d681-76c2-8131-654679248d8c`.
- **Usage, as the run reports it:** 1,800,523 input tokens (1,695,488 cached), 13,550 output
  (3,002 reasoning).

## Applied

All six fixes were applied with Codex's text, in the commit that stores this record:

1. **The CI exclusion** (`ci.yml`, both format steps) became
   `--extend-exclude="docs/**/*codex*/**/*.md,calibration/**/*codex*/**/*.md"`. Checked locally
   with CI's other exclusions: 2,376 files were checked and all were already formatted, against
   2,641 without the exclusion, so 265 stored Markdown files were excluded and no Python file.
2. **The correction file, scan counts and `.rpc` scope:** the column is now "Files listed", and the
   unread set is described with the rerun's header reading of the `.rpc` cases.
3. **The cap chronology:** the records establish the breach by the end of the second scan, not when
   the cap was first crossed. The approved report's sentence is described as the figure of a single
   scan.
4. **ROADMAP:** the charter was approved as committed at
   `ba44599e659c0cf0c4bfb3cb7fbd82b7d101f6b7`, with its blob unchanged since `e0d2c350`.
5. **The errata:** a line labels both entries exploratory, `method_status: not_validated`, and post
   hoc.
6. **The CONSULT2 translation:** two wordings changed ("for 2-minute cadence"; "divides λ by
   four").

## Not done

- **No second round:** block DR allows one.
- **Why that is enough:** fix 1 changes a CI exclusion that the closing names, not a rule,
  threshold or case list. It was checked locally as stated above, and CI on the pushed commit is the
  check that counts.
