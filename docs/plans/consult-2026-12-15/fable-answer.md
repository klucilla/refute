DECISION: 1

Read at `55caa92e7d43849b7ed8e71ff233e94e96662bec`, read-only; nothing was run except `git diff --stat`, `git blame`, `git log`, `wc` and `grep`. Line counts are from `wc -l`; the "after" counts are my estimates from function ranges, not measured.

## 2. Why

1. **Every open code blocker except D1 sits in what path 1 deletes.** B2 is in `check_bundle.py:151-181` (admission), B3 in `compare/effective.py:68-126` and `compare/bundle.py:85-104`, B4 in `execute.py:231-237`. Of the freeze review's eight, F1 to F3 were born there too (`docs/backlog/v0.5.26-freeze-review-findings.md:14-23`). The comparison had none.
2. **Path 2's example rule would not have produced a lock in v0.5.26.** `git blame` at `6160b5c8` puts B1 (`tests/test_v0526_run.py:989-1004`), B4 (`execute.py:231-237`) and B3's first route (`effective.py:87-90`) in the original bundle commit `7c94e87c`, not in the fix diff. They were found by the round's final review, which Convergent reviews does not govern. Path 2 also costs a blind review and weakens a rule for every later phase (`CLAUDE.md:174-178`).
3. **The state machine protects something C1 does not have.** It classifies not-run, unresolved, incomplete, evidence-lost and complete so that an interrupted run cannot be quietly retried. With no hidden data, inputs fixed by SHA-256 in the lock (`compare/run_c1.py:172-179`) and a comparator with no clock, random or environment read (my grep of `c1.py`, `run_c1.py`, `verdict.py`; `inputs.py:80` only filters `GIT_*`), a retry cannot give a different result without being caught by byte equality.
4. **The recorder-free path already exists and is tested.** `dossier.py:192-212` (`reproduce`) goes `run_c1.main` → `outputs_of` → `problems_of(snapshot, made, None)` → dossier, with no log or after-record. `tests/test_v0526_run.py:1496-1500` exercises it. Path 1 makes that the only path.
5. **The pattern is the same for five attempts.** 50 of 101 blockers were enforcement machinery and 70% of later-round findings were fix-born (`docs/plans/consult-2026-12-11/A1-diagnosis.md:4-5`). v0.5.26 cut lines but kept the recorder, and the one fix added 704 lines and removed 196 (`git diff --stat 85fc99cb 6160b5c8`).
6. **Integrity holds under the existing rules.** A second execution is a rerun, and a charter may approve a named rerun with reason, procedure and trigger (`CLAUDE.md:86`, `119-128`). E4 is the precedent (`docs/plans/v0.5.26-charter.md:87`).
7. **Sealing before the verification run removes the choice between results.** The first complete package is sealed at once (`docs/right-of-reply.md:17-21`). The rerun can only confirm it or void it.
8. **The log obligation stays, as a write-only record.** The blockers came from code that reads the log to admit or classify, not from the duty to write it (`CLAUDE.md:128`).
9. **Pausing (path 3) discards settled evidence for no integrity gain.** Criteria 1 and 2 are met and reusable by hash (`docs/reports/v0.5.26-report.md:76-77`), and the comparator is unchanged and blocker-free.
10. **Proportion.** The six preliminary executions took 15.061 CPU-seconds (`docs/plans/consult-2026-12-14/answer.md:27`); Convergent reviews, item 5, asks for the simplest check that satisfies the rules (`CLAUDE.md:180`).

## 3. The path

### What the next charter must state

- **Authority, anew.** The direct-replication basis and the disclosure, for this phase only; the five attempts cited with their labels; the maintainer's recorded "change of approach" decision under the advance rule (`ROADMAP.md:34-35`).
- **Three named executions, each once, in this order.**
  - **E4**, the named rerun of E2b's check, as before. Its `inputs.json` must equal the locked `expected_inputs.json` byte for byte.
  - **C1**, the run, from a clean clone of K.
  - **V1**, the named verification rerun, approved with the charter. *Reason:* the verdict is accepted by recomputation, not by a record of the execution. *Procedure:* the same `run_c1.py` command, from a second, fresh clone of K at another place. *Trigger:* the seal commit is pushed; V1's before-entry cites the seal commit and `core_sha256`, so the record itself proves the order.
