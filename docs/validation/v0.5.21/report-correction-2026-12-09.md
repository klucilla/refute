# v0.5.21: the corrections of END-V0521, item 2 (2026-12-09, block EE)

END-V0521 ([#218, comment 7549908715](https://github.com/klucilla/refute/issues/218#issuecomment-7549908715),
the maintainer's, unedited; stored byte for byte in [end-v0521-body.md](end-v0521-body.md), 2443 bytes,
SHA-256 `b65145e625b1de1dc2f633418f0e1b805718836e62669a6fa4a4d8d94b6ecb7b`) approved the phase report
at `d60705be64299fb2231c377cd827e2de0f93ca4d` with only three corrections from block ED's final Codex
review ([ed-final-answer.md](codex-diff/ed-final-answer.md)) applied before the gate. This file records
them; the earlier version stays readable at `d60705be`.

| | File | Before | After |
|---|---|---|---|
| (a) | `ROADMAP.md`, the v0.5.21 caps line | "at most 5 agent blocks" | "at most 7 agent blocks (raised from 5 by CAP-V0521; 8 by END-V0521, item 3)" |
| (b) | `docs/reports/v0.5.21-report.md`, Deviations | "was fixed in `3eb997a3`" | "was partly addressed in `3eb997a3`" |
| (c) | `tests/v059/test_prototype.py`, the docstring of `test_admission_stops_at_a_passed_deadline` | "on a fixed past date instead of the real clock" | states that `pick` still reads the real clock and that any real date is past the fixed `DEADLINE` |

The report: before, 25275 bytes, SHA-256 `7cd488dcfe53e515309055689c076f97f70febc1d5ff417582408dd57efe7183`;
after, 25286 bytes, SHA-256 `a9170488292e70641e89aaba61c03a9df01b7eff6fe58cde79b0595367cce8b7`.

Impact: wording only. No criterion, measurement, hash of a run, count or verdict changes; (c) changes
no test code. Nothing else in the report is edited, so its lines that call END-V0521 pending describe the
state when it was written.
