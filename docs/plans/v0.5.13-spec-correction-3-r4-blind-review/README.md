# The blind review of specification correction 3, revision 4 (round 2)

Stored under the maintainer's decision AX1 (#218, block AX, recorded in comment 7250216935).
Labels: `exploratory`, `method_status: not_validated`.

## What it is

The same Fable agent that reviewed revision 3, resumed in the same conversation, read only, and
authorized by the maintainer. As the maintainer reports it, it used about 37 thousand more tokens,
on 2026-11-29. The review of revision 3 is stored in
[`v0.5.13-spec-correction-3-r3-blind-review/`](../v0.5.13-spec-correction-3-r3-blind-review/README.md).

**The verdict:** `APPROVABLE`, with no blocking items and 3 non-blocking items:
1. line 295, "fails the same way";
2. line 232, the Skowron et al. journal clause, which the reviewer could not confirm;
3. line 33, revision 4's own Codex rounds not recorded.

These items are handled by the dated correction file
`docs/plans/v0.5.13-spec-correction-3-r4/correction-2026-11-29.md` (AX3). Revision 4 is not
edited.

## The stored files

Copied byte for byte from `.cache/v0513/blind-review-sc3-r4/` by the meter's unit `store-file`.
Each SHA-256 equals the maintainer's value in AX1:

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `PROMPT-round2.md` | 2,021 | `042dce60208922a5e571da6a2d558de0f9effcf4ea9e65bf9b2fe8ba0515a8ec` |
| `result/answer.md` | 3,836 | `8eec355ebe10c60451ff0ee17ca47f503083ece931c8664460b989422c7a6b1c` |

## The round's other inputs, checked without copying

The unit `ax1-check` (`docs/validation/v0.5.13/tools/ax1_check.py`) wrote `inputs-check.json`.
- **The git copies at `5759e26b`.** Each file there is equal to the file at HEAD.

  | File | SHA-256 at `5759e26b` |
  | --- | --- |
  | revision 4 | `72fa6ab6baafd2f87f82cab0e4ef9751b0ec82184a963324a0d5350259129481` (the prompt's value) |
  | the diff from revision 3 | `520837036243521421614b58c84e91a3499b43992fc1f20a70c2234aed15e610` |
  | `aw2-floor-bias.json` | `aa639a7e75dcb878385d93261c5abc3eb9ab51a09510430b70445713a4e5cf4c` |
  | `aw2-m227-count.json` | `01e85c09e1808a5a99fbfed18d0f4bac9dd8ebc2cdd612005edb72017fad8409` |

- **The body of #218 comment 7249830163,** as the GitHub API returns it, with a final LF, has the
  maintainer's SHA-256 `61cc28e2d03ad565c8949bdd45aacaf27a18eaf76b040da2cc9dda57c689aaf0`.
