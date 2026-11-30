# Blind review: `docs/plans/two-lanes-proposal.md`

Reviewed at `451e93a92416f56eff4cd39d2e40923b7c89062c`. The SHA-256 of the proposal (`5058820f…38b9`) and of `CLAUDE.md` (`c92a3157…f27d`) match the brief. Read-only; nothing written outside `/tmp/rev` scripts. "P:n" means line n of the proposal.

## 1. Verdict

**`APPROVABLE_WITH_CHANGES`.** The proposal relaxes no safeguard on purpose, and its "what never changes" list (P:83-115) is complete against Process diet 2, item 7. But its lane rule is default-allow with an incomplete path list, so engineering work can reach verdict-bearing code, and three of its checks cannot work as written. It also would have moved almost nothing of v0.5.13: that phase's cost came from the per-call meter, the accounting criterion, charter-added stops and blind reviews of unfrozen code, none of which the proposal touches.

## 2. Blocking items

**B1. The classifier is default-allow, and its list is incomplete (P:38-55).**
- "Everything else is engineering" (P:54) contradicts "In doubt, the confirmatory lane" (P:36). Only a default-deny list makes that sentence enforceable by code.
- Unguarded today, by a static import closure of `src/refute` (my script): `packs/tess/battery.py` imports `detrend`, `events`, `params`, `power`, `rednoise`, `types`, `calib05/values`, `core/reproduce` and `core/sensitivity`. None is on the list.
- Also unguarded: `packs/tess/adapter.py` (which cadences are read), `packs/tess/holdout.py`, `core/seal.py`, `core/dossier.py`, `core/hashing.py` (imported by `codehash.py:17`), `drand.py`, all of `packs/ml/**` (paper verdicts), `.github/**`, `.claude/hooks/command_guard.py` and `.gitattributes`.
- "Every module that defines a battery version (1 to 5) or its parameters" (P:43) is not a path. Version 5 is wired through shared files: `params.py:413-446`, `pipeline.py`, `inconclusive.py`. Only `screen_d5.py` is version-5-only.
- `.cache/frozen/**` (P:44) is git-ignored (`.gitignore:16`), so it can never appear in a diff.
- Items 3 and 4 (P:50-52) describe behaviour and future text, not a diff. No code can check them.
- The recorded-output backstop (item 2) is narrow: `tests/baseline_code_v0511.py:11-18` covers synthetic plans of versions 1 to 4 on two scenarios. A loader or detrender change on real data passes it.

Replacement for P:33-55:

> ### 2.1 Which lane a change belongs to
> `scripts/lane.py` decides from the paths a commit range touches (added, modified, deleted, renamed: both names), and from nothing else. Each path gets one class; the change gets the strictest: `phase` > `guarded` > `free`. A path matching no pattern is `guarded`. Any error gives `phase`.
> - **free:** `src/refute/cli.py`; `src/refute/packs/tess/plots.py`; `src/refute/experimental/**`; `tests/**` and `scripts/**` except those named below; `docs/cli.md`, `docs/testing/**`, `docs/maintenance/**`, `docs/backlog/**`, `docs/engineering/**`; `CHANGELOG.md`; a file **added** under `docs/plans/`.
> - **phase:** every other path under `src/refute/`, except `src/refute/__init__.py`; `calibration/**`; `docs/validation/**`, `docs/gates/**`, `docs/reports/**`; a modified or deleted file under `docs/plans/`; `tests/fixtures/**`, `tests/baseline_code*.py`, `tests/test_v0511_identity.py`, the files of `RECORDED_VALUE_TESTS` in `scripts/ci_plan.py`, `tests/test_lock_compat.py`, `tests/test_canonical_lock.py`, `tests/test_codehash.py`, `tests/test_holdout*.py`; `scripts/verify_locked_tags.py`, `scripts/lock_compat_snapshot.py`.
> - **guarded:** everything else. Among it: `src/refute/__init__.py`, `pyproject.toml`, `uv.lock`, `.github/**`, `.claude/**`, `.gitattributes`, `.python-version`, `.pre-commit-config.yaml`, `scripts/lane.py`, `scripts/ci_*.py`, `scripts/commit_checked.py`, `tests/conftest.py`, `README*.md`, `CITATION.cff`, `.zenodo.json`, `LICENSE`, `docs/sources/**`, `CLAUDE.md`, `ROADMAP.md`.
> No module outside `src/refute/experimental/` imports from it; a test checks this. A change to `uv.lock` or `pyproject.toml` that alters any third-party package, version, hash or marker is a dependency change and follows the dependency rules. The three lists are a rule: changing them needs a blind review.
> **Conduct rules, not checkable from a diff:** an engineering-lane run never reads data that a lock, a holdout or a hidden window protects, nor a target not yet exposed; and no public text cites an engineering-lane number as a result.

