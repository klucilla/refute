You are reviewing a lock-spec draft for the Refute project, read-only. Answer in English only.

Repository: the working directory, a clean clone at commit 72e6b54732bc9b495f25f7ea9bb630f07a6cce5b.
Artifact under review: `docs/plans/v0.5.24-lock-spec.md` (266 lines) and the bundle it freezes,
`calibration/v0.5.24/` (with its tests, `tests/test_v0524_c1.py`). This is round 1 of at most 3 in this
thread, under the rule "Convergent reviews" in `CLAUDE.md`. Round 1 reviews the whole artifact.

Rules that govern it (read them in the clone): `CLAUDE.md` (Process diet, Process diet 2 items 1 to 7,
Convergent reviews, Non-negotiable rules, Pre-registration process, Working mode (v0.3)) and
`ROADMAP.md`, "How phases work". The charter it details: `docs/plans/v0.5.24-charter.md` (approved at
`e50bdfa2`); the opening that approved it, with its decisions: `docs/validation/v0.5.24/open-v0524-body.md`.
OPEN-V0524, item 1, carries the charter review's open findings B10, B11, C2 and D1 into this lock-spec as
requirements (`docs/plans/v0.5.24-charter-review/r3-answer.md` states them and their smallest edits).

Context to read as needed:
- the earlier attempt: `docs/plans/v0.5.23-lock-spec.md`, `calibration/v0.5.23/` (unchanged since
  `0c3dadea`), and its findings, `docs/backlog/v0.5.23-lock-spec-findings.md`;
- the evidence of the charter's T rows before the fix: `docs/plans/v0.5.24-lock-spec-review/README.md`
  and `before-0c3dadea/test_before.py`;
- the run log so far: `docs/validation/v0.5.24/run-log.jsonl` (the inputs check and the revalidation
  rerun, both already run under OPEN-V0524, items 2 and 5 (iv));
- the pack for decision (0): `calibration/v0.5.24/replicate-pack.diff` (not applied; a separate stop,
  OPEN-V0524, item 6; its tests were run on a scratch clone, lock-spec section 10);
- the launcher's measurements behind B10 (JOB_TIME overshoot with the watchdog off): lock-spec,
  section 7.

Classify every finding with Convergent reviews, item 1, quoted here exactly:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular:
1. Does the bundle implement what the lock-spec says, and does the lock-spec implement the charter
   (sections 3 to 10) and OPEN-V0524? In particular the comparator (R3-1, R3-2, R3-3), the verdict
   table, the effective outcome and criterion 3.
2. B10, B11, C2, D1: does the lock-spec resolve each as round 3's smallest edit asks? For B10, is the
   CPU reservation an upper bound through termination, including a stalled watchdog? For B11, is the
   disk reservation held across launcher records, temporary files and copies until the writes end?
3. The caps (charter, sections 4 and 6): do they hold by construction, recorded from outside, with the
   minimum of machinery (Convergent reviews, item 5)?
4. The order (section 2): criterion 1, the fixed inputs, decision (0) and the pack on `main`, full CI,
   the freeze on that commit, the lock (b1) on the verified commit, the check of section 8, the run.
5. The evidence (Convergent reviews, item 2): for each T row of the charter's section 3, a test that
   fails for the stated reason at `0c3dadea` and passes after, with JUnit counts.
6. Anything else that would produce a wrong verdict or criterion status, or breach a rule.

Output format:
- Verdict on the first line: `APPROVABLE` (no blocking finding) or `NOT APPROVABLE`.
- Then the blocking findings, numbered B1, B2, ..., each with: the lock-spec section (or file and line),
  the rule or scenario (state, step, consequence), and the smallest edit that would resolve it.
- Then the non-blocking findings, numbered N1, N2, ..., each in one or two lines.
Do not modify any file. Do not use the network.
