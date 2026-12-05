FIX_REQUIRED

### Draft

Line references are to [proportionality-rule-draft.md](/C:/Projetos/refute/docs/plans/proportionality-rule-draft.md).

1. **Blocking | §1, lines 13–19.** A zero-download budget can trigger an immediate stop even for CPU-only work. A required execution that cannot fit the remaining budget can leave the phase stalled below the cap. The reservation check also needs to account for concurrent work. **Replace with:**

   > Before confirmatory preparation, the approved charter commits the measurement scope, evidence for its projected cost M in CPU-h and downloaded GB, and the maintainer’s reason for k. Estimate only the registered measurement. Per resource, preparation is capped at k × M. A zero cap permits zero use of that resource. For every pre-lock scientific execution, commit its reservation before launch and its actual use after it ends, including failures and abandoned attempts. Start only if settled usage plus all outstanding and new reservations fits both caps. Stop under §6 upon reaching a positive cap, when the next required execution cannot fit, or when compliance cannot be verified. M, k and these caps never increase. Existing budgets apply.

2. **Non-blocking | §2, lines 23–29.** The selection output can itself document prior use. The intended exception is an identifier mention alone. The search also needs an explicit binding to the actual lock parent. **Replace with:**

   > Before selection, commit the record types, identifier aliases and deterministic search rules. Run the search against the actual lock parent and include its SHA, output and source citations in the locked pre-registration, covering every documented exposure and logged exploratory read. An identifier mention alone does not establish exposure. Known exposure or influence still disqualifies under Process diet 2, item 4. If a new exposure invalidates selection, stop and apply existing order and approval rules. Each result carries the provenance limit “exposure declared from committed records only”.

3. **Blocking | §3, lines 36–37.** Comparing five rounds with the charter’s total can overlook rounds already spent elsewhere in the phase. An `APPROVABLE` response on a superseded candidate also cannot clear the current one. **Replace with:**

   > Before each counted round, check capacity under both the five-round lock cap and the remaining phase-wide charter budget. The existing phase-budget stop applies. If either budget is exhausted without `APPROVABLE` on the current candidate, or that candidate requires another counted round that cannot fit, stop under §6. Required reviews remain mandatory. No budget amendment resumes the stopped attempt.

4. **Blocking | §5, lines 48–52.** The list protects existing records but could let a release implement future confirmatory work or alter scientific behavior while leaving those files intact. The singular “exact commit” is also ambiguous when the tag and deployment use different commits. **Replace with:**

   > Engineering releases may proceed outside a phase, including while the lanes are on hold, if they preserve scientific rules, thresholds, locks, calibrations, frozen batteries, verdicts, records and scientific behavior, and leave future confirmatory scope untouched. Apply Working mode (v0.3), one Codex round, dependency rules, full CI on the exact commit of each gated step, and the public-text, tag and publication checks and approvals in `docs/data-publication.md`.

5. **Non-blocking | §7, lines 66–67.** The adoption map should explicitly identify the existing one-line cap increase provision. **Replace from “Process diet 2” through “item 7.” with:**

   > Process diet 2 items 1, 2 and 4 adopt §§1, 4 and 2 respectively. Item 1 excludes the §1 bounds from the one-line cap increase provision. Add §6 subject to item 7.

### Blind-review package

6. **Non-blocking | [prompt.md](/C:/Projetos/refute/docs/plans/proportionality-review/prompt.md:5), lines 5–8 and 69–71.** The delivery command uses bare `python`, contrary to the supplied project rules. The closing instructions still ask for hashes checked by the reviewer after moving verification to the adviser.

   **Replace lines 5–8 with:**

   > The adviser pins the reviewed commit SHA, runs `build_manifest.py check --ref <sha>` with the project’s virtual-environment Python, and exports only the listed files from that commit into an empty directory without repository history:

   **Replace lines 69–71 with:**

   > Choose no numeric policy for the maintainer. If text changes cannot make the draft sound, say `NOT_APPROVABLE` and explain why. End with the files read and their SHA-256 values as recorded in the manifest verified by the adviser.

Sections 4 and 6 preserve mandatory approvals, gate and advance rules, and the evidence required to lock. Both manifest checks passed. The in-memory archive contained exactly six files, with all five payload hashes verified. The ROADMAP excerpt matches lines 6–75, and the hold quotation matches line 105. The package is blind and static and retains the English verdict format and the 400,000-token cap.

The 743-word draft fits an in-memory A4 layout estimate at 11 pt with half-inch margins. Actual print pagination remains for the adviser to confirm. The pinned SHA matched. The local checkout was on `main` and contained an unrelated untracked directory. I left it untouched.

