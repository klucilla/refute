# General audit of 2026-12-08, A3 (process): the answer, English translation

Translated by the agent from [`A3-answer.md`](A3-answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `0b2db23e96ae076059d373f15b473b5b8bbc7218425ceed0adbe89de5e04814e`). The original
prevails. Findings are inputs, not decisions (DECISIONS-2026-12-08, #218 comment 7505499448,
item 1); not a verdict of Refute, not a rerun. Numbers, paths, links and code are copied as written;
decimal commas become decimal points and the thousands separator "." becomes ",".

---

VERDICT: the scientific safeguards are intact, but the process costs much more than it protects: in
16 days it produced 415 decision comments and 15 closed phases, with 1 gate SURVIVED and no
confirmatory measurement of #224.

## Findings

**P0. The current pattern of stops makes the next confirmatory phase (`replicate`) unworkable; do
not open it without changing the charter's mould.**
- Evidence: v0.5.19 spent 27 Codex rounds (20 on the lock alone), about 1,156,000 Fable tokens and
  about 15 approval comments in 37 h, and ended with "a frozen package and no measurement"
  (`ROADMAP.md` 185-213; `docs/reports/v0.5.19-report.md` 69).
- The Codex budget was amended from 20 to 30 and the 7-day deadline extended to 2027-02-21 (#218,
  comment 7388615839, item 6).
- v0.5.13 had 163 comments, about 819 thousand characters, 357 commits (2 in `src/`), 10 amendments
  to the charter, and closed with gate REFUTED.
- Why it matters: three rounds of #224 without measuring anything. The same mould applied to a third
  party's claim (TYC 7188-1606-1), with a right of reply, repeats the result.

**P1. The approvals do not distinguish the maintainer from the agent.**
- Evidence: the 415 comments of #218 and the 2,009 commits have the same author, `klucilla`. Issue
  #228, item 3, already says that the gate "cannot tell... the maintainer's decision from the
  agent's text"; it has been open since 2026-11-26, with 0 comments.
- The approval check uses "author klucilla, unedited, exact first line" (comment 7388615839,
  item 4), which does not tell the two apart.
- Why it matters: every mandatory stop rests on a record that the agent itself can write. That
  protection is missing.

**P1. The stops work as relay, not as human review.**
- Evidence: on 2026-11-27, decisions of about 5,500 characters arrived 4 to 7 minutes after stop
  reports of 5,000 to 7,000 characters (for example 7219034361 at 13:04 and 7219180143 at 13:11;
  7223561536 at 16:41 and 7223634913 at 16:45).
- The blocks go from A to DY, about 125 in 10 days, drafted by the "adviser" and pasted by the
  maintainer.
- The "adviser" runs gates, blind reviews and consults, but does not appear in `CLAUDE.md`
  (0 mentions); Working mode, item 5, says that the "second agent" is Codex.
- Why it matters: the cost is the maintainer's latency ("I don't want to keep approving",
  `docs/plans/process-diet-4-draft/`). The real control belongs to another model, whose role is not
  written down.

**P1. The gate has lost its consequence.**
- Evidence: of the 14 phases closed after the amendment of 2026-11-21 (v0.5.6 to v0.5.19), 9 closed
  "with declared limits", 8 of them with gate REFUTED; 4 WEAKENED; 1 SURVIVED (`ROADMAP.md`
  665-691).
- Item 6 says "a REFUTED gate closes nothing" (`ROADMAP.md` 66), but case (c) closes right after.
- The limits labels accumulate: v0.5.19 carries four, literal (`ROADMAP.md` 229-236).

**P1. Contradictory rules, or rules not followed.**
- Codex "up to three for a lock" and a budget of "default 20" are in the same paragraph of
  `CLAUDE.md` (Process diet); the practice was 20 lock rounds.
- "WEAKENED with every issue tracked as a GitHub issue" (`ROADMAP.md` 16) became comments in #59
  ("v0.3 follow-ups", 82 comments, 118 thousand characters), which cannot be tracked one by one.
- "The phase issue" is #218, whose title is the pause of the v0.5 line, used by 16 phases.
- The 7-day time box limits nothing: the median duration of the phases is about 12 h.
- The 0.5.20 release was done "engineering, outside a phase", with commits in `src/` (`0d54657c`,
  `d1336595`) and the lanes on hold; the text only allows this after activation.
- In v0.5.21, a presentation phase, there were already 4 comments by the maintainer on the first day
  (OPEN, STOPA, STOPPT, PUBTEXT), including an approval under the rerun rule to render again HTML
  pages of synthetic data (7458443650, item 2). The consult of 12-05 foresaw about 8 in six weeks.

**P1. The "diets" fattened the text, and the third left dead weight.**
- `CLAUDE.md` had 270 lines on 2026-11-20 and has 498 today (5,793 words).
- The "Two lanes" section has 40 lines and 1,177 words, and is not in force (PD3-HOLD, 7311276904).
- `scripts/lane.py` (1,192 lines) and `tests/test_lane.py` (1,346 lines) only report, after
  5 correction rounds and 13 recorded limits (`docs/plans/process-diet-3-impl/limits.md`).
- Two reforms were rejected after blind review (diet 4 and proportionality), and the reorganization
  of `CLAUDE.md` received `CHANGE_OF_MEANING`.