- **The outcome table, fixed before any result.**

  | What happened | Recorded as | What may still run |
  |---|---|---|
  | C1 ends with exit code 0, exactly the four outputs, and `problems_of` empty | sealed at once; the verdict takes effect only after V1 and the recount | V1, then the recount |
  | Anything else in C1 | no verdict; criterion 4 not met; outputs stay private; no dossier | a new start only with its own approval; else the limits report |
  | V1 is not complete, or any of the four files differs by a byte | criterion 4 unverifiable; no verdict; the sealed core stays | nothing is sent; the maintainer decides; no third execution without its own approval |
  | V1 equal and the recount passes | the table's verdict, an `INCONCLUSIVE` one included | the notice, the gate |

- **The log is a record of conduct, not evidence of the verdict.** One append-only file; a before-entry and an after-entry per execution; an execution begins when its before-entry is written. No tool reads the log to decide anything.
- **The conditions, restated, not inherited by reference.** C-22, C-24, C-26, C-28, C-29 and C-39 of `docs/plans/v0.5.25-conditions-r2.md:63-93` presuppose the recorder and the after-record. The charter must say, for each, "as written", "replaced by section N" or "retired, with its reason". Inherited whole, each becomes a freeze blocker.
- **Caps by a bound, not a measurement.** Each execution has a wall-clock timeout (I suggest 120 s); CPU is bounded by wall seconds × 32 logical CPUs, so three executions stay under 3.2 CPU-h, below the 5 CPU-h ledger threshold (`CLAUDE.md:64`). Zero downloads; disk bounded by the fixed 4 MiB per output.
- **Embargo.** The public log holds exit codes, wall seconds and "equal: yes or no" only. Output digests live in the sealed core. The charter states that a seal digest of deterministic outputs from public inputs is recomputable only by someone who has already reproduced the result.
- **Review order.** The build round closes, with its final Codex review and those fixes, before V is frozen and the freeze review is requested.

### Code

| File | Now | After | What changes |
|---|---|---|---|
| `compare/c1.py`, `inputs.py`, `compare/verdict.py`, `gen_claim.py` | 959 | 959 | nothing, byte for byte |
| `compare/run_c1.py` | 332 | ~320 | `start_of` and the two start prints go |
| `compare/bundle.py` | 328 | ~245 | `main_of`, `log_entries`, `identity`, `differs`, `e4_problem` go |
| `check_bundle.py` | 372 | ~305 | `admission` goes; `raw_bundle` lists through the existing `bundle.on_disk`, which refuses a link before reading it (D1) |
| `compare/effective.py` | 340 | ~215 | `state_of_run`, `evidence`, `use_unknown`, the state table go; `problems_of` and its helpers stay |
| `dossier.py` | 247 | ~230 | `build` takes the outputs and the log; a `verify` command compares V1's four files with the sealed ones |
| `record.py` + `execute.py` | 445 | ~130 | the job object, consumption states, after-record, nonce and admission go; what stays writes a before-entry, runs the child with a timeout, writes an after-entry |
| **Bundle Python** | **3,023** | **~2,400** | about 200 lines are new; about 620 lines of state logic are deleted |
| Tests (`tests/test_v0526_*.py`) | 2,976 | ~1,700 | recorder, admission and state cases go; B1 fixed by never cleaning: each test clone gets a new folder, no `git clean`, no `rmtree` |

A freeze reviewer reads about 2,400 lines of bundle code and about 1,700 of tests. Of the code, 959 lines are byte-identical to files reviewed in two phases and about 1,250 are reviewed code with deletions only.

### What the gate and the recount check

- **The recount** (read-only, on the sealed dossier): the seal is the pushed one; the core's file list and digests match it; `problems_of` is empty on the sealed outputs; the verdict and coverage rebuilt from the 54 rows equal `verdict.json`; the whole core rebuilt from the sealed outputs and log is byte-equal. It evaluates no input.
- **The gate**: K has V as its one parent and adds only the two lock files; the full CI evidence is on V; the log has exactly E4, C1 and V1, in order; V1's before-entry cites the pushed seal; V1's receipt names four files, their sizes and "equal"; the recount receipt passes; disclosures and limits are on every result; criterion 5's records.

## 4. Does re-execution fit the rules, and what does it lose

