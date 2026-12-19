# Refute Roadmap

This file is the single source of truth for project phases.
Agents working in this repo must read it before planning any work.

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
    For phases covered by **Convergent reviews** (`CLAUDE.md`), that freeze review applies its
    finding criteria and its one fix-and-verify round. The phase gate and pre-adoption blind reviews
    keep their own requirements.

## Cross-cutting principles

These hold for every phase. They add no work to the current phase; they constrain
how later work is done.

- **"Everyone can use it".** The volunteer client (v0.8 Refute@Home; numbered v0.7 until
  2026-11-03) must work
  for non-technical users: one-click installers for Windows and macOS, no Python
  or terminal required, a graphical interface, Portuguese and English from day
  one, results explained in plain language, and nothing sent anywhere without
  explicit confirmation. Technical decisions in earlier phases must not block
  this.

## Current phase

**v0.5.29 Replicate C1, the last attempt: the printed numbers of the TYC 7188-1606-1 search, under
Amendment 1.** Open since 2026-12-19T16:06:20Z, the timestamp of the maintainer's approval
([#218, comment 7870234194](https://github.com/klucilla/refute/issues/218#issuecomment-7870234194),
OPEN-V0529, items (a) to (f), stored byte for byte in
[open-v0529-body.md](docs/validation/v0.5.29/open-v0529-body.md)), which cites the charter's commit
`93ac53cffb920f2a0c04e7334db272b27bb215b8`.
- **Charter:** [docs/plans/v0.5.29-charter-final.md](docs/plans/v0.5.29-charter-final.md), SHA-256
  `298a7ce869dbf4e05b4bebebaf9c4394aa4097709068f7ea85a0418651c51cb1`, 106 lines: the draft of
  `d9c36e10df2b3b47c2d76f8af4c8896fbba4e1e4` with the blind review's edits 3 to 5. Its header still
  reads "Draft, not approved"; this section records the approval, and the approved blob is not edited.
  Its round's final review: [record](docs/plans/v0.5.29-charter-review/README.md). The builder's
  classification under Amendment 1: [docs/plans/v0.5.29-findings-under-amendment-1.md](docs/plans/v0.5.29-findings-under-amendment-1.md)
  (F1 in its junction form and F3 blocking under (b), the other 15 non-blocking).
- **Amendment 1** ([#218, comment 7873080770](https://github.com/klucilla/refute/issues/218#issuecomment-7873080770),
  AMEND-V0529-1, stored in [amend-v0529-1-body.md](docs/validation/v0.5.29/amend-v0529-1-body.md)):
  [docs/plans/v0.5.29-charter-amendment-1.md](docs/plans/v0.5.29-charter-amendment-1.md), SHA-256
  `ee14086f6dd715e69421e4012ca0323d5397a40baa66866f70c9e7c16f600c79`, after one blind review
  (ACCEPTABLE AS WRITTEN, [record](docs/plans/v0.5.29-charter-amendment-1/blind-review/README.md)).
  Section 5, item 3: `DECLARED` carries the declared limit of section 3 and the X-01 sentence of
  section 2, literally (A1 of the [build review](docs/validation/v0.5.29/build-review/README.md)).
- **The last attempt** (items (b) and (e)): the pause of CLOSE-V0528, item (b), is lifted for this phase
  only; this is the seventh and last confirmatory attempt on C1. If the lock is not reached, C1 is
  paused with no end date, and resuming it needs the maintainer's decision in #218.
- **Eligibility after X1** (item (c)): a narrow exception to Process diet 2, item 4, adopted after one
  blind review ([record](docs/plans/v0.5.29-eligibility/blind-review/README.md)), as written in
  [determination-final.md](docs/plans/v0.5.29-eligibility/determination-final.md) (SHA-256
  `1ed77f7fe5e98c0d9dd51d17857d9a4e251b7c38a4f37ea8dac0a853cef85323`), with its conditions of
  withdrawal; this phase only, no precedent, no rule text changed, the advance rule not waived. Every
  verdict and report carries the declared limit of the charter's section 3: "This is not a blind
  confirmation", with X1's result and X-01.
- **Named reruns, each once** (item (c), charter section 7): E4, the input check, a rerun of E2b; C1,
  the locked run, a rerun of X1's comparison; V1, the verification rerun of C1.
- **Authority** (item (d)): a C1 paper verdict in this phase on the author's published files at the pin
  `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, as a direct replication, for this phase only; before
  E4, nobody opens a file of the author's; no author code runs.
- **Caps** (item (f)): E4, C1 and V1, 120 s each; 2.4 CPU-h; 0 downloads; 4 GB of disk at the physical
  peak, every clone counted. **Time box:** 7 days, to 2026-12-26T16:06:20Z (the notice and the e-mail).
  **Blocks:** 8, the gate outside. **Codex:** 20 rounds, the reviews of the charter's section 9 outside.
- **Exit criteria** (charter, section 11), each assessed on its own:
  - [ ] 1. Printed numbers: E3b and the read of the page, 54 of 54, carried by the hash check.
  - [ ] 2. The author's checks: E1b and the read of the script, 54 of 54, the same way.
  - [ ] 3. Locked before running: no known blocking finding open, then a pushed lock whose order git
    proves.
  - [ ] 4. Run under the lock, with a verdict: a complete C1 package bound to K, sealed at once; V1
    equal byte for byte; the locked table's verdict with its coverage, given again by the recount.
  - [ ] 5. The author first: the notice and the e-mail sent, with the complete reply annex, before any
    public text on the result.
- **Stops** (charter, section 12): the lock (b1), with `scripts/ci_evidence.py V' --level full`; the
  run (b2), after E4; the notice and the e-mail, each on its own; the close.

**0.5.20:** an engineering release outside a phase; there was no phase v0.5.20
([docs/releases/v0.5.20-publication.md](docs/releases/v0.5.20-publication.md)).


**Not changed:** Part B stays blocked: a close with declared limits does not satisfy a failed
precondition (the v0.5.13 charter, section 2). **#224 is paused** (CLOSE-V0519, item 4,
[#218, comment 7429470983](https://github.com/klucilla/refute/issues/218#issuecomment-7429470983)):
after three correction rounds without success, under the advance rule. F1 stays off real data; no
further round runs; reopening #224 needs a new charter with a change of
approach, approved by the maintainer. This is not an infeasibility record: infeasibility was not
shown. #224 stays open and unmet ([its comment](https://github.com/klucilla/refute/issues/224#issuecomment-7429542867)).
The v0.5.14 charter draft on #224's follow-up was not approved and stays as a record
([DIRECTION-2026-11-30](https://github.com/klucilla/refute/issues/218#issuecomment-7291090958),
items 1 and 2).

**Process diet 3:** the lanes are on hold and not in force
([PD3-HOLD](https://github.com/klucilla/refute/issues/218#issuecomment-7311276904)); commit 3 was
not made, and `scripts/lane.py`, its tests and the `lane` job report only. Limits:
[docs/plans/process-diet-3-impl/limits.md](docs/plans/process-diet-3-impl/limits.md).

### Previous phase record: v0.5.28 C1 explored: one run of the comparison of v0.5.27, exploratory only

**Closed on 2026-12-19: 'closed, exploratory only (exit criteria 1 and 2 met: RR1 ran once, inputs equal byte for byte; X1 ran once, exit 0, 54 of 54 rows evaluated: 53 agree, 1 disagrees (C1-45), 0 not decided; integrity 10 of 10; comparator_errors empty; gate SURVIVED, 2 minor documentary findings corrected; declared limit: a physical disk peak of about 1.08 GB during RR1 with the driver review's clone present, above the 1 GB cap on the conservative reading, about 540 MB for the scientific executions alone; post hoc, method_status: not_validated; no lock, no verdict, no claim; C1 paused for confirmatory work; finding tracked in docs/backlog/v0.5.28-exploratory-findings.md)'**, by the maintainer's decision in
[#218, comment 7858778373](https://github.com/klucilla/refute/issues/218#issuecomment-7858778373)
(CLOSE-V0528, item (a), 2026-12-19T01:52:52Z, stored as
[close-v0528-body.md](docs/validation/v0.5.28/close-v0528-body.md)), under the advance rule, case (a).
- **Opening:** 2026-12-18T13:06:21Z
  ([#218, comment 7841237682](https://github.com/klucilla/refute/issues/218#issuecomment-7841237682),
  CLOSE-V0527 and OPEN-V0528, items (c) to (e), stored as
  [open-v0528-body.md](docs/validation/v0.5.28/open-v0528-body.md)), citing the charter's commit
  `0372b322641f0878e8131ba6743e98caa7f50f22`.
- **The label:** the label above, literally. It is exploratory and post hoc: no lock, no verdict, no
  claim. Every later result that uses this phase's work carries it, with the labels of v0.5.22 to
  v0.5.27, which the summary and the run log's note carry literally.
- **Charter:** [docs/plans/v0.5.28-charter.md](docs/plans/v0.5.28-charter.md), SHA-256
  `b3fd81ef29c4c29d3f90eefd447bcec6353addf61b2782b19a07dbd6009ea35e`, 31 lines. Its header still reads
  "Draft, not approved; the phase is not open"; the approved blob is not edited.
- **The single execution:** RR1 (the input check, a named rerun of E2b) and X1 (`compare()` of
  `calibration/v0.5.27/` at `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`, unchanged, through the external
  driver [drive_c1.py](docs/validation/v0.5.28/drive_c1.py), reviewed once by Codex, no blocking
  finding), once each. RR1: `inputs.json` equal to `expected_inputs.json` byte for byte. X1: exit 0,
  54 of 54 rows evaluated, 53 agree, 1 disagrees (C1-45), 0 not decided; integrity 10 of 10;
  `comparator_errors` empty. The row values stay private in `.cache/v0528/`, bound by SHA-256 in the
  run log; nothing about C1 is public or sent to the author.
- **C1 paused** for confirmatory work (CLOSE-V0528, item (b)): any later confirmatory attempt cites this
  run in its pre-registration; X-01 (C1-45 disagrees) stays recorded and not decided in
  [docs/backlog/v0.5.28-exploratory-findings.md](docs/backlog/v0.5.28-exploratory-findings.md), and any
  change of the comparison rule made after this result is declared as such.
- **Caps:** 0.84 s and 0.12 s of CPU, of 0.5 CPU-h; nothing downloaded; disk: about 540 MB for the
  scientific executions, a physical peak of about 1.08 GB during RR1 with the driver review's clone
  present, above the 1 GB cap on the conservative reading (a declared limit,
  [errata](docs/validation/v0.5.28/errata.md)).
- **Time box:** to 2026-12-21T13:06:21Z; the phase closed inside it.
- **Run log:** [docs/validation/v0.5.28/run-log.jsonl](docs/validation/v0.5.28/run-log.jsonl), two
  executions with their entries and one note; errata:
  [docs/validation/v0.5.28/errata.md](docs/validation/v0.5.28/errata.md).
- **Report:** [docs/reports/v0.5.28-exploratory-summary.md](docs/reports/v0.5.28-exploratory-summary.md),
  accepted as committed at `2ddcfebd0a09b80fe8a27021871ad140226785e8` (item (a); SHA-256
  `e257c5bdfa55da72696397cca03fa10bafee29055a0f62c2df381f8a31abefdc`). The closing commit changes only its status sentence, as item (c) says.
  The gate read it at `6c9335b2`; the changes after it are in the errata log.
- **The gate:** one new read-only Codex conversation (thread `01a28bcd-d626-7b41-81b3-9587736dfb3f`) on a
  clean clone of `6c9335b2`.
  - **Verdict:** `SURVIVED` ([docs/gates/v0.5.28-review.md](docs/gates/v0.5.28-review.md), with
    [its record](docs/gates/v0.5.28-review-record.md) and an English translation).
  - **Findings:** G-01 and G-02 (minor), documentary, corrected once in `2ddcfebd`.
- **Exit criteria** (the charter, section 5; item (a)):
  - [x] 1. RR1 ran once, with both log entries; X1 ran once, with both log entries: **met** (the run
    log, entries 1 to 4).
  - [x] 2. The summary is in git: **met** (`6c9335b2`, accepted at `2ddcfebd`); coverage 54 of 54.
- **Records:** `docs/validation/v0.5.28/` holds the decisions stored byte for byte (OPEN, CLOSE), the
  driver, its review, the gate and the run log.

### Previous phase record: v0.5.27 Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search

**Closed on 2026-12-18: 'closed with declared limits (lock not reached: build review 9 blocking findings, corrections attempted for 8 and B6 kept as approved, 4 still open at the freeze; freeze review NOT APPROVABLE with 8 blocking findings (F1 to F8), no correction or delta round by the maintainer's decision; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; C1 paused (OPEN-V0527, item 6); findings tracked in docs/backlog/v0.5.27-freeze-review-findings.md)'**, by the maintainer's decision in
[#218, comment 7841237682](https://github.com/klucilla/refute/issues/218#issuecomment-7841237682)
(CLOSE-V0527 and OPEN-V0528, item (a), stored as
[close-v0527-body.md](docs/validation/v0.5.27/close-v0527-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-17T11:05:33Z
  ([#218, comment 7803884543](https://github.com/klucilla/refute/issues/218#issuecomment-7803884543),
  OPEN-V0527, stored as [open-v0527-body.md](docs/validation/v0.5.27/open-v0527-body.md)), citing the
  charter's commit `8077cf48dbe15c5c7963aed9c244563b6ac28f8a`. The sixth attempt and a change of approach:
  verify by recomputing the comparison, not by recording the execution.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The report carries the labels of v0.5.22 to
  v0.5.26, literally.
- **Charter:** [docs/plans/v0.5.27-charter.md](docs/plans/v0.5.27-charter.md), SHA-256
  `e67bef8efa7d7aa15f11d49143d578165649dbca586ec1a5de6d6ce6dd0e8206`, 142 lines. Its header still reads
  "Draft, not approved; the phase is not open"; the approved blob is not edited.
- **The bundle:** `calibration/v0.5.27/` at `V` = `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`, 16 files and
  3,482 lines; nothing changed in `src/` or in a dependency. Full CI at `V`: 32 jobs
  ([run 50158536073](https://github.com/klucilla/refute/actions/runs/50158536073)).
- **Lock not reached.** The build review found 9 blocking points (corrections attempted for 8, B6 kept
  as approved, 4 still open at the freeze). The freeze review, thread
  `01a28605-362c-7341-aebd-d1eab5b30dde`, returned `NOT APPROVABLE` at `V` with 8 blocking findings, F1 to
  F8; by the maintainer's decision there was no correction and no delta round
  ([records](docs/validation/v0.5.27/freeze-review/README.md)). The round's final review, thread
  `01a28902-1757-71a3-a9fb-8f8f0c6cf301`, found 2 blocking and 7 non-blocking documentary findings, all
  corrected in `37338d4f` ([record](docs/validation/v0.5.27/round-review/README.md)). The run log holds two
  notes and no execution. There is no lock, E4, run, V1, verdict for C1, notice or e-mail to the author.
- **C1 paused** (OPEN-V0527, item 6; CLOSE-V0527 and OPEN-V0528, item (b)). It may be looked at again only
  as exploration, with no lock, verdict or claim (item (c)).
- **Caps:** 2 of 8 agent blocks; no execution; 0 CPU-h; nothing downloaded.
- **Time box:** to 2026-12-24T11:05:33Z; the phase closed inside it.
- **Run log:** [docs/validation/v0.5.27/run-log.jsonl](docs/validation/v0.5.27/run-log.jsonl), two notes;
  errata: [docs/validation/v0.5.27/errata.md](docs/validation/v0.5.27/errata.md).
- **Report:** [docs/reports/v0.5.27-report.md](docs/reports/v0.5.27-report.md), the limits report,
  approved as committed at `cdd9d74de368f3bba5a37cefdf4349aa9be66618` (item (a); SHA-256
  `1a6edf6e662695ea6e21291fbf1d5bcd17fb2c348c9e96c6ce09fb93ae2acf68`). The closing commit changes only its status line, as item (e) says.
  The gate read its draft at `70c45e90`; the changes after it are in the errata log.
- **The gate:** one new read-only Codex conversation (thread `01a28927-0d43-73c0-89c4-637a35054fd1`) on a
  clean clone of `70c45e90`.
  - **Verdict:** `REFUTED` ([docs/gates/v0.5.27-review.md](docs/gates/v0.5.27-review.md), with
    [its record](docs/gates/v0.5.27-review-record.md) and an English translation).
  - **Findings:** F1 to F8, still open; G-01 (important), the untested push of `37338d4f`, a declared
    limit; G-02 to G-05 (minor), corrected in `cdd9d74d`. They are tracked in
    [docs/backlog/v0.5.27-freeze-review-findings.md](docs/backlog/v0.5.27-freeze-review-findings.md), not in #59.
- **Exit criteria** (the charter, section 11; item (a)):
  - [x] 1. Printed numbers: **met**. E3b and the maintainer's read of the page, 54 of 54, carried by the
    check of the charter's section 4.
  - [x] 2. The author's checks: **met**. E1b and the maintainer's read of the script, 54 of 54, carried
    by the same check.
  - [ ] 3. Locked before running: **not met** (lock not reached; F1 to F8 open).
  - [ ] 4. Run under the lock, with a verdict: **not met** (not run; cause: criterion 3).
  - [ ] 5. The author first: **not met** (not run; no result; nothing was sent).
- **Records:** `docs/validation/v0.5.27/` holds the decisions stored byte for byte (OPEN, CLOSE), the
  build review, the freeze review, the round's final review and the gate.

### Previous phase record: v0.5.26 Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search

**Closed on 2026-12-15: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking findings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round's final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tracked in docs/backlog/v0.5.26-freeze-review-findings.md)'**, by the maintainer's decision in
[#218, comment 7734216994](https://github.com/klucilla/refute/issues/218#issuecomment-7734216994)
(CLOSE-V0526, stored as
[close-v0526-body.md](docs/validation/v0.5.26/close-v0526-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-14T12:12:35Z
  ([#218, comment 7698385166](https://github.com/klucilla/refute/issues/218#issuecomment-7698385166),
  OPEN-V0526, stored as [open-v0526-body.md](docs/validation/v0.5.26/open-v0526-body.md)), citing the
  charter's commit `5ce75b8bb6248fcbde90fe32ac40aac6f66a839f`. A change of approach after v0.5.22 to
  v0.5.25: the settled evidence reused, and only a complete run with a dossier.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The report carries the labels of v0.5.22,
  v0.5.23, v0.5.24 and v0.5.25, literally (CLOSE-V0526, item 5).
- **Charter:** [docs/plans/v0.5.26-charter.md](docs/plans/v0.5.26-charter.md), SHA-256
  `7b14b4eec1816819d2c9bdc0f221ae8f464f3d96e8741eae8d4886acfc2fb5f0`, 150 lines (OPEN-V0526, item 1).
  Its header still reads "Draft, not approved; the phase is not open"; this section records the
  approval, and the approved blob is not edited. It had one review
  ([record](docs/plans/v0.5.26-charter-review/README.md)).
- **The authority** (OPEN-V0526, item 4): a C1 paper verdict in this phase only, on the files at the pin
  `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2` already read in v0.5.22's block GA. Disclosure: "the
  author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the
  author's". Not a blind confirmation; the comparison rule was fixed on 2026-12-12, after that reading.
  No verdict was reached, and no file of the author's was opened.
- **The bundle:** `calibration/v0.5.26/`, 17 files and 3,570 lines (v0.5.25's: 23 files and 6,599
  lines); nothing changed in `src/` or in a dependency. It was rehearsed on synthetic data only.
- **Lock not reached** (charter, section 10; CLOSE-V0526, item 3). The freeze review, thread
  `01a276d2-aa50-77a1-b173-8b7cd585089c`, returned `NOT APPROVABLE` at `85fc99cb` with 8 blocking
  findings, F1 to F8, each fixed once in `6160b5c8`. The one delta round, sent by mistake to thread
  `01a27452-c5b6-7cb0-bcb5-ef34465f9fb8` and not done again, closed the 8 and returned `NOT APPROVABLE`
  with 1 new one, D1. The round's final reviews found 4 more, B1 to B4 (block 1, thread
  `01a2772e-3fbc-7133-8342-9907518bd05a`), and extended B1 (block 2, thread
  `01a27881-c20f-7310-96d0-08dad6b13132`) ([records](docs/validation/v0.5.26/freeze-review/README.md)).
  The run log is empty: no scientific execution. There is no lock, E4, run, verdict for C1, notice in
  issue #1 or e-mail to the author.
- **Caps** (OPEN-V0526, items 7 and 8): E4 and 1 run; 0.5 CPU-h, 0 bytes of downloads and 2 GB of peak
  disk; 7 agent blocks, the gate outside.
  - **Used:** 3 of 7 blocks (blocks 1 and 2, and the closing block); no execution; 0 CPU-h; nothing
    downloaded.
- **Time box:** seven calendar days, to 2026-12-21T12:12:35Z; the phase closed inside it.
- **Run log:** [docs/validation/v0.5.26/run-log.jsonl](docs/validation/v0.5.26/run-log.jsonl), empty;
  errata: [docs/validation/v0.5.26/errata.md](docs/validation/v0.5.26/errata.md).
- **Report:** [docs/reports/v0.5.26-report.md](docs/reports/v0.5.26-report.md), the limits report,
  approved as committed at `ae0cad79fe5ed137d8e09dea2376ca4b8aa4e31b` (CLOSE-V0526, item 1; SHA-256
  `d9208a4b0c70934da6862e31cf45dd8ed07959b661ff14ed095a353f17d170b8`). The gate read its draft at
  `02d0be52` (SHA-256 `df3802f7f545bf4ca73bfd1b42395db7516a755dbdb9af423f27ad779b217d8f`); the change is in
  the errata log. It is not edited after this.
- **The gate:** one new read-only Codex conversation (thread `01a27889-3c09-7763-bead-b80df3700402`) on a
  clean clone of `02d0be52`.
  - **Verdict:** `REFUTED` ([docs/gates/v0.5.26-review.md](docs/gates/v0.5.26-review.md), with
    [its record](docs/gates/v0.5.26-review-record.md) and an English translation).
  - **Findings:** the five known blocking findings (D1, B1 and B3 critical; B2 and B4 important); G-01
    (important), tracked as part of B3; G-02 (important), in the errata; G-03 (minor), corrected in the
    report; G-04 (minor), M1 and M2. None is a new blocking finding of the bundle. They are tracked in
    [docs/backlog/v0.5.26-freeze-review-findings.md](docs/backlog/v0.5.26-freeze-review-findings.md),
    not in #59, with three paths that are recorded and not decided (CLOSE-V0526, item 4).
- **Exit criteria** (the charter, section 10; CLOSE-V0526, item 5):
  - [x] 1. Printed numbers: **met**. E3b and the maintainer's read of the page, 54 of 54, carried by the
    check of the charter's section 4.
  - [x] 2. The author's checks: **met**. E1b and the maintainer's read of the script, 54 of 54, carried
    by the same check.
  - [ ] 3. Locked before running: **not met** (lock not reached; D1 and B1 to B4 open).
  - [ ] 4. Run under the lock, with a verdict: **not met** (not run; cause: criterion 3).
  - [ ] 5. The author first: **not met** (not run; no result; nothing was sent).
- **Records:** `docs/validation/v0.5.26/` holds the decisions stored byte for byte (OPEN, CLOSE), the
  freeze review, the round's final reviews and the gate.

### Previous phase record: v0.5.25 Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search

**Closed on 2026-12-14: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md)'**, by the maintainer's decision in
[#218, comment 7696911762](https://github.com/klucilla/refute/issues/218#issuecomment-7696911762)
(CLOSE-V0525, stored as
[close-v0525-body.md](docs/validation/v0.5.25/close-v0525-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-12T04:59:43Z
  ([#218, comment 7644914696](https://github.com/klucilla/refute/issues/218#issuecomment-7644914696),
  OPEN-V0525, stored as [open-v0525-body.md](docs/validation/v0.5.25/open-v0525-body.md)), citing the
  charter's commit `3c5cc1c71c90dcdacd266a1348968f2a44180013`. A change of approach after v0.5.22,
  v0.5.23 and v0.5.24: a local, offline execution without a launcher, with the printed numbers and the
  author's checks settled first.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The report carries the labels of v0.5.22,
  v0.5.23 and v0.5.24, literally (CLOSE-V0525, item 5).
- **Charter:** [docs/plans/v0.5.25-charter-r2.md](docs/plans/v0.5.25-charter-r2.md), SHA-256
  `4839735eeab63b97f629ec32ec67de7713fb5df0407e7a24df1e08a95eca454e`, 150 lines (OPEN-V0525, item 2).
  The first version, `docs/plans/v0.5.25-charter.md`, is not approved. The approved text's header still
  reads "Draft, not approved; the phase is not open"; this section records the approval, and the
  approved blob is not edited. Its 36 conditions:
  [docs/plans/v0.5.25-conditions-r2.md](docs/plans/v0.5.25-conditions-r2.md), SHA-256
  `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`.
- **Item 0** (OPEN-V0525): a C1 paper verdict authorized in this phase only, on the files at the pin
  `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2` already read in v0.5.22's block GA. Disclosure: "the
  author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the
  author's". Not a blind confirmation. No verdict was reached.
- **The two attempts:** E1 (the audit of the author's 54 checks) and E2 (the input check) passed; E3
  (the page check) left C1-33 `unresolved`. E1b, E2b and E3b, approved by RERUN-V0525
  ([#218, comment 7673938630](https://github.com/klucilla/refute/issues/218#issuecomment-7673938630),
  stored as [rerun-v0525-body.md](docs/validation/v0.5.25/rerun-v0525-body.md)), passed: 54 of 54 rows,
  none unresolved. The maintainer read the 54 rows on the page and 58 items of the author's script, 112
  "yes" ([record](docs/validation/v0.5.25/reads/README.md)).
- **The `replicate` pack** is in `src/` since `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0`, approved by
  PACK-V0525
  ([#218, comment 7682420576](https://github.com/klucilla/refute/issues/218#issuecomment-7682420576)).
  The fixes of F10 and F11 changed `src/refute/core/claim.py` and `src/refute/core/codehash.py` beyond
  it, in `f47373c06b466c8fe839b2e9f5f25860096da830`; the maintainer accepted them on `main` at the close
  (CLOSE-V0525, item 6).
- **Lock not reached** (charter, section 9; CLOSE-V0525, item 3). The freeze review, thread
  `01a27212-672f-7ec3-be96-4e0dd0ba7c4b`, returned `NOT APPROVABLE` at `1bec8b49` with 14 blocking
  findings, F1 to F14; the one delta round, at `f47373c0`, closed them and returned `NOT APPROVABLE` with
  3 new ones, G1 to G3 ([records](docs/validation/v0.5.25/freeze-review/README.md)). The run log, line
  19, records `lock_not_reached`. There is no lock, E4, run, verdict for C1, notice in issue #1 or
  e-mail to the author.
- **Caps** (OPEN-V0525, item 10; RERUN-V0525, item (c)): 8 agent blocks; E1 to E4, E1b to E3b and 1 run;
  0.5 CPU-h, 0.1 GB of downloads and 2 GB of peak disk.
  - **Used:** 8 of 8 blocks (HL to HR, and the closing block); 6 executions; 15.061 s of CPU recorded;
    nothing downloaded; the other measures are in the report.
- **Time box:** seven calendar days, extended before it ended to 2026-12-26T04:59:43Z (RERUN-V0525, item
  (e)); the phase closed inside it.
- **Run log:** [docs/validation/v0.5.25/run-log.jsonl](docs/validation/v0.5.25/run-log.jsonl); errata:
  [docs/validation/v0.5.25/errata.md](docs/validation/v0.5.25/errata.md).
- **Report:** [docs/reports/v0.5.25-report.md](docs/reports/v0.5.25-report.md), approved as committed at
  `dd03003b498b4fc003b0f487a51e7e09448b447c` (CLOSE-V0525, item 1; SHA-256
  `bfca337e0a091bd228d498506bc05205bc52311e981ab9c44258db2cfe1056c0`). The gate read its draft at `012563ac`
  (SHA-256 `b21e22dcdaf8241524015f17dc6222ae56be030e3073148e12084c678f868df2`); the change is in the errata
  log. It is not edited after this.
- **The gate:** one new read-only Codex conversation (thread `01a273f4-426b-74f3-8361-814410c0ad7b`) on a
  clean clone of `012563ac`.
  - **Verdict:** `REFUTED` ([docs/gates/v0.5.25-review.md](docs/gates/v0.5.25-review.md), with
    [its record](docs/gates/v0.5.25-review-record.md) and an English translation).
  - **Findings:** three critical (G1 to G3), three important (G4 to G6) and two minor (G7, G8), none
    new. They are tracked in
    [docs/backlog/v0.5.25-freeze-review-findings.md](docs/backlog/v0.5.25-freeze-review-findings.md),
    not in #59, with a proposal for the next charter that is recorded and not decided (CLOSE-V0525,
    item 4).
- **Exit criteria** (the charter, section 9; CLOSE-V0525, item 5):
  - [x] 1. Printed numbers: **met**. E3b matched 54 of 54 rows, none unresolved; the maintainer's read
    of the page, 54 "yes".
  - [x] 2. The author's checks: **met**. E1b's correspondence is complete, 54 rows, none unresolved; the
    maintainer's read of the script, 58 "yes".
  - [ ] 3. Locked before running: **not met** (lock not reached).
  - [ ] 4. Run under the lock, with a verdict: **not met** (not run; cause: criterion 3).
  - [ ] 5. The author first: **not met** (not run; no result; nothing was sent).
- **Records:** `docs/validation/v0.5.25/` holds the decisions stored byte for byte (OPEN, RERUN, the
  reads, PACK, CLOSE), the executions, the freeze review and the gate. The bundle is in
  `calibration/v0.5.25/`; it was rehearsed on synthetic data only.

### Previous phase record: v0.5.24 Replicate C1 only, second attempt: the printed numbers of the TYC 7188-1606-1 search, under Convergent reviews

**Closed on 2026-12-11: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)'**, by the maintainer's decision in
[#218, comment 7623364534](https://github.com/klucilla/refute/issues/218#issuecomment-7623364534)
(CLOSE-V0524, stored as
[close-v0524-body.md](docs/validation/v0.5.24/close-v0524-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-10T20:31:58Z
  ([#218, comment 7599554004](https://github.com/klucilla/refute/issues/218#issuecomment-7599554004),
  OPEN-V0524), citing the charter's commit `e50bdfa288be309cb2dc11a361c0646a98d41799`. It took up C1
  again after v0.5.22 and v0.5.23.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The phase used no v0.5-line battery, so
  no earlier phase's label is carried (CLOSE-V0524, item 6).
- **Charter:** [docs/plans/v0.5.24-charter.md](docs/plans/v0.5.24-charter.md), SHA-256
  `265b4314db7c34185d685cbeb22053adde4b6e6378bcbc8a2d409d0287cf813c`, 150 lines, approved as
  committed at that SHA (OPEN-V0524, item 1). Its status header still reads "Draft, not approved; the
  phase is not open"; this section records the approval, and the approved blob is not edited.
  OPEN-V0524's body is stored byte for byte in
  [docs/validation/v0.5.24/open-v0524-body.md](docs/validation/v0.5.24/open-v0524-body.md).
- **Item 0, branch (a)** (OPEN-V0524, item 0): a C1 paper verdict authorized in this phase only, on
  the files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2` already read in v0.5.22's block GA.
  Disclosure: "the author's files were read before the lock (v0.5.22, block GA); the checks and
  printed values are the author's". No verdict was reached.
- **Lock not reached** (charter, section 6; CLOSE-V0524, item 4).
  - **The lock-spec:** [v0.5.24-lock-spec.md](docs/plans/v0.5.24-lock-spec.md) went through three
    Codex rounds in thread `01a2621c-db16-75d0-a96b-de4e7968cf65`, the whole budget, all
    `NOT APPROVABLE`: 12, 10 and 8 blocking findings, at `72e6b547`, `e3f63d7d` and `d89fceab`
    ([records](docs/plans/v0.5.24-lock-spec-review/README.md)). The run log, line 7, records
    `lock_not_reached`.
  - **What did not happen:** no freeze review; no commit of the `replicate` pack in `src/` or
    `pyproject.toml` (the diff stays a patch, `calibration/v0.5.24/replicate-pack.diff`); no lock and
    no run (0 of 2 runs); no verdict for C1; no notice in issue #1, no e-mail, no reply period.
  - **Done in the phase:** 3 of 6 checks through the launcher (`check-1`, `check-2`, `check-3`); the
    planned dependency change, `filelock` 4.2.4 to 4.3.2 (`950b08ce`), after
    `scripts/ci_evidence.py 6576f16d --level full` passed; the Linux CI fix (`c1b7e264`).
  - **Kept as records, for a new attempt:** the bundle at `d89fceab7cbaae578cf67ae87953318610445c19`
    (`calibration/v0.5.24/`), with the `replicate` pack still a patch; the lock-spec and its three
    rounds, with the fix tables and the per-case JUnit outcomes; the revalidation records (`check-2`,
    `check-3`).
- **Caps** (charter, sections 4 and 6): 4 agent blocks; Codex at most 3 rounds for the lock-spec; at
  most 6 checks and 2 runs; 1 CPU-h, 0.2 GB of downloads and 1 GB of peak disk.
  - **Used:** 3 of 4 blocks (IE, IF, IG) and 3 of 3 lock-spec rounds; 3 of 6 checks, 0 runs; 900 of
    3,600 CPU-seconds counted at the full reservation (1.202 s measured); 150 MB of disk counted;
    nothing downloaded.
  - **Outside the budget:** the pack's review and the gate.
- **Time box:** seven calendar days, to 2026-12-17T20:31:58Z; the phase closed inside it.
- **Run log:** [docs/validation/v0.5.24/run-log.jsonl](docs/validation/v0.5.24/run-log.jsonl);
  errata: [docs/validation/v0.5.24/errata.md](docs/validation/v0.5.24/errata.md).
- **Report:** [docs/reports/v0.5.24-report.md](docs/reports/v0.5.24-report.md), approved as committed
  at `90215eafaf62e8fb649431b407a3665d9178f57b` (CLOSE-V0524, item 1; SHA-256
  `27ddc195834421b0012e08cecf33a10c405e6ad7ac1e2e4f8943fa407c709364`). The gate checked its draft at
  `0b7990bb` (SHA-256 `e5fac3e3c03a256ade31cb5d0e39466c8be6924909ea81f4e4d1be6ca910db40`); the change
  is in the errata log. It is not edited after this.
- **The gate:** one new read-only Codex conversation (thread
  `01a26504-7669-74f2-b013-c9e3747d16e1`) on a clean clone of `0b7990bb`.
  - **Verdict:** `REFUTED`
    ([docs/gates/v0.5.24-review.md](docs/gates/v0.5.24-review.md), with
    [its record](docs/gates/v0.5.24-review-record.md) and an English translation).
  - **Findings:** one critical (G-1), four important (G-2 to G-5) and one minor (G-6), with the
    lock-spec's R3-B1 to R3-B8. They are tracked, none applied, in
    [docs/backlog/v0.5.24-lock-spec-findings.md](docs/backlog/v0.5.24-lock-spec-findings.md), not in
    #59 (CLOSE-V0524, item 3).
- **Exit criteria** (the charter, section 7):
  - [ ] 1. The manifest revalidated: **UNVERIFIABLE** at the gate. `check-3` gives 54 of 54 rows
    unchanged, none unresolved, none corrected; the page match still accepts a digit that the
    extraction puts on the next line, and whether that affects C1-33 could not be checked (G-2); the
    author's script's SHA-256 is not in the checks' before-entries (G-3; CLOSE-V0524, item 5).
  - [ ] 2. Locked before running: **not met** (lock not reached).
  - [ ] 3. Run under the lock: **not met** (not run; cause: criterion 2).
  - [ ] 4. A verdict for C1: **not met** (not run; cause: criterion 2).
  - [ ] 5. The result goes to the author first: **not met** (no result; nothing was sent).
- **Records:** `docs/validation/v0.5.24/` holds the decisions stored byte for byte (OPEN,
  DECIDE-V0524-R1, CLOSE), the run log and errata, and the gate's prompt and answer. The Codex rounds
  are in [docs/plans/v0.5.24-lock-spec-review/](docs/plans/v0.5.24-lock-spec-review/README.md); the
  bundle is in `calibration/v0.5.24/`.

### Previous phase record: v0.5.23 Replicate C1 only: the printed numbers of the TYC 7188-1606-1 search

**Closed on 2026-12-10: 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)'**, by the maintainer's decision in
[#218, comment 7594058851](https://github.com/klucilla/refute/issues/218#issuecomment-7594058851)
(CLOSE-V0523, stored as
[close-v0523-body.md](docs/validation/v0.5.23/close-v0523-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-10T15:30:25Z
  ([#218, comment 7591158752](https://github.com/klucilla/refute/issues/218#issuecomment-7591158752),
  OPEN-V0523), citing the charter's commit `5f903916a5da393ab786e605b31182d48cef4d6e`. It took up C1
  alone from v0.5.22.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The phase used no v0.5-line battery, so
  no earlier phase's label is carried (CLOSE-V0523, item 6).
- **Charter:** [docs/plans/v0.5.23-charter.md](docs/plans/v0.5.23-charter.md), SHA-256
  `71358d0b7c250d13ba4a2cdcab72fdc47c1fbd8bc6a51f6e350bb9f0da34a33f`, 149 lines, approved as
  committed at that SHA (OPEN-V0523, item 1). Its status header still reads "Draft, not approved; the
  phase is not open"; this section records the approval, and the approved blob is not edited.
  OPEN-V0523's body is stored byte for byte in
  [docs/validation/v0.5.23/open-v0523-body.md](docs/validation/v0.5.23/open-v0523-body.md).
- **Item 0, branch (a)** (OPEN-V0523, item 0): a C1 paper verdict authorized in this phase only, on
  the files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2` already read in v0.5.22's block GA.
  Disclosure: "the author's files were read before the lock (v0.5.22, block GA); the checks and
  printed values are the author's". No verdict was reached.
- **Lock not reached** (charter, section 4; CLOSE-V0523, item 4).
  - **The lock-spec:** [v0.5.23-lock-spec.md](docs/plans/v0.5.23-lock-spec.md) went through three
    Codex rounds in thread `01a260af-49dd-7e20-b7cb-a3b105036464`, the whole budget, all
    `NOT APPROVABLE`: 7, 7 and 6 blocking findings, at `42ca6546`, `35d10b6f` and `0c3dadea`
    ([records](docs/plans/v0.5.23-lock-spec-review/README.md)). The run log, entry 1, records
    `lock_not_reached`.
  - **What did not happen:** no freeze review; no commit of the `replicate` pack in `src/` or
    `pyproject.toml`; no lock and no run; no scientific execution; no verdict for C1; no notice in
    issue #1, no e-mail, no reply period.
  - **Kept as records, for a new attempt:** the bundle at `0c3dadea07877ef77d7ac3b6c5b89ff46b237d26`
    (`calibration/v0.5.23/`), with the `replicate` pack still a patch (`replicate-pack.diff`); the
    lock-spec and its three rounds; the revalidation record.
- **Caps** (charter, section 4): 4 agent blocks; Codex at most 3 rounds for the lock-spec; at most 2
  runs, 1 CPU-h, 0.2 GB of downloads and 1 GB of peak disk.
  - **Used:** 3 of 4 blocks (HB, HC, HD) and 3 of 3 lock-spec rounds; 0 runs, 0 CPU-h, nothing
    downloaded; `.cache/v0523/` was never created for a run.
  - **Outside the budget:** the gate.
- **Time box:** seven calendar days, to 2026-12-17T15:30:25Z; the phase closed inside it.
- **Run log:** [docs/validation/v0.5.23/run-log.jsonl](docs/validation/v0.5.23/run-log.jsonl);
  errata: [docs/validation/v0.5.23/errata.md](docs/validation/v0.5.23/errata.md).
- **Report:** [docs/reports/v0.5.23-report.md](docs/reports/v0.5.23-report.md), approved as committed
  at `46346260e9d44f2200e324fce9562fcaa9d5083d` (CLOSE-V0523, item 1; SHA-256
  `c6f68d54592fcc7c2b241fdb3aaffe33d7bb244b9b1be51f98a1dadbb03d340e`). The gate checked its draft at
  `9338912c` (SHA-256 `48ff36ea3366cc723b6be18416580faa96ab4c988b1e9ac153c01c83ed1ffc94`); the change
  is in the errata log. It is not edited after this.
- **The gate:** one new read-only Codex conversation (thread
  `01a260e0-b445-7563-8130-8cc3b3b60ee3`) on a clean clone of `9338912c`.
  - **Verdict:** `REFUTED`
    ([docs/gates/v0.5.23-review.md](docs/gates/v0.5.23-review.md), with
    [its record](docs/gates/v0.5.23-review-record.md) and an English translation).
  - **Findings:** two critical (G-1, G-2), four important (G-3 to G-6) and two minor (G-7, G-8),
    with the lock-spec's R3-1 to R3-8. They are tracked, none applied, in
    [docs/backlog/v0.5.23-lock-spec-findings.md](docs/backlog/v0.5.23-lock-spec-findings.md), not in
    #59 (CLOSE-V0523, item 3).
- **Exit criteria** (the charter, section 5):
  - [ ] 1. The manifest revalidated: **UNVERIFIABLE** at the gate. The record gives 54 of 54 rows
    unchanged, none unresolved, none corrected; the method drops the sign of C1-33's exponent, so
    C1-33's `unchanged` does not attest the printed sign (G-1, R3-6; CLOSE-V0523, item 5).
  - [ ] 2. Locked before running: **not met** (lock not reached).
  - [ ] 3. Run under the lock: **not met** (not run; cause: criterion 2).
  - [ ] 4. A verdict for C1: **not met** (not run; cause: criterion 2).
  - [ ] 5. The result goes to the author first: **not met** (no result; nothing was sent).
- **Records:** `docs/validation/v0.5.23/` holds the decisions stored byte for byte (OPEN, CLOSE), the
  run log and errata, and the gate's prompt and answer. The Codex rounds are in
  [docs/plans/v0.5.23-lock-spec-review/](docs/plans/v0.5.23-lock-spec-review/README.md); the bundle
  is in `calibration/v0.5.23/`.

### Previous phase record: v0.5.22 Replicate: the TYC 7188-1606-1 search

**Closed on 2026-12-10: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)'**, by the maintainer's decision in
[#218, comment 7589265948](https://github.com/klucilla/refute/issues/218#issuecomment-7589265948)
(CLOSE-V0522, stored as
[close-v0522-body.md](docs/validation/v0.5.22/close-v0522-body.md)), under the advance rule's
amendment of 2026-11-21, case (c).
- **Opening:** 2026-12-09T17:41:30Z
  ([#218, comment 7560320264](https://github.com/klucilla/refute/issues/218#issuecomment-7560320264),
  OPEN-V0522), citing the charter's commit `2081d8fede94d0a3d4edbb6c250b9f454bbce903`.
- **Why this phase:** it is the `refute replicate` phase decided by
  [DIRECTION-2026-12-06](https://github.com/klucilla/refute/issues/218#issuecomment-7458339152),
  item 3, and [DECISIONS-2026-12-08](https://github.com/klucilla/refute/issues/218#issuecomment-7505499448),
  items 2 and 6.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The phase used no v0.5-line battery, so
  no earlier phase's label is carried (CLOSE-V0522, item 6).
- **Charter:** [docs/plans/v0.5.22-charter.md](docs/plans/v0.5.22-charter.md), SHA-256
  `ba9ff65c3b05703f4cc44d8ab097dbd1d5aa8942a5c835a192285f36b3d4ba35`, 150 lines, approved as
  committed at that SHA (OPEN-V0522, item 1).
  - **The approved sources file:**
    [v0.5.22-charter-sources.md at `2081d8fe`](https://github.com/klucilla/refute/blob/2081d8fede94d0a3d4edbb6c250b9f454bbce903/docs/plans/v0.5.22-charter-sources.md),
    SHA-256 `d515d3a0061fa2a75cfccc13f313035f8230379e03ed8e7506f272ccec82a5bb`.
  - **Later additions** (G1, CLOSE-V0522, item 3): the current file,
    [docs/plans/v0.5.22-charter-sources.md](docs/plans/v0.5.22-charter-sources.md), adds sources read
    after the approval. They are not part of the approved blob:
    - in `d7a6ebe5` (block GA): the census cadence, the container image and the upload action;
    - in `15ebbd92` (lock-spec round 3): its section 6, the GitHub repository rulesets.
  - **The status header:** the charter's header still reads "Draft, not approved; the phase is not
    open". This section records the approval, and the approved blob is not edited.
  - **OPEN-V0522's body** is stored byte for byte in
    [docs/validation/v0.5.22/open-v0522-body.md](docs/validation/v0.5.22/open-v0522-body.md).
- **Choices** (charter, section 9): (i) to (ix) and the OpenPGP key generated by the maintainer, each
  approved on its own (OPEN-V0522, item 2).
- **Amendment 1:** OPEN-V0522, item 3, required it before the lock
  ([text](docs/plans/v0.5.22-charter-amendment-1.md)). It was drafted in block GA and never approved,
  because the lock stop was not reached. It does not apply (CLOSE-V0522, item 2).
- **Lock not reached** (LOCKPREP-V0522, item 2,
  [#218, comment 7584362595](https://github.com/klucilla/refute/issues/218#issuecomment-7584362595)).
  - **The lock-spec:** [v0.5.22-lock-spec.md](docs/plans/v0.5.22-lock-spec.md) went through five
    Codex rounds, the whole lock budget, all `NOT APPROVABLE`. Round 5's two findings were fixed at
    `580e7ca43971989841fb45510be8aafff38542f8`.
  - **The freeze review** of that bundle, a new read-only Codex conversation, returned
    `NOT APPROVABLE` with 5 blocking findings and 1 non-blocking
    ([answer](docs/plans/v0.5.22-charter-review/gb-freeze-answer.md)).
  - **What did not happen:**
    - no lock was made;
    - `klucilla/refute-replications` was not created;
    - the author's code was never run by Refute;
    - there is no verdict for C1, C2 or C3.
  - **Kept as records** (CLOSE-V0522, item 4): amendment 1; the `replicate` pack, still a patch
    (`calibration/v0.5.22/replicate-pack.diff`, never applied to `src/`); the lock-spec and the bundle
    at `580e7ca4`.
- **Caps** (charter, section 4; OPEN-V0522, item 5): 5 agent blocks; Codex at most 5 rounds per lock;
  hosted: 2 attempts; local: 2 CPU-h, 0.5 GB of downloads, 2 GB of peak disk.
  - **Used:** 4 of 5 blocks (GA to GD) and 5 of 5 lock rounds.
  - **Outside the budget:** the freeze review and the gate.
  - **Hosted:** 0 attempts.
  - **Local downloads:** about 0.09 GB.
  - **Not measured:** CPU-h and peak disk
    ([report-correction-2026-12-10.md](docs/validation/v0.5.22/report-correction-2026-12-10.md), G2).
- **Time box:** seven calendar days, to 2026-12-16T17:41:30Z; the phase closed inside it.
- **Labels:** paper verdicts for C1 to C3 only (none was reached); C4, C5 and the census are
  `exploratory`.
- **Run log:** [docs/validation/v0.5.22/run-log.jsonl](docs/validation/v0.5.22/run-log.jsonl);
  errata: [docs/validation/v0.5.22/errata.md](docs/validation/v0.5.22/errata.md).
- **Report:** [docs/reports/v0.5.22-report.md](docs/reports/v0.5.22-report.md), approved as committed
  at `f603870efb8dac31be70049dca6087041978df65` (CLOSE-V0522, item 1; SHA-256
  `3b98cf3b3393731e46fd5bb83def77b11563baf0bd3b88bdb1637c34fec1352e`). It is not edited after this.
  G2 and G4 are corrected in
  [report-correction-2026-12-10.md](docs/validation/v0.5.22/report-correction-2026-12-10.md).
- **The census** (criterion 6), `exploratory`, `method_status: not_validated`, metadata only:
  - 1,007 Gaia DR4 `vari_planetary_transit` sources, all crossmatched to the TIC within 5″;
  - 715 matched, 292 ambiguous, 0 unmatched;
  - 362 of the 715 matched sources have a TIC with a SPOC 2-minute light curve
    ([census-summary.json](docs/validation/v0.5.22/census-summary.json)).

  It says nothing about the transit candidates themselves.
- **The gate:** one new read-only Codex conversation (thread
  `01a2603c-5f22-7702-8fe4-4a4ab5e1c1e4`) on a clean clone of `a7c7dc67`.
  - **Verdict:** `REFUTED`
    ([docs/gates/v0.5.22-review.md](docs/gates/v0.5.22-review.md), with
    [its record](docs/gates/v0.5.22-review-record.md) and an English translation).
  - **Findings:** four critical (F1 to F4), four important (F5, G1, G2, G3) and two minor (N1, G4).
    They are tracked in
    [docs/backlog/v0.5.22-freeze-review-findings.md](docs/backlog/v0.5.22-freeze-review-findings.md),
    not in #59 (CLOSE-V0522, item 3).
- **Exit criteria** (the charter, section 5):
  - [ ] 1. Locked before running: **not met** (the freeze review's blocking findings;
    LOCKPREP-V0522, item 2).
  - [ ] 2. Run under the lock: **not met** (not run; cause: criterion 1).
  - [ ] 3. A verdict for each of C1, C2 and C3: **not met** (not run; cause: criterion 1).
  - [x] 4. C4 and C5 reported as exploratory diagnostics: **met**. C4 is "not run" (cause:
    criterion 2). C5 is "not assessed: artifact missing" (`check1/` absent at the pin).
  - [ ] 5. The result goes to the author first: **not met** (no result; nothing was sent).
  - [x] 6. The census: **met** (run log, entries 4 and 5; 362 of 715).
- **Records:** `docs/validation/v0.5.22/` holds:
  - the decisions stored byte for byte (OPEN, LOCKPREP, CLOSE);
  - the run log and errata;
  - the census script and summary;
  - the gate's prompt and answer;
  - the report's correction of 2026-12-10.

  The Codex rounds are in [docs/plans/v0.5.22-charter-review/](docs/plans/v0.5.22-charter-review/README.md);
  the lock bundle is in `calibration/v0.5.22/`.

  Labels: `exploratory`, `method_status: not_validated` for the census, C4 and C5.

### Previous phase record: v0.5.21 The visual side of `refute demo`

**Closed on 2026-12-09: 'closed with declared limits (gate REFUTED: criterion 4 not met, no record of an outside run, END-V0521, item 1; criteria 1 to 3 met; G21-1 to G21-3 important and G21-4 minor, tracked in docs/backlog/v0.5.21-gate-findings.md)'**, by the maintainer's decision in
[#218, comment 7550285032](https://github.com/klucilla/refute/issues/218#issuecomment-7550285032)
(CLOSE-V0521, stored as
[close-v0521-body.md](docs/validation/v0.5.21/close-v0521-body.md)), under the advance rule's
amendment of 2026-11-21, case (c). It had opened on 2026-12-06T11:35:07Z
([#218, comment 7456706960](https://github.com/klucilla/refute/issues/218#issuecomment-7456706960),
OPEN-V0521), citing the charter's commit `47fed6635143244f0112348fc8562419e10d0510`.
- **The limits label:** the label above, literally. Every later result that uses this phase's work
  carries it. This relaxes no target and changes no verdict. The demo runs `fast_plan_dict()`, not a
  v0.5-line battery, so no earlier phase's label is carried (CLOSE-V0521, item 4).
- **Charter:** [docs/plans/v0.5.21-charter.md](docs/plans/v0.5.21-charter.md), SHA-256
  `ce9d0196bd67f7a617093940aa4e269415513684b99c82958d010714c51c15d6`, 147 lines, approved as
  committed at that SHA (OPEN-V0521, item 1). Its status header still reads "Draft, not approved;
  the phase is not open"; this section records the approval, and the approved blob is not edited.
  OPEN-V0521's body is stored byte for byte in
  [docs/validation/v0.5.21/open-v0521-body.md](docs/validation/v0.5.21/open-v0521-body.md).
- **Changes decided at approval** (they hold by OPEN-V0521 itself; the charter is not edited):
  - *Item 2, the six scenes,* replacing the list of section 2 (ii): (1) the star; (2) the light that
    dims (the dip the search found); (3) the guess written and locked before looking
    (pre-registration); (4) the tests attacking one by one; (5) the curtain of hidden data; (6) the
    outcome seal in Refute's verdict vocabulary, never "it is true". Each scene is triggered by a
    real event or value of the run; the animation shows and never decides. Where the demo's run has
    no such step (a lock, hidden data), the scene says plainly what this run does instead and never
    shows a step that did not happen. The check against `expected.json` and the limits card stay.
  - *Item 4, a scope addition:* both pages are also written in Brazilian Portuguese
    (`report.pt-BR.html`, `animation.pt-BR.html`), from the same `run.json`, with the labels of
    section 4 translated on every scene and section; the forbidden-word checks are extended to
    their Brazilian Portuguese equivalents, listed in the phase's first `src/` commit; exit criteria
    1 and 2 apply to these pages too. Section 12 is otherwise unchanged: no release of 0.5.21
    inside the phase.
- **Caps** (section 6; OPEN-V0521, item 3, unchanged by items 2 and 4): at most 7 agent blocks (raised from 5 by CAP-V0521; 8 by END-V0521, item 3) of
  preparation and 8 Codex rounds to the phase report (the charter's 6, raised to 8 by STOPPT-V0521,
  item 2,
  [#218, comment 7462122416](https://github.com/klucilla/refute/issues/218#issuecomment-7462122416);
  the gate and reviews a standing rule requires are outside); 2 CPU-h, 0 GB of downloads (any download is a stop), 2 GB peak disk. Reaching a cap
  is a stop, never a budget amendment.
- **Stops** (section 8): the first commit in `src/`, with Codex's review of the diff attached; any
  dependency change; any public text; the phase report; and the charter's own (a) the first
  rendered prototype of the pages, (b) the preparation cap, (c) the Codex cap.
- **Time box:** seven calendar days, to 2026-12-13T11:35:07Z.
- **Labels:** `exploratory`, `method_status: not_validated`; the demo runs `fast_plan_dict()`, not a
  v0.5-line battery, and the charter's header carries no earlier phase's limits label.
- **Run log:** [docs/validation/v0.5.21/run-log.jsonl](docs/validation/v0.5.21/run-log.jsonl);
  errata: [docs/validation/v0.5.21/errata.md](docs/validation/v0.5.21/errata.md).
- **Report:** [docs/reports/v0.5.21-report.md](docs/reports/v0.5.21-report.md), approved as
  committed at `92a64987157c5a1968e969d39d81e945f758cb8b` (CLOSE-V0521, item 1; SHA-256
  `a9170488292e70641e89aaba61c03a9df01b7eff6fe58cde79b0595367cce8b7`), with the three corrections
  of END-V0521, item 2
  ([#218, comment 7549908715](https://github.com/klucilla/refute/issues/218#issuecomment-7549908715);
  recorded in [report-correction-2026-12-09.md](docs/validation/v0.5.21/report-correction-2026-12-09.md)).
  It is not edited after this.
- **The result:** `refute demo` also writes a self-contained report page and a six-scene animation,
  in English and Brazilian Portuguese, from one `run.json`, on synthetic data; the README section is
  the one approved in PUBTEXT-V0521. Tested SHA `64cee073c881099ea458c89581a8ede56a80c5d7`
  ([CI run 47661127822](https://github.com/klucilla/refute/actions/runs/47661127822), the full
  matrix, all success).
- **The gate:** one new read-only Codex conversation (`gpt-6.2-sol`, thread
  `01a25aa3-dbfb-7e82-b737-e08fd1f3a58e`) on a clean clone of `92a64987`, after END-V0521 item 4's
  `git diff --stat` check passed: `REFUTED`
  ([docs/gates/v0.5.21-review.md](docs/gates/v0.5.21-review.md), with
  [its record](docs/gates/v0.5.21-review-record.md) and an English translation). One critical
  finding (criterion 4 itself, which stays not met; resuming it needs a new decision of the
  maintainer), three important (G21-1 to G21-3) and one minor (G21-4), tracked in
  [docs/backlog/v0.5.21-gate-findings.md](docs/backlog/v0.5.21-gate-findings.md), not in #59
  (CLOSE-V0521, item 3).
- **Exit criteria** (the charter, section 7):
  - [x] 1. The report is self-contained and faithful: **met** at `64cee073` (the gate, criterion 1),
    with the exception of limit L1, the reports' coverage units (STOPPT-V0521, item 4).
  - [x] 2. The animation has the six scenes from the run: **met** at `64cee073` (the gate,
    criterion 2).
  - [x] 3. The demo still meets v0.5.15's acceptance: **met** at `64cee073` (the gate, criterion 3;
    CI's ubuntu wall time 20.6 to 27.5 s).
  - [ ] 4. An outsider ran it: **not met**, for missing evidence (END-V0521, item 1: no outside person
    delivered the record with the required fields; an oral report is not proof; the gate,
    criterion 4).
- **Cost:**
  - Codex: 8 of 8 budget rounds; outside the budget, the final reviews of blocks DX, DY, DZ and ED,
    and the gate.
  - Preparation: 8 of 8 agent blocks (DX to EE; the cap raised from 5 to 7 by CAP-V0521 and to 8 by
    END-V0521, item 3).
  - Machine: two logged demo runs, 68.7 CPU-s, 0 GB downloaded, peak disk 2,964,130 bytes in run 2
    (run 1 not measured).
- **Records:**
  - `docs/validation/v0.5.21/`: the decisions stored byte for byte (OPEN, STOPA, STOPPT, PUBTEXT,
    DIRECTION-2026-12-06, DECISIONS-2026-12-08, CAP, END, CLOSE), the Codex rounds and final
    reviews (`codex-diff/`), the run log and errata, the report's correction of 2026-12-09;
  - the cache archive of 2026-12-06
    (`docs/maintenance/cache-archive-2026-12-06-dz/`, its
    [manifest](docs/maintenance/cache-archive-2026-12-06-dz/manifest-dz.json)).

  Labels: `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.19 #224's third and last round: one confirmatory measurement of F1 on fresh stars

**Closed on 2026-12-05: 'closed with declared limits (gate REFUTED: criterion 1 not run, END-V0519, procedural; criterion 2 met; #224 round 3 of 3 spent; #224 paused; charter §7 download cap breached in block DN)'**, by the maintainer's decision in
[#218, comment 7429470983](https://github.com/klucilla/refute/issues/218#issuecomment-7429470983)
(CLOSE-V0519, stored as
[close-v0519.json](docs/validation/v0.5.19/lock/sources/close-v0519.json)), under the advance
rule's amendment of 2026-11-21, case (c). It had opened on 2026-12-03T12:56:37Z
([#218, comment 7379077007](https://github.com/klucilla/refute/issues/218#issuecomment-7379077007),
OPEN-V0519), citing the charter's commit `ba44599e659c0cf0c4bfb3cb7fbd82b7d101f6b7`.
- **The limits label:** the label above, carried with v0.5.13's, v0.5.16's, v0.5.17's and v0.5.18's,
  literally (quoted below). Every later result that uses this phase's work carries it. This relaxes
  no target and changes no verdict. #224 stays open and unmet, and is paused; Part B stays blocked.
- **Round count and #224** (OPEN-V0519, item 2; END-V0519; CLOSE-V0519, item 4): the measurement's
  terminal non-success spends **#224's round 3 of 3**. After three correction rounds without
  success, the maintainer decides a **pause**. F1 stays off real data, and no further round runs. A
  new charter with a change of approach, approved by the maintainer, is needed to reopen #224. This
  is not an infeasibility record.
- **The cap breach** (CLOSE-V0519, item 3): reading the Drive archive counts as downloads under
  charter §7, as END-V0519 treated it. Block DN's two full content scans read at least
  9,529,010,934 bytes from the Drive, against the 6 GB cap, with no prior raise. This is recorded as
  a breach of the cap, not as a slip. No result depends on it.
- **Charter:** [docs/plans/v0.5.19-charter.md](docs/plans/v0.5.19-charter.md), SHA-256
  `360f835287d6283532827a2680e2cfe609db0e9b4907e64cc93eda60e42123f1`, approved as committed at
  `ba44599e659c0cf0c4bfb3cb7fbd82b7d101f6b7` (OPEN-V0519, item 1), with the charter blob unchanged
  since `e0d2c350`. Its status header still reads "DRAFT, not approved", and the
  approved blob is not edited.
- **Amendments** (ADOPT2-V0519,
  [#218, comment 7412189864](https://github.com/klucilla/refute/issues/218#issuecomment-7412189864)):
  - [pool rule amendment 1](docs/plans/v0.5.19-pool-rule-amendment-1.md), adopted for this phase. If
    it is reused, its final text goes through a blind review before a lock (the gate's A7, noted in
    #59).
  - [charter amendment 1](docs/plans/v0.5.19-charter-amendment-1.md), approved: the Codex budget is
    30 rounds.
  - The phase deadline was extended to 2027-02-21T00:00:00Z (LOCKPREP-V0519, item 6).
- **Report:** [docs/reports/v0.5.19-report.md](docs/reports/v0.5.19-report.md), approved as
  committed at `3175eb0502ff490ac6ef6a754b445b92a19bc0bd` (CLOSE-V0519, item 1; SHA-256
  `c7a5976757af63273c3670434b17f0ea051ccbe73a4de57266b568d80b3a174d`), not edited.
  [The correction of 2026-12-05](docs/reports/v0.5.19-report-correction-2026-12-05.md) records the
  gate's A2:
  - both scans of block DN (9,529,010,934 bytes read from the Drive);
  - the seven supplementary passes (no byte totals recorded);
  - the recorded CPU of both, 5,646.5 CPU-s in all;
  - the cap breach.
- **The result:** a frozen package and no measurement. The package is the port of correction 5
  (`src/refute/packs/tess/screen_d5.py`, the patch approved in SRC-V0519), its harness, and the
  Fable freeze review (Path 2). The lock's preparation did not converge (Codex lock rounds, budget
  6 to 25). PROBE-V0519 ran its plan only (names and sizes). The measurement was ended as 'not run'
  (END-V0519,
  [#218, comment 7425888757](https://github.com/klucilla/refute/issues/218#issuecomment-7425888757)).
- **The gate:** one fresh read-only Fable session (`claude-fable-5-2`) by the adviser on a clean
  checkout of `3175eb0502ff490ac6ef6a754b445b92a19bc0bd`: `REFUTED`
  ([docs/gates/v0.5.19-review.md](docs/gates/v0.5.19-review.md), with
  [its record](docs/gates/v0.5.19-review-record.md) and an English translation).
  - Its two important findings are tracked in #59
    ([comment 7429542385](https://github.com/klucilla/refute/issues/59#issuecomment-7429542385)).
  - A1 (CI red on `3175eb05`: this file's open-phase paragraph said 'closed') is fixed by this
    closing commit.
- **Exit criteria** (the charter, section 10):
  - [ ] 1. Confirmatory measurement, §5's success under the adopted Path: **not met** (not run,
    END-V0519, a procedural reason; the gate, criterion 1).
  - [x] 2. Frozen package: **met** (the gate, criterion 2). The evidence:
    - the port's tests (57) and the harness's tests (71) pass, by JUnit, reproduced by the gate;
    - the port's patch is the one approved in SRC-V0519, and `src/` changed only in that commit;
    - the freeze review answer is stored with the SHA-256 that ADOPT-V0519 cites, verdict
      `APPROVABLE`, Path 2;
    - Codex `codex-port` round 3 and `codex-freeze-package` round 2 were `APPROVABLE`.

    It was never bound to a lock.
- **Cost:**
  - Codex: 27 of 30 budget rounds, the 27th being this closing check.
  - Fable: the freeze review, the amendment blind review, CONSULT2-V0519 and the gate, about
    1,156,000 tokens in all.
  - CPU: 5,646.5 CPU-s recorded in block DN alone. The records are partial, and there is no caps
    ledger.
- **Records:**
  - `docs/validation/v0.5.19/`: the lock drafts and sources, the probe, the Codex rounds, the run
    and errata logs, `a2-accounting.json`;
  - `docs/plans/v0.5.19-freeze-review/`, `docs/plans/v0.5.19-amendment-review/`,
    `docs/plans/consult2-v0519/` (with an English translation of the answer);
  - the cache archive of 2026-12-04
    ([docs/maintenance/cache-archive-2026-12-04/](docs/maintenance/cache-archive-2026-12-04/README.md)).

  Labels: `exploratory`, `method_status: not_validated`.

**v0.5.19's carried labels,** literally (the charter's header): v0.5.13: 'closed with declared
limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null gate and
the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5 not
run)'; v0.5.16: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate design in
V was certified under the declared model; criterion 2 not run)'; v0.5.17: 'closed; gate WEAKENED
(A1 tracked in #59: the pool rule's seed instruction)'; v0.5.18: 'closed with declared limits (gate
REFUTED: criterion 1 not run by the maintainer's decision; criterion 2 met; correction round 2 of
3 on #224)'.

### Previous phase record: v0.5.18 F1 correction 5 (red-noise-aware): a single design round

**Closed on 2026-12-02: 'closed with declared limits (gate REFUTED: criterion 1 not run by the maintainer's decision; criterion 2 met; correction round 2 of 3 on #224)'**, by the maintainer's decision in
[#218, comment 7362198766](https://github.com/klucilla/refute/issues/218#issuecomment-7362198766)
(CLOSE-V0518), under the advance rule's amendment of 2026-11-21, case (c). It had opened on
2026-12-02T15:06:56Z ([#218, comment 7349746522](https://github.com/klucilla/refute/issues/218#issuecomment-7349746522),
OPEN-V0518).
- **The limits label:** the label above, carried with v0.5.13's, v0.5.16's and v0.5.17's, literally.
  Every later result that uses this phase's work carries it. This relaxes no target and changes no
  verdict. #224 stays open and unmet; Part B stays blocked.
- **Round count** (CLOSE-V0518, item 4): this phase counts as a correction round without success on
  #224, so the count is **2 of 3**. This replaces the readings in OPEN-V0518 item 2 and
  AMEND-V0518-1 item 3 ("not run" spends no round; the count stays 1 of 3), and was decided with
  the blind review's forecast and the NR-R5 recount known.
- **Decisions D1 and D2** (CLOSE-V0518, item 3), confirmed in the maintainer's words: the NR-R5
  recount from the stored per-star records, as read-only verification and not a rerun
  ([#218, comment 7359425936](https://github.com/klucilla/refute/issues/218#issuecomment-7359425936));
  §4's binding measurement does not run
  ([#218, comment 7360727198](https://github.com/klucilla/refute/issues/218#issuecomment-7360727198)).
  From now on, a decision that releases a stop is posted by the maintainer in #218 before the work.
- **Charter:** [docs/plans/v0.5.18-charter.md](docs/plans/v0.5.18-charter.md) (commit
  `2cb2b8999e03549a933309a2fb6875c0305b0f66`, SHA-256
  `463e9a56680fa190133e10f4ff31e521eee3d7098d8b33fcfa66574f5ef3af39`); amendment 1
  ([AMEND-V0518-1](https://github.com/klucilla/refute/issues/218#issuecomment-7354400310),
  [record](docs/validation/v0.5.18/approvals/AMEND-V0518-1.md)).
- **Report:** [docs/reports/v0.5.18-report.md](docs/reports/v0.5.18-report.md), approved as
  committed at `967764731eb2096123c380a72ffe694bd0d97f41` (CLOSE-V0518, item 1), not edited;
  [the correction of 2026-12-02](docs/reports/v0.5.18-report-correction-2026-12-02.md) records
  CLOSE-V0518 item 6 (NR-R5 beside Panel R's registered rule: correction 5 would meet it in neither
  class; the projection with phi = 1; the deleted paths; `sim18.py`'s missing V / Var(c), a
  prerequisite of any future §4 run). The 120 per-star records of NR-R5's `runs/0005` are committed
  under `docs/validation/v0.5.18/nrr5/runs-0005/`, each checked against its manifest.
- **The result:** the correction 5 specification
  ([docs/plans/v0.5.18-f1-correction-5.md](docs/plans/v0.5.18-f1-correction-5.md)), its oracle and
  tests; the binding projection (181.32 CPU-h, 199.45 with reserve) above the cap; NR-R5 by artifact
  recount (verification), exploratory and post hoc.
- **The gate:** one fresh read-only Fable session (`claude-fable-5-2`) by the adviser on a clean
  checkout of `967764731eb2096123c380a72ffe694bd0d97f41`: `REFUTED`
  ([docs/gates/v0.5.18-review.md](docs/gates/v0.5.18-review.md), with
  [its record](docs/gates/v0.5.18-review-record.md)); its four important findings are tracked in #59
  ([comment 7362241648](https://github.com/klucilla/refute/issues/59#issuecomment-7362241648)).
- **Exit criteria** (the charter, section 10):
  - [ ] 1. Synthetic, all §4 binding decisions hold: **not met** (not run, by the maintainer's
    decision D2; the gate, criterion 1).
  - [x] 2. Specification complete, tested and Codex-reviewed: **met** (the gate, criterion 2: the
    specification §§1 to 11, the oracle's SHA-256 equal in every run-log receipt, the CI of
    `96776473` with the 64 `test_v0518_*` tests passing on Windows, Codex rounds 1 to 3 and the final
    review, the blind review).
- **Records:** `docs/validation/v0.5.18/` (the D1 record, the run log, NR-R5 and its recount, the
  approvals, the Codex rounds, the errata log), `docs/plans/v0.5.18-blind-review/`. Labels:
  `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.17 #224's real-noise gates with margin: a single sizing round

**Closed on 2026-12-02: 'closed; gate WEAKENED (A1 tracked in #59: the pool rule's seed
instruction)'**, by the maintainer's decision in
[#218, comment 7345770289](https://github.com/klucilla/refute/issues/218#issuecomment-7345770289)
(CLOSE-V0517), under the advance rule, case (a). It had opened on 2026-12-02T00:13:23Z
([#218, comment 7330288692](https://github.com/klucilla/refute/issues/218#issuecomment-7330288692),
OPEN-V0517).
- **Carried labels:** v0.5.13's and v0.5.16's, literally. #224 stays open and unmet; Part B stays
  blocked.
- **No rule is adopted** (CLOSE-V0517, item 4): the gate specification's proposed correction of #224
  and the pool rule (revision 3, A1 fixed; Codex's check `CHECKED`,
  [docs/validation/v0.5.17/codex-cv/](docs/validation/v0.5.17/codex-cv/README.md)) go, as they then
  stand, to the confirmatory phase's rule freeze review before its lock; adoption happens only there.
- **Charter:** [docs/plans/v0.5.17-charter.md](docs/plans/v0.5.17-charter.md) (commit
  `f23f1bb71cae2a4d2d72977366825fffe0db4919`, SHA-256
  `9d3a5b23dafb906766d40ccb505054d27a99c9b51c4a0a57e752892842122c5e`); the 2nd of at most 3
  correction rounds on #224.
- **Report:** [docs/reports/v0.5.17-report.md](docs/reports/v0.5.17-report.md), approved as
  committed at `ba524b60dd1ac86b6ce1c993b48dd255a5bd40ea` (CLOSE-V0517, item 1), not edited;
  [the correction of 2026-12-02](docs/reports/v0.5.17-report-correction-2026-12-02.md) records the
  gate's minor findings B2 to B7 (CLOSE-V0517, item 4).
- **The result:** [docs/plans/v0.5.17-gates-spec.md](docs/plans/v0.5.17-gates-spec.md): G = 100 per
  class (m = 20, N = 2,000; c_N = 17, D = 2.00, c_R = 61, c_L = 199) the only design of the grid
  holding all 12 decisions, under the declared synthetic model; the pool rule
  [docs/plans/v0.5.17-pool-rule.md](docs/plans/v0.5.17-pool-rule.md).
- **The gate:** one fresh read-only Fable session (`claude-fable-5-2`) by the adviser on a clean
  checkout of `ba524b60dd1ac86b6ce1c993b48dd255a5bd40ea`: `WEAKENED`
  ([docs/gates/v0.5.17-review.md](docs/gates/v0.5.17-review.md), with
  [its record](docs/gates/v0.5.17-review-record.md)); its important finding A1 is tracked in #59
  ([comment 7345845413](https://github.com/klucilla/refute/issues/59#issuecomment-7345845413)).
- **Exit criteria** (the charter, section 9):
  - [x] 1. Gate sizing: **met** at G = 100, under the declared synthetic model (the gate, criterion 1:
    its recount of the 72 Clopper–Pearson bounds and 24 decisions from `verify.json`).
  - [x] 2. Pool rule: **met**, with one important finding, A1 (the gate, criterion 2), fixed in the
    pool rule's revision 3 and tracked in #59 until the confirmatory freeze review.
- **Next:** F1 correction 5 (red-noise-aware), under its own charter and authorization (CLOSE-V0517,
  item 5).
- **Records:** `docs/validation/v0.5.17/` (the D1 record, the run log, the results, the Codex
  rounds, the errata log, the Drive manifest and its re-check), `docs/plans/v0.5.17-freeze-review/`.
  Labels: `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.16 Sizing #224's real-noise gates by derivation

**Closed on 2026-12-01: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate
design in V was certified under the declared model; criterion 2 not run)'**, by the maintainer's
decision in [#218, comment 7325834853](https://github.com/klucilla/refute/issues/218#issuecomment-7325834853)
(CLOSE-V0516), under the advance rule's amendment of 2026-11-21, case (c). It had opened on
2026-12-01T19:55:33Z ([#218, comment 7323696109](https://github.com/klucilla/refute/issues/218#issuecomment-7323696109),
OPEN-V0516).
- **The limits label:** the label above, carried with v0.5.13's (this phase uses v0.5.13 work).
  Every later result that uses this phase's work carries it. This relaxes no target and changes no
  verdict.
- **No gate specification is adopted.** #224 stays open and unmet; Part B stays blocked.
- **Charter:** [docs/plans/v0.5.16-charter.md](docs/plans/v0.5.16-charter.md) (commit
  `c80110d54a1b068676ae2bcfb9de8043a692cc23`, SHA-256
  `527378a9e8f624ad77aaf62653e87f9895518c4945b455a2865374b4aa82df9a`).
- **Report:** [docs/reports/v0.5.16-report.md](docs/reports/v0.5.16-report.md), approved as
  committed at `243a7d727e15301ce6b20e0346f3b1a79bf0c929` (CLOSE-V0516, item 1), not edited;
  [the correction of 2026-12-01](docs/reports/v0.5.16-report-correction-2026-12-01.md) records the
  gate's findings (CLOSE-V0516, item 4).
- **The result:** [docs/plans/v0.5.16-gates-spec.md](docs/plans/v0.5.16-gates-spec.md): D1's exact
  selection (m\* = 42) was certified under independent rows, but no design of the verification
  grid V held every D2 decision under correlated rows; nothing proposed.
- **The gate:** one fresh read-only Fable session (`claude-fable-5-2`) by the adviser on a clean
  checkout of `243a7d727e15301ce6b20e0346f3b1a79bf0c929`: `REFUTED`
  ([docs/gates/v0.5.16-review.md](docs/gates/v0.5.16-review.md), with
  [its record](docs/gates/v0.5.16-review-record.md)); its three important findings are tracked in
  #59 ([comment 7325885797](https://github.com/klucilla/refute/issues/59#issuecomment-7325885797)).
- **Exit criteria** (the charter, section 9):
  - [ ] 1. Gate sizing: **not met** (unresolved): no design of V was certified under the declared
    model (the gate, criterion 1).
  - [ ] 2. Ready confirmation text: **not met** (not run), as the charter's section 9 says when
    criterion 1 fails (the gate, criterion 2).
- **Process diet 4** (auto-close): a draft and its blind review stored as a record only, not
  adopted ([docs/plans/process-diet-4-draft/](docs/plans/process-diet-4-draft/RECORD.md)).
- **Records:** `docs/validation/v0.5.16/` (the D1 record, the run log, the results, the Codex
  rounds, the errata log). Labels: `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.15 `refute demo` and the v0.5.6 showcase

**Closed on 2026-12-01: 'closed with declared limits (gate REFUTED: criterion 1 not met: `refute
demo` can write Python bytecode outside --out; criterion 2 met)'**, by the maintainer's decision in
[#218, comment 7322224992](https://github.com/klucilla/refute/issues/218#issuecomment-7322224992)
(CLOSE-V0515), under the advance rule's amendment of 2026-11-21, case (c). No rescue round is run.
It had opened on 2026-12-01T14:39:45Z
([#218, comment 7314622372](https://github.com/klucilla/refute/issues/218#issuecomment-7314622372),
OPEN-V0515).
- **The limits label:** the label above. Every later result that uses this phase's work carries it.
  This relaxes no target and changes no verdict.
- **Charter:** [docs/plans/v0.5.15-charter.md](docs/plans/v0.5.15-charter.md) (commit
  `8b634031bc65e6804272907360cfa552e049fa3a`, SHA-256
  `18841705d36017714c01a9aa443dcc401fb59705168bb6374ff763b7103439d4`), with
  [amendment 1](docs/plans/v0.5.15-charter-amendment-1.md) (AMEND-V0515-1, #218 comment 7314791557)
  and [amendment 2](docs/plans/v0.5.15-charter-amendment-2.md) (AMEND-V0515-2, #218 comment
  7317080184).
- **Report:** [docs/reports/v0.5.15-report.md](docs/reports/v0.5.15-report.md), approved in
  END-V0515 ([#218, comment 7320700446](https://github.com/klucilla/refute/issues/218#issuecomment-7320700446),
  item 2), not edited; [the correction of 2026-12-01](docs/reports/v0.5.15-report-correction-2026-12-01.md)
  records the demo's CI time at the approved SHA (18.7 s; CLOSE-V0515, item 3).
- **Public text:** the README section and [docs/showcase/v0.5.6.md](docs/showcase/v0.5.6.md),
  approved in END-V0515, item 1, and applied in `2f338a5d`
  ([the check](docs/validation/v0.5.15/public-text-check.json)); they stay as approved.
- **The gate:** one fresh read-only Codex thread (`01a232da-8fc8-7111-ad10-af66e364315d`) on a clean
  checkout of `5406a6461d378713d75112e8ad79ab52328e2037`: `REFUTED`
  ([docs/gates/v0.5.15-review.md](docs/gates/v0.5.15-review.md), with
  [its record](docs/gates/v0.5.15-review-record.md)). Its two important findings are tracked in #59
  ([comment 7321191416](https://github.com/klucilla/refute/issues/59#issuecomment-7321191416)): the
  bytecode finding, for a later phase, with the gate's suggested fix; CI's network-dependent setup.
- **Exit criteria** (the charter, section 7):
  - [ ] 1. The demo on `main` meets section 6: **not met** (the gate, criterion 1). The five
    checks of section 6 have evidence (the report; 18.7 s at the approved SHA), but the CLI turns
    bytecode off only after its initial imports, so `refute demo` can write Python bytecode outside
    `--out`, against the charter's section 2; the report had recorded it as limit L3.
  - [x] 2. The page and the README present the published result and its limits accurately (the
    gate, criterion 2, MET: 17/150 against 1/150, the one-sided Fisher p, the `INCONCLUSIVE` and
    `ERROR` counts recomputed from the published records; the ten source hashes and the three
    approved hashes checked; the two README blocks applied literally in `2f338a5d`); approved in
    END-V0515, item 1.
- **Outside the charter:** the deletion guard of the two tools in use (OPEN-V0515, item 3; commit
  `4be20b3f`; [#59 comment 7317198962](https://github.com/klucilla/refute/issues/59#issuecomment-7317198962)).
- **Records:** `docs/validation/v0.5.15/` (the run log, the Codex rounds, the tools, the CI log excerpts).
  Labels: `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.14 The F1 real-noise finding: research note and data record

**Closed on 2026-11-30: 'closed; gate WEAKENED (two important findings tracked in #59: the
deletion guard of bz2_delete.py; CI's network-dependent setup)'**, by the maintainer's decision in
[#218, comment 7292872697](https://github.com/klucilla/refute/issues/218#issuecomment-7292872697),
under the advance rule, case (a). It had opened on 2026-11-30T20:52:48Z
([#218, comment 7291597965](https://github.com/klucilla/refute/issues/218#issuecomment-7291597965)).
- **Charter:** [docs/plans/v0.5.14-f1-note-charter.md](docs/plans/v0.5.14-f1-note-charter.md)
  (commit `189d016ceb68613c89f072b5c95ab4e52fc4d006`, SHA-256
  `cb2525e4b75f79bef199334cc044389263d93f5a00fb7f95f310f7fbcfa1cb29`), with choice Z.
- **Report:** [docs/reports/v0.5.14-report.md](docs/reports/v0.5.14-report.md), approved at stop 2
  ([#218, comment 7292491174](https://github.com/klucilla/refute/issues/218#issuecomment-7292491174)).
- **The note:** [docs/validation/v0.5.14/note/f1-real-noise-note.md](docs/validation/v0.5.14/note/f1-real-noise-note.md);
  not submitted anywhere until a reader from the field has read it.
- **The data record:** Zenodo, DOI 10.5281/zenodo.24697706, created and published by the
  maintainer ([the dated record](docs/validation/v0.5.14/zenodo/published-record-2026-11-30.md)).
- **The gate:** one fresh read-only Codex thread on a clean checkout of
  `37049773e48eaa4d585323760b6deac01b32b1aa`: `WEAKENED`
  ([docs/gates/v0.5.14-review.md](docs/gates/v0.5.14-review.md)); its two important findings are
  tracked in #59.
- **Exit criteria** (the charter, section 9):
  - [x] The checked note and Zenodo draft exist, with the note's and every deposit file's SHA-256
    recorded and each cited record's hash verified from git (the report; the gate, criterion 1).
  - [x] The maintainer approves both products (stop 2, comment 7292491174).
- **Records:** `docs/validation/v0.5.14/` (the run log, the errata log, the note, the Zenodo
  package). Labels: `exploratory`, `method_status: not_validated`.

### Previous phase record: v0.5.13 Battery version 5: calibration on development data, Part A

**v0.5.13 Battery version 5: calibration on development data, Part A (preconditions): closed on
2026-11-30 with declared limits (gate REFUTED: criteria 3 to 6 not met; #224 not met: F1 fails the
real-curve null gate and the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded
late; steps 4 and 5 not run)**, by the maintainer's decision recorded in #218, comment 7281328672,
under the advance rule's amendment of 2026-11-21, option (c). It had opened on
2026-11-27T00:13:24Z.
- **The limits label:** 'closed with declared limits (gate REFUTED: criteria 3 to 6 not met; #224
  not met: F1 fails the real-curve null gate and the zero not_assessed requirement; criterion 6:
  X8 and X2-r21 recorded late; steps 4 and 5 not run)'. Every later result that uses this phase's
  work carries it. This relaxes no target and changes no verdict.
- **The report:** [docs/reports/v0.5.13-report.md](docs/reports/v0.5.13-report.md), approved by the
  maintainer (#218, comment 7281328672, item 1). Its failed targets are listed there.
- **The gate reviews,** both `REFUTED`, and both stay so:
  - [docs/gates/v0.5.13-review.md](docs/gates/v0.5.13-review.md), Claude Fable's, the binding
    verdict, with [its record](docs/gates/v0.5.13-review-record.md);
  - [docs/gates/v0.5.13-review-codex.md](docs/gates/v0.5.13-review-codex.md), Codex's second
    opinion, with [its record](docs/gates/v0.5.13-review-codex-record.md).
- **What the close does not open** (the same decision, item 3):
  - Part B stays blocked (above);
  - correction 4 and amendment 10, revision 2, stay not adopted;
  - #224 stays open;
  - the progress report due on 2026-12-11 is superseded by the close.
- **Part A's exit criteria** (the charter's section 3), as the report records them:
  - [x] 1. #226 passed: met, with its label (amendment 2, revision 8; item V1, below).
  - [x] 2. #227 passed: met, with its label (item AL1, below).
  - [ ] 3. #224 passed: not met. The real-curve panel failed (`panel_passes: false`), correction 4
    was not adopted, and stage A found no ν₀ that meets every gate.
  - [ ] 4. The reason map, emitted by the code and tested: not met (not run).
  - [ ] 5. Identity and CI at the seal: not met (not run).
  - [ ] 6. Accounting: not met. X8 and X2-r21 were recorded late, and the seal's reconciliation
    did not run.

The phase's record while it was open follows, unchanged except where the close marks it.
- **The opening.** It opened with the record of the maintainer's approval (#218, comment
  7206278853) of the charter at `04402e7a`:
  [docs/plans/v0.5.13-charter.md](docs/plans/v0.5.13-charter.md), SHA-256
  `2832dc4870b0fb094e724a3ff6d6fb6c5710f2da5827791b8fa102c06230c813`.
  The decision is comment 7204660147, item 5.
- **The time box** runs to **2026-12-18T00:13:24Z**, extended from 2026-12-04T00:13:24Z by
  amendment 3, approved as it stands (#218, comment 7223634913, item L2), at `5d99b7b0` (SHA-256
  `e6981c1645c2531729b166b6f334d1750ace0f3999c619a3640200a56428aac4`):
  [docs/plans/v0.5.13-charter-amendment-3-extension.md](docs/plans/v0.5.13-charter-amendment-3-extension.md).
  It is the charter's one extension. A short progress report against J2's estimate was due in #218
  on 2026-12-11. *(Superseded by the close: #218, comment 7281328672, item 3.)*
- **The checkpoints** are re-dated by amendment 4, approved as it stands (#218, comment
  7224251159, item M1), at `ac58d685` (SHA-256
  `28fc69d532f4e51455d720b7a8f1ff802adb0df9454e7a2f2b51dc16c5d75078`):
  [docs/plans/v0.5.13-charter-amendment-4-checkpoints.md](docs/plans/v0.5.13-charter-amendment-4-checkpoints.md).
  - Step 0 by day 2 (met), step 1 by 2026-12-03, step 2 by 2026-12-05, step 3 by 2026-12-11, and
    step 4 and the seal by 2026-12-17.
  - A dated checkpoint is met by the end of its day, 23:59:59 UTC. A missed checkpoint is reported
    in #218 the same day.
- **The scope.** This phase is the charter's Part A: the preconditions #226, #227 and #224, the
  reason map, and the meter of #228. Part B (v0.5.14) needs its own charter.
- **Amendment 1 is approved** (#218, comment 7207651312, item D2), at `69de5f9f` (SHA-256
  `cd2a6892…cdbaefc`): [docs/plans/v0.5.13-charter-amendment-1.md](docs/plans/v0.5.13-charter-amendment-1.md).
  The full 307-case KELT-FP cohort stays the confirmatory FP population, and the 135 non-SB1 and
  the 172 SB1 are descriptive groups. The scope question (only the types photometry can refute, or all
  307) is #230, to be decided with a blind review before v0.5.14.
- **Amendment 2, revision 8, is adopted** (#218, comment 7226818333, item R1), at
  `ba9a8ab00cd2d5efab3786f2f20a62d67309d5e3` (SHA-256
  `08ea91d8fd406c629bb67eaa288d8380fa6b0f1deb8c3f638bb3a076a5143d66`):
  [docs/plans/v0.5.13-charter-amendment-2-rev8.md](docs/plans/v0.5.13-charter-amendment-2-rev8.md).
  - It replaces Step 1's rule and exit criterion 1 with decision identity, with no thread pin. The
    margin check does not apply to versions 1 to 4; that is a declared limit of #226 (decision
    P1).
  - It replaces revision 6 (adopted in item L1, at `c6236e91a6bbb108b06e731c2d272ce6b9bd2a57`,
    SHA-256 `86a3853e3d052e5f65c2b3049e58f913abb105997109d362f07056801e235b7c`). Revision 7 was
    proposed and never adopted. Revisions 1 to 7 stay as the record.
  - The third blind review of revision 7 and the diff from it are in
    [docs/plans/v0.5.13-amendment-2-blind-review-3-result/](docs/plans/v0.5.13-amendment-2-blind-review-3-result/README.md)
    and [docs/plans/v0.5.13-amendment-2-rev8/](docs/plans/v0.5.13-amendment-2-rev8/README.md).
  - The dated correction of the sidecar takes effect with this adoption:
    [docs/validation/v0.5.13/correction-2026-11-27-numerical-environment.md](docs/validation/v0.5.13/correction-2026-11-27-numerical-environment.md).
  - **Part B may rely on #226 met under revision 8 only with its label, always visible where it
    is cited** (item R1): '#226 met under amendment 2 (decision identity, post hoc, on exposed
    records); the charter's byte-identity rule was not met at 1 and 4 threads (NR-A1: STOP);
    margin from decision thresholds not assessed for versions 1 to 4'.
- **Amendment 2, revision 6** was adopted in item L1 and is replaced by revision 8.
  - It had replaced revision 4 (adopted in item I1, at `288d5785`, SHA-256
    `7d96726de18157ccd4d20f494a9efcef076107efda9337179b1f5f67870d8d4e`), which stays as the record
    with revision 5.
  - The second blind review and the diff from revision 5 are in
    [docs/plans/v0.5.13-amendment-2-blind-review-2-result/](docs/plans/v0.5.13-amendment-2-blind-review-2-result/README.md)
    and [docs/plans/v0.5.13-amendment-2-rev6/](docs/plans/v0.5.13-amendment-2-rev6/README.md). The
    first blind review and the diff from revision 3 are in
    [docs/plans/v0.5.13-amendment-2-blind-review-result/](docs/plans/v0.5.13-amendment-2-blind-review-result/README.md)
    and [docs/plans/v0.5.13-amendment-2-rev4/](docs/plans/v0.5.13-amendment-2-rev4/README.md).
  - Its label (item I1) is replaced by revision 8's label above.
- **Step 1 is met (#226), before its checkpoint of 2026-12-03** (#218, comment 7228712102, item
  V1). The maintainer declared #226 met under amendment 2, revision 8, with its label: '#226 met
  under amendment 2 (decision identity, post hoc, on exposed records); the charter's
  byte-identity rule was not met at 1 and 4 threads (NR-A1: STOP); margin from decision
  thresholds not assessed for versions 1 to 4'.
  - No pin and no `src/` change were made (item D1). The comparator was approved by hash in item
    U2, frozen at `493ce707c8ea967a232a39421d8d479fdd5371ac`.
  - The records: `docs/validation/v0.5.13/step1/decision-identity-nr-a1-default.json`,
    `-nr-a1-t1.json` and `-nr-a1-t4.json` (exploratory, post hoc), and
    `decision-identity-nr-a2-t2.json` (NR-A2, 2 threads). All four PASS, 20 files each.
  - Part A goes on to step 2 (#227).
- **Step 2 is met (#227), before its checkpoint of 2026-12-05** (#218, comment 7245439182, item
  AL1). The maintainer declared #227 met by Part A's exit criterion 2, with its label:

  '#227 met by exit criterion 2 (exploratory, method_status: not_validated): the 183 frozen
  assertions passed in the final JUnit (183 tests, 0 failures, 0 errors, 0 skipped, no expected
  failure), with the order proved by the push of the evidence commit `8c22555e`. Its limits:
  - V5 and the v0.5.12 gate review exposed oracle values before field selection,
    classification and tolerance design. Expected values came from recipes, and the tolerance
    rule was frozen before generation.
  - C04's secondary phase is not asserted at one grid step (AF1), so #227's coverage of the
    secondary phase is C03 only.
  - The two AI1 launch fixes were not reviewed again by Codex (its rounds were exhausted); the
    adviser checked their diff.
  - The MES reference set uses reading A (AD1): line 182's baseline definition applies to line
    203 and excludes the primary window.
  - Five legacy fit tolerances have no demonstrated five-sigma tail and fall outside the
    `4.01e-05` family error bound.
  - The editable install reported metadata version `0.5.0` against `0.5.12` in `uv.lock`. The
    environment check resolved `refute` to the bound checkout.
  - The launch lock covers accidental errors. Deliberate operator tampering is outside its scope
    (AH1).'

  - **Part B may rely on #227 being met only with the full limits label visible wherever #227
    is cited.**
  - **The manifest:**
    - `docs/validation/v0.5.13/manifests/m227-manifest.json` (SHA-256
      `516dc54daffb01b7c63bc5328c32b80f4469827e07daa95140d5252b13bbdf0f`);
    - its README (SHA-256 `68d485eaa1e8c5025d476cfcc451351bf3a3c31b6e7a54de4362a68e8f1eabd5`);
    - the binding `m227-binding.json` (SHA-256
      `83777666e3fdf741fee67f61a17cc45ba7ee424ec2c7d2b65b49b09b66564251`).

    Its content:
    - 47 cases in the manifest; the final JUnit covers 183 frozen assertions, one test ID each,
      across C01 to C08;
    - fields by class: exact 370, model interval 75, realization-dependent 211;
    - 473 fields not asserted, each with its reason;
    - no strict expected failure.
  - **The order proof:**
    - the evidence commit `8c22555e`, pushed alone with the trailer `CI: order-proof`;
    - its record-only CI run 46180366747;
    - the receipt `docs/validation/v0.5.13/order-proofs/83777666….v2.json`, all checks
      passed.
  - **The probe:**
    - it ran once, after the approval in #218 (comment 7245089100), in run
      `m227-probe__4a848f0124b9`;
    - its record is `docs/validation/v0.5.13/step2/probe-junit.xml` and `probe-result.json`
      (commit `3c0f8b06`);
    - assertion outcomes came from the final JUnit, and the binding also required pytest to
      exit 0;
    - the post-run approval check passed and the result was unmarked (AI2).
  - **External checks:**
    - AG1 records the adviser's check of the manifest's record/key pairs in src/. AG1 said 46
      pairs; the adviser later corrected the count to 47 (18 F1, 3 F1_trap, 10 F2, 4 F3, 4 F4,
      8 U1), a counting error of the adviser's. All 47 exist in src/, each in the record where
      it is asserted; 'state' is a top-level field of every record.
    - AK1 records the adviser's check of the JUnit: 183 tests, 0 failures, 0 errors and
      0 skipped, with the manifest's 183 IDs; the copy in `step2/` identical to the run's; no
      Windows user name in the files.
  - **No `src/` change was made.**
  - **The records:**
    - the approved plan `docs/validation/v0.5.13/step2/plan-proposed-r2.md`;
    - the finding `docs/validation/v0.5.13/step2/finding-spec-line-203.md`;
    - the launch's threat model `docs/validation/v0.5.13/manifests/m227-launch-threat-model.md`
      (AH1, with AI1's declared limit);
    - the adopted text `docs/validation/v0.5.13/step2/declaration-adopted.md`;
    - the Codex rounds in `docs/validation/v0.5.13/step2/codex/`.
  - Part A goes on to step 3 (#224).
- **Amendment 6, revision 3, is adopted** (#218, block AT, item AT1), at
  `0d2183975c861d38cb06976e31e9171e2b89a277` (SHA-256
  `b4d9ddc65e804d38d8d5b00d92438c5cc3043191c04337ad8dc00c91fcaa577e`):
  [docs/plans/v0.5.13-charter-amendment-6-rev3.md](docs/plans/v0.5.13-charter-amendment-6-rev3.md).
  - DEV-T's screening cap is 120 stars, in the frozen order, with the position rule and every
    recorded TOI masked.
  - Its blind review is in
    [docs/plans/v0.5.13-amendment-6-blind-review-result/](docs/plans/v0.5.13-amendment-6-blind-review-result/README.md).
  - The screening reads no curve until the F1 correction is adopted (AT1, AT2).
- **Amendment 7 is adopted** (#218, block AU, item AU5), at
  `9eefcdff1df369ab2ea8ab056010aa8ea95b3f4e` (SHA-256
  `f488840afea4bb5063139fcdfd2e44e28979920e59bd93942db6a9cf562b3e72`):
  [docs/plans/v0.5.13-charter-amendment-7-cpu-cap.md](docs/plans/v0.5.13-charter-amendment-7-cpu-cap.md).
  - Part A's CPU ceiling is 12 CPU-h (43,200 CPU-s); nothing else changes.
  - The meter applies it through `docs/validation/v0.5.13/tools/launch_v7.py`, from its commit on.
- **Amendment 9 is adopted** (#218, block BH, item BH0, comment 7261313180), at
  `bc7fe81535bfc2302d234fd713fd079d04a1af1a` (SHA-256
  `efe362390f45b2d0c051f3543943ae700ed055c5799be29bde798dea2dc74e32`):
  [docs/plans/v0.5.13-charter-amendment-9-cpu-download.md](docs/plans/v0.5.13-charter-amendment-9-cpu-download.md),
  with its adoption record
  [docs/plans/v0.5.13-amendment-9/adoption.md](docs/plans/v0.5.13-amendment-9/adoption.md).
  - Part A's CPU ceiling is 14 CPU-h (50,400 CPU-s) and its download ceiling 9 GB.
  - A projection fits only if `consumed + 1.1 × (remaining projection + reserves) ≤ ceiling`.
  - Nothing else changes. The meter applies it through
    `docs/validation/v0.5.13/tools/launch_v9.py` from the adoption on.
- **Step 3 (#224), not met at the close** (criterion 3 above; its full history is in
  [the report](docs/reports/v0.5.13-report.md)). Part S ran once (#218, comment 7247334194) and the frozen rule
  gave `part_s_passes: false` (`docs/validation/v0.5.13/step3/s3-result-s.json`), so #224 is
  not met in that measurement, whatever the real panel gives. The F1 correction path follows the
  charter (AS5).
  - Specification correction 3 (`docs/plans/v0.5.13-spec-correction-3.md`) is not adopted (AU2).
    Its blind review returned `NOT_APPROVABLE`
    ([docs/plans/v0.5.13-spec-correction-3-blind-review-result/](docs/plans/v0.5.13-spec-correction-3-blind-review-result/README.md)),
    and it returns for a revision 2 before any S2 manifest exists.
- **Records:** `docs/validation/v0.5.13/`.
- **Labels:** `exploratory`, `method_status: not_validated`.

## Proposals

Documents only: none is adopted, and none opens a phase.

- **v0.5.13** is no longer a proposal: its charter was approved, and its Part A closed on
  2026-11-30 with declared limits (above). The earlier proposal stays as a record:
  [docs/plans/v0.5.13-proposal.md](docs/plans/v0.5.13-proposal.md).
- **Two lanes, engineering and confirmatory:**
  [docs/plans/two-lanes-proposal.md](docs/plans/two-lanes-proposal.md) (item A5a). It would
  change rules, so it needs a blind review before it could hold.
- **`refute demo`, then `refute check`:**
  [docs/plans/refute-demo-proposal.md](docs/plans/refute-demo-proposal.md) (item A5b).

## Closed phases

Their records and sections are in [docs/history/roadmap-archive.md](docs/history/roadmap-archive.md), moved there literally on 2026-11-26 (#218,
comment 7203695669, item A1). One row per closed phase, in the order they closed; the label
is the one its record gives.

| Phase | Closed | Result | Record | Report |
|---|---|---|---|---|
| v0.1 Calibration | 2026-10-07 | gate `WEAKENED`; self-claim FAIL | [archive](docs/history/roadmap-archive.md#v01-calibration) | [post-mortem](calibration/POSTMORTEM.md) |
| v0.2 Gauntlet | 2026-10-11 | gate `WEAKENED`; self-claim FAIL | [archive](docs/history/roadmap-archive.md#v02-gauntlet) | [post-mortem](calibration/v0.2/POSTMORTEM.md) |
| v0.3 Replicate papers (ML pack) | 2026-10-20 | gate `WEAKENED` | [archive](docs/history/roadmap-archive.md#v03-replicate-papers-ml-pack) | [gate record](calibration/v0.3/main/gate/README.md) |
| v0.2.1 Gauntlet fixes | 2026-10-27 | ended as not approved | [archive](docs/history/roadmap-archive.md#v021-gauntlet-fixes) | [closing record](docs/validation/v0.2.1/closing-2026-10-27.md) |
| v0.4 Discover (pilot with a funnel) | gate 2026-11-01; release 2026-11-03 | gate `SURVIVED`; published (P7); release v0.4.0 | [archive](docs/history/roadmap-archive.md#v04-discover) | [results](calibration/v0.4/results/README.md) |
| v0.5 Stronger tests | 2026-11-05 | `WEAKENED` | [archive](docs/history/roadmap-archive.md#v05-stronger-tests) | [closing record](calibration/v0.5/results/closing-record.md) |
| v0.5.1 Battery corrections | 2026-11-08 | not approved | [archive](docs/history/roadmap-archive.md#v051-battery-corrections) | [closing record](docs/validation/v0.5.1/closing-record.md) |
| v0.5.2 Battery corrections, round 2 | 2026-11-10 | not approved | [archive](docs/history/roadmap-archive.md#v052-battery-corrections-round-2) | [closing record](docs/validation/v0.5.2/closing-record.md) |
| v0.5.3 Battery corrections, round 3 | 2026-11-12 | not approved | [archive](docs/history/roadmap-archive.md#v053-battery-corrections-round-3) | [closing record](docs/validation/v0.5.3/closing-record.md) |
| v0.5.4 Information checks | 2026-11-13 | closed, neither passed nor failed a target; the v0.5 line paused | [archive](docs/history/roadmap-archive.md#v054-information-checks-change-of-approach-after-round-3) | [pause record](docs/validation/v0.5.4/pause-record.md) |
| v0.5.5 Core resolution | 2026-11-21 | paused, not approved; the v0.5 line closed with declared limits: 'WEAKENED; does not meet D1, D2, D4, T2a' | [archive](docs/history/roadmap-archive.md#v055-core-resolution-change-of-approach-after-the-pause) | [pause record](docs/plans/v0.5.5-v05-line-pause-record.md) |
| v0.5.6 Apply with declared limits | 2026-11-23 | gate `SURVIVED` | [archive](docs/history/roadmap-archive.md#v056-apply-with-declared-limits) | [report](docs/reports/v0.5.6-report.md) |
| v0.5.7 The TOI's own signal | 2026-11-23 | closed at the pilot gate, with declared limits | [archive](docs/history/roadmap-archive.md#v057-the-tois-own-signal) | [report](docs/reports/v0.5.7-report.md) |
| v0.5.8 Output stability | 2026-11-23 | gate `WEAKENED` | [archive](docs/history/roadmap-archive.md#v058-output-stability) | [report](docs/reports/v0.5.8-report.md) |
| v0.5.9 Ephemeris entry: exploratory prototype | 2026-11-24 | gate `WEAKENED` | [archive](docs/history/roadmap-archive.md#v059-ephemeris-entry-exploratory-prototype) | [report](docs/reports/v0.5.9-report.md) |
| v0.5.10 Census and feasibility | 2026-11-24 | declared limits (gate `REFUTED`) | [archive](docs/history/roadmap-archive.md#v0510-census-and-feasibility) | [report](docs/reports/v0.5.10-report.md) |
| v0.5.11 Battery version 5: specification and software | 2026-11-25 | declared limits (gate `REFUTED`: criterion 6 not demonstrated) | [archive](docs/history/roadmap-archive.md#v0511-battery-version-5-specification-and-software) | [report](docs/reports/v0.5.11-report.md) |
| v0.5.12 Battery version 5: corrections before calibration | 2026-11-26 | declared limits (gate `REFUTED`: criteria 2 and 6 not met) | [archive](docs/history/roadmap-archive.md#v0512-battery-version-5-corrections-before-calibration) | [report](docs/reports/v0.5.12-report.md) |
| v0.5.13 Battery version 5: calibration on development data, Part A | 2026-11-30 | closed with declared limits (gate `REFUTED`: criteria 3 to 6 not met; #224 not met: F1 fails the real-curve null gate and the zero not_assessed requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5 not run) | [record](#previous-phase-record-v0513-battery-version-5-calibration-on-development-data-part-a) (in this file until it moves to the archive) | [report](docs/reports/v0.5.13-report.md) |
| v0.5.14 The F1 real-noise finding: research note and data record | 2026-11-30 | closed; gate `WEAKENED` (two important findings tracked in #59: the deletion guard of bz2_delete.py; CI's network-dependent setup) | [record](#previous-phase-record-v0514-the-f1-real-noise-finding-research-note-and-data-record) (in this file until it moves to the archive) | [report](docs/reports/v0.5.14-report.md) |
| v0.5.15 `refute demo` and the v0.5.6 showcase | 2026-12-01 | closed with declared limits (gate `REFUTED`: criterion 1 not met: `refute demo` can write Python bytecode outside --out; criterion 2 met) | [record](#previous-phase-record-v0515-refute-demo-and-the-v056-showcase) (in this file until it moves to the archive) | [report](docs/reports/v0.5.15-report.md) |
| v0.5.16 Sizing #224's real-noise gates by derivation | 2026-12-01 | closed with declared limits (gate `REFUTED`: criterion 1 not met: no gate design in V was certified under the declared model; criterion 2 not run) | [record](#previous-phase-record-v0516-sizing-224s-real-noise-gates-by-derivation) (in this file until it moves to the archive) | [report](docs/reports/v0.5.16-report.md) |
| v0.5.17 #224's real-noise gates with margin: a single sizing round | 2026-12-02 | closed; gate WEAKENED (A1 tracked in #59: the pool rule's seed instruction) | [record](#previous-phase-record-v0517-224s-real-noise-gates-with-margin-a-single-sizing-round) (in this file until it moves to the archive) | [report](docs/reports/v0.5.17-report.md) |
| v0.5.18 F1 correction 5 (red-noise-aware): a single design round | 2026-12-02 | closed with declared limits (gate REFUTED: criterion 1 not run by the maintainer's decision; criterion 2 met; correction round 2 of 3 on #224) | [record](#previous-phase-record-v0518-f1-correction-5-red-noise-aware-a-single-design-round) (in this file until it moves to the archive) | [report](docs/reports/v0.5.18-report.md) |
| v0.5.19 #224's third and last round: one confirmatory measurement of F1 on fresh stars | 2026-12-05 | closed with declared limits (gate REFUTED: criterion 1 not run, END-V0519, procedural; criterion 2 met; #224 round 3 of 3 spent; #224 paused; charter §7 download cap breached in block DN) | [record](#previous-phase-record-v0519-224s-third-and-last-round-one-confirmatory-measurement-of-f1-on-fresh-stars) (in this file until it moves to the archive) | [report](docs/reports/v0.5.19-report.md) |
| v0.5.21 The visual side of `refute demo` | 2026-12-09 | closed with declared limits (gate REFUTED: criterion 4 not met, no record of an outside run, END-V0521, item 1; criteria 1 to 3 met; G21-1 to G21-3 important and G21-4 minor, tracked in docs/backlog/v0.5.21-gate-findings.md) | [record](#previous-phase-record-v0521-the-visual-side-of-refute-demo) (in this file until it moves to the archive) | [report](docs/reports/v0.5.21-report.md) |
| v0.5.22 Replicate: the TYC 7188-1606-1 search | 2026-12-10 | closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md) | [record](#previous-phase-record-v0522-replicate-the-tyc-7188-1606-1-search) (in this file until it moves to the archive) | [report](docs/reports/v0.5.22-report.md) |
| v0.5.23 Replicate C1 only: the printed numbers of the TYC 7188-1606-1 search | 2026-12-10 | closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md) | [record](#previous-phase-record-v0523-replicate-c1-only-the-printed-numbers-of-the-tyc-7188-1606-1-search) (in this file until it moves to the archive) | [report](docs/reports/v0.5.23-report.md) |
| v0.5.24 Replicate C1 only, second attempt: the printed numbers of the TYC 7188-1606-1 search, under Convergent reviews | 2026-12-11 | closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md) | [record](#previous-phase-record-v0524-replicate-c1-only-second-attempt-the-printed-numbers-of-the-tyc-7188-1606-1-search-under-convergent-reviews) (in this file until it moves to the archive) | [report](docs/reports/v0.5.24-report.md) |
| v0.5.25 Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search | 2026-12-14 | closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md) | [record](#previous-phase-record-v0525-replicate-c1-only-local-offline-verdict-first-the-printed-numbers-of-the-tyc-7188-1606-1-search) (in this file until it moves to the archive) | [report](docs/reports/v0.5.25-report.md) |
| v0.5.26 Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search | 2026-12-15 | closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking findings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round's final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tracked in docs/backlog/v0.5.26-freeze-review-findings.md) | [record](#previous-phase-record-v0526-replicate-c1-complete-packages-only-the-printed-numbers-of-the-tyc-7188-1606-1-search) (in this file until it moves to the archive) | [report](docs/reports/v0.5.26-report.md) |
| v0.5.27 Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search | 2026-12-18 | closed with declared limits (lock not reached: build review 9 blocking findings, corrections attempted for 8 and B6 kept as approved, 4 still open at the freeze; freeze review NOT APPROVABLE with 8 blocking findings (F1 to F8), no correction or delta round by the maintainer's decision; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; C1 paused (OPEN-V0527, item 6); findings tracked in docs/backlog/v0.5.27-freeze-review-findings.md) | [record](#previous-phase-record-v0527-replicate-c1-verified-by-recomputation-the-printed-numbers-of-the-tyc-7188-1606-1-search) (in this file until it moves to the archive) | [report](docs/reports/v0.5.27-report.md) |
| v0.5.28 C1 explored: one run of the comparison of v0.5.27, exploratory only | 2026-12-19 | closed, exploratory only (exit criteria 1 and 2 met: RR1 ran once, inputs equal byte for byte; X1 ran once, exit 0, 54 of 54 rows evaluated: 53 agree, 1 disagrees (C1-45), 0 not decided; integrity 10 of 10; comparator_errors empty; gate SURVIVED, 2 minor documentary findings corrected; declared limit: a physical disk peak of about 1.08 GB during RR1 with the driver review's clone present, above the 1 GB cap on the conservative reading, about 540 MB for the scientific executions alone; post hoc, method_status: not_validated; no lock, no verdict, no claim; C1 paused for confirmatory work; finding tracked in docs/backlog/v0.5.28-exploratory-findings.md) | [record](#previous-phase-record-v0528-c1-explored-one-run-of-the-comparison-of-v0527-exploratory-only) (in this file until it moves to the archive) | [report](docs/reports/v0.5.28-exploratory-summary.md) |

The engineering lane's changelog is `CHANGELOG.md`.

## Horizon

The later phases, as they were written. None is open.

---

## v0.6 Variable stars pack

*(Numbered v0.5 until 2026-11-03; renumbered by the consensus of 2026-11-03 under the
maintainer's delegation.)*

*(Starts only under the advance rule of 2026-11-05, as amended on 2026-11-21: after the current
line of work meets its exit criteria, has an infeasibility record, or closes with declared limits.)*

Reuse TESS data to find and classify variable stars.

**Scope**
- Eclipsing binaries and pulsating stars: detection and classification.
- Cross-match with existing variable star catalogs.
- Exporter for the relevant community catalog submission format.

---

## v0.7 Mathematics pack

*(Numbered v0.6 until 2026-11-03; renumbered by the consensus of 2026-11-03 under the
maintainer's delegation.)*

*(Starts only under the advance rule of 2026-11-05, as amended on 2026-11-21: after the current
line of work meets its exit criteria, has an infeasibility record, or closes with declared limits.)*

The purest form of refutation: counterexample search.

**Scope**
- Conjecture spec format with exact, machine-checkable predicates.
- Parallel counterexample search with verifiable certificates.
- Every reported counterexample re-verified independently.

---

## v0.8 Refute@Home (Swarm)

*(Numbered v0.7 until 2026-11-03; renumbered by the consensus of 2026-11-03 under the
maintainer's delegation.)*

*(Starts only under the advance rule of 2026-11-05, as amended on 2026-11-21: after the current
line of work meets its exit criteria, has an infeasibility record, or closes with declared limits.)*

Volunteer computing.

**Scope**
- Work units, a lightweight coordinator and a worker client.
- Each unit runs on two independent workers; results must agree.
- Signed results and reproducibility checks.
- CPU and GPU workers (GPU-accelerated search where it pays off).
- AI-assisted triage that never decides verdicts.
- Evaluation of BOINC (the open-source platform behind SETI@home and
  Einstein@Home) versus a custom coordinator.
- The client follows the "Everyone can use it" principle (see Cross-cutting
  principles above).

---

## v1.0 Stable

*(Starts only under the advance rule of 2026-11-05, as amended on 2026-11-21: after the current
line of work meets its exit criteria, has an infeasibility record, or closes with declared limits.)*

- Stable claim spec and lock format, with a compatibility statement for PRML.
- Pack SDK, templates and documentation site.
- Governance and contribution model for community packs.
