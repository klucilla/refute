# The blind review of specification correction 4 and amendment 10, revision 2

Stored under the maintainer's block BP (#218, recorded in comment 7264846085). Labels:
`exploratory`, `method_status: not_validated`.

**This is a review by a language model, not a verdict of Refute.** It informs the maintainer's
decisions; it changes no recorded result.

## What it is

- **Who and when:** the maintainer's adviser, on 2026-11-29.
- **The reviewer:** one Fable agent, read only, authorized by the maintainer (block BO, decision 2).
- **The package:** built from commit `69854cedfbe3d90af6aa91b60102829470cc642f`. `MANIFEST.md`
  lists every file of the package with its size, SHA-256 and source.
- **The verdicts** (`result/answer.md`, section 1):
  - **specification correction 4**
    (`docs/plans/v0.5.13-spec-correction-4.md`, commit `583278bd`): **`NOT_APPROVABLE`**;
  - **amendment 10, revision 2**
    (`docs/plans/v0.5.13-charter-amendment-10-rev2.md`, commit `6e85ae90`): **`NOT_APPROVABLE`**.

  There are 6 blocking items (4 on the correction, 2 on the amendment) and 12 non-blocking items.
- **The reviewer's proxy** (exploratory, post hoc, not F1, without rule 3's inverse-V_k centring):
  no ν₀ of the grid {2, 4, 8, 16, 32, 64} meets the quiet class's gates (null 6 to 28 against
  at most 3; red 849 to 952 against at least 937).

Correction 4 and amendment 10, revision 2, are not adopted and not edited. Under block BP they
stay paused.

## The stored files

The adviser's three files were copied byte for byte from `.cache/v0513/blind-review-c4/` by the
meter's unit `store-file`. Before the copy, the unit `bp1` (`check`) found each SHA-256 equal to
the maintainer's value in block BP.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `PROMPT.md` | 6,926 | `15611181d40567b3065c2224fe4225364affcb030709c7c894f6c07965139dfd` |
| `MANIFEST.md` | 7,901 | `4d5a2cd5987219879fc9f07c1e9e95c925a6e46763049b4fd67b475390d3bf8a` |
| `result/answer.md` | 20,095 | `4387a7f6f97ee768db8728369985c31ca3652df7d4c11120b281e028ce10ffe1` |

**The three decision comments.** Their bodies are stored as `decisions/comment-<id>.md`. Each is
the stdout of a metered `gh api repos/klucilla/refute/issues/comments/<id> --jq .body`, bound to
the journal. `bp1` (`check`) found each equal to the size and SHA-256 that `MANIFEST.md` lists:

| Comment | Bytes | SHA-256 |
| --- | --- | --- |
| 7263790474 (block BN) | 4,826 | `cbfc6dd2d6b880c1e567ee54136450d818a676f5f027cc9f8b1ef94824c26889` |
| 7264151266 (the rerun approval of `bm-diag-v2`) | 2,558 | `75daf215f94b7d6044dd3fb2906d0a7667cf407922caea910f4c91bf706a8d31` |
| 7264162968 (block BO) | 5,083 | `5f0282d6369467dbb27d80875911c602245627169af37d63c03f88ee5fd4f294` |

The package's other files are copies of tracked files at `69854ced`. `MANIFEST.md` lists them
with their SHA-256, and they are not copied again here.
