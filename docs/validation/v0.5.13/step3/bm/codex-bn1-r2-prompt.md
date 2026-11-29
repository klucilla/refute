# Codex, block BN1, round 2 (the last of BN1): check of the fixes to your round 1 (read only)

Please answer in English. This is a CHECK round, read only: do not edit, run, download or write
anything.

Your BN1 round 1 (`docs/validation/v0.5.13/step3/bm/codex-bn1-r1-answer.md`) returned REFUTED
with tool findings only. You found nothing still a rerun beyond the approved detrend. The fixes
are in the working tree, not committed:
- `docs/validation/v0.5.13/tools/bm_diag_v2.py`;
- `docs/validation/v0.5.13/tools/bm_approval.py`;
- `tests/test_v0513_bm_diag_v2.py`, now 24 of 24 passing in JUnit;
- `docs/validation/v0.5.13/step3/bm/plan-v2.md`, with a new table "Codex's BN1 round 1 findings
  (tool only) and the fixes" and a revised "The single use" section.

The units (`units/bm-diag-v2.json`, `units/bm-approval.json`) are unchanged since round 1.

## Check, one by one (yes, no or cannot tell, with the file and line)

1. **The single launch.** Does `single_launch_problems` now bind the live run to the journaled
   attempt, as `s3_panel.run_launch_problems` does? That means: one `before`, the last and open
   entry (no `after` or `abandoned` for its attempt), the run folder of that attempt, the exact
   argv of the committed unit, `launch_v9.py`, no approval and no retry. Does `run()` pass the
   committed unit's argv and the real runs folder?
2. **The provenance.** Is the committed approval record now required to be the output of a
   successful metered `bm-approval` launch (`s3_screen.metered_output_problems` with the record's
   blob SHA-256)?
3. **The gate on the hashed body.** Does it check the line alone on a line in the body, the tool,
   unit and commit as whole hexadecimal tokens, and both timestamps present and equal? Does the
   recorder refuse missing timestamps? Is `procedure_commit` (the last commit touching the plan,
   tool or unit) the right commit for the approval to name?
4. **The stress case.** Does it now report its single depth and the SE terms, with no arms and no
   limit?
5. **`mask_edges`.** Does it keep only the edges within the span?
6. **Anything new.** Did the fixes introduce a bug, or anything that is a rerun beyond the
   approved detrend? Is any round 1 finding left open?

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding first.
