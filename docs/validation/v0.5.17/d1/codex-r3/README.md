# v0.5.17 Codex round 3 of 8: the D1 record revision 3 and the tools, before any binding run

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `d409a230713402409a22fe35c72490aaafc677d1` (the D1 record revision 3 and the tools), in the same clean detached checkout under `.cache/v0517/`, moved to that commit |
| Prompt | [`prompt.md`](prompt.md), 3,060 bytes, SHA-256 `773c58188c0e5df926fc69c477aaa4fbcbd2f5dcd9fd9c31a313a5d211e4fcd7` |
| Answer, unchanged | [`answer.md`](answer.md), 4,983 bytes, SHA-256 `32f42878828cf3a094720504556f7741198fa4d94137c99c18afdc0b5719112a` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Thread`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (resumed) |
| Usage, this round | 3,217,108 input tokens (3,031,680 cached), 28,023 output tokens (15,567 reasoning) |
| Usage, rounds 1 to 3 summed | 6,383,689 input tokens (5,943,296 cached), 59,618 output tokens (30,669 reasoning) |
| Verdict | `FIX_REQUIRED`; on the new S1 law, `READING` (within D1's remit, the target unchanged); one blocking item; it ran no phase tool and computed no threshold |

**Applied in the D1 record's revision 4 and `sim17.py`:** the floating-point error budget of the
enclosures, made explicit term by term (h's exponentials and sin, the cumulative sums, the
transformed correlation and its knot lookup at the ends of its interval, the means and the
division, the final ratios), each an outward widening with its bound; the endpoint and scipy
comparisons kept as cross-checks. Non-blocking points applied: "a mixture of Gaussians with
different correlation matrices"; the existence argument with g_I's convexity, toy-1's estimates
described as evidence of feasibility. Round 4 checks the budget on the same thread.
