You are an independent, read-only reviewer of the Refute repository (`klucilla/refute`). Your working directory is a clean clone of `origin/main`, with one file added that is not
committed yet: `docs/plans/v0.5.26-charter.md`, the draft charter of phase v0.5.26. No phase is open. This is one pass: there is no second round.

Review the whole draft charter. It has to carry out the scope that `docs/plans/consult-2026-12-14/answer.md` chose (option C, sections 2 to 5), within the rules in force. Read what you need to
judge it, at least:
- `CLAUDE.md` (Phases, Process diet 2, Convergent reviews, Pre-registration process, Working mode) and `ROADMAP.md` ("How phases work" and the record of v0.5.25);
- `docs/right-of-reply.md`;
- `docs/plans/v0.5.25-charter-r2.md`, `docs/plans/v0.5.25-conditions-r2.md` and `docs/validation/v0.5.25/open-v0525-body.md`;
- `docs/backlog/v0.5.25-freeze-review-findings.md`, `docs/validation/v0.5.25/freeze-review/` and `calibration/v0.5.25/`.

Do not modify a file, run scientific code, evaluate an expression of the manifest, or open the author's repository, the preprint or a private transcription.

What blocks is defined by `CLAUDE.md`, Convergent reviews, item 1:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular, but not only:
1. whether each of the defects G1, G2 and G3, and the two protections against R11 and R12, is dealt with by a rule that can be built and tested as written;
2. whether the table of failures covers every state that a step can end in, with no gap, overlap or contradiction with the rest of the charter, `docs/right-of-reply.md` or `ROADMAP.md`;
3. whether the reuse of E1b, E2b, E3b and the two reads is sound, and whether E4 can pass as defined;
4. whether the changes to the 36 conditions are complete: no condition that the charter contradicts without saying so;
5. whether a stop, an approval, a disclosure or a limits label that the rules require is missing or wrong;
6. whether the charter asks for anything that cannot be done without touching what it puts out of scope.

Answer in English, in this form:
- first line: `APPROVABLE` or `NOT APPROVABLE (<n> blocking)`;
- the blocking findings, numbered B1, B2, ...: the line or section, the state, step and consequence, the rule it breaches, and the smallest fix in the text;
- the non-blocking findings, numbered N1, N2, ..., each in one or two sentences;
- what you could not check.