I checked that these patterns exist at `451e93a`. I did not audit each `src` module; that is why the default for `src` is `phase`.

**B2. Unfrozen battery work: the table and the list disagree (P:28 against P:43).** "Experimental features" are engineering, but "battery version … 5" is guarded. Version 5 is `exploratory` (`params.py:414`). Replace the engineering "What" cell of P:28 with:

> CLI, plots, documentation, tests, refactors of free paths, and experimental features that live only in `src/refute/experimental/`. Code of an unfrozen battery version that shares files with frozen versions stays in the confirmatory lane until it is moved there.

**B3. An engineering merge during an open lock makes the claim `TAMPERED` (P:122-124).** The code hash covers every file under `src/` plus `pyproject.toml` and `uv.lock` (`codehash.py:3-8, 71-83`). `replicate` and `calibrate` verify the lock first and abort on `TAMPERED` (`core/run.py:3, 286`; `docs/lock-format.md:30-31`). So a CLI fix merged between a lock commit and its run forces a recorded re-lock. The proposal covers old locks only. Add to section 5:

> **Open locks.** From a lock commit until its results commit is pushed, the claim is listed in `calibration/OPEN-LOCKS.json` (added in the lock commit, emptied in the results commit). While that list is not empty, `scripts/lane.py` fails any change, of any class, that touches `src/**`, `pyproject.toml` or `uv.lock`, except the locked round's own commits.

**B4. Section 2.2's evidence cannot hold as written (P:57-64).**
- `--level full` on a PR head: `ci_plan.py` gives a docs-only PR no test job and a non-`src` PR the fast matrix, and `CLAUDE.md:325-326` starts a full run only "while the commit is the tip of `main`". A PR head is not.
- `verify_locked_tags.py` checks each tag in its own worktree with the tag's own `uv.lock` (its docstring, steps 1 to 3). Its result cannot depend on the PR's diff, so it shows nothing about the PR. It also runs by hand, outside CI.
- "The golden tests" is undefined: `golden-local` is a v0.5.13 phase tool; the standing test is `tests/test_v0511_identity.py`.
- The tested SHA is the PR head, not the merged commit.

Replacement for P:59-62:

> - **CI:** `scripts/ci_evidence.py <sha>` at the level `scripts/ci_plan.py` gives the change (`full` when it touches `src/**`; `fast` otherwise; none for a docs-only change), on the exact commit that becomes `main`'s tip: the merge is a fast-forward of a branch rebased on `main`.
> - **Lane:** `scripts/lane.py` returns `free`, or `guarded` with the approval of section 2.3.
> - **Records unchanged:** the change touches no `phase` path, and `tests/test_v0511_identity.py` and the recorded-value tests pass in that CI run.
> - **Review:** one Codex round on the diff; its answer is stored and linked from the pull request.

**B5. Real-data runs in the engineering lane are under-specified (P:79, P:81).** "Logged in the same way" names no log (the log of item 4 is per phase). "A week" has no start. Process diet 2, item 4, makes a run that gives a recorded case a new value a rerun "whatever the code". Replace rows 7 and 9 with one row:

> An engineering-lane run reads synthetic data, or targets already exposed. On exposed targets it is exploration under item 4: logged before and after in `docs/engineering/log.jsonl` (append-only), within 2 CPU-h and 5 GB per ISO week (UTC), labelled `exploratory`, and subject to the rerun rule unchanged. It never reads a new real target.

**B6. Guarded work that is not a confirmatory act has no lane (P:46-47, P:80, P:114-115, P:136-138).**
- A version bump, `release.yml`, a `CLAUDE.md` record line or a CI pin would need "phase, charter, pre-registration, lock, stops, gate" (P:29).
- v0.5.13 shows the cost: the v0.5.12 package work had seven single approvals (D4, D5, E5, F2, F3, J4, J5) and still became "work outside the charter" (report:331-362).
- Row 8 puts the changelog in `ROADMAP.md`, which P:47 guards.
- Step 4 (P:136-138) builds the classifier in the engineering lane while P:54-55 and P:114 forbid that lane to change its own rule.

Add:

> ### 2.3 Guarded changes
> A `guarded` change is engineering-lane work with one more condition: the maintainer approves the exact diff in the issue, citing the pull request's head SHA, and the commit message carries `Lane-Approval: <comment id>`. It needs no phase, charter or gate, and it is not work outside an open phase's charter. A rule-text change in `CLAUDE.md` or `ROADMAP.md` still needs its blind review first.

