# AZ2: the projected downloads to the seal of step 3 (2026-11-29)

Written under the maintainer's decision AZ2 (#218, block AZ, recorded in comment 7256408666).
These are projections, not measurements. Labels: `exploratory`, `method_status: not_validated`.

## The starting point

- **Charged now:** 5,439,303,264 bytes, from `caps-ledger.json`, field `charged`, after the
  record of block AZ. AZ1's push (2 MB) and this stop's post (5 MB) bring it to about
  **5,446 MB** when the work would resume.
- **The ceiling:** 6,000 MB (amendment 5b). 1 MB = 1,000,000 bytes.

## The charge per unit (the current charging, AZ2's rule included)

| Unit | Charge |
| --- | --- |
| `gh2` to `gh5` (an issue comment, `run list`/`watch`, `api GET`) | 5 MB each, the declared estimate (not measured) |
| `push` | 2 MB each |
| `codex` (one round) | 50 MB each, the declared estimate (not measured) |
| `order-proof-v2` | 2 MB (its recorded upper estimate) |
| `s3-approval` | 5 MB |
| `s3-synth2-run` (one part; `ci_evidence` at launch) | 5 MB per part |
| `s3-screen` (MAST reads) | measured (`transfer.json`); per product read, 2.0 to 2.9 MB assumed. The step 3 plan says "about 2 to 3 MB each"; no SPOC product has been read in this phase. Skipped and full-mask positions read nothing |

## The projection by phase (low to high, MB)

| Phase | Units counted | Low | High |
| --- | --- | ---: | ---: |
| AZ3 (#227's JUnit on 774ce6e8) | offline; 0 to 1 `gh` for an approval check | 0 | 5 |
| AZ4 (manifest S2) | Codex 1 to 3; `gh` 3 to 5 (CI list/watch, the stop post); 2 pushes (normal, order proof); 1 `order-proof-v2` | 71 | 181 |
| S2 (the run) | 1 `s3-approval`; `gh` 4 to 7 (record, stop, CI); 1 to 2 pushes; 1 to 3 run parts; Codex 0 to 1 | 32 | 109 |
| Screening | Codex 1 to 3; 1 order proof; 1 approval; `gh` 4 to 7; 2 to 4 pushes; MAST 40 to 123 products at 2.0 to 2.9 MB (DEV-H: 8 positions, 5 with a full-phase mask, so at most 3 reads; DEV-T walked to a class goal of 20, at most 120) | 161 | 557 |
| Panel (Part R) | Codex 1 to 3; 1 order proof; 1 approval; `gh` 4 to 7; 2 to 4 pushes; 0 to 40 products read again, if not taken from the screening's bytes | 81 | 316 |
| Seal (step 3's report and review) | Codex 1 to 3; `gh` 4 to 8; 2 to 4 pushes | 74 | 198 |
| **Total** | | **419** | **1,366** |

## The test of AZ2: does it fit in 6 GB with 10 % slack?

| Reading of "10 % slack" | Low | High |
| --- | --- | --- |
| The projection plus 10 % fits: 5,446 + 1.1 × P ≤ 6,000 | 5,907: fits | 6,949: does **not** fit |
| The total stays within 90 % of the ceiling: 5,446 + P ≤ 5,400 | does not fit (already 5,446) | does not fit |

**Decision: it does not fit. STOP** (AZ2). AZ3 and AZ4 were not started.

**Proposed, not adopted:** amendment 8,
`docs/plans/v0.5.13-charter-amendment-8-download-ceiling.md`, which raises the ceiling from 6 GB
to 8 GB:
- **reading 1:** 5,446 + 1.1 × 1,366 = 6,949 ≤ 8,000;
- **reading 2:** 5,446 + 1,366 = 6,812 ≤ 7,200, which is 90 % of 8 GB.

**Where the projection is uncertain:**
- **The MAST product size:** assumed, not read.
- **The number of DEV-T positions walked:** it depends on the classes found.
- **Whether the panel reads its products again.**
- **The number of Codex rounds:** each round is charged 50 MB, the largest item after the
  products. About 4 to 12 rounds remain, 200 to 600 MB.

Under AZ2's rule, a unit whose real download is measured is charged its measurement from now on.
This applies to the screening's MAST reads. The `gh` and Codex units are not measured; their
estimates stay (amendment 5, charging `gh` by measured bytes, was rejected in Z1).
