## Verdict

`NOT_APPROVABLE`

Round 1 items **5 and 7** are resolved. Item **2**’s S2 tally and branch criterion are resolved. Items **1 and 3** still need an explicit E1-to-E2 data contract. Item **4** preserves the final R2 approval, but the rerun authorization and closure sequence need clarification. Item **6** is reproducible and arithmetically correct. Its workload allowance still needs one correction.

## Blocking items

### 1. E1 must preserve the inputs to E2’s model check

**§5.2.1–5.2.2, lines 184–215 and 233–259, and §5.3, lines 288–299. Round 1 items 1–3.**

The prose excludes phases with fewer than two epochs, but the displayed formula still sums over every phase and is undefined at `K = 0`. More importantly, E1’s required record lists per-slot estimates and degrees of freedom but omits the phase-level `Q` and epoch membership that E2 must compare. The prior scores themselves are available. I found all 40 R and 80 S2 batch files, with finite recorded `oe_box` for every assessed null and red case. [E1 estimator](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:181), [E2 model check](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:288)

**Replace the displayed estimator and add the following to the E1 record and E2 check:**

> Let `D = {Δ : K_Δ ≥ 2}`. Use `ν = Σ_{Δ∈D}(K_Δ − 1)` and compute the displayed numerator over `D` only. Require `ν ≥ 4` before division. For S2 apply the same phantom calculation without detrending. A missing S2 phantom estimate is recorded with its reason and does not change the generating-covariance tally.
>
> The E1 protocol binds the archived R and S2 original score batches by hash and verifies their manifest identities and expected case keys. For every panel slot and phase, retain the phase identifier, included or excluded status and reason, retained epoch IDs and cadence membership, `K`, `Q`, `s2` where available, and epoch weight sums. Bind these records to the E1 summary by hash.
>
> E2 reads the hash-bound E1 records. Compare one observed and one predicted `Q` per included phase of each panel slot, counted once across the two arms. Use the same epoch membership and weights. `tr(M Cov(x))` is the model’s predicted noise contribution under the common within-phase mean approximation. A missing or mismatched phase, nonfinite prediction, or nonpositive class sum stops the check. Use §5.2.2 for the exposed-panel counts.

Change `§5.2.6` to `§5.2.2` at line 291 and remove the explanatory cross-reference at line 301. The signed contrast and the conditional fit treatment in §5.3 are correctly integrated.

### 2. Consolidate the rerun authorization and finish the closure sequence

**§§7–8, lines 393–443, and §§10 and 13, lines 522–529 and 567–572. Round 1 item 4.**

The final R2 manifest has its own exact-SHA approval after screening. The earlier shared comment names the S3 and screening checks, so those checkpoints are preserved. The remaining ambiguity is that §7 gives two versions of (b) and says “Authorize E1 once after Step 0” even though the heading grants authorization with the charter. The calendar also schedules the seal and report without placing the mandatory phase gate between them. [Pre-authorizations](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:382), [calendar](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:518), [phase gate rule](/C:/Projetos/refute/ROADMAP.md:10)

**Replace lines 393–422:**

> **(b) E1 and E2.** The maintainer’s charter approval authorizes each named rerun once. E1 may launch only after Step 0 and verification of the pushed E1 protocol. E2 may launch only after a valid E1 result permits Branch A and the pushed E2 protocol binds the frozen correction and complete E1 record. Each uses a metered single-use unit. The launcher verifies the charter approval and trigger, exact tool and unit hashes, order receipt, stored Codex review of that commit, and the protocol’s allowlist of inputs and outputs. The allowlist includes the original score records for E1 and the bound E1 records for E2. A missing binding refuses launch.
>
> **(c) Infrastructure retry.** Allow one retry per unit after a tool failure only with affirmative evidence that zero case outputs were produced and no case record was written. Require a stored Codex review of the exact tool-only fix, a fresh cap check, and an `infra` journal entry citing the failed attempt. An unknown output count does not qualify.
>
> **(d) Shared comment.** Each decision is explicit and names the deterministic check that must pass before its following step. A failed check returns to the maintainer. Keep the §8 stops, including the final R2 measurement manifest approval. Before chartered work starts, verify the maintainer’s approval citing the charter SHA and the ROADMAP link. Keep an append-only timestamped run record with provenance, coverage and all outcomes, and link it from the report. Keep one append-only errata log and use separate dated corrections for approved, locked, published or hashed records.

