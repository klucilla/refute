You are reviewing a charter draft for the Refute project, read-only. Answer in English only.

Repository: the working directory, a clean clone at commit 26b24f925a9581fb0539b05cc510ee1ca22a141e.
Artifact under review: `docs/plans/v0.5.24-charter.md` (150 lines). This is round 1 of at most 3 in
this thread, under the rule "Convergent reviews" in `CLAUDE.md`. Round 1 reviews the whole artifact.

Rules that govern it (read them in the clone): `CLAUDE.md` (Process diet, Process diet 2 items 1 to 7,
Convergent reviews, Non-negotiable rules, Pre-registration process, Working mode (v0.3)) and
`ROADMAP.md`, "How phases work".

Context to read as needed:
- the earlier attempt: `docs/plans/v0.5.23-charter.md`, `docs/validation/v0.5.23/open-v0523-body.md`
  (its item 0, branch (a), is re-used as choice (0));
- the findings this charter claims to correct: `docs/backlog/v0.5.23-lock-spec-findings.md`;
- the bundle it starts from: `calibration/v0.5.23/` (commit 0c3dadea is an ancestor of this clone);
- `uv.lock`, `pyproject.toml` and `.pre-commit-config.yaml` for the planned `filelock` update.

Classify every finding with Convergent reviews, item 1, quoted here exactly:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular:
1. Does each row of the table in section 3 name a fix and evidence that satisfies Convergent reviews,
   item 2, for that finding? For rows marked T, would the named test fail for the stated reason at
   0c3dadea? For rows marked R, is the record plus the test enough?
2. Do the caps of section 4 hold by construction as recorded from outside (Convergent reviews, item 5),
   covering every applicable cap: CPU-h, downloads and peak disk?
3. Is the order of section 4 ("The lock and `src/`"), section 9 (b0)/(b1)/(b2) and section 5 (the
   rerun and the dependency change) consistent with the rules on pre-registration order, stops, the
   7-day cooldown and `scripts/ci_evidence.py --level full`?
4. Does the charter respect Process diet 2, item 1 (at most 150 lines, what a charter may and may not
   add) and item 4 (rerun approval: reason, exact procedure, trigger)?
5. Anything else that would produce a wrong verdict or criterion status, or breach a rule.

Output format:
- Verdict on the first line: `APPROVABLE` (no blocking finding) or `NOT APPROVABLE`.
- Then the blocking findings, numbered B1, B2, ..., each with: the charter section and lines, the rule
  or scenario (state, step, consequence), and the smallest edit that would resolve it.
- Then the non-blocking findings, numbered N1, N2, ..., each in one or two lines.
Do not modify any file. Do not use the network.
