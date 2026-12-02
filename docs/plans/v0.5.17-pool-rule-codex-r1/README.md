# v0.5.17 Codex round 7 of 8: the pool rule (the charter, §4, step 7)

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 4 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `d9450ff1a293a66266c03826b3ec88222b336938` (`docs/plans/v0.5.17-pool-rule.md`, revision 1, and its source record), in a clean detached checkout under `.cache/v0517/` |
| Prompt | [`prompt.md`](prompt.md), 2,874 bytes, SHA-256 `5a68d9fec1db4b52bc1866073a2816afd21135027df9e5a4c42fec2bfa2114ef` |
| Answer, unchanged | [`answer.md`](answer.md), 6,959 bytes, SHA-256 `8d3d829f901e551710e98f3d663b360efa1cd37aeb37e3a87bdc7db7506b8c9f` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`); no network |
| Thread | `01a23452-8e0d-7943-9ac6-f52ae101772d` (new; its own question) |
| Usage | 193,377 input tokens (167,808 cached), 6,043 output tokens (2,807 reasoning) |
| Verdict | `FIX_REQUIRED`, four blocking items, each with an exact replacement text |

**Applied literally in the rule's revision 2** (§2 eligible sectors, §3 the TIC frame, §4 item 1
the exposure inventory, §5 order and walk): UTC release and walk-completion cutoffs and the lock
timestamp; no prospective target list opened before the lock; the highest list version linked at
the release cutoff frozen by its bytes; the exposure inventory's sources, coverage and gaps, an
unbounded gap making every affected TIC ineligible; one global SHA-256 walk order committed before
any light curve, an empty transit mask for A, full-class and intermediate positions consumed, the
panel frozen before F1. Non-blocking: the EB licence record meets #34 and OPEN-V0517 item 5; the
ExoFOP export's coverage is the snapshot's TOIs (added to §4 item 2).

No second round: the fixes are Codex's own texts and change nothing beyond them; the rule goes to
the rule freeze review (charter §6) only when both criteria are met.
