# Process diet 3: draft (a proposal only)

> **A proposal, not adopted. No rule changes.** Drafted on 2026-11-30 as process work outside the
> open phase, authorized by the maintainer's approval of 2026-11-30
> ([#218, comment 7291597965](https://github.com/klucilla/refute/issues/218#issuecomment-7291597965),
> item 6 (b)), under block BZ, item 2 (b) (#218, block recorded in comment 7291635349). It combines
> [the two-lanes proposal](two-lanes-proposal.md) with the blocking items B1 to B7 and the
> simplifications S1 to S6 of [its blind review](two-lanes-blind-review/answer.md) (SHA-256
> `093d4fe056bed95a33b8a95592a890053bea60098d3326e0b2a4e17d940ee24c`), **as their exact texts give
> them**. `CLAUDE.md` and `ROADMAP.md` are not edited because of it. A confirmation blind review
> (item 6 (c) of the same approval) follows; nothing holds until the maintainer adopts a reviewed
> text in #218, citing its commit SHA. Codex's round: section 8.
>
> Quoted text is copied from the review and keeps its references ("P:n" is line n of the two-lanes
> proposal; line numbers of `CLAUDE.md` and `ROADMAP.md` are as the review read them at
> `451e93a92416f56eff4cd39d2e40923b7c89062c`, and this draft rechecks them in section 3).

## 1. The two lanes

The proposal's table and its sections 2 and 3 stand as written in
[`two-lanes-proposal.md`](two-lanes-proposal.md), with the replacements below.

## 2. The blocking items B1 to B7 (the review's replacement texts, exactly)

**B1. The classifier is default-allow, and its list is incomplete (P:38-55).** Replacement for
P:33-55:

> ### 2.1 Which lane a change belongs to
> `scripts/lane.py` decides from the paths a commit range touches (added, modified, deleted, renamed: both names), and from nothing else. Each path gets one class; the change gets the strictest: `phase` > `guarded` > `free`. A path matching no pattern is `guarded`. Any error gives `phase`.
> - **free:** `src/refute/cli.py`; `src/refute/packs/tess/plots.py`; `src/refute/experimental/**`; `tests/**` and `scripts/**` except those named below; `docs/cli.md`, `docs/testing/**`, `docs/maintenance/**`, `docs/backlog/**`, `docs/engineering/**`; `CHANGELOG.md`; a file **added** under `docs/plans/`.
> - **phase:** every other path under `src/refute/`, except `src/refute/__init__.py`; `calibration/**`; `docs/validation/**`, `docs/gates/**`, `docs/reports/**`; a modified or deleted file under `docs/plans/`; `tests/fixtures/**`, `tests/baseline_code*.py`, `tests/test_v0511_identity.py`, the files of `RECORDED_VALUE_TESTS` in `scripts/ci_plan.py`, `tests/test_lock_compat.py`, `tests/test_canonical_lock.py`, `tests/test_codehash.py`, `tests/test_holdout*.py`; `scripts/verify_locked_tags.py`, `scripts/lock_compat_snapshot.py`.
> - **guarded:** everything else. Among it: `src/refute/__init__.py`, `pyproject.toml`, `uv.lock`, `.github/**`, `.claude/**`, `.gitattributes`, `.python-version`, `.pre-commit-config.yaml`, `scripts/lane.py`, `scripts/ci_*.py`, `scripts/commit_checked.py`, `tests/conftest.py`, `README*.md`, `CITATION.cff`, `.zenodo.json`, `LICENSE`, `docs/sources/**`, `CLAUDE.md`, `ROADMAP.md`.
> No module outside `src/refute/experimental/` imports from it; a test checks this. A change to `uv.lock` or `pyproject.toml` that alters any third-party package, version, hash or marker is a dependency change and follows the dependency rules. The three lists are a rule: changing them needs a blind review.
> **Conduct rules, not checkable from a diff:** an engineering-lane run never reads data that a lock, a holdout or a hidden window protects, nor a target not yet exposed; and no public text cites an engineering-lane number as a result.

**B2. Unfrozen battery work: the table and the list disagree (P:28 against P:43).** Replace the
engineering "What" cell of P:28 with:

> CLI, plots, documentation, tests, refactors of free paths, and experimental features that live only in `src/refute/experimental/`. Code of an unfrozen battery version that shares files with frozen versions stays in the confirmatory lane until it is moved there.

**B3. An engineering merge during an open lock makes the claim `TAMPERED` (P:122-124).** Add to
the proposal's section 5:

> **Open locks.** From a lock commit until its results commit is pushed, the claim is listed in `calibration/OPEN-LOCKS.json` (added in the lock commit, emptied in the results commit). While that list is not empty, `scripts/lane.py` fails any change, of any class, that touches `src/**`, `pyproject.toml` or `uv.lock`, except the locked round's own commits.

**B4. Section 2.2's evidence cannot hold as written (P:57-64).** Replacement for P:59-62:

> - **CI:** `scripts/ci_evidence.py <sha>` at the level `scripts/ci_plan.py` gives the change (`full` when it touches `src/**`; `fast` otherwise; none for a docs-only change), on the exact commit that becomes `main`'s tip: the merge is a fast-forward of a branch rebased on `main`.
> - **Lane:** `scripts/lane.py` returns `free`, or `guarded` with the approval of section 2.3.
> - **Records unchanged:** the change touches no `phase` path, and `tests/test_v0511_identity.py` and the recorded-value tests pass in that CI run.
> - **Review:** one Codex round on the diff; its answer is stored and linked from the pull request.

**B5. Real-data runs in the engineering lane are under-specified (P:79, P:81).** Replace the
proposal's rows 7 and 9 (its section 3) with one row:

> An engineering-lane run reads synthetic data, or targets already exposed. On exposed targets it is exploration under item 4: logged before and after in `docs/engineering/log.jsonl` (append-only), within 2 CPU-h and 5 GB per ISO week (UTC), labelled `exploratory`, and subject to the rerun rule unchanged. It never reads a new real target.

**B6. Guarded work that is not a confirmatory act has no lane (P:46-47, P:80, P:114-115,
P:136-138).** Add:

> ### 2.3 Guarded changes
> A `guarded` change is engineering-lane work with one more condition: the maintainer approves the exact diff in the issue, citing the pull request's head SHA, and the commit message carries `Lane-Approval: <comment id>`. It needs no phase, charter or gate, and it is not work outside an open phase's charter. A rule-text change in `CLAUDE.md` or `ROADMAP.md` still needs its blind review first.

The review also writes: "Change row 8 to "The engineering lane's changelog is `CHANGELOG.md`".
Change step 4 to "`scripts/lane.py` and its tests are a guarded change; a test compares its lists
with the adopted text."" (row 8 of the proposal's section 3; step 4 of its section 6).

**B7. Nothing enforces the lane (P:29, P:75).** Add to the proposal's row 3:

> `scripts/commit_checked.py` runs `scripts/lane.py` on the staged paths and refuses a `guarded` path without the `Lane-Approval` trailer and a `phase` path outside an open phase; a `lane` job in `ci.yml` repeats the check on every push and pull request and fails otherwise. The agent merges a `free` pull request itself once section 2.2 holds.

## 3. The simplifications S1 to S6 (the review's texts, exactly), with the line each changes

Each line was read again in this repository on 2026-11-30, at the commit that adds this draft;
`CLAUDE.md` lines 55 to 78 and `ROADMAP.md` lines 1 to 59 have not changed since the reviewed
commit.

| # | File and line that changes | Today's text there |
| --- | --- | --- |
| S1 | `CLAUDE.md`, line 57 (Process diet) | "- A caps ledger only for runs above 5 CPU-h." |
| S2 | `ROADMAP.md`, a new bullet after line 17 ("How phases work", after "Results are never tuned to pass a gate") | — |
| S3 | `CLAUDE.md`, Process diet 2, item 1 (lines 71 to 78), appended | "1. **Charter.** Before work starts, one charter file is committed ..." |
| S4 | `ROADMAP.md`, line 59, its last sentence (item 6) | "Rule changes receive a fresh blind review before adoption." |
| S5 | `CLAUDE.md`, lines 55 and 56 (Process diet) | "- Codex: one round by default, up to three for a lock, a verdict or a rule change. Each later round resumes the same conversation (`codex_affinity.ps1 -Thread <id>`)." |
| S6 | `CLAUDE.md`, Process diet 2, item 1 (lines 71 to 78), appended | (as S3) |

**S1. Meter scientific executions only.** Replace `CLAUDE.md:57`:

> - A caps ledger only for runs above 5 CPU-h. Caps, ledgers and the phase log count **scientific executions only**: those that read scientific data or emit a case value. Git, `gh`, ruff, pytest, CI, Codex, reviews and file tools are never metered, charged or journaled, and no charter may require it. The machine rules still bind every process.

**S2. Record-keeping is not an exit criterion.** Add to `ROADMAP.md` after line 17:

> - **Exit criteria are about the phase's question.** They name scientific targets and deliverables only. Resource accounting and record-keeping are never an exit criterion: a slip is an erratum, listed in the report. A gate marks a criterion unmet for a record gap only when the missing record is that criterion's evidence (a lock, an order proof, a hash, a coverage count). A limits label names failed scientific targets only.

**S3. Exploratory charters may not import confirmatory machinery.** Append to `CLAUDE.md` Process
diet 2, item 1:

> A charter is at most 150 lines. For exploratory work it may not require an order proof, a frozen manifest, an approval of a first run, a blind review, or more than one Codex round per question. A result that must gate later work is measured in confirmatory work, once. A resource cap is raised by one line of the maintainer in the phase issue; that is not an amendment.

**S4. Blind review once, at the freeze.** Replace the last sentence of `ROADMAP.md:59`:

> A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or `ROADMAP.md`, and for a change of a rule or threshold that a lock, a calibration or a published result uses. Code or a specification that none of them uses gets one Codex round, and its blind review happens once, when it is frozen for confirmatory use.

**S5. One Codex round means one.** Replace `CLAUDE.md:55-56`:

> - Codex: one round by default, up to three for a lock, a verdict or a rule change. A fix of a finding goes back to Codex only if it changes a rule, a threshold or a case list. A charter states a budget of rounds (default 20); reaching it is a stop. Each later round resumes the same conversation (`codex_affinity.ps1 -Thread <id>`).

**S6. Independent criteria.** Append to item 1 (Process diet 2, item 1, `CLAUDE.md` lines 71 to
78): "Each exit criterion is assessed on its own; the charter states what is recorded and what may
still run when it fails. A zero-tolerance target states its reason."

## 4. S7, the maintainer's open choice

The review's S7, as written:

> **S7. Keep direct commits for `free` paths.** Today a doc fix is a direct commit with one Codex review per round (`CLAUDE.md:281-286, 328-329`). The proposal's PR, full CI and per-PR review are heavier. With B7's commit-time check, PRs are needed only for `guarded` changes. This is the maintainer's choice; A5a asked for PRs.

- **Option S7-a:** `free` paths keep direct commits to `main` (with B7's commit-time check); pull
  requests only for `guarded` changes.
- **Option S7-b:** the proposal as written: a pull request for every engineering-lane change.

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

*(Codex's round, blocking item on section 5, as written:)*

> All safeguards and examples in section 4 of `two-lanes-proposal.md` carry forward. The full ask-first list in `CLAUDE.md`, Working mode (v0.3), item 3, and the individual approvals under GitHub operations remain in force. Each applicable approval is individual. The engineering lane never merges a change to its own lane rule. A dependency change stays a confirmatory-lane step, planned before a lock.

## 6. Known results (the v0.5.13 numbers the review used)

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

## 7. What adoption would take (none taken)

1. The confirmation blind review of this draft (the approval, item 6 (c)).
2. The maintainer's decision on S7 and on the text, citing a commit SHA in #218.
3. Then, in one commit, the adopted rows applied to `CLAUDE.md` and `ROADMAP.md`; `scripts/lane.py`
   and its tests as a guarded change (B6). *(Codex's round, as written:)* "The adoption record also
   identifies the implementation status of B3's open-lock registry and B7's commit-time and CI
   checks. Any unresolved safeguard interaction and the decision on S7 belong in that record."

The proposal's table row "Charter, lock, blind review: none" (engineering lane) is subject to B6
and S4 (Codex's round, non-blocking); the proposal's quoted excerpts are refreshed at the adoption
SHA.

## 8. Codex's round on this draft

One read-only round (prompt and answer stored in [`process-diet-3-codex/`](process-diet-3-codex/))
on `5f7bd3fa629f17857ef92aca202327d6cf58b69a`: **`NOT_APPROVABLE` as written**, three blocking
items, all text, applied above and not reviewed again (section 5's preservation paragraph; section
6's attribution and added context; section 7's adoption record). It found the replacement texts
faithful ("No replacement word differs, is missing, or was added") and all six line anchors right.

## 9. Open items: safeguard concerns Codex recorded (the meaning of the draft is not changed)

Each is copied from Codex's round, as written; the review's replacement texts stay intact. They are
for the confirmation blind review and the maintainer.

| Location | Open safeguard concern |
| --- | --- |
| **B1 and B5** | The `free` pattern includes `docs/engineering/log.jsonl`, so the classifier would accept edits or deletions that violate B5's append-only rule. It also classifies additions under `docs/plans/` by path alone, including a file whose purpose could be pre-registration or another protected record. B5's wording about exposed targets must still inherit item 4's **public-data** restriction, limits on new diagnostics, and every rerun approval. |
| **B3** | The exception for "the locked round's own commits" can admit a change inside the lock's code hash. "Emptied in the results commit" can also clear protection for another outstanding claim if locks overlap. The text leaves open how each claim stays protected until its own result and how a hash-changing commit follows the existing lock rules. |
| **B4 and B7** | B4 requires recorded-value tests "in that CI run" even for docs-only work whose run has no tests. Its CI shorthand also says `fast` outside `src/**`, although the current planner assigns `full` to workflows, `pyproject.toml` and `uv.lock` too. B7's job can report failure after a direct push, and its wording leaves open how the required evidence is checked before `main` moves, how the approval is verified against the final SHA after a rebase, and how a `phase` change is checked against the **authorized charter**, beyond checking that some phase is open. The existing exact-SHA full-CI gates for locks, tags, releases, acceptances and dependency changes still apply. |
| **B1, B6 and S4** | Guarded approval can be read as sufficient for changes to workflow or pre-commit pins, dependency cooldown configuration, command guards or other operational rules. The existing dependency rules cover Actions and hooks too. S4 narrows the current general blind-review rule and leaves safety, privacy, machine, deletion or dependency rules outside `CLAUDE.md` and `ROADMAP.md` exposed to adoption before blind review. B1 explicitly preserves blind review for the lane lists, while §5 bars the engineering lane from merging its own lane-rule change. The draft leaves open who merges such a rule change and how the standing protections apply to guarded changes. |
| **S1 and S2** | S1's "never … journaled" can be read to exclude Git or `gh` order receipts, or failed or abandoned scientific attempts that produced no case value. S2 protects evidence for a criterion, but "a slip is an erratum" and "failed scientific targets only" can be read to drop evidence of a breached stop or strip a standing limit from later results. v0.5.13's adopted label expressly carries the late records forward. Exemptions from accounting need to preserve order, provenance, coverage, failure records, and existing limits labels. |
| **S3** | The ban on a charter requiring "an approval of a first run" can be read to waive the independent first-run approval for third-party code. The ban on order proofs or blind reviews can likewise be read to exclude one already required by a standing rule. A one-line cap increase also leaves open whether approval must precede the affected work. |
| **S5** | The 20-round stop and the narrow list of fixes that go back to Codex are compatible with safeguards if required final and independent reviews still hold. The open case is a fix affecting order, hidden-data access, coverage or evidence without changing a rule, threshold or case list, or a budget reached before a required review. Neither the review budget nor a prior review supplies the missing evidence. |
| **S6** | Independent assessment can be read as permission to execute a dependent step after its precondition fails. In this checkout, #224 remains unmet and Part B remains blocked. Recording another criterion's status leaves the registered execution order and advancement conditions in force. |
| **S7-a** | The direct-commit option has no equivalent in the draft for B4's PR-linked review record or B7's "merge once section 2.2 holds." A commit-time classification alone does not supply those checks or the current local checks and end-of-round review. This is a question for the open choice. **B2** and **S7-b** introduce no separate safeguard conflict beyond the shared lane concerns above. |
