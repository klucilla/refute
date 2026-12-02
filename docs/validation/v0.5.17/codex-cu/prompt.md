You are doing the round's single final review (Working mode, item 2) of block CU of phase v0.5.17, read-only. The checkout `C:/Projetos/refute/.cache/v0517/codex-cu-checkout` is at commit `633c8295c9edf9189ba62aec4ee63614d5894764` (detached, clean). Do not create, edit or delete files, run nothing that writes, fetch nothing. Answer in English.

**The round's commits:** `git log --oneline fd470aff..633c8295` (two commits): the rule freeze review stored in `docs/plans/v0.5.17-freeze-review/` (answer, prompt and manifest byte for byte, `RECORD.md`, `apply_check.py` and its result `apply-check.json`), its texts applied to `docs/plans/v0.5.17-gates-spec.md` and `docs/plans/v0.5.17-pool-rule.md`, a docstring fix in `docs/validation/v0.5.17/tools/sim17.py`, an errata entry; and the report draft `docs/reports/v0.5.17-report.md`.

**Check:**
1. Were the review's four blocking items, its seed sentence and its limits additions applied literally and nothing else changed in the two rules? Is `apply_check.py` a sound proof (normalization, anchors, the replacements, what it would miss)?
2. `RECORD.md`'s "Manifest R's sizing reference" check against `docs/validation/v0.5.13/manifests/s3-manifest-r.json` (read only its rule fields: `sizing`, `bands`, `arms`, `red_control_approximation`; not its star list).
3. The report: does every number and statement match the records (the run log, `check.json`, `derive.json`, `verify.json`, the specification, the review's record, OPEN-V0517 in ROADMAP.md)? Are the carried labels literal, the deviation of S1 stated, the limits complete, and the post-phase plan (OPEN-V0517 item 4) right? Anything that overstates the result?

**Your answer:** a verdict line `SOUND` or `FIX_REQUIRED`, then each finding with file and lines and the exact fix, briefly.