**Add after the calendar:**

> On the scheduled closure day, complete the seal, push the dossier SHA, obtain both §13 gate reviews on that SHA, and present the report and proposed disposition for maintainer approval. The Branch B infeasibility review is a separate decision input. If Branch A stops after E2, S3 or R2, record the failed and unrun steps and return to the maintainer for disposition. At expiry, apply the time-box stop even if the gate or report is pending.

### 3. The E1-S projection leaves the baseline oracle unbudgeted

**§9, lines 459–482 and 484–497, and `projection.py`, lines 34–41. Round 1 item 6.**

The `×3` rationale accounts for the three phantom `_noise_f1` computations. E1 also has to reproduce the original state and `oe_box` on the injected case. The archived score is the comparator for that fourth computation. Separately, the E2-A rationale still describes a panel pass plus smoother weights, with no stated allowance for the model predictions on the E1 phantom phases. The pre-launch refusal is present and should apply to estimates of the actual frozen procedures. [Projection factors](/C:/Projetos/refute/docs/plans/v0.5.14-charter-prep/projection.py:21), [charter cap table](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:457)

**Replace the E1-S factor and its explanation in `projection.py` and §9, then regenerate the projection:**

> E1-S uses four S2-equivalent passes as its planning estimate: three phantom-phase computations and one baseline-oracle computation on the original case. E2-A’s estimate includes the real-arm contrasts and the model predictions for every eligible E1 phantom phase. Before each scientific launch, verify that the estimate covers the operations of the frozen implementation, including identity checks and record writes. Apply the pre-launch refusal if the remaining path does not fit.

With only the E1-S change, that row becomes **22,830.1 CPU-s**, the CPU total becomes **68,306.4**, and the 1.1 reading becomes **75,137.0**, leaving **4,063.0 CPU-s** at the proposed ceiling. Replace the stale historical figures at lines 495–497 with:

> The pinned ledger has 2,996 rows and charges 30,894.932 CPU-s and 8,292,379,696 inbound bytes. Its Codex rows account for 5.10 GB over 102 rounds and its `gh` rows account for 2.288 GB. The projection includes routine overhead using the stated planned counts.

## Non-blocking items

- **Cap arithmetic checks out.** The current §9 rows and totals match `projection-r2.json`. Its reported high ends are **68,858.8 CPU-s**, **3,891,871,507 inbound bytes**, and **3,232,245,631 peak-disk bytes**. Disk slack recomputes to **1,767,754,369 bytes**. The script could expose that value in `slack.disk_bytes` alongside CPU and downloads. [Projection record](/C:/Projetos/refute/docs/plans/v0.5.14-charter-prep/projection-r2.json)
- **Known results are complete for the requested scope.** All 42 indexed Git records match at `2389be26`, including the eight additions. I found no further substantive omission. The three round 1 generated records remain byte-identical in Git. [Known-results index](/C:/Projetos/refute/docs/plans/v0.5.14-charter-prep/known-results-r2.md)
- **Align the summary wording with the decision rule.** At line 40, say “E1 screens whether to proceed with the proposed design on exposed data.” At line 347, use “Branch B (valid E1 table misses its criterion).” At line 591, use “Quiet red sensitivity may fall below 937 at an honest noise level.” Remove the orphaned table header at lines 576–577. Branch B’s evidence standard and the frozen limits are correctly preserved. [Question](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:33), [Branch B](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:347), [risk table](/C:/Projetos/refute/docs/plans/v0.5.14-charter.md:574)

## What I checked and did not check

I verified `main` at `bd5bfb8f318aae30195a3703eede10b11aec2f23`, reviewed the round 2 diff against block BW and the seven round 1 items, checked the archived score coverage, and verified all indexed blob hashes and last-change commits. I reproduced `cost-basis-r2.json` from the committed ledger and screening log and reproduced `projection-r2.json` from that basis. Both matched byte for byte with their output captured in memory.

I did not run E1, E2, F1, or scientific tests, open light-curve products or unexposed data, or verify live GitHub approvals or CI. No files or repository state changed.