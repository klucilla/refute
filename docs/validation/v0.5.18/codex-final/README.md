# v0.5.18 block DA: the round's single final Codex review (outside the budget)

Labels: `exploratory`, `method_status: not_validated`. Block DA, step 3 (#218, comment
7360727198): the round's single review of all the phase's commits (Working mode, item 2), outside
the charter's budget of 10 rounds (9 used).

| | |
| --- | --- |
| Reviewed | `e1c7bbf188f7df467dd11e23302b716e350a856c` (`2cb2b899..e1c7bbf1`, 25 commits), in the clean detached checkout `.cache/v0518cx/codex-co` |
| Prompt | [`prompt.md`](prompt.md), 3,004 bytes, SHA-256 `ef22afa41293197da0a70c545442f5e5c98ff63ade1ff65927d65ba2d913972d` |
| Answer, unchanged | [`answer.md`](answer.md), 4,597 bytes, SHA-256 `b9e98dfd762771a51637dc3548bd4e4b1717a5ede7e3a1d374906f2d5644b404` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a238e3-dd34-7370-a5ec-d7d89641bd22` (new) |
| Usage | 2,727,335 input tokens (2,575,872 cached), 12,425 output tokens (4,196 reasoning) |
| Verdict | `FIX_REQUIRED` |

Codex verified: the carried labels and D2's quote are literal; criterion 1 has the prescribed
unrun status with no round spent; criterion 2's `met` is supported; the next steps are attributed
options; no `src/` file or earlier phase record changed in the 25 commits; the NR-R5 table, the CPU
total (2,352.625 s) and the frozen projection recompute from the records.

**Applied** (the report, the errata log, the D1 record, the blind review's `RECORD.md`,
`ROADMAP.md`):
1. Gate handoff: ROADMAP's current-phase entry links amendment 1, D2 and the report; the report
   restores the charter §8 case (c) requirement for a `REFUTED` gate. The gate's SHA is the final
   pushed commit, checked at the stop.
2. Append-only history and deviations: an errata entry discloses the placeholder that `e2a37129`
   replaced and `46d564e8`'s two changes after the toy look; the report lists them.
3. The recount: the report and the errata state that round 9's fix changed eligibility and the
   order of the evidence checks, and that `recount-1` was launched before a follow-up round.
4. NR-R5: "the baseline's counts reproduce"; the loss intervals; the reductions as 47 and 52 per
   1,000; "The authorized NR-R5 ran once. The artifact recount rescored no case."
5. The forecast's alternative, "or both failing R6 + S2 alike", in the report and `RECORD.md`.
6. D1 tooling: the per-case V / Var(c) and its summaries described as requirements of the unrun
   measurement (the D1 record, §4, and the report); §10's "unchanged" qualified. The specification's
   §8 is left as written: it states what the harness must report.
7. Caps: seq 4's 71,680 bytes and the total 40,429,737; `seeds-1` and `geometry-1` ran in business
   hours (a deviation); the archive's Drive manifest is linked in the report; the gate can verify
   correction 5's committed aggregate and its provenance, not re-derive its per-star intervals.

## Check of the fixes (the same thread)

| | |
| --- | --- |
| Reviewed | `42e0a7c34401dad4e58c1fc8fdf427743f567832`, the diff from `e1c7bbf1`, the same checkout moved to that commit |
| Prompt | [`prompt-r2.md`](prompt-r2.md), 1,851 bytes, SHA-256 `672c514dc1e5fd06a50614f018444e709b8ed50407caa0cda3aa7bebf2542867` |
| Answer, unchanged | [`answer-r2.md`](answer-r2.md), 2,213 bytes, SHA-256 `5196b45578d34edacff1b55bdad07241a501052bd853c4c16c0d266e949ea967` |
| Thread | `01a238e3-dd34-7370-a5ec-d7d89641bd22` (resumed) |
| Usage, as the resumed run reports it | 3,668,434 input tokens (3,477,632 cached), 17,599 output tokens (7,125 reasoning) |
| Verdict | `FIX_REQUIRED`: the earlier findings applied faithfully; the tolerance change consistent with B1 and the specification's §§4, 7 and 10 |

**Applied:**
1. ROADMAP: the opening terms on caps and NR-R5 marked as superseded by amendment 1; the local
   amendment record linked; D2 issued after the recount was reviewed.
2. The archive's status: at `42e0a7c3` it was pending; in the next commit the archive is done and
   its manifests are named in the report ("Caps"), so "archived" holds there. The report states
   this check's result.
3. The residual covariance: Codex's sentence ("the frozen full linear smoother A, with fit
   selections and clips held fixed"), with Aᵀh = 0 (the specification, §9, item 2).

**Not applied:** the tests' Linux coverage. Codex proposes moving `import jobrun` in
`tools/runlog18.py` into `main()` and removing the module-level skips. `tools/runlog18.py`'s
SHA-256 is in every launch receipt of the run log; changing it after the phase's runs would make
the committed launcher differ from the one the receipts name. The 37 tests stay on the Windows CI
jobs; the refactor is left to #59. No further round: the remaining fixes are wording.

**Also in the commit `42e0a7c3`, found in block DA:** CI on `main` was red on most of the phase's pushes (two
test-only causes, fixed forward; the report's deviations and the errata).