Change row 8 to "The engineering lane's changelog is `CHANGELOG.md`". Change step 4 to "`scripts/lane.py` and its tests are a guarded change; a test compares its lists with the adopted text."

**B7. Nothing enforces the lane (P:29, P:75).** The ruleset `protect-main` has only `deletion` and `non_fast_forward` (`gh api …/rulesets/<id>`), and agent and maintainer share one account (report:437-439). Add to row 3:

> `scripts/commit_checked.py` runs `scripts/lane.py` on the staged paths and refuses a `guarded` path without the `Lane-Approval` trailer and a `phase` path outside an open phase; a `lane` job in `ci.yml` repeats the check on every push and pull request and fails otherwise. The agent merges a `free` pull request itself once section 2.2 holds.

## 3. Additional simplifications the proposal misses

The numbers come from `docs/validation/v0.5.13/log.jsonl` (6,038 lines; 3,019 metered executions).

**S1. Meter scientific executions only.** Replace `CLAUDE.md:57`:

> - A caps ledger only for runs above 5 CPU-h. Caps, ledgers and the phase log count **scientific executions only**: those that read scientific data or emit a case value. Git, `gh`, ruff, pytest, CI, Codex, reviews and file tools are never metered, charged or journaled, and no charter may require it. The machine rules still bind every process.

- **Saves:** 2,999 of 3,019 journal entries (20 emitted a case value), nine launcher versions, the exceptions file (X1 is two `gh` reads), and amendments 5, 5b, 7, 8 and 9.
- **Why the ceilings moved:** Codex calls (charged 50 MB each) and git/`gh` units were 97% of charged downloads. The scientific units and their preparation used 4.4 CPU-h and 0.23 GB, inside the charter's original 8 CPU-h and 3 GB.
- **No safeguard weakens:** item 4's log of every scientific run, failures included, stays.

**S2. Record-keeping is not an exit criterion.** Add to `ROADMAP.md` after line 17:

> - **Exit criteria are about the phase's question.** They name scientific targets and deliverables only. Resource accounting and record-keeping are never an exit criterion: a slip is an erratum, listed in the report. A gate marks a criterion unmet for a record gap only when the missing record is that criterion's evidence (a lock, an order proof, a hash, a coverage count). A limits label names failed scientific targets only.

- **Saves:** the accounting criterion failed v0.5.11, v0.5.12 and v0.5.13 (`ROADMAP.md` closed-phases table; report:92), and each failure brought a heavier meter. The v0.5.13 label carries "X8 and X2-r21 recorded late" into every later result.
- **No safeguard weakens:** evidence for every PASS and the order proofs are kept by the sentence itself.

**S3. Exploratory charters may not import confirmatory machinery.** Append to `CLAUDE.md` Process diet 2, item 1:

> A charter is at most 150 lines. For exploratory work it may not require an order proof, a frozen manifest, an approval of a first run, a blind review, or more than one Codex round per question. A result that must gate later work is measured in confirmatory work, once. A resource cap is raised by one line of the maintainer in the phase issue; that is not an amendment.

- **Saves:** v0.5.13 was labelled `exploratory` (report:14) but its 587-line charter added ten stops (charter:538-550), 17 order proofs and a manifest approval per measurement. Amendments 3 and 4 (time box and checkpoints) were made on day 1 of a phase that closed on day 4.
- **No safeguard weakens:** exploratory outputs are never verdicts; rerun approval and all of item 2's stops stay.

**S4. Blind review once, at the freeze.** Replace the last sentence of `ROADMAP.md:59`:

> A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or `ROADMAP.md`, and for a change of a rule or threshold that a lock, a calibration or a published result uses. Code or a specification that none of them uses gets one Codex round, and its blind review happens once, when it is frozen for confirmatory use.

- **Saves:** four of v0.5.13's eight blind reviews (correction 3, revisions 1, 3 and 4; correction 4) and their authorization stops, all on F1, which no lock uses.
- **No safeguard weakens:** nothing unfrozen can give a verdict, and the freeze reviews the whole.

**S5. One Codex round means one.** Replace `CLAUDE.md:55-56`:

> - Codex: one round by default, up to three for a lock, a verdict or a rule change. A fix of a finding goes back to Codex only if it changes a rule, a threshold or a case list. A charter states a budget of rounds (default 20); reaching it is a stop. Each later round resumes the same conversation (`codex_affinity.ps1 -Thread <id>`).

- **Saves:** 50 of the 104 Codex calls were resumed rounds, across 54 questions.
- **No safeguard weakens:** Codex is advisory; the round's final review stays.

