## How phases work

- **One phase at a time.** Each phase is planned and built in its own session.
  Never plan or build work from a future phase.
  Engineering-lane work is not phase work. It may run while no phase is open or beside the open
  phase, but it never builds the scope of a future phase's confirmatory work.
- **Every phase ends with a gate.** The next phase starts only when *(for advancement from
  2026-11-21 on, the amendment to the advance rule below applies)*:
  1. All exit criteria of the current phase are met, with evidence.
  2. An independent review (fresh, read-only session) returns `SURVIVED`,
     or `WEAKENED` with every issue tracked as a GitHub issue.
- **Results are never tuned to pass a gate.** If a pre-registered claim fails,
  the failure is reported and analyzed, never hidden by changing thresholds,
  targets or data.
- **Exit criteria are about the phase's question.** They name scientific targets and deliverables
  only. Resource accounting and record-keeping are never an exit criterion: a slip is an erratum,
  listed in the report. A gate marks a criterion unmet for a record gap only when the missing record
  is that criterion's evidence (a lock, an order proof, a hash, a coverage count). A limits label
  names failed scientific targets only. A breach of a stop, of rerun approval, of pre-registration
  order or of a hidden-data rule is never a slip: it is reported as a breach, and the result it
  touches is not evidence. Labels already adopted stay as written and are still carried.
- **Advance rule (the maintainer's decision of 2026-11-05).** A new capability phase starts only
  after the current line of work succeeds: every declared target either PASSes or is shown to be
  infeasible with the available data (one infeasibility record per such target, with evidence,
  reviewed by Codex and by an independent review, approved by the maintainer). Until then, the next phase is a
  correction phase on the same line (v0.5.1, v0.5.2, ...). Each correction round has its own
  pre-registration, targets fixed before code, a fresh confirmation set never used in
  development, caps and a stop rule; a round's targets are never relaxed after its results. After
  three correction rounds without success, the maintainer decides between a change of approach,
  an infeasibility record, or a pause. *(Clarified by the maintainer on 2026-11-05: every
  declared target that does not PASS needs its own infeasibility record.)*
- **Amendment of 2026-11-21 (the maintainer's decision, #218).** A phase may advance when the
  previous phase (a) met its exit criteria, or (b) has an infeasibility record, or (c) closed with
  declared limits: its failed targets are listed, its battery carries a limits label (for v0.5:
  'WEAKENED; does not meet D1, D2, D4, T2a'), and every later result that uses that battery
  carries the label. (c) relaxes no target and changes no verdict. This amendment was adopted with
  the results of v0.5 to v0.5.5 known. *(Dated: it applies from 2026-11-21 on, and the rule above
  stays as it was for every earlier phase.)*
- **Process diet 2** (adopted by the maintainer's decision of 2026-11-24, #218, comment
  7122240195, as the final text of its blind review; record:
  [docs/plans/process-diet-2/](docs/plans/process-diet-2/README.md)). Applies to phases opened
  after its adoption is recorded; v0.5.9 keeps the rules it was opened with. Items 3 and 6 are
  here; items 1, 2, 4, 5 and 7 are in CLAUDE.md, "Exploratory and confirmatory work". The numbers
  1 to 7 are the same in both files.
  It is amended by Process diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger).
  - **3. Time box.** Execution stops seven calendar days after the charter's approval, unless the
    maintainer has recorded, before expiry, an extension with its reason and a new deadline (one
    at a time). A locked run that has started finishes as registered, and the time box shortens no
    right-of-reply period, dependency cooldown or registered wait. At the stop, record each
    criterion as met, failed or not run. Expiry closes nothing and advances nothing: the phase
    waits for the maintainer, who alone records a close under case (a), (b) or (c) of the
    2026-11-21 amendment, as written in "How phases work". Expiry opens no automatic rescue round.
    Any later correction phase follows the advance rule.
  - **6. Gate.** For a solely exploratory phase with no lock, scientific verdict, scientific
    acceptance, change of a rule or threshold in `src/`, or separately mandated review, one fresh,
    read-only Codex session may serve as the independent gate. Fresh means a new thread, never a
    resumed one, that has seen neither the design round nor any other thread of the phase. It
    receives only the dossier: a clean checkout of a pushed SHA, with the gate-review protocol and
    the phase name as its whole prompt, and no summary from the builder. Store its review
    unchanged with the model, thread id, prompt and SHA. A `WEAKENED` gate has every issue
    tracked; a `REFUTED` gate closes nothing, and a review after fixes is another fresh session,
    with every review stored. It also counts as the round's final Codex review only when it is
    that fresh session. Retain the required independent reviews for confirmatory work and
    infeasibility decisions. A fresh blind review before adoption is required for a rule change in
    `CLAUDE.md` or `ROADMAP.md`, for a change to a safety, privacy, machine, deletion or dependency
    rule or to the gate-review protocol wherever it is written, and for a change of a rule or
    threshold that a lock, a calibration or a published result uses. Code or a specification that
    none of them uses gets one Codex round, and its blind review happens once, when it is frozen for
    confirmatory use. That freeze review precedes the first lock that uses it.

