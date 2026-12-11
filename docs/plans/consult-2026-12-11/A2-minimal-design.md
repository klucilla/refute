# C1 minimal design: run the comparator on a GitHub-hosted runner, keep only what a rule requires

## Summary and recommendation
1. Seven of the eight blocking findings left open in v0.5.24 (R3-B1 to R3-B7) concern `launch.py`, which exists only to enforce caps and records the charter promised; only R3-B8 touches the verdict (`docs/backlog/v0.5.24-lock-spec-findings.md:20-27`).
2. No binding rule requires in-harness enforcement of caps, disk reservations, crash recovery, Drive copies or a pre-approved rerun. The rules require a charter that states caps, a lock before the run, a run log, rerun approval, deterministic verdicts with coverage, and the embargo.
3. **Recommendation: option B.** One `workflow_dispatch` job in a private repository, on a fresh GitHub-hosted VM, runs the locked comparator from a clean checkout of the lock commit; the gate's read-only recount is the second, independent execution.
4. This removes `launch.py` (1,431 lines) and most of `tests/test_v0524_c1.py` (1,806 lines), and adds about 20 lines of shell and 25 of YAML. The comparator, the inputs check and the verdict table stay as reviewed.
5. It needs no rule change, but it does need the maintainer's decision for a change of approach after three attempts (`ROADMAP.md:33-35`). Convergence is more likely, not guaranteed: the revalidation's page matching and the 54 expressions remain open verdict-level risks.

Nothing in the repository was modified and no repository code was run.

## 1. What is a charter promise and what is a rule

### Dropped: exists only because the v0.5.24 charter promised it

| Component | Where | Why no rule requires it |
|---|---|---|
| CPU bound through termination (Job Object, guard process, wall kill, 300 s and 900 s reservations) | charter `docs/plans/v0.5.24-charter.md:61-68`; lock-spec `:234-258` | The rule asks only that the charter "fixes the question, target and data scope, resource caps (CPU-h, downloads, disk peak)" (`CLAUDE.md:83-85`). "A caps ledger only for runs above 5 CPU-h" (`CLAUDE.md:64`). "Resource accounting and record-keeping are never an exit criterion: a slip is an erratum" (`ROADMAP.md:21-22`). |
| 50 MB disk reservation, written-byte counting, output size bounds | charter `:69-71`; lock-spec `:259-278` | Same rules. Convergent reviews, item 5: "Machinery is sized to what runs" and "External measurement may supply resource evidence" (`CLAUDE.md:180-183`). |
| Zero-download guards (UNC, reparse points, alternates, `GIT_*`) | charter `:63-64`; lock-spec `:301-305` | They back the promise "0 bytes by construction" (charter `:68-69`), not a rule. |
| Launcher lock, `pending.json`, `guard.json`, `--recover` | lock-spec `:223-226`, `:288-297` | No rule on crash recovery. The rule is rerun approval (below). |
| Pre-approved rerun (b3) and its eligibility logic | charter `:114-118`; lock-spec `:186-194` | A charter "may approve named reruns" (`CLAUDE.md:86-87`); it need not. |
| Close plan and Drive copy | charter `:136-138`; lock-spec `:155-166` | The Drive is required only for "Raw outputs larger than 5 MB" (`CLAUDE.md:324`); the four outputs are bounded at 4 MiB each (lock-spec `:272`). |
| Sealed after-entry records read by `effective.py` | lock-spec `:167-185` | Replaced by a one-line seal (kept, below). |
| "Inputs from the existing cache only" | charter `:51-52`, `:147` | A charter choice, (iv). |

### Kept: required by a binding rule