**S6. Independent criteria.** Append to item 1: "Each exit criterion is assessed on its own; the charter states what is recorded and what may still run when it fails. A zero-tolerance target states its reason." Criteria 4 and 5 were "not run" only because they were chained behind #224 (charter:59-66), and the red gate failed only on `not_assessed` (report:208). No target is relaxed.

**S7. Keep direct commits for `free` paths.** Today a doc fix is a direct commit with one Codex review per round (`CLAUDE.md:281-286, 328-329`). The proposal's PR, full CI and per-PR review are heavier. With B7's commit-time check, PRs are needed only for `guarded` changes. This is the maintainer's choice; A5a asked for PRs.

## 4. Non-blocking items

- P:68 quotes `03247c8`. `CLAUDE.md` changed twice since (`d8f13000`, `04ff3a23`); the quoted lines still exist (14, 71, 82, 90, 93, 282, 328). Re-quote at the adoption SHA.
- Phase gates of exploratory phases use the claim vocabulary; four in a row read "gate `REFUTED`" with no claim. Consider met / not met / not run per criterion instead.
- Each stop produced two comments (decision echo, then report): 72 echoes and 846 KB in the phase window. One comment could carry both.
- A second GitHub account for agents would let a ruleset require the maintainer's review on guarded paths. GitHub's rulesets offer required status checks and required pull requests (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets, read 2026-11-30); I did not check plan limits.
- The lane split matches the risk-based approach of FDA's Computer Software Assurance guidance, final in September 2025 (https://www.fda.gov/regulatory-information/search-fda-guidance-documents/computer-software-assurance-production-and-quality-system-software, read 2026-11-30). I read its summary only.
- The v0.5.13 journal kept metering after the close (v0.5.14 charter prep, to line 6038) while `ROADMAP.md:76` says no phase is open.

## 5. Estimated effect on a phase like v0.5.13

Baseline, opening to the end of 2026-11-30:

| Measure | Count |
|---|---|
| Comments on #218 | 168 (72 decision records, 17 standalone approvals or directions) |
| Codex calls | 104 |
| Blind reviews | 8 |
| Amendment items | 11, with about 16 revisions |
| Commits | 369 (one scientific `src/` commit) |
| Record files | 781 under `docs/validation/v0.5.13/`, 312 `v0.5.13` files under `docs/plans/` |

- **The proposal as written: about zero.** The one `src` change is in a battery module, the tools live under `docs/validation/**`, and the package work touches `pyproject.toml`, `uv.lock`, public text and a release. All stay guarded or ask-first. For small fixes it adds work (S7).
- **With B1 to B7:** the seven package decisions remain, but as clean guarded changes instead of a charter deviation. A CLI or docs change no longer waits for a phase.
- **With S1 to S6 (my estimate from comment titles, not from reading each block):**
  - Maintainer stops: about 26 of 89 go. Roughly 16 concern only ceilings, time box, meter or accounting (blocks L2, M1, Z, AA, AU5, AZ, BA, BG, BH, BJ, BK, BT, BV and three approvals). Roughly 10 concern blind reviews and adoptions of F1 corrections (AT to AY, BO, BP).
  - Codex calls: 104 to about 45 to 55.
  - Blind reviews: 8 to 4.
  - Amendments: 11 to 4 (1, 2, 6, 10).
  - Journal: 3,019 entries to about 100.
- **What stays:** amendment 2's eight revisions and three blind reviews (#226 concerns frozen versions 1 to 4) and every rerun approval.
- **The remaining stops** depend on how much S3 keeps charters from adding their own; the records cannot settle that.

## 6. What I checked and did not check

**Checked:**
- the proposal in full, and both hashes;
- `CLAUDE.md` and `ROADMAP.md` lines 1-140 and 287-335;
- the v0.5.13 report in full, and its charter's sections 3, 8 and 9;
- the journal, aggregated by unit with scripts in `/tmp/rev`;
- #218's comment count (315) and the first lines of its comments, plus comments 7291090958 and 7203695669;
- `codehash.py`, `lock.py` and `run.py` (verify paths), `ci_plan.py`, `ci_evidence.py` and `verify_locked_tags.py` (headers), the identity test and its baseline;
- a static import graph of `src/refute`;
- the repository's rulesets.

**Not checked:**
- no test, `refute` command or tag verification was run;
- I did not read each Codex answer, blind review or decision block, so section 5's attribution is by title and file name;
- I did not audit each `src` module for the lists of B1;
- I did not verify that the proposed `lane.py` checks are implementable in `commit_checked.py` beyond reading its header;
- the two web sources were read through a summarizing fetch, not in full.

Nothing in this report comes from the user's memory.
