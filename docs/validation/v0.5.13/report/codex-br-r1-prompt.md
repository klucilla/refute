# Codex, block BR, one round (read only): the draft phase report, the records and the recount

You are reviewing, read-only, the repository at commit
`dd06495345bf25ed72bb92dc52a31f6e99701f6f` (branch `main`). Run git and read files as you need.
Do not write anything. Answer in English.

## Context

v0.5.13 is Part A of a charter (`docs/plans/v0.5.13-charter.md`). Its exit criteria are in the
section "Part A's exit criteria". Criterion 1 was replaced by amendment 2, revision 8 (see
ROADMAP.md, "Current phase").

Precondition #224 (step 3) went through several attempts:
- Part S failed;
- correction 3 revision 4 was adopted, and S2 passed;
- the real-curve panel failed;
- an exploratory diagnostic (BM) ran;
- correction 4 and amendment 10 revision 2 were not adopted after a blind review
  (`NOT_APPROVABLE`);
- stage A of correction 4's calibration ended at exit 1.

The maintainer's block BR asks for:
- a dated note on stage A;
- a dated status of correction 4 and amendment 10 revision 2 (the documents unedited);
- a draft phase report;
- a read-only reconciliation of the journal against the caps ledger.

The maintainer, not the agent, records the close.

## The files to review

- `docs/reports/v0.5.13-report.md` (the draft report).
- `docs/validation/v0.5.13/step3/c4a/note-2026-11-30-stage-a-exit-1.md`.
- `docs/plans/v0.5.13-spec-correction-4-status-2026-11-30.md`.
- **The recounts:**
  - `docs/validation/v0.5.13/tools/br_reconcile.py`, its unit `units/br-reconcile.json` and its
    output `docs/validation/v0.5.13/report/br-reconcile.json`;
  - `docs/validation/v0.5.13/tools/br_recount.py`, its unit `units/br-recount.json` and its
    output `step3/c4a/br-recount.json`.
- **`docs/validation/v0.5.13/exceptions.jsonl`:** the new last line, X2-r21, a late
  reconciliation of the standing exception X2.
- **`tests/test_v0513_s3_synth2.py`:** the two test fixes of blocks BQ and BR, in commits
  `fd305cdd` and BR1.
- **`docs/validation/v0.5.13/units/gh6.json`:** a unit for one status comment on #224.

## Questions

1. **The criteria table.** Is each of the six criteria marked correctly (met, failed or not run)
   on the evidence cited? Check every SHA-256 the report cites against git at this commit
   (`git show <commit>:<path> | sha256sum`). Do the same for the cited records' content:
   `panel_passes`, `s2_passes`, `part_s_passes` and stage A's exit. Is any claim made without
   evidence?
2. **Criterion 6.** Is "failed" right by the charter's section 8? X8 and X2-r21 are both recorded
   late. Is the reconciliation by `br_reconcile.py` a correct, independent recount of the ledger's
   charging rule? Look for a bug that would make it close falsely: the cursor, the order, the
   rounding, the abandoned entries, the exceptions. Is X2-r21's count basis honest and
   conservative?
3. **The proposed label.** The maintainer's wording names #224 and steps 4 and 5 but not
   criterion 6. Does the report state that mismatch clearly, without changing the maintainer's
   wording?
4. **`br_recount.py`.** Is it a correct read-only recount? Does the note state its results
   faithfully?
5. **The history of #224, the ceilings' sequence and the slips.** Is anything wrong or missing
   that the records show? Is every link and SHA-256 right?
6. **Wording.** Any "confirmed", "discovery", verdict language beyond the records, a new target
   or number, or a new rule disguised as "carried forward"?
7. **The test fixes.** Does the test fix relax what the test proved?

For each finding, give the file and line, say whether it is **text or tool** or whether it
**changes a criterion's marking or the label**, and propose the exact fix. End with one verdict:
`SURVIVED`, `WEAKENED` or `REFUTED`.