| Kept | Rule text |
|---|---|
| Lock before the run, order provable by git, stop before it | "claim + test plan are canonicalized and hashed (SHA-256) BEFORE hidden data is revealed" (`CLAUDE.md:236-237`); "Stop before a lock or drand checkpoint, the approval of public text or of the phase report" (`CLAUDE.md:103-104`) |
| Freeze review on the exact commit | "The first lock may use only that commit, with every known blocking finding resolved" (Convergent reviews, item 4) |
| Full CI on the locked commit | "locks, tags, releases, acceptances and dependency changes still require `scripts/ci_evidence.py <sha> --level full`" (Working mode, item 7) |
| Deterministic verdict with coverage; the 54 fixed IDs; the input inventory (R3-1, R3-2, B5, B6) | "No LLM output is ever the final verdict"; "zero coverage is INCONCLUSIVE, never PASS"; item 7: "evidence for every PASS" |
| Pins with source and date (`pins.json`) | "the source + retrieval date must be recorded" |
| One append-only run log | "before each run, the question and choices with a machine timestamp; after it, provenance, coverage and every outcome" (`CLAUDE.md:128-130`) |
| Rerun approval, one by one | "Every rerun needs issue approval of its reason and exact procedure before it runs" (`CLAUDE.md:122-123`) |
| Earlier attempts cited | "cites every earlier attempt in its pre-registration" (item 4) |
| Embargo, seal hash, human delivery | "Negative results on papers are published only after a right-of-reply period for the authors" (`CLAUDE.md:281-282`); seal hash "committed and pushed at once, with no content" (`docs/right-of-reply.md:17-21`); "only hashes or neutral metadata" (`:41-42`); "An agent never sends email" (`:11-13`) |
| Exposure disclosure | OPEN-V0524, item 0, conditions (`ROADMAP.md:108-113`) |
| Stop before the first `src/` commit (the `replicate` pack) | Process diet 2, item 2 |

## 2. Options

### A. Local run, OS-level limits only
- **What it gives:** affinity and priority from `start /BELOWNORMAL /AFFINITY`; a fresh clone at the lock SHA; outputs kept in git-ignored `.cache/`.
- **Limit:** without elevation Windows cannot hard-bound what the charter promised. The project's own record (Microsoft Learn, read 2026-12-10) says the job time limit covers user-mode time only, a write-bytes limit only notifies, and job I/O rate control is unsupported (`docs/plans/v0.5.24-lock-spec-review/README.md:36-43`).
- **Consequence:** A works only if the caps are *measured, not enforced*. The reviewer's B10 and B11 (a stalled watchdog, a transient file; `docs/plans/v0.5.24-charter-review/r3-answer.md:7-8`) then return as "work beyond the charter". Any wrapper that answers them is the launcher again.
- **Verdict:** feasible, but it repeats the failure mode. Keep it as a fallback that needs a charter amendment.

