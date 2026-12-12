## Q1. Forward-looking classification

The classification concerns the underlying requirement that survives removal of the v0.5.24 machinery.

| Finding | Classification |
|---|---|
| R3-B1 | `promise-only` |
| R3-B2 | `promise-only` |
| R3-B3 | `blocker` |
| R3-B4 | `promise-only` |
| R3-B5 | `promise-only` |
| R3-B6 | `promise-only` |
| R3-B7 | `promise-only` |
| R3-B8 | `blocker` |
| G-2 | `blocker` |

Binding rules for the three surviving blockers:

- **R3-B3:** “The core never changes after the seal.” (`docs/right-of-reply.md:20-21`). Finality of sealed evidence survives. Thread-draining machinery is optional.
- **R3-B8:** “Any edit after locking = TAMPERED.” (`CLAUDE.md:237`). The execution must demonstrably use the authorized locked material.
- **G-2:** “No check may PASS without evidence that it examined data.” (`CLAUDE.md:286`). Also “missing, invalid or unverifiable required evidence” (`CLAUDE.md:157`). The printed value must be established reliably, regardless of the matching method.

**Total: three blockers and six promise-only findings.**

## Q2. Residual requirements

| Finding | What remains under B | Simplified local design |
|---|---|---|
| R3-B1 | Credible CPU and elapsed-time evidence within the approved caps. | Yes, through local measurement. |
| R3-B3 | Evidence that outputs and relevant logs are finalized before sealing. | Yes, identical requirement. |
| R3-B4 | Resource evidence and authorization for the local revalidation. | Yes, identical requirement. |
| R3-B7 | Evidence that scientific access stays within authorized sources, including the offline revalidation. | Yes, through verified local inputs and offline execution. |

## Q3. Hard enforcement and C-26

**No binding rule requires a hard, mechanically enforced CPU, time or disk bound** for this local execution absent an additional charter promise.

`CLAUDE.md:85` requires “resource caps (CPU-h, downloads, disk peak)”. Lines 180-183 require proportionate machinery and permit external measurement covering every applicable cap.

I would accept the following evidence for C-26.

- **CPU:** measured process-tree CPU consumption, including children, with elapsed time and affinity recorded.
- **Downloads:** verified local inputs, disabled network-fetch paths and evidence supporting zero scientific downloads.
- **Disk:** conservative bounds derived from the fixed inputs, bounded output writers, temporary files and applicable copies, supported by measured usage.
- **Admission:** adequate remaining headroom before each authorized execution.
- **Interruption:** record available evidence, stop if accounting is materially uncertain, and never assume missing consumption was zero.

Caps remain binding. Measurement does not excuse an overrun.

## Q4. R0 counts

Confirmed.

| Classification | Count | IDs |
|---|---:|---|
| Necessary | 31 | All except C-13 and C-30 |
| Excessive | 1 | C-30 |
| Unclear | 1 | C-13 |
| Missing | 6 | C-34 through C-39 |

**Entirely specific to option B:** C-16 and C-27.

C-17, C-18, C-23, C-25, C-26 and C-28 retain substantive requirements locally, with their hosted-specific provisions removed.

## Q5. Advance rule

**Yes.** Under `ROADMAP.md:27-43`, the maintainer can authorize a fourth C1 attempt as a change of approach without changing a rule. The three prior phases have already closed with declared limits under case (c). The maintainer should record the change-of-approach decision in the phase issue, identify the three prior attempts and their limitations, explain the material design change, establish the phase-specific direct-replication authority for the exposed files, and approve the new committed charter by SHA, linked from `ROADMAP.md`, with targets fixed before code. No infeasibility declaration or rule amendment is necessary, provided the new approach preserves every standing safeguard.