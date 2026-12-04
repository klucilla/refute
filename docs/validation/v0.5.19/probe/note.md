# PROBE-V0519: plan only; read step not run (charter §7 caps); END-V0519

Labels: `exploratory`, `method_status: not_validated`. Not a verdict, not a result of the decision
rule: the rule of [`README.md`](README.md) was never applied, because the read step never ran.

- **What ran.** `probe.py plan` only, on 2026-12-04 (pid 55460, processors 8 to 31, BelowNormal):
  names and sizes of the files of the two roots, with the guard applied; no file content was opened.
  Its summary is [`plan-summary.json`](plan-summary.json) (counts and sizes only; made by
  [`plan_summary.py`](plan_summary.py)). The plan output itself (`plan.json`, 35,393,537 bytes,
  SHA-256 `3c95b4caa8c3f5e928ef02a3990db2edc685426f75ac25ca2190e289e85550b8`) lists paths, so it is
  archived to the Drive with a checked manifest
  ([`manifest-v0519dp.json`](../../../maintenance/cache-archive-2026-12-04/manifest-v0519dp.json))
  and not committed.
- **What it found.** 267,359 files, 49,585,496,781 bytes: the Drive archive 92,523 files,
  42,500,789,820 bytes; `.cache` 174,836 files, 7,084,706,961 bytes. Guarded and never opened:
  32 files (260,267 bytes) on the Drive, 508 files (7,732,621 bytes) in `.cache`. 13 git stores.
  CPU projected from the synthetic benchmark's rates: 2,419 to 3,909 s, below 80 % of the 3 CPU-h
  cap.
- **Why the read step did not run.** It would have read about 42.5 GB from the Drive archive and
  needed up to 20 per-worker 4-byte bitmaps of 0.54 GB on disk, against the charter's §7 caps
  ([`v0.5.19-charter.md`](../../../plans/v0.5.19-charter.md)): 6 GB of downloads and 8 GB of peak
  disk. The agent stopped before it started. The maintainer then ended the measurement as 'not run'
  without amending the caps: END-V0519,
  [#218 comment 7425888757](https://github.com/klucilla/refute/issues/218#issuecomment-7425888757),
  stored as [`../lock/sources/end-v0519.json`](../lock/sources/end-v0519.json).
- **Phase log.** The plan's `before` and `after` entries are in
  [`../run-log.jsonl`](../run-log.jsonl) (block DP).

Not measured, so not reported: bytes by format and container, files that cannot be decompressed,
`M_d`, the 8-byte set, B4, the projected chance loss, the frozen set's size and fit.
