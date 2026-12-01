You are making the round's single review of the Refute repository, read-only. One round; no
follow-up. A fresh conversation. The working folder is a clean detached checkout of
`03aef530` (the tip of local `main`).

## What to review

All the commits of phase v0.5.15 so far: `git log --oneline 8b634031..03aef530` and
`git diff 8b634031 03aef530`. They are:
- `6842266c`, `a18cbf80`, `873c76ed`, `d2df9458`: the phase's opening (ROADMAP "Current phase",
  the run log), the charter's status header, amendments 1 and 2 (records in `docs/plans/`).
- `4be20b3f`: the deletion guard in `scripts/verify_locked_tags.py` and
  `src/refute/packs/tess/adapter.py` (outside the charter; its own two Codex rounds are in
  `docs/maintenance/deletion-guard-2026-12-01/ck/`).
- `6c5f58a0`: `refute demo` (`src/refute/demo/`, `src/refute/cli.py`, `tests/test_demo.py`,
  `docs/validation/v0.5.15/tools/run.py`; its two Codex rounds in
  `docs/validation/v0.5.15/codex-demo/`).
- `4b58327f`, `03aef530`: the showcase drafts (`docs/showcase/`), the logged run
  (`docs/validation/v0.5.15/run-log.jsonl`), the text review (`docs/validation/v0.5.15/codex-text/`)
  and the report draft (`docs/reports/v0.5.15-report.md`).

Rules: `CLAUDE.md`, the charter `docs/plans/v0.5.15-charter.md` and its amendments. Amendment 2
settles findings: a finding is fixed when its trigger is realistic on the maintainer's PC
(Windows 11, Python 3.13) or in CI (ubuntu-24.04 and windows-2025, Python 3.12 and 3.13);
otherwise it is recorded as a limit. Earlier reviews' findings were already settled: do not
reopen them unless the code does not do what their records say.

## Questions

1. **Defects** in the code of this range: bugs, crashes, a test that cannot fail, a Windows/Linux
   difference, a CI failure you can foresee (the full matrix runs these tests).
2. **Rules:** anything that breaks `CLAUDE.md` or the charter (labels, coverage shown as a pass,
   writes outside `.cache` or `--out`, records edited in place, a hash typed without a source, a
   change to science code, thresholds or lock verification).
3. **Records:** do ROADMAP, the amendments' records, the run log and the report state what the
   commits and the records show? Any number in the report that its sources do not support?

## Answer format

First line exactly one of `APPROVE` or `FIX_REQUIRED`. Then the findings, each with file:line,
whether its trigger is realistic (as above), and **blocking** only for a realistic defect, a rule
broken, or a record that misstates. Under 800 words, in English.
