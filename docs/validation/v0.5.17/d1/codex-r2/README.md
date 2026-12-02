# v0.5.17 Codex round 2 of 8: the D1 record revision 2 and the tools, before any binding run

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `9a59af30ea29cea20468c48c631cff8b551942ae` (the D1 record revision 2 and the tools), in the same clean detached checkout under `.cache/v0517/`, moved to that commit |
| Prompt | [`prompt.md`](prompt.md), 2,778 bytes, SHA-256 `ff4d155e620afe0dd823860eac75488d2f44ba7c4e74203e5026e43d892a949f` |
| Answer, unchanged | [`answer.md`](answer.md), 7,718 bytes, SHA-256 `b8f5effb98ecfa8962905a1b24decd20827724c105c4ee0a4b6d3cafe55e022c` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Thread`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (resumed from round 1) |
| Usage, this round | 2,038,619 input tokens (1,890,816 cached), 19,961 output tokens (10,055 reasoning) |
| Usage, rounds 1 and 2 summed | 3,166,581 input tokens (2,911,616 cached), 31,595 output tokens (15,102 reasoning) |
| Verdict | `FIX_REQUIRED`; on the S1 floor reading, `TARGET_CHANGE`; five blocking items; it ran no phase tool and computed no threshold |

**Settled:** the floor reading is withdrawn; it is not put to the maintainer. The charter's §3
lets D1 "fix its valid construction", so revision 3 keeps the per-state target (each ratio inside
[3.99, 4.01]) and changes the S1 law, by a rule stated in the record, to a two-point mixture of the
common factor with two parameters for the two targets. Its other items, in revision 3 and the tools:

1. Per-state attainment restored; the direction claim replaced by Codex's sentence (S1's effect on
   the N1 null pass is empirical).
2. The solver searches λ ∈ (0, 1] with λ = 1 exact; its reasons separate "attainment not
   established" from invalid inputs, and none claims impossibility.
3. Validated enclosures replace the interpolated table: the integral over u (r = sin u) with a
   monotone integrand, outward widening, the total checked against p − p², and scipy's values
   required inside the enclosures (a refusal condition, not a record).
4. toy-2 is a gate (exit 1) with deterministic tallies, the three selection cases, a misaligned
   list refused and the full JSON round trip.
5. The launcher binds `seeds-2`'s prior files as committed reads (a fixed list), the canonical
   outputs, the pool (absent before the check, hash-matched after), the environment across the
   chain and the locked numpy and scipy versions; `provenance()` checks where the imported modules
   were loaded from.

Non-blocking points applied: the design effect labelled an approximation; the per-step CPU budgets
labelled estimates, the job CPU authoritative; leftover processes recorded and failing a launch.
Round 3 goes back on the same thread, with the READING / TARGET_CHANGE question for the new law.
