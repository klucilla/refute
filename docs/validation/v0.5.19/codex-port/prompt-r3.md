# v0.5.19 block DD: Codex round 3 (of the charter's budget of 20; the last of the three this block allows)

Read only; do not modify any file. This resumes rounds 1 and 2 (round 2: `FIX_REQUIRED`). The working
folder is a clean checkout of `main` at `fbabebc693dff2e711772938c7d48a9ef1213175` with the uncommitted port patch applied again (the test
file added with intent-to-add, so `git diff` shows it). The harness fixes are in `fbabebc693dff2e711772938c7d48a9ef1213175`
(`git diff 162d2df0 fbabebc693dff2e711772938c7d48a9ef1213175`).

What I applied, by your round 2 item:

1. **Blocking, a pending stop is not a short quota.** `decide(results=None, ...)` means no finished
   walk exists: nothing is inferred from it (no short-quota reason), each class's `stars` and `counts`
   are `None`, the record carries `walk: "none"` (`"finished"` otherwise), and the check is `not run`
   unless an upstream cause is passed (then `INCONCLUSIVE`). A finished walk with zero admissions
   (`results={}`) still gives the short-quota reasons. A started measurement (`complete`,
   `interrupted`) with `results=None` is refused (`ValueError`). Tests: the pending case, an unresolved
   frame before any walk, a finished empty walk; `gates` is `None` in all three.
2. **Wording.** The port's section comment and the test header now say "record-value equivalence
   under the frozen runtime bindings" and list the call-time `DetrendParams().segment_gap_days` lookup
   among the departures.
3. **The pair limit.** Your fixture, parametrized: `2000 + arange(n) * STEP`, P = 0.4, t0 = 2000.05,
   the white-noise curve; n = 509 is refused at "fewer than 100 pairs at a lag", n = 510 is assessed;
   both compared with the oracle record.
4. **The fixture.** Period and epoch within 4 ULPs, discrete fields exact; the hashed input is
   `1 + 1e-4 * ((arange(4000) % 7) - 3)` on `2000 + arange(4000) * (2/1440)` (no libm call), its
   SHA-256 recomputed once against the pinned `s3_panel.py` and pasted.
5. Runner duties, including keeping exposure and read records when `WalkStop` unwinds the walk, go
   to the stop report.

Please check that these fixes are right and complete and that nothing earlier regressed.

## Answer

A verdict on the first line, `APPROVABLE` or `FIX_REQUIRED`; then numbered findings, each with file and
line, blocking or not, and the exact fix. Be concise.
