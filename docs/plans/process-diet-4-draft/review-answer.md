# Blind review: Process diet 4, item 8 (auto-close)

Reviewed: `process-diet-4-autoclose-draft.md` (SHA-256 `5ddec1de...3395b55`, checked) against the
repository at `c80110d5` (`CLAUDE.md`, `ROADMAP.md`, `.claude/commands/`, `scripts/lane.py`).
Read-only; nothing was changed, no network.

## Verdict: APPROVABLE_WITH_CHANGES

The idea is sound: with the scope list, an eligible phase holds no lock, verdict, acceptance or
public text, so the end-of-phase comment is a wait, not a check. As drafted, though, it has six
defects. Each has verbatim text in section 5; with all of it applied, the text can be adopted
without another review.

## 1. Does item 8 weaken a safeguard?

No item 7 safeguard (`CLAUDE.md:144-148`), non-negotiable rule (`CLAUDE.md:235-250`) or the
advance rule (`ROADMAP.md:27-43`) is removed: opening the next phase stays with the maintainer,
and the scope list excludes everything those rules protect. The gate rule (`ROADMAP.md:12-16`)
accepts `WEAKENED`; item 8 is stricter. "No LLM output is ever the final verdict"
(`CLAUDE.md:39-41`) is not breached, because an eligible phase has no verdict. But the draft
weakens or contradicts five texts:

- **B1. "Results are never tuned to pass a gate" (`ROADMAP.md:17-19`), through gate re-rolls.**
  Item 6 lets a review after fixes be "another fresh session" (`ROADMAP.md:66-67`). The builder
  launches the gate and reads its verdict. Without the maintainer's comment, nothing stops fixing
  and re-gating until one session says `SURVIVED`. The draft does not say that only the first gate
  counts.
- **B2. Item 5 (`CLAUDE.md:138-142`).** "Marks the report 'approved by rule (item 8)'" edits the
  report after the gate read it: the approved bytes are then not the gated bytes, and an approved
  record "is never edited".
- **B3. Item 3 (`ROADMAP.md:55-57`).** "the maintainer, who alone records a close" stays in force
  and the appended sentence contradicts it. The draft also never says an auto-close is a case (a)
  close, nor what happens after the time box expires.
- **B4. Item 1 (`CLAUDE.md:87-88`) and item 2 (`CLAUDE.md:102-104`).** "A charter ... never removes
  one of item 2" and "Keep all mandatory individual approvals": item 8 is exactly a charter-time
  removal of the report-approval stop. Both need an explicit exception. So does the header's
  "Apart from what items 1, 5 and 6 state, it relaxes no rule" (`CLAUDE.md:79-80`).
- **B5. The gate protocol (`.claude/commands/gate-review.md:82-84`)** says the review is saved
  "with the maintainer's approval". Evidence (ii) cannot exist without that approval unless item 8
  says so. The protocol is the gate's whole prompt (item 6), and changing it needs this blind
  review.

## 2. Deterministic or conduct?

| Condition | Checkable from | Kind |
|---|---|---|
| "auto-close: yes" in the charter approval | GitHub API (author, unedited, as `lane.py:523-528` checks) | deterministic |
| Report committed and pushed; SHA | git | deterministic |
| Gate stored with model, thread id, prompt, SHA; verdict line | `docs/gates/` | deterministic record of an LLM judgement |
| Gate is the phase's first and only one | `docs/gates/`, the phase log | partly conduct (an unstored session is invisible) |
| `ci_evidence.py <sha> --level full` | CI | deterministic |
| No open lock | `calibration/OPEN-LOCKS.json` | deterministic |
| No lock, dossier, dependency change, tag, release, `README` change | `git diff <open>..<close>` by path | deterministic |
| No rerun, no breach, no work beyond the charter, no third-party first run, no publication, no hidden-data read | the phase log and conduct | conduct |

Acceptable, because the project already accepts conduct rules with a stated threat model
(`docs/plans/process-diet-3-impl/limits.md`: mistakes, not a deliberate bypass), and the same
conduct binds today's maintainer-closed phases. The condition is that the conduct items are
written down as checked: the report must carry a table of the scope items with the check used,
so the gate reads it (N1 below makes this cheap).

## 3. Can an eligible phase produce something later work depends on?

Yes, in three ways the scope list does not cover:

- An exit criterion that is a **registered precondition** of later work (#224 before Part B;
  `CLAUDE.md:99-100`, `ROADMAP.md:93-94`). An auto-close would satisfy it with no human look.
