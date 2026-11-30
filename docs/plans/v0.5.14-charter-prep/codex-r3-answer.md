## Verdict

`APPROVABLE` as draft charter text at `f17a53a43dab8a73ca61d0bafefaf6f79535b5a3`. All three round 2 blockers are resolved. Phase approval remains the maintainer’s decision.

## Blocking items

None.

- **E1 and E2:** The estimator sums over `D` and requires `ν ≥ 4` before division. E1 preserves the phase records by hash, E2 uses them once per included phase across both arms, and the exposed-panel count reference points to §5.2.2. [E1 and E2](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:182)
- **Authorizations and stops:** §7 consolidates (b), (c), and (d). The Branch A comment retains explicit approvals and intervening checks. The final R2 measurement manifest still requires separate approval of its exact SHA before scoring. The closure sequence includes the seal, both gate reviews, and the report approval. [Checkpoint chain](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:333), [closure sequence](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:558)
- **Caps:** E1-S budgets four passes, E2-A includes predictions for the eligible phantom phases, and the pre-launch refusal applies to the frozen implementation. Every §9 figure matches `projection-r3.json`. [Cap table](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:478), [projection](/C:/Projetos/refute/docs/plans/v0.5.14-charter-prep/projection-r3.json)

| Resource | Projection with 1.1 factor | Ceiling | Slack |
|---|---:|---:|---:|
| CPU | 75,137.0 CPU-s | 82,800 CPU-s | 7,663.0 CPU-s |
| Downloads | 3,891,871,507 bytes | 5,000,000,000 bytes | 1,108,128,493 bytes |
| Peak disk | 3,232,245,631 bytes | 5,000,000,000 bytes | 1,767,754,369 bytes |

## Non-blocking items

- `projection.py` retains a comment saying E1-S uses `×3`. Replace it with “E1-S uses four S2-equivalent passes: three phantom-phase computations and one baseline-oracle computation. E2-B uses 1.25 passes for the unchanged no-detrend path.” The executable factor is already correct. [Projection source](/C:/Projetos/refute/docs/plans/v0.5.14-charter-prep/projection.py:35)
- The Branch B cost summary omits the gate and report from its list. For consistency with §10, use “Branch B uses step 0, E1, the evidence record and its reviews, the seal, both phase gate reviews, and the report.” [Branch B cost summary](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:525)

## What I checked and did not check

I verified `main` at the requested SHA, compared the round 3 diff with the round 2 replacements and inherited approval rules, and reproduced the pinned cost basis and revised projection **byte for byte in memory**. I also rechecked all 42 indexed Git records and verified that the earlier generated artifacts retain their bytes.

I did not run E1, E2, F1, or scientific tests, open light-curve products or unexposed data, or verify live GitHub approvals or CI. No files or repository state changed.