# v0.5.17 Codex round 1 of 8: the D1 record and the tools, before any binding run

Labels: `exploratory`, `method_status: not_validated`. Block CT, step 3 (#218; OPEN-V0517).

| | |
| --- | --- |
| Reviewed | `7a503017083c4a919aab1bdeeae08c27efe5786c` (the D1 record revision 1 and the tools), in a clean detached checkout under `.cache/v0517/` |
| Prompt | [`prompt.md`](prompt.md), 3,173 bytes, SHA-256 `69f25dbedd7d44a4722ed69ca090406fc6303684085d47191a438c698609dbdc` |
| Answer, unchanged | [`answer.md`](answer.md), 10,561 bytes, SHA-256 `b7ab95442c186b6fa51f87cf8980884fd07196c33e64545ff937d7424851cd3c` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23423-ed7a-7460-8fae-31c5ea380966` (new) |
| Usage | 1,127,962 input tokens (1,020,800 cached), 11,634 output tokens (5,047 reasoning) |
| Verdict | `FIX_REQUIRED`, seven blocking items; it ran no phase tool and computed no threshold |

**Applied in the D1 record's revision 2 and the tools, before any binding run:**

1. S1's attainment: the **floor reading** declared explicitly (both ratios at least 4 and the weaker
   at 4, within 0.01, established by bounds), with its reason and the toy-1 ratios known when it
   was chosen; Codex allowed a floor "if made explicit before the check run". It changes a rule,
   so it goes back to Codex (round 2), with the question whether it is a reading of §3 or a target
   change (the maintainer's, charter §6).
2. The tail table on |r| ∈ [0, 1] with exact ends, bounds from the neighbouring knots, a knot ladder
   to 128,001, the λ domain [0, 1) by a scan and bisection; "computed exactly" removed.
3. Selection only on a complete grid with valid checks (`assemble_verify`).
4. Two labelled ρ bases, design effects, raw tallies and the three margins for every row.
5. Self-test seeds by part (`selftest_parts`), toy-1's offsets enumerated, undeclared labels
   refused, a new collision check `seeds-2` to a new output.
6. The chain bound in `runlog17.py` (`CHAIN`), prerequisites with the same executed files,
   committed reads, a pushed `HEAD` checked by `git ls-remote`, `verify` bound to the check's hash,
   and the provenance of every loaded module, the interpreter and the numpy and scipy versions.
7. The check budgeted; the planning stop on the timing forecast with its overhead and a 1.25
   margin; 120 s of headroom; an overrun recorded as a stopped attempt.

Non-blocking points applied: the pool file created exclusively (`xb`); S1 described as a
null-calibrated stress with no red target; the plateau text made conditional as Codex wrote it.