- A **threshold, case list, specification or code** that a later lock or calibration then uses.
  Item 6's freeze review (`ROADMAP.md:72-74`) covers code and specifications, not a number or a
  list taken from the report.
- A **Zenodo draft** or other publication draft: the list excludes "publication", not the draft
  the maintainer later publishes.

The exclusion text is in B6 ("Limits of use" and the scope bullet).

## 4. Completeness: every place that must change

1. `ROADMAP.md:55-58` (item 3): replace the sentence (B3).
2. `ROADMAP.md` after line 74: insert item 8 (B6).
3. `ROADMAP.md:47-50` and `CLAUDE.md:31-33`, `75-77`: "Items 3 and 6" becomes "Items 3, 6 and
   8"; "The numbers 1 to 7" becomes "1 to 8"; add the amendment line (B4).
4. `CLAUDE.md:79-80`: "items 1, 5 and 6" (B4).
5. `CLAUDE.md:87-88` (item 1) and `102-104` (item 2): the exceptions (B4).
6. `CLAUDE.md:138-142` (item 5): no edit needed once B6 says the report "counts as approved".
7. `CLAUDE.md` after line 148: a stub for item 8 (B4).
8. `CLAUDE.md:162` (Two lanes, 2.1) and `scripts/lane.py:532-555`: a closing commit must cite a
   maintainer comment whose first line is `CLOSE-<PHASE-ID> <sha>`. An auto-close has none. The
   lanes are on hold (`ROADMAP.md:99-102`), so this does not block adoption, but item 8 must say
   it is unusable under an enforced lane check that does not accept it (in B6).
9. `.claude/commands/gate-review.md:82-84` (B5) and `.claude/commands/next-phase.md:20-23`
   ("Propose, for approval, the closing change"; N2).
10. Unchanged and consistent: "Every phase ends with a gate" (`ROADMAP.md:12-16`), the advance
    rule and its amendment, `CLAUDE.md:17-21`, Working mode item 3 (`CLAUDE.md:406-418`; the
    notice is a comment in the existing phase issue, not a new announcement issue).

## 5. Blocking items, with text to apply verbatim

**B3. `ROADMAP.md`, item 3.** Replace "Expiry closes nothing and advances nothing: the phase waits
for the maintainer, who alone records a close under case (a), (b) or (c) of the 2026-11-21
amendment, as written in "How phases work"." with:

```text
Expiry closes nothing and advances nothing: the phase waits for the maintainer, who alone records a close under case (a), (b) or (c) of the 2026-11-21 amendment, as written in "How phases work"; the one exception is an auto-close under item 8, a case (a) close that the agent records, and only before expiry.
```

**B6 (with B1, B2 and question 3). `ROADMAP.md`, after item 6, insert in place of the draft's
section 2:**

