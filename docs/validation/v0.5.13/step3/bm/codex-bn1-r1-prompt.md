# Codex, block BN1, round 1 (the BM1 conversation): the diagnostic's version 2 (read only)

Please answer in English. You are a read-only reviewer: do not edit, run, download or write
anything.

The maintainer has decided (block BN, #218 comment 7263790474) that the diagnostic is a RERUN, to
be approved explicitly with its reason and exact procedure. Its "with detrend" path repeats the
panel's detrend on the same frozen null inputs. The upper-clip count must not be recorded. The
work must cover your BM1 findings. Version 1 (commit b575ff17) stays as the record. Version 2 is in
new files, not yet committed:

- `docs/validation/v0.5.13/step3/bm/plan-v2.md`, the plan, with a table that maps each of your
  BM1 findings to the change;
- `docs/validation/v0.5.13/tools/bm_diag_v2.py`, the tool, compared with `tools/bm_diag.py`;
- `docs/validation/v0.5.13/tools/bm_approval.py`, the recorder of the maintainer's approval line
  `APPROVE-BM-DIAG <plan v2 SHA-256>`;
- `docs/validation/v0.5.13/units/bm-diag-v2.json` and `units/bm-approval.json`, the units;
- `tests/test_v0513_bm_diag_v2.py`, on synthetic data (21 of 21 pass in JUnit).

Nothing will run in this block. The tool runs only after the maintainer's approval and the record
of that approval.

## Questions (answer each with yes, no or cannot tell, and the file and line)

1. **Your BM1 rerun findings.** Is each one covered?
   - The null fail counts are read from `s3-result-r.json`, not recounted.
   - No upper-clip count is formed or written: `detrend_flux` keeps only the trend.
   - No limit is re-applied to the non-evaluable slots: depths and terms only, with the recorded
     reason copied.

   Is anything else still a recorded output given a new value, beyond the repeated detrend that
   the rerun approval covers? For example the evaluable-slot count, or the stdout.
2. **Your BM1 tool findings.** Is each one covered?
   - the five record files bound to HEAD, with their blob SHA-256 written;
   - the panel run's success and completeness check;
   - the flare rate with Wilson, near epochs with in-box cadences only;
   - `z_white_raw`'s per-star spread;
   - the viability by pool, with `p` from the DEV-T stars read, the free positions from 121 onward
     (amendment 10, proposed), and the exact joint probability (`joint_at_least`).
3. **The single use.** Is it sound?
   - the approval record committed, its line naming the plan, and its body naming the tool's and
     the unit's SHA-256;
   - the unit's only launch and the journal's last `before`, by `launch_v9.py`, with no extra
     argument and no retry;
   - the exclusive marker created before any curve is read;
   - `scientific` and `emits_case_values` in the unit.

   Can it run twice, or run without the approval?
4. **`bm_approval.py`.** Does it refuse a comment that is not the maintainer's, an edited comment,
   or a line that is not alone? Does the gate in `bm_diag_v2.approval_problems` match the record
   it writes?
5. **Bugs.** Does any quantity come out wrong? For example the parity convention against
   `s3_panel.inject`, `detrend_flux` against `s3_panel.detrend_every_cadence` (the same trend),
   the distances, `joint_at_least`, the stress cases among the non-evaluable terms, `half_count`,
   or `recorded_fails`.

End with one line: `VERDICT: SURVIVED`, `WEAKENED` or `REFUTED`. List any blocking finding
first, and separate "still a rerun beyond the approved one" from tool bugs.
