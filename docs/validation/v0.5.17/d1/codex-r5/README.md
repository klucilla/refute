# v0.5.17 Codex round 5 of 8: the D1 record revision 5 (the enclosures' budget)

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `3e9717d32ab89bd38d911b22104588bfa513aaab` (the D1 record revision 5 and `sim17.py`), in the same clean detached checkout under `.cache/v0517/`, moved to that commit |
| Prompt | [`prompt.md`](prompt.md), 1,277 bytes, SHA-256 `a0f5e980b6445ca756b84197668f927fc1734277b27923ef4d431b0f1efaea5b` |
| Answer, unchanged | [`answer.md`](answer.md), 3,079 bytes, SHA-256 `1d5c17412a2e2422fb04682ed7e72826b0d3698023fe0a52730152053ef5871e` (its links point into that temporary checkout or to public NumPy and Microsoft pages it cited) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Thread`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (resumed) |
| Usage, this round | 5,120,588 input tokens (4,884,736 cached), 37,747 output tokens (21,826 reasoning) |
| Usage, rounds 1 to 5 summed | 15,306,999 input tokens (14,426,112 cached), 130,710 output tokens (71,855 reasoning) |
| Verdict | `FIX_REQUIRED`, one blocking item: the budget assumed accuracy bounds of the platform's sin and exp; the rest sound by inspection; no other launch blocker |

**Applied in the D1 record's revision 6 and `sim17.py`** (Codex's suggested option): sin and exp
are enclosed directly in IEEE arithmetic, never by the platform's functions. sin u by adjacent
partial sums of its alternating series on [0, π/2]; exp(x) by reduction to exp(x/1152) on [−1, 0],
adjacent alternating partial sums, and ten squarings, with outward widening at each step; the sine
brackets feed both the integrand and the knot lookup (running maximum and minimum). The endpoint
and scipy comparisons stay as cross-checks.