### B. One job in a private repository on a GitHub-hosted runner (recommended)
**Shape.**
- The maintainer creates a private repository holding one file, the stub workflow. Its text is a locked attachment (`stub.yml`).
- The stub takes one required input, the lock commit SHA. It checks out `klucilla/refute` at that SHA, sets up `uv` with the pins `ci.yml` already uses (`.github/workflows/ci.yml:62`, `:185`), runs the locked `run.sh`, and uploads `out/` (`release.yml:84`'s pin).
- `run.sh` does, in order: `HEAD` equals the input SHA; `uv sync --locked`; `refute verify` gives `PASS`; `check_bundle.py`; a fetch of the author's commit at the pin into `.cache/author`; `inputs.py`; `compare/run_c1.py`; `sha256sum` of the four outputs. It prints hashes, never values.
- Both source repositories are public, so no secret exists; the job's token is read-only.

**What is guaranteed from outside.**

| Property | Guaranteed by | Source (read 2026-12-11) |
|---|---|---|
| Time | `timeout-minutes`: the limit after which GitHub cancels the job; hard ceiling 6 hours per job | [workflow syntax](https://docs.github.com/actions/using-workflows/workflow-syntax-for-github-actions) (search excerpt); [Actions limits](https://docs.github.com/en/actions/reference/limits) |
| CPU | 2 CPUs for a standard Linux runner in a private repository | [runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) |
| Disk and downloads | the VM's 14 GB SSD | same page |
| No drift, no leftover state (R3-B8, recovery) | a new VM per job and a clean checkout at the SHA | same page |
| Embargo | the private repository's access control; artifacts and logs kept 90 days by default, up to 400 for private repositories | [Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) |

**Honest check against the rules.**
- **"No GitHub Actions"** is v0.5.24's charter line 72 and its phase record (`ROADMAP.md:124`), not a standing rule. A new charter may choose otherwise.
- **"Unit tests and CI must NOT depend on the network"** covers tests. The run is a scientific execution; its tests stay synthetic and offline. The fetched bytes are bound twice: by the commit ID and by the SHA-256 of each of the 11 files in the locked `inputs.json`.
- **Third-party code:** no author code runs. The three actions are the pinned ones this repository already uses. I still list one approval at the opening, because they run in a new repository.
- **Dependency rule:** the stub lives outside this repository and reuses existing pins, so `uv.lock`, `pyproject.toml` and the workflow pins do not change.
- **Machine rules:** not engaged; nothing runs on the PC until the gate's recount.
- **Caps:** the charter states them at what the platform enforces. The evidence is GitHub's job timestamps, which Convergent reviews, item 5, permits.
- **Tokens:** the maintainer creates the repository, pastes the stub and clicks "Run workflow". The agent handles no credential.

**Zero cost.**
- Standard runners are free in public repositories, so the project's CI is unaffected.
- For private repositories GitHub Free includes $12 of compute a month and 500 MB of artifact storage; Linux 2-core costs $0.006 a minute; without a valid payment method usage is blocked when the allowance ends ([billing page](https://docs.github.com/en/billing/concepts/product-billing/github-actions), stored copy of 2026-12-08, read 2026-12-11).
- A 10-minute ceiling costs at most $0.06 of the allowance.
- **Condition, not verified by me:** the maintainer confirms at the opening that the account has no payment method or a $0 Actions budget, and that other private repositories leave room.

**Costs of B.**
- Choice (iv) is dropped: downloads are no longer zero.
- The run depends on the author's commit staying fetchable. A failed fetch is "not run" and a stop.
- The private log is not public evidence until the release.

### C. Alternatives
- **C1, the public CI:** rejected. Its logs are public, which breaks the embargo.
- **C2, the existing Hyper-V VM:** rejected. It needs Administrator steps and exists for third-party code (`docs/sandbox.md`).
- **C3, B plus the gate's recount (adopted into B):** "A reviewer's read-only recount, `refute verify` and `refute check-dossier` are verification, not reruns" (`CLAUDE.md:123-124`). The gate recomputes the four outputs on the PC from the cached objects and compares their SHA-256 with the seal. Two environments must agree.

## 3. A "requirements first" review protocol

**Protocol.**
1. **R0, inside the charter review** (its own thread, within its three rounds). The prompt gives the charter, a one-page design and the rule texts. It asks: "List every condition you would need to return `APPROVABLE` for the lock-spec and the freeze. For each: an ID, the rule or charter line it enforces, the deterministic check or record that shows it, and the scenario it prevents." The answer is stored and frozen as `acceptance-checklist.md`, linked from the charter.
2. **Code is written against the checklist.** Each condition gets one test or one record (Convergent reviews, item 2).
3. **Lock-spec round 1** reviews the whole artifact and answers per condition: met, unmet, or not applicable. Rounds 2 and 3 are delta rounds (item 3): unmet conditions, the diff and regressions.
4. **Every finding names** the checklist ID or, if new, the rule quoted and the state, step and consequence (item 1). The prompt also quotes item 5 and `ROADMAP.md:21-22`.
5. **The freeze review** is unchanged: fresh, whole commit, one fix round.

**Does it need a rule change?**
- **As written above, no.** It is a charter choice: the charter "fixes ... reviews and stops" (`CLAUDE.md:83-85`), and R0 uses the existing budget.
- **It cannot be binding.** Item 3 says "A newly identified blocker must be resolved before any approval or step it affects, even if it is outside the diff", and item 4 keeps the freeze review "a fresh, read-only review of the whole frozen commit". A charter "never removes ... a safeguard of item 7".
- **A binding list** (findings outside it never block) changes the definition of a blocking finding in `CLAUDE.md`. That is a rule change and needs a blind review first (`ROADMAP.md:69-72`). I do not recommend it; the gain comes from the smaller surface, and a binding list would weaken the freeze.

## 4. Charter skeleton (72 lines)

```markdown
# v0.5.25 Replicate C1 only, third attempt: one job on a hosted runner: charter
> Draft, not approved; the phase is not open. A change of approach after three attempts
> (ROADMAP.md, advance rule). Rules: Process diet 2, Convergent reviews; the lanes are on hold.

## 1. Question and verdict
As v0.5.24 charter, section 1: the 54 checks, one verdict among REPRODUCED, NOT_REPRODUCED,
NOT_REPRODUCIBLE, INCONCLUSIVE. No author code runs. Nothing is recomputed from Gaia.

## 2. Target and earlier attempts (Process diet 2, item 4)
Target, pin, preprint and consent as v0.5.24 charter, section 2. Cited: v0.5.22, v0.5.23 and
v0.5.24, each closed with limits, no verdict; findings in docs/backlog/v0.5.2{2,3,4}-*.md.
Disclosure, verbatim, in every verdict and report: "the author's files were read before the
lock (v0.5.22, block GA); the checks and printed values are the author's".

## 3. Design
- Bundle calibration/v0.5.25/: v0.5.24's manifest, pins, inputs.json, inputs.py, compare/,
  revalidation/, gen_claim.py, check_bundle.py; new run.sh and stub.yml; no launch.py.
- The run: one workflow_dispatch job in a private repository of the maintainer, ubuntu-24.04,
  timeout-minutes 10, token read-only, input = the lock commit SHA. It checks out
  klucilla/refute at that SHA and runs run.sh: HEAD check, uv sync --locked, refute verify,
  check_bundle, fetch of the author's commit at the pin, inputs.py, run_c1.py, SHA-256 of outputs.
- The stub's SHA-256 is checked by the job against the locked stub.yml. Hashes only are printed.
- A failed step before run_c1.py starts is "not run". A started run with incomplete output is
  INCONCLUSIVE.

## 4. Caps (each enforced by the platform; evidence: GitHub's job record)
- Scientific executions: 1 revalidation check (local), 1 run (hosted). Any other: a stop.
- CPU-h: 0.5 (10 minutes on 2 CPUs, with margin). Downloads and peak disk: the runner's 14 GB.
- The local check: under 1 CPU-minute expected, measured; CPUs 8 to 31, BelowNormal.
- Codex: 3 rounds for the charter (R0 included), 3 for the lock-spec. Agent blocks: 4.
- Time box: 7 days. A cap rises by the maintainer's line, beforehand.

## 5. Named rerun (before the lock)
The revalidation, once ("check-4"). Reason: gate finding G-2 of v0.5.24 (a digit on the next
line). Procedure: the corrected check_rows.py on the cached preprint, pinned by SHA-256; the
boundary rule skips white space; a row not matched exactly is unresolved. Its CSV carries,
per row, the matched page window. Trigger: the opening. No expression is evaluated.

## 6. Exit criteria (each assessed on its own)
1. Manifest revalidated: the 54 IDs, none unresolved; rows with a sign, an exponent or a range
   also read on the page by the maintainer, recorded. Unmet: the lock stays stopped.
2. Locked before running: freeze review with no known blocking finding; pushed lock commit.
3. Run under the lock: four outputs, the 54 IDs, the input inventory equal to inputs.json.
4. A verdict for C1 with coverage (of 54; k of K files compared).
5. The result goes to the author first, delivery recorded, before any public text on it.
Unmet criteria are recorded; the close is the maintainer's, under the advance rule.

## 7. Stops
- (a) Opening: this charter (commit, SHA-256); the change of approach; the hosted run and its
  three pinned actions; the Actions budget confirmed at $0; section 5's rerun; the reply period.
- (s) The replicate pack: its own decision, with Codex's review, before the first src/ commit.
- (b1) The lock, after ci_evidence --level full on the freeze-verified commit.
- (b2) The run, conditional on the pushed lock SHA recorded; the maintainer starts it.
- (c) The notice, the e-mail, then each public text, each approved on its own.
- Any rerun: a new approval in the issue, with reason and procedure. None is pre-approved.

## 8. Reviews
Charter: one Codex thread; R0 freezes the acceptance checklist (non-exhaustive: a new blocker
under Convergent reviews, item 1, still blocks). Lock-spec: one thread, answers per checklist
ID. Freeze: fresh, read-only, one fix round. Gate: fresh, read-only; it recounts the four
outputs locally from the cached objects and compares their SHA-256 with the seal.

## 9. Records and embargo
- Run log docs/validation/v0.5.25/run-log.jsonl, append-only: the before-entry (lock SHA, stub
  SHA-256, every input's SHA-256) is pushed before the run; after it, at once, the job's times
  and conclusion and the SHA-256 of each output and of the full after-entry (the seal).
- Outputs stay in the private artifact and in git-ignored .cache/v0525/ until the release.
- Release after the recorded delivery: at once if REPRODUCED, else after the reply period.

## 10. Dropped from v0.5.24's charter, and why that is allowed
- In-harness CPU and disk enforcement, reservations, guard: caps are now platform limits;
  a charter fixes caps, no rule fixes their enforcement (Convergent reviews, item 5).
- Zero downloads, cache-only inputs (choice iv): a choice; inputs are bound by SHA-256.
- Crash recovery and the pre-approved rerun (b3): every rerun needs its own approval anyway.
- Drive copy and close plan: required only above 5 MB; the outputs are far below it.
- Sealed launcher records: replaced by the seal line and by the gate's recount.
Out of scope: as v0.5.24 charter, section 11.
```

## 5. Open risks

**Verdict-level, inherited.**
1. **Page matching (G-2).** The match still accepts a printed value followed by a digit on the next line, and the gate could not verify criterion 1 from a clone (`docs/backlog/v0.5.24-lock-spec-findings.md:47`). This matcher has failed three times: sign (R3-6), contiguous digit (B8), line break (G-2). The skeleton makes it fail closed and adds a human read of the risky rows, but a further false-accept class may exist. Whether page windows may be committed depends on the preprint's licence, which I did not check.
2. **The 54 expressions.** The revalidation checks printed values and literals; it evaluates nothing (lock-spec `:81`). I found no record of a row-by-row review that each expression is the author's check. A wrong expression gives a wrong verdict either way. The freeze prompt should ask for that audit, with the author's script available read-only.
3. **Input integrity.** `check-1` to `check-3` ran under the launcher before its fixes (lock-spec `:306-308`), and `check-2`'s before-entry lacked the script's SHA-256 (G-3). In B the run repeats the inputs check itself, but the binding rests on SHA-1 object IDs plus 11 pinned SHA-256 values.
4. **Not a blind test.** The files were read before the lock; the disclosure is carried.
5. **Comparator findings may recur.** B5, B6, R3-1 and R3-2 were fixed with tests, but `effective.py` must be trimmed (it reads launcher records, `calibration/v0.5.24/compare/effective.py:124`), which is new code to review.

**Design-level, new.**
6. **The stub is outside the lock's code hash.** The job's self-check of its SHA-256 is evidence only if the pasted stub is honest; the independent evidence is GitHub's stored workflow file for the run.
7. **The pack diff.** Reviewed once (`NOT APPROVABLE`, three findings), fixed, not reviewed again (lock-spec `:377-384`). The freeze review may find more.
8. **Platform dependence.** The author's commit may stop being fetchable; an outage; a billing change (the allowance is now stated in dollars); the 90-day retention. The timeout cancels a job, and I could not read the full text of that section, only the definition.
9. **Embargo is non-publication, not secrecy.** The code and files are public and the run is deterministic, so anyone can compute the result; the seal hashes would confirm it.
10. **Reply period.** `docs/right-of-reply.md:60` says 30 days; v0.5.24's choice (iii) says 14 (charter `:146`). The opening should decide explicitly.
11. **Process.** The checklist cannot bind the reviewer; three rounds can again be spent. A fourth attempt is the maintainer's decision under the advance rule. The lanes are on hold, so the `src/` change is phase work.

## Notes on sources
- Repository facts: read from `/home/claude/refute` on 2026-12-11.
- GitHub facts: the pages linked above, read 2026-12-11. The fetch tool returned stored copies dated 2026-11-23 to 2026-12-09.
- Windows Job Object limits: cited from the project's record, not re-read by me.
- No fact in this report comes from the user's memory.
