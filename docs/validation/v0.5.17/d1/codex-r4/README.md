# v0.5.17 Codex round 4 of 8: the D1 record revision 4 (the enclosures' error budget)

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `a0f9996e7e2b1a66a82e1d7e73fc0d06eb33f7ae` (the D1 record revision 4 and `sim17.py`), in the same clean detached checkout under `.cache/v0517/`, moved to that commit |
| Prompt | [`prompt.md`](prompt.md), 1,396 bytes, SHA-256 `4ec587263ed28de5d7a2f782da8f28fefa45258cd97d13d21dbef6fa86e63b74` |
| Answer, unchanged | [`answer.md`](answer.md), 3,522 bytes, SHA-256 `bd57a70656ad901e4a3654fe23c0b32509c9180fcb91e625004f4851b87861c9` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Thread`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (resumed) |
| Usage, this round | 3,802,722 input tokens (3,598,080 cached), 33,345 output tokens (19,360 reasoning) |
| Usage, rounds 1 to 4 summed | 10,186,411 input tokens (9,541,376 cached), 92,963 output tokens (50,029 reasoning) |
| Verdict | `FIX_REQUIRED`, two blocking items; no other launch blocker; it ran no phase tool and computed no threshold |

**Applied in the D1 record's revision 5 and `sim17.py`:**

1. The integrand's budget split at 1 − sin u = 1/128 for both thresholds: A and, above the split,
   B widened relatively (argument, sin and exp rounding); B widened by 1e-300 absolute for
   subnormal values and enclosed by [0, 1e-300] below the split; the last knot's upper value
   raised for the interval from fl(π/2) to π/2; ρ normalized by the enclosure of q(1) = p(1 − p)
   (lower over upper, upper over lower), so scipy's normal tail is only a cross-check.
2. Each stored pair correlation enclosed by ±1e-12 within [−1, 1] before the affine transform, a
   stored |r| above 1 + 1e-12 invalid; the transformed interval's absolute value looked up at both
   ends.
