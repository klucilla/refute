You are reviewing, read only, a draft charter of the Refute repository, in a clean detached checkout
of `c5e044d2bbb3b719fb94802dc3224909dbaaa3d0` (the working directory). This is round 1 of at most
three (DECIDE-224, item 4, and block DC on #218; their texts are in
`docs/plans/consult-224/DECIDE-224.md`). Do not write any file and do not run anything that writes
(if you run Python, use `-I -B` with `PYTHONDONTWRITEBYTECODE=1`). Do not reopen decisions the
maintainer already took in DECIDE-224; check that the draft implements them. Answer in English, at
most about 1,000 words.

The file under review: `docs/plans/v0.5.19-charter.md` (added in `c5e044d2`; `git show --stat
c5e044d2`). Its rules of reference: `CLAUDE.md` ("Exploratory and confirmatory work", Process diet,
Process diet 2 items 1, 2, 4, 5, 7; "Pre-registration process"); `ROADMAP.md` ("How phases work",
items 3 and 6, and the advance rule with its 2026-11-21 amendment); `docs/plans/v0.5.17-gates-spec.md`
§5; `docs/plans/v0.5.17-pool-rule.md` (revision 3); the v0.5.18 records
(`docs/plans/v0.5.18-*.md`, `docs/validation/v0.5.18/`, `docs/reports/` for v0.5.18 if present);
`docs/plans/consult-224/` (the consult, its translation, CONSULT-224 and DECIDE-224); and
`docs/validation/consult-224/diagnostic/`.

Check, citing file and line:
A. **DECIDE-224 item 4, clause by clause.** The draft uses the v0.5.17 gates (§5) and pool rule
   revision 3 as written, with no new number; declares the rule change as made post-result; cites
   every earlier attempt (name any attempt or record missing, or any wrong fact in §2's list);
   describes Path 1, Path 2 and the intermediate class for the freeze review to choose; fixes
   success and failure before any data (failure is 3 of 3 with no fourth round); does not run the
   synthetic §4; has the freeze review weigh c_N = 17 against the Wilson wording (11), c_R = 61 as
   weak evidence, and Path 2's coverage risk for Part B; binds nothing until approved by SHA; and
   states CPU, download and disk caps, stops, and the Fable freeze review's purpose, number and cost.
B. **Process diet 2 item 1.** The charter fixes question, target and data scope, resource caps,
   exit criteria (each assessed alone, with what is recorded and what may still run on failure,
   fixed before results), reviews and stops; at most 150 lines; it adds stops and removes none of
   item 2 or a safeguard of item 7; nothing it requires is forbidden to a charter.
C. **Numbers and quotations.** Every number in the draft (G = 100, m = 20, N = 2,000, c_N = 17,
   D = 2.00, c_R = 61, c_L = 199 where used, Panel R's registered rule, NR-R5's counts and losses,
   Panel R's counts, the v0.5.13 screening yields 51/41/18 of 110, the activity thresholds 1.5 and
   3, 1,945.5 CPU-s, the walk estimates of about 610 and 220 usable TICs, the 294,000 tokens, the
   1.5 to 3.5 GB) agrees with its source; each sentence §4 quotes from §5 or the pool rule is
   literal; the carried labels are literal (ROADMAP.md); and each abbreviated SHA-256 in §3 matches
   the file's blob at `341eec55` (`git show 341eec55:<path> | sha256sum`, or Python).
D. **Soundness of the plan.** The work order (§6) respects pre-registration order (seed after the
   lock commit; each pool-rule step committed before the next; panel frozen before F1 runs), the
   exact-SHA `ci_evidence.py --level full` gate before the lock, and the `src/` stop; the time box
   and its extension are consistent with ROADMAP.md item 3; every branch of §5 is reachable and
   mapped to an outcome; Path 2's reread sentences narrow and do not loosen; nothing reads a holdout
   or an unexposed target before its lock.
E. Anything ambiguous enough that a later reader could apply it two ways; anything that would
   bind before approval; anything that should not be in a draft charter.

End with one line: `VERDICT: APPROVABLE` (no fix needed) or `VERDICT: FIX_REQUIRED` followed by a
numbered list of exact fixes (exact replacement text for wording; keep the file at most 150 lines).
