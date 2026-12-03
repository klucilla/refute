# v0.5.19 block DD: Codex on the correction 5 port, its equivalence tests and the harness

Labels: `exploratory`, `method_status: not_validated`. Block DD, step 5 (#218, #224): one Codex
round on the uncommitted `src/` patch, the port's tests and the harness, up to three if Codex asks
for fixes. These are rounds 1 to 3 of the charter's budget of 20 (`docs/plans/v0.5.19-charter.md`,
section 8); 17 remain. Codex ran read only (sandbox read-only), on CPUs 8 to 31, through
`.cache/v04/tools/codex_affinity.ps1 -Workdir`, in the clean detached checkout
`.cache/v0519dd/codex-co`, with the port patch applied over the commit named in each round (the test
file added with intent-to-add). Rounds 2 and 3 resume round 1's thread.

The patch under review is not committed (the charter's stop before the first commit in `src/`,
section 6.2). Its last version, the one round 3 reviewed: `.cache/v0519dd/f1c5-port.patch`,
42,777 bytes, SHA-256 `93b232abd915b198c8ade9131aac036516a1a28c398d52cb71e5bb14b0eb21be`
(`src/refute/packs/tess/screen_d5.py` +481 lines, `tests/test_v0519_f1c5_port.py` new, 466 lines;
purely additive).

| Round | Reviewed | Prompt | Answer, unchanged | Verdict |
| --- | --- | --- | --- | --- |
| 1 | `6addb7dac28b42781f858478465eb73a8df8a0a6` + patch | [`prompt-r1.md`](prompt-r1.md), 6,031 bytes, SHA-256 `685fdfb21bd5c26bfd92bb2c08988c85e3aa8aad70a4eb47d837cd78f66f5ec3` | [`answer-r1.md`](answer-r1.md), 7,654 bytes, SHA-256 `1159651e3bd6bde1783f4d135e7e13d0c1c8da5cc5216585687b451999d7947a` | `FIX_REQUIRED` |
| 2 | `162d2df0c6adc653c8024618c78074f806f12329` + patch | [`prompt-r2.md`](prompt-r2.md), 3,973 bytes, SHA-256 `5467ea4130c5fabf626625c3ebf8e17c3f560effd605543a29e0b079ca1ffe39` | [`answer-r2.md`](answer-r2.md), 3,310 bytes, SHA-256 `0e65e7eafb8a748be11293c481faf2f5aae4f44a4a58caa8850c1cc876666392` | `FIX_REQUIRED` |
| 3 | `fbabebc693dff2e711772938c7d48a9ef1213175` + patch | [`prompt-r3.md`](prompt-r3.md), 2,370 bytes, SHA-256 `223e9399ba68bd7b856463688e52b4e3b5f6b03ab639bc43048413b308b73271` | [`answer-r3.md`](answer-r3.md), 2,162 bytes, SHA-256 `9c258280a81813fc3bdbbd7797fe155cf39a2f8b3ef84b6cbbee7301d151299a` | `APPROVABLE` |

Thread `01a23c16-a034-7093-ae50-6bc624df766c` (new in round 1, resumed in rounds 2 and 3). Usage as
each run reports it: round 1, 1,284,770 input tokens (1,178,496 cached), 13,367 output (3,636
reasoning); round 2, 2,651,080 (2,511,872 cached), 21,789 output (6,810 reasoning); round 3,
3,515,278 (3,367,552 cached), 25,478 output (7,628 reasoning).

**An aborted start, not a round.** The first launch of round 1 (thread
`01a23c16-4aa8-7e71-b65b-e2da81278d9a`) went out with the commit placeholder `{HEAD}` still in its
prompt, because the command that filled it was refused by the command guard. It was stopped by its
task right after it started (its events: thread started, turn started, one item; no answer), no
Codex process of it remained, the placeholder was filled by a saved script and round 1 was launched
again. It is not counted in the budget.

The answers' file links name `C:/Projetos/refute/...`. That folder had the same patch applied
uncommitted and the same commits; the patch reverse-applies there (`git apply --check -R`).

## Round 1: applied

1. Blocking, port parameters: `f1_c5`'s first parameter is `t` again, the oracle's name; a
   keyword-call test against the oracle. The label copies stay; every departure is documented in
   the port's section comment, its docstring and the test header.
2. Integration via the harness's scorer callback: accepted by Codex, no change.
3. More `not_assessed` paths, each compared with the oracle: `gamma(0)` (a flat level per segment),
   the numerical catch (AM2 with `sector="x"`), an isolated singleton and an isolated duplicate
   pair, both rank guards (timestamp clusters), the real 100-pair limit, and the trend and
   pseudo-inverse self-checks by fault injection. Not reached: non-finite `h`, the spectral guard,
   non-positive `V`; the non-finite `V` branch is redundant.
4. Blocking, `decide` and a measurement `not run`: gates `None`, counts kept, the check
   `INCONCLUSIVE` for an upstream cause or a short deciding quota, `not run` otherwise.
5. `fullmatch` for the commit, seed and TIC text; a `WalkStop` exception passes through `walk`.
   Lock-time items go to the runner (the stop report).
6. Runner duties: listed in the stop report.
7. Harness tests: a fixed Manifest R geometry and injected-input hash; the 0.20 ceiling at exactly
   0.20 in both bands; the aggregate check at the red and coverage boundaries under both paths.

Commit `162d2df0` (harness and its tests); the port's changes stay in the patch.

## Round 2: applied

1. Blocking: `decide(results=None)` when no finished walk exists; then no short quota is inferred,
   stars and counts are `None`, `walk: "none"`, the check `not run` or, with an upstream cause,
   `INCONCLUSIVE`; a started measurement needs a finished walk. Tests: pending, an unresolved frame
   before any walk, a finished empty walk.
2. Wording: record-value equivalence under the frozen runtime bindings; the call-time
   `DetrendParams().segment_gap_days` lookup listed among the departures.
3. The pair limit at its boundary: 509 cadences refused (99 pairs), 510 assessed (100 pairs).
4. The fixture: period and epoch within 4 ULPs, discrete fields exact, the hashed input built
   without libm.
5. Runner duties, including keeping read and exposure records when `WalkStop` unwinds the walk: the
   stop report.

Commit `fbabebc6` (harness and its tests); the port's changes stay in the patch.

## Round 3

`APPROVABLE`, no fix. Codex: include the port test in the first `src/` commit once approved; σ_ref,
the Path and the intermediate-class option remain the freeze review's.
