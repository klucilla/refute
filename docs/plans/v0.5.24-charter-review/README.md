# v0.5.24 charter review

Codex review of [`../v0.5.24-charter.md`](../v0.5.24-charter.md) under **Convergent reviews**
(CLAUDE.md; adopted by ADOPT-CR, #218, comment 7598037749). Block ID (#218).

- **Budget:** at most 3 rounds in one thread; reaching 3 is a stop.
- **Round 1** reviews the whole charter. Its prompt quotes Convergent reviews, item 1.
- **Later rounds** resume the same thread with `-Thread`. They receive the reviewed and current commits,
  the full diff, the open blocking findings and the fix evidence, and review only those and the text
  they interact with.
- **Storage:** each round's prompt and answer are stored here unchanged, in English. Codex runs read-only
  (`.cache/v04/tools/codex_affinity.ps1`, CPUs 8 to 31).

## Rounds

| Round | Reviewed commit | Thread | Verdict | Blocking | Files |
|---|---|---|---|---|---|
| 1 | `26b24f925a9581fb0539b05cc510ee1ca22a141e` | `01a26181-2e9a-7fe1-982e-199249d4f3a2` | `NOT APPROVABLE` | 15 (B1 to B15); 4 non-blocking (N1 to N4) | [`r1-prompt.md`](r1-prompt.md) (3,052 B, SHA-256 `585cf287…fe4c`), [`r1-answer.md`](r1-answer.md) (10,579 B, SHA-256 `dd66f49a…e036`) |

## Round 1: what the revision does

The revised charter answers each blocking finding in one revision. These are documentary findings about
the charter's text, so the evidence (Convergent reviews, item 2) is the diff itself.

| Finding | Where the charter answers it |
|---|---|
| B1 (`src/` approved after its first commit) | §4 `src/`: its own decision before the first `src/` commit, with Codex's diff review, then on `main` (v0.5.23's shape); §9 (b) has (b1) and (b2) only |
| B2 (dependency change gated too late) | §5: on a branch, full matrix by `workflow_dispatch`, `ci_evidence --level full` on that SHA, then fast-forward; other packages go back to the maintainer; upload times listed |
| B3 (G-6, CI uses the network) | §3: the maintainer's decision in CLOSE-V0523, item 3, quoted; not reopened |
| B4 (revalidation procedure) | §5: the full pipeline, its pinned inputs and its output |
| B5 (`unresolved` row) | §7, criterion 1 |
| B6 (digest test) | §3, R3-1 row |
| B7 (read-once test) | §3, R3-2 row |
| B8 (cache vs author checksum) | §4, Inputs |
| B9 (launch and recovery) | §3, R3-3 and R3-4 rows |
| B10 (CPU ceiling) | §4, the launcher: a Job Object, a wall-clock kill and a kernel user-time limit; §3, R3-5 row |
| B11 (disk cap) | §4, the launcher: a 50 MB bound per execution and a reservation before each start; §3, R3-5 row |
| B12 (zero downloads) | §4, the launcher and the entry-point inventory; §3, R3-7 row |
| B13 (interpreter; G-2; G-8) | §3, the R3-8, G-2 and G-8 rows |
| B14 (run before the lock commit) | §9 (b1), the check before (b2); §7, criterion 2 |
| B15 (delivery; gate access; close) | §7, criterion 5 and the line after it; §10, Release; §11 (iii) |