**P2. Cost of record-keeping.**
- Of 830 commits since 2026-11-20, 12 touch `src/`.
- `docs/validation` has 4,766 files (376 MB) and `docs/plans` 977; `src/` has 130.
- Each gate produces 4 files (prompt, record, review in Portuguese, translation).
- Charters of 147 to 150 lines press against the cap of 150.

**What the work produced in the period:** battery v5 in software (not calibrated), the F1 note with
its Zenodo record, `refute demo`, the 0.5.20 release and the v0.5.6 showcase.

## Improvements designed

1. **"3 stops" charter mould** (no rule change; 1 agent block). New file:
   `docs/plans/charter-template.md`.
   - Stops: opening; lock (if any); closing, together with the public text and the report.
   - Reruns named in the charter already, as item 1 of diet 2 allows (re-rendering, re-execution
     after a correction that changes no rule).
   - No `src/` stop in a phase without a lock.
   - 5 Codex rounds per lock, with no budget amendment. Kill criterion: without `APPROVABLE` at the
     5th round, record "not run" and close.
   - Deadline in real days (2 to 3), with no extension for long waits.
   - Check: a test that counts the stops and caps declared in the charter.

2. **Separate the identities** (2 h of the maintainer, 1 agent block).
   - The agent comments through a GitHub App or a service account; approvals stay only with
     `klucilla`, through the browser.
   - `verify_comment.py` rejects a different author and an edited comment.
   - Closes #228, item 3.
   - As a tool and a charter clause, it changes no rule; written into `CLAUDE.md`, it requires a
     blind review.

3. **Trackable backlog** (1 block). One issue per "important" gate finding, with the label
   `gate-finding`; #59 becomes an index. One issue per phase, and #218 is closed as a record. This
   is complying with the existing rule.

4. **Single consolidation of the rules** (requires a blind review; 2 blocks, 1 review, 1 correction
   round; if it is not approvable, abandon it).
   - Keep intact: pre-registration and order by push, locks and hash, deterministic verdicts and
     their vocabulary, zero coverage = `INCONCLUSIVE`, never submit automatically, right of reply,
     privacy, machine, deletion, dependencies with cooldown, rerun approval in confirmatory work,
     hidden data.
   - Merge: diets 1, 2 and 3 into a single section, with a single rule for Codex rounds.
   - Remove from `CLAUDE.md`: "Two lanes", which goes to `docs/plans` as a record; `lane.py` stays
     as a report only.
   - Write: the role of the adviser; engineering release outside a phase; rerun does not apply to
     synthetic demonstration data.
   - Method: a sentence-by-sentence table (keep, merge, remove), to avoid another
     `CHANGE_OF_MEANING`.

5. **Gate with consequence** (requires a blind review; may go into item 4). A REFUTED gate in a
   phase without a lock blocks the release or the public text until the correction. The limits label
   becomes an identifier in `docs/LIMITS.md`, instead of literal chains.

6. **Gates in plain English** (P2; it touches the gate protocol, so it requires a blind review).
   Eliminates the translation files.

## Next steps (2 to 4 weeks)

1. Close v0.5.21 with a single final stop (criterion 4 and report together).
2. Before the `replicate`: items 1 and 2 above (charter mould and separate identities).
3. Open the `replicate` with this mould and measure: number of maintainer comments (target 3 or
   fewer) and Codex rounds (target 5 or fewer per lock).
4. Item 3 (backlog) in parallel, as maintenance.
5. Only after a phase has run in the mould: the consolidation (item 4), with one blind review and a
   closed budget.
6. Do not reopen the lanes or create a "diet 5" before that.

## What I did not verify

- Who physically typed each comment (the API does not show it). The separation by short tokens
  since 11-28 is my inference.
- The counts per phase come from a regex classifier and from windows between comments; they are
  approximate, about ±10%.
- Codex rounds of the phases before v0.5.15 and the token costs: I used what the reports declare,
  without recounting.
- I did not run tests or `refute demo`; there is no `.venv` in this clone.
- I did not read in full the 21 blind-review folders or `docs/STATUS.md`.
- I did not use external facts from the web.
- Out of scope, in one line: the 0.5.20 numbering is a release without a phase in the ROADMAP, which
  confuses the reader.

## Sources (read on 2026-12-08)

- `/home/claude/refute` at `71b0a1a2`:
  - `CLAUDE.md`
  - `ROADMAP.md` (lines 6-142, 144-236, 646-691)
  - `docs/reports/v0.5.15-report.md` to `v0.5.19-report.md`
  - `docs/plans/proportionality-rule-draft.md`, `proportionality-review/RECORD.md`,
    `proportionality-codex/README.md`
  - `docs/plans/process-diet-4-draft/`
  - `docs/plans/process-diet-3-impl/limits.md` and `hold-comment-7311276904.md`
  - `docs/plans/claude-md-reorg/decision-2026-11-26.md`
  - `docs/plans/strategy-2026-12-05/` and `consult-2026-12-06/`
  - charters v0.5.10 to v0.5.21
  - `scripts/lane.py`, `scripts/commit_checked.py`, `.github/workflows/ci.yml`
  - `git log`
- GitHub, REST API, read only:
  - https://github.com/klucilla/refute/issues/218 (415 comments; ids cited above)
  - https://github.com/klucilla/refute/issues/59
  - https://github.com/klucilla/refute/issues/228
  - list of open issues and CI runs of `main` (last: `71b0a1a2`, success, 2026-12-07)
- User's memory: no information from the memory was used as a fact in this report.
