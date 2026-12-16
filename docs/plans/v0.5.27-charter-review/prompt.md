You are an independent, read-only reviewer of the Refute repository (`klucilla/refute`). Your working directory is a clean clone of `origin/main`, with one file added that is not
committed yet: `docs/plans/v0.5.27-charter.md`, the draft charter of phase v0.5.27. No phase is open. This is the round's one final review: one pass, with no second round.

Review the whole draft charter. It has to carry out path 1 of the consultation in `docs/plans/consult-2026-12-15/` (both answers: verify by recomputing the comparison, not by
recording the execution), within the rules in force. Read what you need to judge it, at least:
- `CLAUDE.md` (Phases, Process diet 2, Convergent reviews, Pre-registration process, Working mode) and `ROADMAP.md` ("How phases work" and the records of v0.5.25 and v0.5.26);
- `docs/right-of-reply.md`;
- `docs/plans/v0.5.26-charter.md`, `docs/plans/v0.5.25-charter-r2.md` and `docs/plans/v0.5.25-conditions-r2.md` (the 36 conditions);
- `docs/plans/consult-2026-12-15/` (the prompt and both answers);
- `docs/backlog/v0.5.26-freeze-review-findings.md`, `docs/validation/v0.5.26/` and `calibration/v0.5.26/`.

Do not modify a file, run scientific code, evaluate an expression of the manifest, or open the author's repository, the preprint or a private transcription.

What blocks is defined by `CLAUDE.md`, Convergent reviews, item 1:

> 1. **Blocking findings.** A finding blocks if it identifies an established breach, a missing
>    prerequisite, missing, invalid or unverifiable required evidence, or a concrete, plausible
>    scenario in which the artifact as written would produce a wrong verdict or criterion status or
>    breach an applicable rule. Identify the relevant state, step and consequence where needed to
>    establish the finding. Charter and lock-spec review prompts quote this item.

Check in particular, but not only:
1. whether removing the recorder, the admission and the state of an interrupted run leaves every obligation of the rules met (the append-only log of every execution, failed and
   abandoned ones included; rerun approval; the order "lock before run"; the seal at once), and whether any part of the charter still needs that machinery;
2. whether the named rerun V1 is a valid rerun under Process diet 2, item 4 (reason, exact procedure, trigger), cannot become a choice between two results, and is compatible with
   "a result that must gate later work is measured in confirmatory work, once";
3. whether the table of failures covers every state that a step can end in, with no gap, overlap or contradiction with the rest of the charter, `docs/right-of-reply.md` or `ROADMAP.md`;
4. whether each of the 36 conditions is disposed of soundly: no condition kept that the charter contradicts, none retired or adapted without a sound reason;
5. whether a stop, an approval, a disclosure, a limits label or a citation of the five earlier attempts that the rules require is missing or wrong;
6. whether the charter asks for anything that cannot be done without touching what it puts out of scope (`src/`, dependencies, CI and lane rules).

Answer in English, in this form:
- first line: `APPROVABLE` or `NOT APPROVABLE (<n> blocking)`;
- the blocking findings, numbered B1, B2, ...: the line or section, the state, step and consequence, the rule it breaches, and the smallest fix in the text;
- the non-blocking findings, numbered N1, N2, ..., each in one or two sentences;
- what you could not check.
