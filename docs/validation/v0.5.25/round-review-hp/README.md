# End-of-round review of block HP (2026-12-13)

One pass, read-only, of `95c156b4..6dfed4bcde7a7e4dc2d01ac7617f26c23227a053`, with the drafts of the limits report and of the closing comment, which
are not in the repository: Codex (`gpt-6.3-astra`, effort high, sandbox read-only, thread `01a26fe6-4f37-7aa0-ba2a-b0373ada1a11`). The
[prompt](prompt.md), with both drafts as reviewed, and the [answer](codex-answer.md) are stored as given, except for the end of the file. The
drafts have no effect: the maintainer has not decided to close the phase.

| # | Finding | Codex | Done |
|---|---|---|---|
| 1 | draft report: no link to the run log | blocking | fixed in the draft: the link, and the lines of the six executions |
| 2 | both drafts: the CPU and disk figures without what the first attempt did not measure | blocking | fixed in the drafts |
| 3 | draft report: no section on corrections and on the deletion outside `cache_guard` | blocking | fixed in the draft |
| 4 | draft report: the three predicates changed between the attempts are left out | non-blocking | fixed in the draft |
| 5 | draft close: `lock_not_reached` would be logged after the gate, and fields for provenance are missing | non-blocking | fixed in the draft: the line comes before the gate |
| 6 | `reads/README.md`: facts that only the agent saw are stated as if the repository showed them | non-blocking | fixed, with an erratum |

The corrections were not read by a second review: this block has one pass. The read itself, 112 items with no answer, was confirmed.