```text
  - **8. Auto-close.** A phase closes under case (a) of the 2026-11-21 amendment without the
    maintainer's end-of-phase comment only when every condition below holds; otherwise every stop
    of item 2 applies as written. In doubt, the phase is not eligible.
    - **Eligibility, fixed at the charter's approval.** The charter says "Auto-close: requested"
      and that the phase is solely exploratory as item 6 defines it, and none of its exit criteria
      is a precondition that a charter or an earlier decision registered for later work. The
      maintainer's comment that approves the charter says "auto-close: yes" and is not edited.
      Without both, the phase is not eligible. No amendment makes a phase eligible, and an
      amendment that changes an exit criterion after any result of the phase is known ends
      eligibility.
    - **Scope, checked at close.** From its opening to its close the phase had no lock, drand
      checkpoint, dossier, scientific verdict, scientific acceptance, infeasibility record or
      limits label; no adoption, change or freeze of a rule, threshold, case list, specification
      or battery version that a lock, a calibration or a published result uses, and no change of
      a rule or threshold in `src/`; no rerun, dependency change, first run of third-party code,
      separately mandated review, tag, release, publication or draft of a publication, deletion
      outside `.cache/`, work beyond the charter, or change to public text (the root README, the
      site, a release, an announcement); and its time box has not expired. Any of these ends
      eligibility from that moment, and the normal end-of-phase stop applies.
    - **Evidence, checked at close.** (i) The phase report is committed and pushed, and lists each
      scope condition above with the check used. (ii) The binding independent gate of item 6, a
      fresh session on a clean checkout of the pushed SHA that holds the report, returns
      `SURVIVED` with every exit criterion MET, and it is the first and only gate session of the
      phase: a gate session that returns anything else, or ends without a verdict, ends
      eligibility, and no review after fixes restores it. The agent stores the review as item 6
      says; in an eligible phase that needs no approval. (iii)
      `scripts/ci_evidence.py <sha> --level full` passes on that SHA. (iv) No stop of item 2 is
      pending, and no stop, rerun approval, pre-registration order or hidden-data rule was
      breached. (v) `calibration/OPEN-LOCKS.json` lists no claim.
    - **Effect.** The agent records the close in `ROADMAP.md` with the label
      `'closed; gate SURVIVED (auto-close)'`, "under the advance rule, case (a), by item 8", the
      charter-approval comment, the gate's record, the gated SHA and the report's SHA-256, and
      posts one notice in the phase issue whose first line is `AUTO-CLOSE-<PHASE-ID> <gated sha>`.
      The notice is not an approval and stands in for none. The report file is not edited: from
      the close commit it counts as approved for item 5 and is corrected only by a separate dated
      file. While the lane checks are in force, an auto-close is used only once `scripts/lane.py`
      accepts its closing commit; the check is never bypassed.
    - **Limits of use.** Every output of an auto-closed phase stays `exploratory`. None is a
      precondition, a threshold, a case list, a frozen input or evidence for a lock, a
      calibration, an acceptance, a verdict, an infeasibility record or public text. Such a use
      needs the maintainer's own approval of that output at the stop where it is used, and the
      freeze review of item 6 where that applies.
    - **What stays with the maintainer.** Opening the next phase; every stop of item 2 that the
      phase reaches; any gate other than that first `SURVIVED`; any close under case (b) or (c)
      of the 2026-11-21 amendment. The maintainer may void an auto-close or record a dated
      correction of it at any time; neither changes an earlier verdict.
```

**B4. Cross-references.**

`CLAUDE.md`, item 1, after "A charter adds stops and never removes one of item 2 or a safeguard of
item 7.", insert:

```text
The one exception is the phase report's approval, under ROADMAP.md, item 8.
```

`CLAUDE.md`, item 2, after "Keep all mandatory individual approvals, pre-registration checkpoints
and phase-specific stops.", insert (and drop the draft's parenthesis):

```text
The one exception: the approval of the phase report is replaced by ROADMAP.md, item 8, when every condition of an auto-close holds.
```

`CLAUDE.md`, after item 7, insert:

```text
8. *Auto-close: in ROADMAP.md, "How phases work".*
```

`CLAUDE.md:79-80`: replace "Apart from what items 1, 5 and 6 state" with "Apart from what items 1,
5, 6 and 8 state".

`CLAUDE.md:31-33` and `75-77`, `ROADMAP.md:47-49`: replace "items 3 (time box) and 6 (gate)" /
"items 3 and 6" / "Items 3 and 6" with the same words plus "and 8 (auto-close)" / "and 8"; replace
"The numbers 1 to 7" with "The numbers 1 to 8"; after each "It is amended by Process diet 3 ..."
line add:

```text
It is amended by Process diet 4 (item 8, auto-close; items 1, 2 and 3), for phases whose charter is approved after its adoption is recorded.
```

**B5. `.claude/commands/gate-review.md:82-84`.** Replace "must save it, with the maintainer's
approval, to" with:

```text
must save it, with the maintainer's approval (not needed in a phase eligible under ROADMAP.md, item 8), to
```

## 6. Non-blocking

- **N1.** Add a small script (`scripts/autoclose_check.py <phase> <sha>`) that tests the
  deterministic rows of section 2 and writes a JSON record cited by the notice. Engineering work,
  no rule text.
- **N2.** `.claude/commands/next-phase.md:20-23`: add "unless the phase auto-closes under
  ROADMAP.md, item 8".
- **N3.** `CLAUDE.md:162` and `scripts/lane.py:532-555`: before the lanes reopen, accept a closing
  commit whose trailer cites the charter-approval comment containing "auto-close: yes" and whose
  notice begins `AUTO-CLOSE-<PHASE-ID>`. The lane lists are a rule (`CLAUDE.md:167`), so that
  change needs its own blind review.
- **N4.** Expect few eligible phases: v0.5.14 (Zenodo record, maintainer-approved products) and
  v0.5.15 (README text) would both have been ineligible, and neither gate returned `SURVIVED`.
  The rule is safe partly because it is narrow; the maintainer should know the saving is small.
- **N5.** The draft's "Applies to phases whose charter is approved after the adoption is
  recorded" is correct and is carried in B4's amendment line.
