# v0.5.24 charter review

> **Budget spent: 3 rounds, the last `NOT APPROVABLE`. This is a stop (block ID); the charter at
> `e50bdfa2` is not revised further without the maintainer's decision.**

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
| 2 | `904d6aa7b473c5b4183de0cf597d176e0baeec31` | `01a26181-2e9a-7fe1-982e-199249d4f3a2` (resumed) | `NOT APPROVABLE` | B1, B2, B4, B5, B7 to B9, B14, B15 resolved; B3, B6, B10 to B13 open; new C1 to C4; non-blocking N5, N6 | [`r2-prompt.md`](r2-prompt.md) (27,763 B, SHA-256 `fbba75d6…b73b`), [`r2-answer.md`](r2-answer.md) (5,502 B, SHA-256 `1c06b90f…d70d`) |
| 3 | `e50bdfa288be309cb2dc11a361c0646a98d41799` | `01a26181-2e9a-7fe1-982e-199249d4f3a2` (resumed) | `NOT APPROVABLE` | B6, B12, B13, C1, C3, C4 resolved; B3, B10, B11, C2 open; new D1; non-blocking N7, N8 | [`r3-prompt.md`](r3-prompt.md) (20,224 B, SHA-256 `07ad3ab0…bb75`), [`r3-answer.md`](r3-answer.md) (3,036 B, SHA-256 `d61f9474…0d2a`) |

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

## Round 2: what the revision does

| Finding | Where the charter answers it |
|---|---|
| B3 (G-6) | §3: G-6 stays with engineering (CLOSE-V0523, item 3); whether the full-CI gates may rely on that CI is the maintainer's decision under Convergent reviews, item 2, at the opening, and without it those steps stay stopped; §9 (a) |
| B6 (outputs not hashable at the freeze) | §3, R3-1 row: input digests and expected output names fixed before the lock; output digests recorded and re-verified at the run |
| B10 (kernel time; stalled watchdog) | §4, the launcher: each execution counts the wall time from its start to the verification that its job is gone (one CPU, so user plus kernel time is at most wall time), or its full limit if larger; no start until the previous one is counted |
| B11 (writes outside the reservation) | §4, the launcher: each execution writes only in its own folder under `.cache/v0524/`; the reservation is held until the size after is recorded; records, sealed copies and copies into git count; §5, the CSV is copied out afterwards |
| B12 (a UNC alternate bypasses proxy and git settings) | §4, the launcher refuses non-local input and object paths, alternates included; §3, R3-7 row (the missing-object test kept as a control) |
| B13 (R3-8 evidence) | §3, R3-8 row: the exact invocation as documentary evidence, and a separate test of the new launcher |
| C1 (freeze SHA checked too late) | §9 (b1): clean checkout at the approved SHA; the lock's recorded commit and the lock commit's parent checked before the push |
| C2 (close path without a delivery) | §10: a limits report and gate record citing sealed records by SHA-256, each approved, before the release or with no lock or delivery |
| C3 (the locked rerun's approval) | §8 and §9 (b3): its own approval, on the same lock and inputs, only on the recorded trigger |
| C4 (a failed input check) | §4, Inputs: it counts as an execution and stops the next scientific step |
| N5, N6 | §5 (each artifact's upload time); §8 (the rerun's public before-entry cites the first by SHA-256) |

## After round 3: the stop

The budget of 3 rounds is reached with five blocking findings open. Nothing below is applied; each is
round 3's own text, in short, for the maintainer's decision (Convergent reviews, item 2).

| Finding | Round 3's smallest edit |
|---|---|
| B3 (G-6) | the opening decision names compliant evidence; sections 5 and 9 stay stopped until exact-SHA full CI evidence exists that meets the network rule, or an adopted rule change applies |
| B10 (CPU with a stalled watchdog) | reserve, before each launch, a proven upper bound on the job's total CPU through termination; test the stalled-watchdog case |
| B11 (disk) | hold the disk reservation across launcher records, temporary files and scientific copies until those writes finish |
| C2 (close order) | section 9 (c) lets the limits report and gate record be approved on their own when no result exists or delivery has not occurred |
| D1 (criterion 5 and a limits report) | require recorded delivery before public text that discloses the result; the hash-only limits report and gate record follow section 10 |

Non-blocking findings, recorded here: N1 to N4 (round 1), N5 and N6 (round 2, applied), N7 (define
**R** as an exact documentary record) and N8 (keep "in #218" for cap increases).
