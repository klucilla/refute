You are reviewing, read only, three commits of the Refute repository, in a clean detached checkout of
`1b1b85e4e7003b6af7afd14f604481bbec9a165f` (the working directory). This is a single check round
(DECIDE-224, item 3, on #218; its text is in `docs/plans/consult-224/DECIDE-224.md`): check only, no
redesign. Do not write any file and do not run anything that writes (if you run Python, use
`-I -B` with `PYTHONDONTWRITEBYTECODE=1`; you may run `diag224.py selftest`, but never
`diag224.py run`). Answer in English, at most about 800 words.

The commits (`git log --oneline 341eec55..1b1b85e4`):
1. `be5cb81d`: `docs/plans/consult-224/` (the consult's stored prompt and answer, record,
   translation, and the two decision comments).
2. `b1a4f7ac`: `docs/validation/consult-224/diagnostic/plan.md`, `diag224.py`, `run_diag.ps1`: the
   question, quantities, cases and confirmation rule, committed before the run.
3. `1b1b85e4`: `result.json`, `run-log.jsonl`, `note.md`: the single run's output and the note.

Check, citing file and line:
A. **Order and scope.** The plan was committed before the run (`result.json`'s `head_at_run` and
   `script_sha256`, the log's `before` line); the script at `1b1b85e4` is byte-identical to the one
   in `b1a4f7ac`. The plan meets Process diet 2 item 4's conditions for a new diagnostic (CLAUDE.md,
   "Exploratory and confirmatory work", item 4: (i) to (iii)) and is not a rerun; it reads only the
   inputs it names (the 80 `.a.json`/`.b.json` records of
   `docs/validation/v0.5.18/nrr5/runs-0005/nrr5-stars/`, `run-0005-manifest.json`, manifest R's
   `tic`/`class`, `nrr5-recount.json`'s `report` and `inputs_sha256`), and imports no oracle or
   harness module.
B. **The script implements the plan.** Every quantity in plan.md §3 and every claim and rule of §4
   is computed as written (denominators, strict inequalities, the median convention, the reason
   keys, the ranking rule, the rounding rule); `selftest` passes; the integrity check precedes
   parsing.
C. **The result.** Recompute independently from the 80 committed records (read them yourself) at
   least: R1's 996 assessed rows, median, counts above 2 and 3; R2's per-star fails of the active
   null arm, the top four, the zero-fail count, TIC 400515645's fail OE5 range and median; R3's
   lost rows by star and reason per class, arm and version, and the Stage A `evaluable` check.
   Confirm or refute each value in `result.json` and the reconciliation with `nrr5-recount.json`.
D. **The note.** Its statements match `result.json` and the plan's rule; its verdicts per reading
   (R1 confirmed, R2 not confirmed on two named claims, R3 confirmed) follow the rule fixed before
   the run, with no reinterpretation; it labels everything exploratory and post hoc, re-scores
   nothing, and reports the slips truthfully (the unpinned run, the late `after` line, the
   unpinned self-test, `diagnostic_folder_clean_at_run` false). Say whether any slip affects the
   result's validity.
E. **Commit 1.** `prompt.md` and `answer.md` have SHA-256
   `eb0aa5a903ba357b80ff55a376632142e30c4442af5f5a07712df90d97359beb` (6,569 bytes) and
   `36d9c8e6d59ab760b58769b74f6c7c3f3ddeb7804d2ba0d67a39cec49b0349f3` (15,029 bytes); the record's
   facts agree with `DECIDE-224.md` and `CONSULT-224.md`; the translation is faithful to the
   Portuguese answer (name any sentence whose meaning changed).
F. Anything in the three commits that changes a rule, a threshold, a case list, `src/`, a
   dependency, or an approved or hashed record.

End with one line: `VERDICT: CONFIRMED` (everything checks) or `VERDICT: FIX_REQUIRED` followed by
a numbered list of exact fixes (exact replacement text where it is wording).
