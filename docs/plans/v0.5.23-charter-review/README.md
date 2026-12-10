# Codex review of the v0.5.23 charter draft (block HA, #218)

Block HA allows at most 3 Codex rounds on the charter, all in one thread, each asking: "Is this
approvable AS A CHARTER? Answer APPROVABLE or NOT APPROVABLE; list blocking findings separately from
non-blocking ones; lock-level detail belongs in the lock-spec, not here." The draft was revised
between rounds in response to the blocking findings.

- **Run** (the agent's record, not shown by the stored files): through
  `.cache/v04/tools/codex_affinity.ps1` (read-only sandbox, CPUs 8 to 31); thread
  `01a2606e-b66a-7352-88d2-38a9a43e0cf2`, read from each round's event log, resumed by rounds 2 and 3.
- **Working tree:** a clean clone at `9c5db5feb8d287050c552c2612dede46e92a5706`, plus the uncommitted
  draft, replaced before each round by the revised draft (each prompt says so).
- **Files:** the prompts and answers as written and returned; the agent converted line ends to LF.

| Round | Prompt | Answer | Verdict | Blocking | Non-blocking |
|---|---|---|---|---|---|
| 1 | [ha-r1-prompt.md](ha-r1-prompt.md) | [ha-r1-answer.md](ha-r1-answer.md) | `NOT APPROVABLE` | 7 | 3 |
| 2 | [ha-r2-prompt.md](ha-r2-prompt.md) | [ha-r2-answer.md](ha-r2-answer.md) | `NOT APPROVABLE` | 4 | 3 |
| 3 | [ha-r3-prompt.md](ha-r3-prompt.md) | [ha-r3-answer.md](ha-r3-answer.md) | `APPROVABLE` | 0 | 1 |

**The charter included in this commit** is [`v0.5.23-charter.md`](../v0.5.23-charter.md), 149 lines,
SHA-256 `71358d0b7c250d13ba4a2cdcab72fdc47c1fbd8bc6a51f6e350bb9f0da34a33f`. Before the commit the
agent compared it (`cmp`) with the copy in the clone that round 3 read, and found them identical.

**How the findings were handled.**
- Round 1's findings (7 blocking, 3 non-blocking) and round 2's (4 blocking, 3 non-blocking) were
  answered by revisions documented in the next round's prompt. Round 2 still raised the authority
  issue first raised in round 1; round 3 found no blocking finding.
- **Open, non-blocking (round 3):** a public before-entry of the rerun could disclose a sealed status
  if it quoted the first attempt's log. The fix proposed (cite the first attempt's entry by SHA-256 in
  the public log and keep the rerun's reason in the sealed log) is lock-level detail, proposed for the
  future lock-spec.
- **A precondition, not a defect (round 3):** choice (0). The phase opens only after a #218 record of
  either (a) an authorization the maintainer cites for a C1 verdict on the already exposed files, or
  (b) a narrow exception to Process diet 2, item 4, adopted after the blind review of ROADMAP.md, "How
  phases work", item 6.

**Final review of the block** (a fresh Codex conversation on these records before the commit):
[ha-final-review-prompt.md](ha-final-review-prompt.md), [ha-final-review-answer.md](ha-final-review-answer.md),
verdict `FIX NEEDED` on this README only (5 wording findings, all applied in this text; the counts and
verdicts above were confirmed). The charter was not changed.

Answers link files of a local clone under `.cache/` (`/C:/Projetos/refute/.cache/fa/ha-r1/...`), not
part of the repository; the same files are in this repository at `9c5db5fe`.
