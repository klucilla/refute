# v0.5.16 charter draft: Codex's round

Labels: `exploratory`, `method_status: not_validated`. Block CP (#218, comment 7323053136), step 4:
one Codex round on the draft, in a new conversation. The draft is not approved and opens no phase.

| | |
| --- | --- |
| Reviewed | `docs/plans/v0.5.16-charter.md` at `18ef7a7689851d9a58316cf266e20c2ff2d03a8e` (147 lines), in a clean detached checkout under `.cache/cp/` |
| Prompt | [`codex-r1-prompt.md`](codex-r1-prompt.md), 4,342 bytes, SHA-256 `2b6baee3d08a556f977eee68cec3ec413d745930b55c5fb3f4d07c4ae52ae4ee` |
| Answer, unchanged | [`codex-r1-answer.md`](codex-r1-answer.md), 14,804 bytes, SHA-256 `caa8ca017cea4a6336a688ae4509c390c2c72072346a738cacce2a8a80fb6ada` (its links point into that temporary checkout) |
| Model | `gpt-6.2-sol`, reasoning effort `high`; read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23322-9ce8-7f50-842b-8c5f9b5acf9c` (new) |
| Usage | 1,142,201 input tokens (1,044,352 cached), 14,505 output tokens (5,177 reasoning) |
| Verdict | `NOT_APPROVABLE` (as draft text; it approves nothing) |

**What changed after it** (the charter's next commit): every blocking item's replacement text was
applied as written, by the original line ranges it named (header; §2; §3; §4; §5; §6 and §7; §8;
§9; §10). Its suggestion to cut the sources section was applied in part: two lines with the two
external URLs and their read date stay, because the block requires every external fact to carry its
URL and date. The result has 140 lines. The replacements removed the draft's open choice T (Codex
used 0.95 joint and 0.05 per defect throughout) and two errors of the draft:

- the draft's blanket claim that a fixed reference multiple D cannot meet the red targets over
  a ∈ [1, 1.5] was wrong: below D = 4.5 the ideal's worst rate exceeds R1's best (0.159 against
  0.067 at D = 3), so a count threshold can separate them; feasibility is left to the derivation;
- the draft treated DEV-T positions 121 to 287 as unexposed: they were read in v0.5.6 Part B
  (`v0.5.13-charter-amendment-6-rev3.md`, line 112). The confirmatory pool must be an evidenced
  unexposed or prospective pool, fixed in the pre-registration text.

D3 is now reported only (it determines no criterion), the blind review is one session, and the gate
is a separate Fable session. No second Codex round was run (the block allowed one).
