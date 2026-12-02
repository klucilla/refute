### A. Committed bytes

All **120** blobs under `nrr5-stars/` match the manifest by relative path, byte count, and SHA-256. The subtree contains exactly those files, totaling **1,945,811 bytes**. The manifest also lists `stderr.txt` and `stdout.txt`. Both gate SHA-256 hashes match. The answer is **15,590 bytes**, and replacing the single `$ARGUMENTS` in the parent template reproduces the **4,912-byte** prompt byte for byte. `run-0005-manifest.json:9–622`, `v0.5.18-review-record.md:9–21`.

### B. Counts and projection

Panel R requires at most 3 null rejections, at least 937 red rejections, and zero losses per 1,000. All eight rejected/lost pairs match the recount. `s3-result-r.json:2178–2181`, `nrr5-recount.json:1222–1383`, correction `:18–45`.

| Arm | Baseline | Correction 5 | Correction 5 against the rule |
|---|---:|---:|---|
| Quiet null | 51/2 | 4/4 | Misses count and loss limits |
| Quiet red | 972/2 | 852/4 | Misses count and loss limits |
| Active null | 79/21 | 27/24 | Misses count and loss limits |
| Active red | 976/21 | 957/24 | Meets count. Fails only through losses |

Both baseline null arms miss both limits. Both baseline red arms meet the count and fail on losses. The quiet-red 95% intervals match, **0.960–0.983** and **0.798–0.897**. At phi = 1, I reproduced **121.79** binding, **133.97** with reserve, **134.75** for the cap comparison, and **119.22** budget, all in CPU-h. `binding_above_cap` is `false`. `frozen.json:59–83`, `size18.py:99–151`.

### C–E. Scope, provenance, and diff

The correction covers item 6, labels the comparison exploratory and post hoc, and gives no new verdict. The recount checks seq 5’s receipt first and requires the exact 122-file manifest in `.cache/v0518/runs/0005`. `sim18.py` retains variance components and emits neither the per-case ratio nor its per-cell summaries. The deletion totals reconcile as **130 files + 8 directories**, **41 + 1**, and **9 + 1**. The first two match the approved report’s archive counts. The third is supplemental, and the Drive logs were outside this check. Correction `:11–14,70–190`, approved report `:235–243`, `nrr5_recount.py:63,105–129,307–319`, `sim18.py:259–260,304–316,678–711`.

The record cites the correct authorizations, closure decisions, and #59 tracking. The translation preserves the findings and verdict, with one CI sentence to correct. The diff leaves the approved report, existing hashed JSON, rules, thresholds, case lists, `src/`, and dependencies unchanged. The only existing file edited is `errata.md:94–104`. The nested `.gitattributes:1` applies only to `nrr5-stars/**`. `OPEN-V0518.md:8`, `v0.5.18-review-record.md:27–43`. [CLOSE-V0518](https://github.com/klucilla/refute/issues/218#issuecomment-7362198766), [block DB](https://github.com/klucilla/refute/issues/218#issuecomment-7362215521), [#59](https://github.com/klucilla/refute/issues/59#issuecomment-7362241648).

VERDICT: FIX_REQUIRED

1. In `v0.5.18-review-record.md:12`, replace the line with “whose SHA-256 was checked against CLOSE-V0518 item 2 and whose size was checked as required by block DB.” The comments give the hash and require a size check, but supply no expected size.
2. After record line 25, add “The gate thread ID is unavailable in the recorded handoff.” The charter requires explicit disclosure of unavailable metadata (`v0.5.18-charter.md:116–118`).
3. In `v0.5.18-review-translation-en.md:103–104`, use “2026-12-02T23:19:38Z: **in_progress**. All completed jobs had succeeded. Only `ubuntu-24.04 / Python 3.12.15 / heavy-g` was still running.” The Portuguese qualifies **completed** jobs (`v0.5.18-review.md:95–97`).
4. In correction lines 64–65, use “The binding part with its reserve would still exceed that budget even after all R6-dt work was trimmed.” Binding alone exceeds the budget under `size18.py:122–130`.
5. In correction line 172, set the link target to `../validation/v0.5.18/nrr5/runs-0005/nrr5-stars/` so it opens the directory named in the link.