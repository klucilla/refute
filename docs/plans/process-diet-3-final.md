# Process diet 3: final text (for the maintainer's adoption)

> **Not adopted. No rule changes until the maintainer adopts this text in #218, citing its commit
> SHA.** Process work outside any phase (no phase is open), under block CC, item 7 (#218, block
> recorded in comment 7292898199). It is the [draft](process-diet-3-draft.md) (SHA-256
> `d412c80a824f176a2e2ab9217e40960c531c96d2c2f15392cd26640fd03c6509`) with the replacement texts of
> sections 2 and 3 and the coherence edits of section 4 of
> [the confirmation blind review](process-diet-3-confirmation-review/answer.md) (SHA-256
> `0d0f415ceca55701f32dce649fe6c310b6834742f71db535338d1e863abaf850`) applied literally, following
> that review's section 5. The draft itself carries the blocking items B1 to B7 and the
> simplifications S1 to S6 of [the first blind review](two-lanes-blind-review/answer.md) (SHA-256
> `093d4fe056bed95a33b8a95592a890053bea60098d3326e0b2a4e17d940ee24c`) on
> [the two-lanes proposal](two-lanes-proposal.md). No text is added beyond what the reviews and
> the draft give; where the placement or the reading is not given, the item is in section 7, "Open
> points", undecided. Codex's fidelity round: section 8.
>
> Line numbers are those of `CLAUDE.md` and `ROADMAP.md` at the commit that adds this file; the
> diff is given as the exact text to insert or replace, each in a `text` block. A tag such as
> [K1] or [B4 + S-B4] names the review item the text comes from ("S-x" is the confirmation
> review's section 3 text for item x).

## 1. How the text is adopted [K1, as written]

The adopted text is one file, `docs/plans/process-diet-3-final.md`, holding the literal diff to `CLAUDE.md` and `ROADMAP.md`. The lane rule (the table, sections 2.1 to 2.3, "Open locks" and the run rule of B5) becomes a new section `## Two lanes` in `CLAUDE.md`, directly after "Exploratory and confirmatory work"; rows 1 to 6 of the proposal's section 3 and S1 to S6 go to the lines named. The proposal's sections 1, 5 and 6 are not rule text and are not copied.

## 2. The diff to `CLAUDE.md`

### 2.1 A new section, inserted after line 123 (the end of "Exploratory and confirmatory work") and before "## Two modes, one engine"

The wording of this block comes from the sources; its order is one reading only, not decided:
where the **Applies** paragraph goes (open point P11), where the exact-SHA sentence goes (P9), and
whether "Open locks" and the run rule sit under the heading of section 2.3 (P13).

```text
## Two lanes

**Applies** to phases opened after its adoption is recorded; v0.5.14 keeps the rules it was opened with. Labels, verdicts and records already adopted stay as written. The engineering lane and guarded changes may be used only from the commit that `ROADMAP.md` records as completing the implementation (`scripts/lane.py` and its tests, `calibration/OPEN-LOCKS.json`, the commit-time check and the `lane` job), with `scripts/ci_evidence.py <sha> --level full` on it. Apart from what this text states, it relaxes no rule; in doubt, the existing rule applies.

| | Engineering lane | Confirmatory lane |
|---|---|---|
| **What** | CLI, plots, documentation, tests, refactors of free paths, and experimental features that live only in `src/refute/experimental/`. Code of an unfrozen battery version that shares files with frozen versions stays in the confirmatory lane until it is moved there. | calibration, battery promotion (a version frozen for confirmatory use), locks, pre-registrations, acceptances, verdicts, infeasibility records |
| **How** | a branch and a normal pull request; CI; one review (Codex); merge after review | everything that exists today: phase, charter, pre-registration, lock, stops, gate |
| **Charter, lock, blind review** | none | as today |
| **Outputs** | software; any number it prints on real data is `exploratory`, `method_status: not_validated` | verdicts, under the existing vocabulary |

### 2.1 Which lane a change belongs to
`scripts/lane.py` decides from the paths a commit range touches (added, modified, deleted, renamed: both names), and from nothing else. Each path gets one class; the change gets the strictest: `phase` > `guarded` > `free`. A path matching no pattern is `guarded`. Any error gives `phase`. The class only orders the checks; the conditions add up per path. Every `guarded` path in a commit needs the `Lane-Approval` trailer, whatever else the commit touches, and every `phase` path needs an open phase. In a commit of an open phase the trailer may cite the maintainer's approval of the charter, of a stop or of the phase report, when that approval covers the edit (for example a status record in `ROADMAP.md`).
- **free:** `src/refute/cli.py`; `src/refute/packs/tess/plots.py`; `src/refute/experimental/**`; a `.py` file added or modified under `tests/`, except those named below; a file **added** under `scripts/` outside `scripts/vm/`; `docs/cli.md`, `docs/testing/**`; a file **added** under `docs/maintenance/`; `docs/backlog/**`, `docs/engineering/**`; `CHANGELOG.md`; a file **added** under `docs/plans/`.
- **phase:** every other path under `src/refute/`, except `src/refute/__init__.py`; `calibration/**`; `docs/validation/**`, `docs/gates/**`, `docs/reports/**`; a modified or deleted file under `docs/plans/`; `tests/fixtures/**`, every other file under `tests/` that is not a `.py` file, `tests/baseline_code*.py`, `tests/test_v0511_identity.py`, the files of `RECORDED_VALUE_TESTS` in `scripts/ci_plan.py`, `tests/test_lock_compat.py`, `tests/test_canonical_lock.py`, `tests/test_codehash.py`, `tests/test_holdout*.py`; `scripts/verify_locked_tags.py`, `scripts/lock_compat_snapshot.py`.
- **guarded:** everything else. Among it: `src/refute/__init__.py`, `pyproject.toml`, `uv.lock`, `.github/**`, `.claude/**`, `.gitattributes`, `.python-version`, `.pre-commit-config.yaml`, `scripts/lane.py`, `scripts/ci_*.py`, `scripts/commit_checked.py`, `tests/conftest.py`, `tests/test_lane*.py`, `tests/test_command_guard.py`, `tests/test_commit_checked.py`, `tests/test_ci_*.py`, `tests/vm/**`, a deleted or renamed test file, every existing file under `scripts/` not named as `phase`, a modified or deleted file under `docs/maintenance/`, `README*.md`, `CITATION.cff`, `.zenodo.json`, `LICENSE`, `docs/sources/**`, `CLAUDE.md`, `ROADMAP.md`.
No module outside `src/refute/experimental/` imports from it; a test checks this. A change to `uv.lock` or `pyproject.toml` that alters any third-party package, version, hash or marker is a dependency change and follows the dependency rules. The three lists are a rule: changing them needs a blind review.
**Conduct rules, not checkable from a diff:** an engineering-lane run never reads data that a lock, a holdout or a hidden window protects, nor a target not yet exposed; and no public text cites an engineering-lane number as a result.

### 2.2 What the engineering lane must show before a merge
- **CI:** `scripts/ci_evidence.py <sha>` at the level `scripts/ci_plan.py` gives the change, on the exact commit that becomes `main`'s tip: the merge is a fast-forward of a branch rebased on `main`.
- **Lane:** `scripts/lane.py` returns `free`, or `guarded` with the approval of section 2.3.
- **Records unchanged:** the change touches no `phase` path, and `tests/test_v0511_identity.py` and the recorded-value tests pass in that CI run when that run has test jobs.
- **Review:** one Codex round on the diff; its answer is stored and linked from the pull request.
- **Experimental features:** labelled `experimental` in `--help` and in every output they write, with `method_status: not_validated` and the limits label of the battery they use.

The exact-SHA `--level full` gates for locks, tags, releases, acceptances and dependency changes are unchanged.

### 2.3 Guarded changes
A `guarded` change is engineering-lane work with one more condition: the maintainer approves the exact content in the issue, citing the tree SHA of the pull request's head (`git rev-parse <head>^{tree}`); the trailer `Lane-Approval: <comment id>` is then added to the head commit by amending its message only, and the CI evidence of section 2.2 is taken on that amended commit. The `lane` job reads the comment and fails unless the landed commit's tree is the approved one; a rebase that changes the tree needs a new approval. It needs no phase, charter or gate, and it is not work outside an open phase's charter. A rule-text change in `CLAUDE.md` or `ROADMAP.md` still needs its blind review first.

**Open locks.** From a lock commit until its results commit is pushed, the claim is listed in `calibration/OPEN-LOCKS.json` (added in the lock commit, its entry removed in that claim's results commit). While that list is not empty, `scripts/lane.py` fails any change, of any class, that touches `src/**`, `pyproject.toml` or `uv.lock`, except a commit that carries `Open-Lock: <claim id>` for a listed claim; such a commit is confirmatory work under the lock rules, and a change inside the code hash still makes that claim `TAMPERED` and needs a recorded re-lock.

An engineering-lane run reads synthetic data, or **public** targets already exposed. On exposed targets it is exploration under item 4: logged before and after in `docs/engineering/log.jsonl` (append-only), within 2 CPU-h and 5 GB per ISO week (UTC), labelled `exploratory`, and subject to the rerun rule unchanged. It never reads a new real target. The `lane` job fails a change to `docs/engineering/log.jsonl` whose old content is not a prefix of the new. Each `before` entry names its targets and the committed record that exposed each.
```

### 2.2 Edits to existing lines of `CLAUDE.md`

**Line 14** ("Phases (read first)", item 2), append [proposal, section 3, row 1]:

```text
Engineering-lane work is not phase work. It may run while no phase is open or beside the open phase, but it never builds the scope of a future phase's confirmatory work.
```

**Line 52**, replace "A blind review only for rule changes." with [coherence, section 4]:

```text
A blind review only for rule changes (as ROADMAP.md, item 6, defines them).
```

**Lines 55 and 56** (Process diet), replace with [S5 + S-S5]:

```text
- Codex: one round by default, up to three for a lock, a verdict or a rule change. A fix of a finding goes back to Codex only if it changes a rule, a threshold or a case list. A charter states a budget of rounds (default 20); reaching it is a stop. Each later round resumes the same conversation (`codex_affinity.ps1 -Thread <id>`). The round's final review (Working mode, item 2), the gate and any review a standing rule requires are outside the budget and are never skipped because it is reached. A fix that touches order, hidden-data access, coverage or evidence also goes back.
```

**Line 57** (Process diet), replace with [S1 + S-S1]:

```text
- A caps ledger only for runs above 5 CPU-h. Caps, ledgers and the phase log count **scientific executions only**: those launched to download or read scientific data or to emit a case value, including failed and abandoned attempts. Git, `gh`, ruff, pytest, CI, Codex, reviews and file tools are never metered, charged or journaled, and no charter may require it. The machine rules still bind every process. This removes no order proof, lock, hash, approval or provenance record.
```

**Lines 66 to 69** (the Process diet 2 header): add [coherence, section 4] "amended by Process diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger)" (placement: open point P4).

**Lines 71 to 78** (Process diet 2, item 1), append [proposal, row 4; S3 + S-S3; S6 + S-S6]:

```text
It applies to phases, so to the confirmatory lane; engineering-lane work has no charter. A charter is at most 150 lines. For exploratory work it may not require an order proof, a frozen manifest, an approval of a first run, a blind review, or more than one Codex round per question. A result that must gate later work is measured in confirmatory work, once. A resource cap is raised by one line of the maintainer in the phase issue; that is not an amendment. This limits what a charter adds; it removes nothing a standing rule requires: the stops of item 2, rerun approval, the first run of third-party code, a blind review of a rule change. A cap is raised before the work it covers. Each exit criterion is assessed on its own; the charter states what is recorded and what may still run when it fails. A zero-tolerance target states its reason. What may still run is fixed in the charter before results are known. Assessment is not execution: a precondition that a charter or an earlier decision registered (#224 before Part B) stays.
```

**Lines 79 to 87** (Process diet 2, item 2), append [proposal, row 5]:

```text
Unchanged for the confirmatory lane. An engineering-lane pull request that touches `src/` outside the guarded paths needs no stop; its review is section 2.2.
```

**Lines 281 to 287** (Working mode (v0.3), item 1): its first sentence gets [coherence, section 4] "for confirmatory-lane work and `free` changes" (placement: open point P5); append [proposal, row 3; B7 + K5]:

```text
The engineering lane uses a pull request and requires the evidence of section 2.2. The confirmatory lane keeps item 1 as it is. `scripts/commit_checked.py` runs `scripts/lane.py` on the staged paths and refuses a `guarded` path without the `Lane-Approval` trailer and a `phase` path outside an open phase; a `lane` job in `ci.yml` repeats the check on every push and pull request and fails otherwise. The agent merges a `free` pull request itself once section 2.2 holds. Outside an open phase, a modified file under `docs/plans/` passes with the `Lane-Approval` trailer. A failed `lane` job on `main` is a stop: the commit is reverted by a new commit before any other work.
```

**Lines 327 to 331** (Working mode (v0.3), item 2), append [proposal, row 6]:

```text
For the engineering lane, the review is per pull request.
```

**Lines 332 to 343** (Working mode (v0.3), item 3), add a bullet [coherence, section 4]:

```text
- a `guarded` change (Two lanes, section 2.3)
```

## 3. The diff to `ROADMAP.md`

**Lines 8 and 9** ("How phases work", the first bullet), append [proposal, row 2]: "The same
exception as row 1." (its literal form: open point P3).

**After line 17** ("Results are never tuned to pass a gate"), insert [S2 + S-S2]:

```text
- **Exit criteria are about the phase's question.** They name scientific targets and deliverables only. Resource accounting and record-keeping are never an exit criterion: a slip is an erratum, listed in the report. A gate marks a criterion unmet for a record gap only when the missing record is that criterion's evidence (a lock, an order proof, a hash, a coverage count). A limits label names failed scientific targets only. A breach of a stop, of rerun approval, of pre-registration order or of a hidden-data rule is never a slip: it is reported as a breach, and the result it touches is not evidence. Labels already adopted stay as written and are still carried.
```

**Lines 35 to 40** (the Process diet 2 bullet): add [coherence, section 4] "amended by Process
diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger)" (placement: open point
P4).

**Line 59** (item 6), replace its last sentence, "Rule changes receive a fresh blind review before
adoption.", with [S4 + S-S4]:

```text
A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or `ROADMAP.md`, for a change to a safety, privacy, machine, deletion or dependency rule or to the gate-review protocol wherever it is written, and for a change of a rule or threshold that a lock, a calibration or a published result uses. Code or a specification that none of them uses gets one Codex round, and its blind review happens once, when it is frozen for confirmatory use. That freeze review precedes the first lock that uses it.
```

**The closed-phases table** [proposal, row 8, as B6 changes it]: "The engineering lane's changelog is
`CHANGELOG.md`" (placement: open point P6).

## 4. S7: the maintainer's choice (S7-a recommended by the confirmation review)

- **S7-a (recommended):** this text is added to `CLAUDE.md` (placement: open point P12):

  ```text
  A `free` change is a direct commit under Working mode (v0.3), items 1 and 2, unchanged (ruff, the affected tests, one push per batch, the round's one Codex review), with the lane check in `scripts/commit_checked.py`. Section 2.2 and pull requests apply to `guarded` changes only; the labels of section 2.2's last bullet apply to every experimental feature.
  ```

  The confirmation review, as written: "This equals today's checks for the same paths. S7-b's pull
  request for `free` paths cannot be enforced anyway: `protect-main` has only `deletion` and
  `non_fast_forward`."
- **S7-b:** that text is not added: a pull request for every engineering-lane change (the draft's
  "Option S7-b: the proposal as written").

## 5. What never changes

**Process diet 2, item 7** (`CLAUDE.md`, line 119), quoted:

> 7. **Safeguards.** Preserve pre-registration order, locks, hidden data, rerun approval, deterministic verdicts and their vocabulary, evidence for every PASS, zero coverage as `INCONCLUSIVE`, "results are never tuned to pass a gate", "no earlier verdict changes", the advance rule with its 2026-11-21 amendment, the non-negotiable rules, and all safety, privacy, machine, deletion and dependency rules.

**The non-negotiable rules** (`CLAUDE.md`, "Non-negotiable rules", line 170), quoted:

> - NEVER invent scientific facts. Target IDs, periods, published parameters and classifications must come from an authoritative source (e.g., NASA Exoplanet Archive, ExoFOP, MAST) and the source + retrieval date must be recorded.
> - NEVER submit anything to scientific bodies automatically. A human always submits.
> - NEVER describe a result as a confirmed discovery. Refute produces candidates and verdicts only.
> - Verdicts are about claims, never about authors. Negative results on papers are published only after a right-of-reply period for the authors.
> - Out of scope: medical/diagnostic claims and dual-use biology or chemistry.
> - Unit tests and CI must NOT depend on the network. Use synthetic data (injected signals) for tests.
> - No check may PASS without evidence that it examined data. Every TestResult reports its coverage; zero coverage is INCONCLUSIVE, never PASS. This applies to every domain pack.

The draft's paragraph, with its last two sentences replaced [K6]:

> All safeguards and examples in section 4 of `two-lanes-proposal.md` carry forward. The full ask-first list in `CLAUDE.md`, Working mode (v0.3), item 3, and the individual approvals under GitHub operations remain in force. Each applicable approval is individual. A `free` change never changes the lane rule or its enforcement; such a change is `guarded`, and its rule text needs a blind review first. Guarded approval replaces no standing rule. A dependency change (a third-party package, a pre-commit hook revision, a GitHub Actions pin, the cooldown setting) stays planned in a phase before its lock, with the 7-day cooldown and `scripts/ci_evidence.py <sha> --level full`; that phase's approval is its `Lane-Approval`. The agent merges a `guarded` change only with the approval of section 2.3.

(Whether this paragraph enters `CLAUDE.md`: open point P1.)

## 6. Adoption and implementation (the confirmation review's section 5, as written)

**One approval comment in #218, each item approved on its own:**
1. Adopt the final text, citing its commit SHA.
2. S7-a or S7-b.
3. Authorize the implementation as process work outside v0.5.14's charter, naming the files: `CLAUDE.md`, `ROADMAP.md`, `scripts/lane.py`, `scripts/commit_checked.py`, `.github/workflows/ci.yml`, `calibration/OPEN-LOCKS.json`, and the tests.
4. Confirm the open locks at adoption. I found none: v0.5.14 has "no scientific execution" (`ROADMAP.md:84-85`), and no lock was made in v0.5.5 (pause record, line 101).

**Implementation order:**
1. Commit 1: the rule text in `CLAUDE.md` and `ROADMAP.md`, exactly the diff.
2. Commit 2:
   - `scripts/lane.py` with tests for list equality with the `CLAUDE.md` text, the per-path conditions, the open-locks block, the log-prefix check, the trailer and the tree check;
   - the test that nothing outside `src/refute/experimental/` imports from it;
   - `calibration/OPEN-LOCKS.json` as `[]`;
   - the hook in `scripts/commit_checked.py`;
   - the `lane` step in `ci.yml` with `issues: read`;
   - `CHANGELOG.md` and `docs/engineering/log.jsonl`.
3. `scripts/ci_evidence.py <sha> --level full` on commit 2 (it touches `.github/workflows/` and `calibration/`), then the round's one Codex review.
4. Commit 3: `ROADMAP.md` records "lanes in force from `<sha>`".

Until step 4 nothing uses the lane.

From the first review [B6], as written: "`scripts/lane.py` and its tests are a guarded change; a test
compares its lists with the adopted text." From the confirmation review's non-blocking items, as
written: "`scripts/lane.py` can parse the first line under `## Current phase`; a test should pin
both forms." "The `lane` check belongs in the `plan` job, so that `CI: order-proof` runs stay
without a test job." "`CHANGELOG.md`, `docs/engineering/` and `src/refute/experimental/` do not
exist yet. Creating the last one changes the code hash, so it waits until first use and for an
empty open-locks list." "the round's Codex review should read every `cli.py` diff."

From the draft's section 7 (Codex's first round on it), as written: "The adoption record also
identifies the implementation status of B3's open-lock registry and B7's commit-time and CI
checks. Any unresolved safeguard interaction and the decision on S7 belong in that record."

From the draft's section 7, as written: "The proposal's table row "Charter, lock, blind review:
none" (engineering lane) is subject to B6 and S4 (Codex's round, non-blocking); the proposal's
quoted excerpts are refreshed at the adoption SHA."

## 7. Open points (not decided here)

- **P1. Section 5's paragraph.** K1 names what enters `## Two lanes` (the table, sections 2.1 to
  2.3, "Open locks", the run rule of B5) and does not name the "What never changes" paragraph that
  K6 rewrites. Whether it enters `CLAUDE.md`, and where, is not given.
- **P2. "Section 2.2" and "section 2.3" inside existing lines.** Rows 3 and 5 of the proposal and
  B7 cite "section 2.2" and "section 2.3"; in `CLAUDE.md` these are the subsections of
  `## Two lanes`, whose own numbering ("2.1" to "2.3") the review keeps. Whether the references read
  "Two lanes, section 2.2" (as the coherence edit for item 3 does) is not given.
- **P3. ROADMAP.md's first bullet.** Row 2 of the proposal reads "The same exception as row 1." The
  literal sentence for `ROADMAP.md` (row 1's sentence repeated, or a reference to `CLAUDE.md`) is
  not given.
- **P4. The Process diet 2 headers.** Section 4 gives the phrase "amended by Process diet 3 (items 1
  and 6; Process diet, lines on Codex and the caps ledger)" for `CLAUDE.md:66-69` and
  `ROADMAP.md:35-40`, not the sentence it goes into.
- **P5. Working mode, item 1.** Section 4: "its first sentence gets 'for confirmatory-lane work and
  `free` changes'"; where in the sentence is not given.
- **P6. The changelog row.** B6 changes the proposal's row 8 to "The engineering lane's changelog
  is `CHANGELOG.md`"; that row targets "ROADMAP.md, the closed-phases table", and the review gives
  no sentence or placement there.
- **P7. Row 3 against S7-a.** Row 3 says "The engineering lane uses a pull request and requires the
  evidence of section 2.2"; the S7-a paragraph says "Section 2.2 and pull requests apply to
  `guarded` changes only". If S7-a is adopted, how row 3's sentence reads is not given.
- **P8. The table's row "Charter, lock, blind review: none".** Codex's first round on the draft
  (non-blocking) marked it as subject to B6 and S4; the review gives no new cell text.
- **P9. "Records unchanged".** S-B4 says to add "when that run has test jobs" and the sentence on
  the exact-SHA gates; this text appends the first to the bullet's sentence and the second as a
  line after the list.
- **P10. The applicability clause and v0.5.14.** K1's clause says "v0.5.14 keeps the rules it was
  opened with"; v0.5.14 has since closed (ROADMAP.md). Section 6, as written, also cites "outside
  v0.5.14's charter" and `ROADMAP.md:84-85`, which held "no scientific execution" at the
  commit the confirmation review read (`50049987af116d4511c2a2525a8b65d5f1408f08`; v0.5.14's run
  log, run 128) and no longer do since the close commit; how they read at adoption is not given.
- **P11. Where the applicability clause goes.** K1 gives the **Applies** paragraph as part of the
  replacement for D:20-21 and does not name its place in `CLAUDE.md`; this text puts it first in
  `## Two lanes`.
- **P12. Where the S7-a text goes.** Section 3 of the review gives the S7-a text and not its place
  in `CLAUDE.md` (in `## Two lanes`, or in Working mode (v0.3), item 1).
- **P13. The order inside `## Two lanes`.** K1 lists "the table, sections 2.1 to 2.3, 'Open locks'
  and the run rule of B5"; this text keeps that order and puts "Open locks" and the run rule after
  section 2.3, without headings of their own beyond B3's bold "Open locks.".
- **P14. The word "public" in B5.** The review writes "or **public** targets already exposed",
  the added word in bold; this text keeps it as given. Whether the bold stays in `CLAUDE.md` is not
  given.
- **P15. B7's merge sentence against S7-a.** B7 (in Working mode (v0.3), item 1, above) says "The
  agent merges a `free` pull request itself once section 2.2 holds."; the S7-a text says "Section
  2.2 and pull requests apply to `guarded` changes only". If S7-a is adopted, how B7's sentence
  reads is not given (Codex's fidelity round, finding 4).

## 8. Codex's fidelity round

One read-only Codex round on fidelity only (block CC, item 8), with the scripted check
[`fidelity_check.py`](process-diet-3-codex/round-2/fidelity_check.py) and its report beside it.
The prompt, the answer and the round's record are stored in
[`process-diet-3-codex/round-2/`](process-diet-3-codex/round-2/). Its verdict was
`FAITHFUL_WITH_FIXES`; the fixes were applied to this file as that record lists, and were not
reviewed again.

## 9. Known results (the draft's section 6, copied unchanged)

*(Codex's round, as written:)* "The counts below are reported by the blind review in sections 2, 3
and 5. They were not independently recomputed for this draft. The projected effects of S1 to S6 are
the reviewer's estimates from comment titles, without reading each decision block."

- **The journal:** `docs/validation/v0.5.13/log.jsonl`, 6,038 lines, 3,019 metered executions, of
  which 20 emitted a case value.
- **Downloads:** Codex calls (charged 50 MB each) and git/`gh` units were 97 % of charged downloads;
  the scientific units and their preparation used 4.4 CPU-h and 0.23 GB, inside the charter's
  original 8 CPU-h and 3 GB.
- **The accounting criterion** failed v0.5.11, v0.5.12 and v0.5.13.
- **The charter:** 587 lines, labelled `exploratory`; ten stops added; 17 order proofs; amendments 3
  and 4 made on day 1 of a phase that closed on day 4.
- **Blind reviews:** eight, four of them on F1 (correction 3, revisions 1, 3 and 4; correction 4).
- **Codex:** 104 calls, 50 of them resumed rounds, across 54 questions.
- **Baseline, opening to the end of 2026-11-30:** 168 comments on #218 (72 decision records, 17
  standalone approvals or directions); 104 Codex calls; 8 blind reviews; 11 amendment items, with
  about 16 revisions; 369 commits (one scientific `src/` commit); 781 record files under
  `docs/validation/v0.5.13/` and 312 `v0.5.13` files under `docs/plans/`.
- **The review's estimate with S1 to S6:** maintainer stops about 26 of 89 go; Codex calls 104 to
  about 45 to 55; blind reviews 8 to 4; amendments 11 to 4; journal 3,019 entries to about 100.
- **The v0.5.12 package work:** seven single approvals (D4, D5, E5, F2, F3, J4, J5), recorded as
  "work outside the charter".
- *(Codex's round, as written:)* "The review attributes 2,999 of 3,019 journal entries and nine
  launcher versions to the accounting burden addressed by S1. The 6,038-line journal includes
  metering after the v0.5.13 close. The reviewer estimated about zero effect from the original
  two-lanes proposal alone. Of the roughly 26 stops estimated to go under S1 to S6, roughly 16
  concern ceilings, time box, metering or accounting, and roughly 10 concern F1 blind reviews and
  adoptions. The estimate leaves amendment 2's eight revisions and three blind reviews, and every
  rerun approval, in place."

## 10. What of the draft is replaced, and by what

"D:n" is line n of the draft. Every other line of the draft is in this file unchanged (the
fidelity check, check G).

- D:1-16 (the title and the header): replaced by this file's title and header.
- D:18-21 (section 1): replaced by K1 (section 1 above).
- D:23-26, 36-37, 41-42, 46, 53-54, 58-59 and 68 (section 2's heading, the items' titles, their
  reasons and the sentences that place each text): replaced by the placements of sections 2 and 3
  above.
- D:64-66 (B6's sentence on row 8 and step 4): the row 8 text is in section 3 above (open point
  P6), and the step 4 text in section 6.
- D:30-32, 44, 48, 50, 56 and 62 (rule texts the confirmation review changes in part: K2, K4 and
  its texts for B3, B4 and B5): in this file with those changes applied.
- D:72-85, 87, 91, 95-96, 100, 104 and 108-110 (section 3's heading, its note on the line anchors,
  its table, and the S items' titles and placing sentences): replaced by the placements of sections
  2 and 3 above, whose anchors were read again at this file's commit; S6's text (D:109-110) is in
  this file unchanged.
- D:89 and 102 (S1 and S4, changed in part by the confirmation review): in this file with those
  changes applied.
- D:112-120 (section 4, the review's S7 quote and the two options): replaced by the confirmation
  review's S7-a text and recommendation (section 4 above).
- D:138 and 140 (the paragraph of section 5 and its label): the paragraph is in section 5 above
  with K6 applied.
- D:142 (section 6's heading): replaced by section 9's heading.
- D:174-185 (section 7, what adoption would take): replaced by the confirmation review's section 5
  (section 6 above); its two quotes are kept there, and its note on the table row is also open
  point P8.
- D:187-193 (section 8, Codex's first round): a record of that round, stored in
  [`process-diet-3-codex/`](process-diet-3-codex/); not rule text.
- D:195-210 (section 9, the open safeguard concerns): answered item by item by the confirmation
  review's section 3, whose texts are applied above.