**It fits, as a named rerun and only as that.**
- **The rerun rule.** Re-execution is not in the verification list (recount, `refute verify`, `check-dossier`; `CLAUDE.md:123-124`), and `dossier.py:22-23` says itself that reproduction is a rerun for Refute. Approved by name in the charter, with reason, procedure and trigger, it is within `CLAUDE.md:86`.
- **Evidence for every PASS.** Unchanged for the verdict: coverage `completed/54`, zero coverage `INCONCLUSIVE` (`compare/verdict.py:77-91`). The equality check must itself show it examined data: it passes only with exactly four named, non-empty files on both sides and `problems_of` empty on V1's own outputs. Two absent packages are not "equal".
- **Criterion 4.** "A complete package bound to K, and the locked table's verdict with its coverage, which the recount gives again" (`docs/plans/v0.5.26-charter.md:112`) still holds. Only the definition of "complete" changes: exit code 0, four outputs, `problems_of` empty and V1 byte-equal, in place of an after-record's say-so. Sections 5.2 and 5.3 of that charter are charter text, not standing rules.

**One sentence the charter must address:** "A result that must gate later work is measured in confirmatory work, once" (`CLAUDE.md:94`). The charter states that the measurement is the sealed C1 package; V1 yields no result of its own and can only confirm or void.

**What it loses:**
- machine evidence of how a failed or interrupted first execution went; the log says only that it began and how it ended;
- measured process-tree CPU time, replaced by an upper bound;
- the nonce that made the public digest unguessable;
- the positive distinction between "never started" and "started and incomplete"; both become "no verdict, a new start needs its own approval".

**Does the loss matter with no hidden data? No, for the verdict.** Those records guard against re-running until a result pleases. Here a re-run cannot change the result undetected, and any new start still needs the maintainer's approval. Neither design can prove that no unrecorded execution happened before the lock; the backlog says so (`docs/backlog/v0.5.26-freeze-review-findings.md:68-70`). The loss would matter for any claim with a holdout or hidden window, so the charter should say this design is for C1 only.

## 5. The three most likely failures, and what the charter states now

1. **The freeze reviewer reads the missing record as a missing safeguard** (a finding of the F2 kind: "a sealed record establishes criterion 4 while the execution history contradicts it"). *State now:* the outcome table above; that the log is not evidence for any criterion; the per-condition disposition of the old conditions; and that the freeze prompt quotes these.
2. **Fix-born blockers and a late review spend the one fix again.** In v0.5.26 the round's final review ran after the fix was spent and found B1 to B4 (`docs/validation/v0.5.26/round-review-1/README.md:11-12`). *State now:* the build round ends, with its final review and fixes, before V is frozen; D1 and B1 are fixed in the build round, each with a test that fails first; a freeze fix is made by deletion or by reuse of an already reviewed function; and if the fix batch needs more than a stated number of new non-test lines (I suggest 60), the work stops for the maintainer instead of being sent to the delta round.
3. **The two executions differ, or the first is not complete, on the real files.** The form of the author's `SHA256SUMS` is still unknown (`docs/reports/v0.5.26-report.md:103`), and a transient read error in one execution alone would make them differ. *State now:* the table's third row, with no third execution without its own approval; a synthetic test, on both CI operating systems, that runs the comparator from two clones and requires byte-equal packages; and that a complete, equal `INCONCLUSIVE` meets criterion 4.

## 6. What blocks this path today

No standing rule blocks it and no rule text changes. These must be done first:

- **No phase is open** (`ROADMAP.md:94-95`). A new charter of at most 150 lines, committed, linked and approved by SHA.
- **The direct-replication authority ended with v0.5.26** (`docs/reports/v0.5.26-report.md:126`). It must be granted anew, with the disclosure.
- **The advance rule** asks for the maintainer's decision after three rounds without success (`ROADMAP.md:34-35`). Path 1 is a change of approach and needs that decision on record, with the five attempts cited (`CLAUDE.md`, Process diet 2, item 4).
- **V1 needs issue approval before it runs**, in the charter, with reason, exact procedure and trigger (`CLAUDE.md:86`, `119-123`).
- **The 36 conditions cannot be carried by reference** as v0.5.26's section 8 did (`docs/plans/v0.5.26-charter.md:95-99`); see section 3.
- **`docs/right-of-reply.md:17-18` puts "the logs" in the sealed core.** The write-only log must be in it.
- **B1 is live in CI now** (`git clean -ffdx` on every push that runs the tests; backlog, line 17). It should be fixed whatever is decided; under the on-hold lane rules a test-file edit outside a phase is the maintainer's call.
- **Stale sentences** in `docs/validation/v0.5.26/freeze/README.md` and the bundle README (M1, M2) stay as records; the new bundle needs its own README, not a copy.