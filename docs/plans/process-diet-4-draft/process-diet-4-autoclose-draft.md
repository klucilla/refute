# Process diet 4: auto-close of eligible phases (draft for a blind review)

> **DRAFT, not adopted.** Proposed by the maintainer's adviser on 2026-12-01 at the maintainer's
> request (chat, 2026-12-01: "não quero ficar aprovando"). Base: `main` at `c80110d5`
> (`CLAUDE.md`, `ROADMAP.md`). It changes rule text, so it needs a fresh blind review before
> adoption (`ROADMAP.md`, item 6) and the maintainer's adoption in #218 citing the reviewed text.

## 1. The problem

Every phase today ends with a maintainer comment that approves the phase report and records the
close (Process diet 2, item 2: "Stop before ... the approval of public text or of the phase
report"; item 3: "the phase waits for the maintainer, who alone records a close"). For a phase that
is purely exploratory or presentational and whose binding independent gate returns `SURVIVED`,
that comment adds a human wait without adding a check: the gate has already verified the
criteria, and nothing in the phase can bind a later result.

## 2. The rule (proposed text)

**8. Auto-close.** A phase closes without the maintainer's end-of-phase comment when all of the
following hold; otherwise every stop of item 2 applies as written.

- **Eligibility, fixed at the charter's approval.** The maintainer's comment that approves the
  charter says "auto-close: yes". Without it, the phase is not eligible. An amendment cannot make
  a phase eligible after any of its results is known.
- **Scope, checked at close.** During the phase there was no lock, drand checkpoint, dossier,
  scientific verdict, scientific acceptance, infeasibility record, adoption of a rule or
  threshold, rerun, dependency change, release, publication, deletion outside `.cache/`, and no
  change to public text (the root README, the site, a release, an announcement). Any of these
  makes the phase ineligible from that moment, and the normal end-of-phase stop applies.
- **Evidence, checked at close.** (i) The phase report is committed and pushed. (ii) The binding
  independent gate of item 6, a fresh session on a clean checkout of the pushed SHA that holds the
  report, returns `SURVIVED`, and marks every exit criterion met with evidence. (iii)
  `scripts/ci_evidence.py <sha> --level full` passes on that SHA. (iv) No stop of item 2 is
  pending, and no stop, rerun approval, pre-registration order or hidden-data rule was breached.
  (v) No lock is open.
- **Effect.** The agent records the close in `ROADMAP.md` with the label
  `'closed; gate SURVIVED (auto-close)'`, marks the report "approved by rule (item 8)", and posts
  one notice in the phase issue that cites the gate's record. The notice is not an approval. The
  report then counts as approved and is corrected only by a separate dated file.
- **What stays with the maintainer.** Opening the next phase; every stop of item 2 that the phase
  reaches; any gate other than `SURVIVED` (`WEAKENED`, `REFUTED`, or no gate); any close under case
  (b) or (c) of the 2026-11-21 amendment. The maintainer may record a dated correction of an
  auto-closed phase at any time; it changes no earlier verdict.

## 3. The literal changes

**`ROADMAP.md`, item 3 (Time box), sentence "Expiry closes nothing and advances nothing: the phase
waits for the maintainer, who alone records a close under case (a), (b) or (c) of the 2026-11-21
amendment, as written in "How phases work"."**, append:

```text
An auto-close under item 8 is the only close the agent records.
```

**`ROADMAP.md`, after item 6**, insert item 8 as section 2 above gives it (item 7 stays in
`CLAUDE.md`).

**`CLAUDE.md`, Process diet 2, item 2 (Stops)**, after "Stop before a lock or drand checkpoint, the
approval of public text or of the phase report,", insert:

```text
(the phase report's approval is replaced by ROADMAP.md, item 8, when an auto-close applies)
```

**Both Process diet 2 headers**: add "It is amended by Process diet 4 (item 8, auto-close)."

**Applies** to phases whose charter is approved after the adoption is recorded. It relaxes no
other rule; in doubt, the existing rule applies.

## 4. What does not change

Process diet 2, item 7 (safeguards), the non-negotiable rules, the advance rule and its
2026-11-21 amendment, pre-registration order, locks, hidden data, rerun approval, deterministic
verdicts and their vocabulary, zero coverage as `INCONCLUSIVE`, "results are never tuned to pass a
gate", "no earlier verdict changes", and every safety, privacy, machine, deletion and dependency
rule.

## 5. Questions for the blind review

1. Does item 8 weaken any safeguard of Process diet 2, item 7, or any non-negotiable rule?
2. Is every condition checkable from records (deterministic), or which ones rest on conduct?
3. Can an eligible phase produce anything that a later lock, calibration or published result uses,
   so that the maintainer's approval of it would still be needed?
4. Are the literal changes complete and consistent with the rest of `CLAUDE.md` and `ROADMAP.md`
   (for example the time box, item 6, the advance rule, the Two lanes section)?
5. What exact replacement texts, if any, are needed for adoption?
