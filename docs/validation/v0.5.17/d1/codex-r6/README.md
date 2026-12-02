# v0.5.17 Codex round 6 of 8: the D1 record revision 6, before any binding run

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `d9450ff1a293a66266c03826b3ec88222b336938` (the D1 record revision 6 and `sim17.py`), in the same clean detached checkout under `.cache/v0517/`, moved to that commit |
| Prompt | [`prompt.md`](prompt.md), 1,300 bytes, SHA-256 `1708ec6b295623d354d8bdda39a82af3d649927db5528b5f2c8b1f6d70c71a60` |
| Answer, unchanged | [`answer.md`](answer.md), 1,929 bytes, SHA-256 `b749619710b8584dc0ac6301dcd8d3047a590b3d278df26d032fd57725d710e9` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Thread`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (resumed) |
| Usage, this round | 5,844,085 input tokens (5,593,472 cached), 41,489 output tokens (24,360 reasoning) |
| Usage, rounds 1 to 6 summed | 21,151,084 input tokens (20,019,584 cached), 172,199 output tokens (96,215 reasoning) |
| Verdict | **`SOUND`**: the budget justifies the enclosure used to certify S1; no blocking item before the binding chain |

**The joint verdict (charter §6):** the D1 record revision 6 and its tools are settled for the
binding chain. The one non-blocking point is applied before any run: `_exp_bracket` returns 0 for
a subnormal lower bound, so the helper's own contract is exact (it changes no rule, threshold or
case list, and Codex found the integrand's bound valid without it).
