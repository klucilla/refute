# Confirmation blind review: `docs/plans/process-diet-3-draft.md`

Reviewed at `50049987af116d4511c2a2525a8b65d5f1408f08`; the draft's SHA-256 is `d412c80a…6509`, as in the brief. Read-only: scripts only in `/tmp/rev3`, nothing written to the repository or GitHub. "D:n" is line n of the draft, "P:n" line n of `two-lanes-proposal.md`.

## 1. Verdict

**`APPROVABLE_WITH_CHANGES`.** The draft carries B1 to B7 and S1 to S6 word for word, and all six line anchors are right. It is not adoptable as it stands, though: there is no single adoptable text, one rule is circular (B6's trailer), one ordering lets a guarded change through unapproved, and the `free` list reaches sandbox scripts, byte-for-byte records and golden values. With the replacement texts below applied verbatim in one consolidated text, no safeguard of Process diet 2, item 7, is weakened, and no second blind review is needed (precedent: Process diet 2 was adopted "as the final text of its blind review", `CLAUDE.md:61-62`).

## 2. Blocking items

**K1. No single adoptable text, no location for the lane rule, no applicability clause (D:20-21, D:178).**
- D:20-21 adopts the proposal "as written, with the replacements below", so the rule is spread over three files.
- No line says where sections 2.1 to 2.3, "Open locks" and B5's row go in `CLAUDE.md`. B6 needs that location: "a test compares its lists with the adopted text" (D:65-66).
- Dangling references remain: P:120-121 and P:128 cite "section 2.1, items 1 and 2 / item 4", which B1 removes; P:124 cites `verify_locked_tags.py` "in section 2.2", which B4 removes.
- There is no applicability clause. v0.5.14 is open under a charter with caps (`ROADMAP.md:76-83`), and S1 says "no charter may require it".

Replace D:20-21 with:

> The adopted text is one file, `docs/plans/process-diet-3-final.md`, holding the literal diff to `CLAUDE.md` and `ROADMAP.md`. The lane rule (the table, sections 2.1 to 2.3, "Open locks" and the run rule of B5) becomes a new section `## Two lanes` in `CLAUDE.md`, directly after "Exploratory and confirmatory work"; rows 1 to 6 of the proposal's section 3 and S1 to S6 go to the lines named. The proposal's sections 1, 5 and 6 are not rule text and are not copied.
> **Applies** to phases opened after its adoption is recorded; v0.5.14 keeps the rules it was opened with. Labels, verdicts and records already adopted stay as written. The engineering lane and guarded changes may be used only from the commit that `ROADMAP.md` records as completing the implementation (`scripts/lane.py` and its tests, `calibration/OPEN-LOCKS.json`, the commit-time check and the `lane` job), with `scripts/ci_evidence.py <sha> --level full` on it. Apart from what this text states, it relaxes no rule; in doubt, the existing rule applies.

**K2. B6 is circular: a commit cannot carry the id of the comment that approves its own SHA (D:62, with D:48).**
- The approval cites the head SHA; the trailer needs the comment id; B4 makes that same commit `main`'s tip by fast-forward.
- Adding the trailer changes the SHA that was approved and tested.

Replace the first sentence of 2.3 (D:62) with:

> A `guarded` change is engineering-lane work with one more condition: the maintainer approves the exact content in the issue, citing the tree SHA of the pull request's head (`git rev-parse <head>^{tree}`); the trailer `Lane-Approval: <comment id>` is then added to the head commit by amending its message only, and the CI evidence of section 2.2 is taken on that amended commit. The `lane` job reads the comment and fails unless the landed commit's tree is the approved one; a rebase that changes the tree needs a new approval.

**K3. "Strictest class" lets a guarded path through unapproved (D:29 against D:70).**
- D:29 gives a change the strictest class, `phase` > `guarded`. A commit that edits `.github/workflows/ci.yml` and adds one file under `docs/validation/` is then `phase`, allowed whenever a phase is open.
- D:70 reads per path, so the two texts disagree.
- Per-path approval without a phase route would cost: in the v0.5.13 window `ROADMAP.md` changed in 15 commits, 13 of them phase commits (my simulation of B1 over 376 commits: 343 phase, 26 free, 7 guarded).

Append to 2.1, after "Any error gives `phase`.":

> The class only orders the checks; the conditions add up per path. Every `guarded` path in a commit needs the `Lane-Approval` trailer, whatever else the commit touches, and every `phase` path needs an open phase. In a commit of an open phase the trailer may cite the maintainer's approval of the charter, of a stop or of the phase report, when that approval covers the edit (for example a status record in `ROADMAP.md`).

**K4. The `free` list reaches safety scripts, records and recorded values (D:30-32).**
- `scripts/**` is free. That includes `scripts/vm/**`: the JEA endpoint module, `proxy-seed/allowlist.txt`, `isolation/`, and `launch-paper.sh`, which `CLAUDE.md:355-356` names as an approved `sudo -n` script.
- Also free: the affinity launchers, and three scripts `ci.yml` runs that do not match `scripts/ci_*.py` (`check_interpreter.py` at ci.yml:133, `junit_counts.py` at ci.yml:179).
- `docs/maintenance/**` is free, yet `.pre-commit-config.yaml` keeps `docs/maintenance/cache-archive-2026-11-24/(a|b)/` as byte-for-byte records.
- `tests/**` is free, yet `tests/v0513_sc3_golden.json`, `_goldens.json`, `_freeze.json` and two more JSON files sit outside `tests/fixtures/`.
- B6 calls the lane's tests guarded (D:65), but the guarded list names only `scripts/lane.py`.
- `docs/engineering/log.jsonl` is free, so B5's "append-only" is unenforced.

In D:30, replace "`tests/**` and `scripts/**` except those named below; `docs/cli.md`, `docs/testing/**`, `docs/maintenance/**`," with:

> a `.py` file added or modified under `tests/`, except those named below; a file **added** under `scripts/` outside `scripts/vm/`; `docs/cli.md`, `docs/testing/**`; a file **added** under `docs/maintenance/`;

In D:31, after "`tests/fixtures/**`," add: "every other file under `tests/` that is not a `.py` file,".

In D:32, after "`tests/conftest.py`," add:

> `tests/test_lane*.py`, `tests/test_command_guard.py`, `tests/test_commit_checked.py`, `tests/test_ci_*.py`, `tests/vm/**`, a deleted or renamed test file, every existing file under `scripts/` not named as `phase`, a modified or deleted file under `docs/maintenance/`,

Append to B5's row (D:56):

> The `lane` job fails a change to `docs/engineering/log.jsonl` whose old content is not a prefix of the new. Each `before` entry names its targets and the committed record that exposed each.

**K5. A charter cannot be revised before its phase opens (D:31 with D:70).**
- A modified file under `docs/plans/` is `phase`, and B7 refuses a `phase` path outside an open phase.
- Process diet 2, item 1, has the charter committed and approved before work starts (`CLAUDE.md:71-73`), so before the phase is open.

Append to B7's text (D:70):

> Outside an open phase, a modified file under `docs/plans/` passes with the `Lane-Approval` trailer. A failed `lane` job on `main` is a stop: the commit is reverted by a new commit before any other work.

**K6. Section 5's last paragraph contradicts B6 and B1 (D:140 against D:62, D:33).**
- "The engineering lane never merges a change to its own lane rule", yet B6 makes `scripts/lane.py` "engineering-lane work with one more condition".
- "A dependency change stays a confirmatory-lane step", yet `pyproject.toml`, `uv.lock`, `.github/**` and `.pre-commit-config.yaml` are `guarded`.

Replace the last two sentences of D:140 with:

> A `free` change never changes the lane rule or its enforcement; such a change is `guarded`, and its rule text needs a blind review first. Guarded approval replaces no standing rule. A dependency change (a third-party package, a pre-commit hook revision, a GitHub Actions pin, the cooldown setting) stays planned in a phase before its lock, with the 7-day cooldown and `scripts/ci_evidence.py <sha> --level full`; that phase's approval is its `Lane-Approval`. The agent merges a `guarded` change only with the approval of section 2.3.

**K7. The S texts need the limits Codex recorded.** The exact additions are in section 3 below (B3, B4, S1 to S6). Each is one or two sentences and removes nothing the review saved.

## 3. Open items of section 9

- **B1 and B5: resolved by K4**, plus one word in B5: "or **public** targets already exposed". Additions under `docs/plans/` by path alone are not a real risk: a lock or selection output lives under `calibration/**`, which is `phase`.
- **B3: real risk, small.** The exception does not weaken the lock (the code hash still gives `TAMPERED`, `codehash.py:3-8`), but "emptied" unprotects an overlapping claim. Replace "emptied in the results commit" with "its entry removed in that claim's results commit". Replace "except the locked round's own commits" with "except a commit that carries `Open-Lock: <claim id>` for a listed claim; such a commit is confirmatory work under the lock rules, and a change inside the code hash still makes that claim `TAMPERED` and needs a recorded re-lock".
- **B4 and B7: resolved by text.**
  - In B4, delete the parenthesis "(`full` when it touches `src/**`; `fast` otherwise; none for a docs-only change)". `ci_plan.py:57-58` also gives `full` for `calibration/`, `.github/workflows/`, `pyproject.toml` and `uv.lock`.
  - In "Records unchanged", add "when that run has test jobs".
  - Add "The exact-SHA `--level full` gates for locks, tags, releases, acceptances and dependency changes are unchanged."
  - The final-SHA concern is K2; the after-the-push failure is K5.
  - The check against the authorized charter stays with the gate review; code checks only that a phase is open.
- **B1, B6 and S4: real risk; resolved by K6 and this S4 text.** Replace S4's first sentence up to "uses." with: "A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or `ROADMAP.md`, for a change to a safety, privacy, machine, deletion or dependency rule or to the gate-review protocol wherever it is written, and for a change of a rule or threshold that a lock, a calibration or a published result uses." Append: "That freeze review precedes the first lock that uses it."
- **S1: real risk on failed attempts.** Replace "those that read scientific data or emit a case value" with "those launched to download or read scientific data or to emit a case value, including failed and abandoned attempts". Append: "This removes no order proof, lock, hash, approval or provenance record."
- **S2: real risk.** Append: "A breach of a stop, of rerun approval, of pre-registration order or of a hidden-data rule is never a slip: it is reported as a breach, and the result it touches is not evidence. Labels already adopted stay as written and are still carried."
- **S3: real risk on the third-party first run.** Append: "This limits what a charter adds; it removes nothing a standing rule requires: the stops of item 2, rerun approval, the first run of third-party code, a blind review of a rule change. A cap is raised before the work it covers."
- **S5: resolved by text.** Append: "The round's final review (Working mode, item 2), the gate and any review a standing rule requires are outside the budget and are never skipped because it is reached. A fix that touches order, hidden-data access, coverage or evidence also goes back."
- **S6: resolved by text.** Append: "What may still run is fixed in the charter before results are known. Assessment is not execution: a precondition that a charter or an earlier decision registered (#224 before Part B) stays."
- **S7-a: resolved, and I recommend it.** Text: "A `free` change is a direct commit under Working mode (v0.3), items 1 and 2, unchanged (ruff, the affected tests, one push per batch, the round's one Codex review), with the lane check in `scripts/commit_checked.py`. Section 2.2 and pull requests apply to `guarded` changes only; the labels of section 2.2's last bullet apply to every experimental feature." This equals today's checks for the same paths. S7-b's pull request for `free` paths cannot be enforced anyway: `protect-main` has only `deletion` and `non_fast_forward` (`gh api …/rulesets/24791706`).

## 4. Non-blocking items

- **`src/refute/cli.py` as `free`.** It is a thin wrapper, but it holds the `verify` refusal of `prepare-inputs` (cli.py:118-121) and the calls to `create_lock`, `seal` and `execute_run`. Acceptable with B3 and the recorded-value tests; the round's Codex review should read every `cli.py` diff.
- **Edits for coherence after adoption:**
  - `CLAUDE.md:52`: "A blind review only for rule changes" becomes "… (as ROADMAP.md, item 6, defines them)".
  - Working mode, item 3: add a bullet "a `guarded` change (Two lanes, section 2.3)".
  - Working mode, item 1: its first sentence gets "for confirmatory-lane work and `free` changes".
  - The Process diet 2 header (`CLAUDE.md:66-69`, `ROADMAP.md:35-40`): add "amended by Process diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger)". No Process diet 2 item becomes obsolete.
- **"A phase is open" needs a machine-readable form.** `scripts/lane.py` can parse the first line under `## Current phase`; a test should pin both forms.
- **The `lane` check belongs in the `plan` job**, so that `CI: order-proof` runs stay without a test job.
- **`CHANGELOG.md`, `docs/engineering/` and `src/refute/experimental/` do not exist yet.** Creating the last one changes the code hash, so it waits until first use and for an empty open-locks list.
- **Codex's faithfulness finding stands.** My script matched all 12 quoted blocks and the three inline texts after whitespace normalization.

## 5. Adoption path

**Before the comment:** the agent writes `docs/plans/process-diet-3-final.md` (an added file), which is the draft plus sections 2 and 3 above, verbatim, as a literal diff. One Codex round checks faithfulness only.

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

## 6. What I checked and did not check

**Checked:**
- the draft, the proposal, the earlier review, its record, and Codex's prompt and answer, all in full;
- fidelity by script (`/tmp/rev3/fid.py`);
- `CLAUDE.md` lines 40-125 and 276-365, and `ROADMAP.md` lines 1-110, for the six anchors;
- `scripts/ci_plan.py` (lines 1-140), `scripts/ci_evidence.py` (header and `evaluate`), `scripts/commit_checked.py` (header), `codehash.py` (lines 1-90), `cli.py` (lines 100-260), `.pre-commit-config.yaml`, `.claude/settings.json`, and the script references in `ci.yml`;
- the tracked files under `scripts/`, `tests/` and `docs/maintenance/`;
- a simulation of B1's classifier over the 376 commits since 2026-11-27 (`/tmp/rev3/lane_sim.py`);
- the `protect-main` ruleset, and item 6 of comment 7291597965;
- the one-account limit (`docs/reports/v0.5.13-report.md:437-439`).

**Not checked:**
- no test, `refute` command or CI run was executed;
- I did not audit each test file or `src` module for the lists;
- I did not verify that the `lane` job can read issue comments with the workflow's token;
- I did not recount the v0.5.13 figures of the draft's section 6;
- I did not read the v0.5.14 charter;
- whether a lock is open rests on `ROADMAP.md` and the pause record only;
- no web source was needed or read.

**Rules that rest on conduct only:**
- an engineering run reads no hidden or unexposed data;
- no public text cites an engineering number;
- the approval's author (one GitHub account);
- what counts as a "scientific execution" (S1);
- which fixes go back to Codex (S5);
- whether an approval "covers" a `ROADMAP.md` edit (K3).

All of these are conduct today as well, and each leaves a record a gate review can read; I find that acceptable. Everything else is checkable by `scripts/lane.py`, its tests, the `lane` job or a stored record.

Nothing in this report comes from the user's memory.
