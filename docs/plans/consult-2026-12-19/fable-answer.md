DECISION: 1, 2, 4, 5

(Step 3 is not a separate step: the author is contacted only through the right-of-reply notice inside step 2, after the seal. Step 6 is rejected.)

## 2. Why

- **The review rule is what stopped C1, not the comparison.** Six attempts ended with no lock, and the blocking findings moved into the machinery written to satisfy earlier reviews (`docs/reports/v0.5.27-report.md:72-80`). The unchanged comparison then ran once with 54 of 54 rows covered and no error (`docs/reports/v0.5.28-exploratory-summary.md:33-35,47`).
- **Most of F1 to F8 carry no path to a different verdict.** The agent's own reading is one high, two medium and five low, and none was born in `compare/c1.py` or `inputs.py` (`docs/backlog/v0.5.27-freeze-review-findings.md:16-29,55-56`). Today a breach of procedure or a hypothetical scenario blocks whatever its risk (`CLAUDE.md:156-160`).
- **A reproduction cannot be the only route to blocking.** The blind review of 2026-12-10 already refused an exclusive wrong-outcome test, because a missing approval, order proof or evidence would stop blocking (`docs/plans/convergent-reviews/README.md:39-41,101-103`). So step 1 replaces only the "concrete, plausible scenario" limb and keeps the other three.
- **The change fits the core principle.** A test that fails on the reviewed commit decides whether a scenario blocks, not the reviewer's prose (`CLAUDE.md:37-41`). The cited studies point the same way (`docs/backlog/v0.5.27-freeze-review-findings.md:58-71`).
- **Step 2 runs the comparison rule, the manifest and the verdict table unchanged.** Any change now comes after X1 and must be declared as such (`docs/backlog/v0.5.28-exploratory-findings.md:10-13`, `docs/plans/v0.5.25-charter-r2.md:69-70`, `ROADMAP.md:17-19`). Unchanged bytes give the strongest order proof available: the files were frozen at `V` before X1 ran (`docs/reports/v0.5.28-exploratory-summary.md:13,20`).
- **The outcome of step 2 is foreseeable, and the pre-registration must say so.** One completed row outside its predicate gives `NOT_REPRODUCED` (`calibration/v0.5.27/compare/verdict.py:14`). A negative verdict means a 30-day reply period before publication (`docs/right-of-reply.md:60,86,97-98`).
- **Asking the author before the lock is refused.** CLOSE-V0528 (b) says nothing about C1 is sent to the author (`docs/validation/v0.5.28/close-v0528-body.md:9`), and an answer would feed a post-result row change. The notice after the seal is the proper channel, and it already says what happens if the author shows an error in Refute's procedure: a new claim, locked and run, published beside the first (`docs/right-of-reply.md:44-66`).
- **Step 4 comes after step 2, during the reply wait.** A fix in `src/` changes the code hash and belongs in a phase before a lock (`docs/backlog/audit-2026-12-12-findings.md:28`). C1's verdict comes from the bundle's own table, and R11 and R12 are protected locally (`docs/plans/v0.5.27-charter.md:58-59,142`). A02 touches the coverage rule (`docs/backlog/audit-2026-12-12-findings.md:10`), so it must be closed before any release.
- **Step 5 is last.** A release or site update is ask-first public text (`CLAUDE.md:447-448`), the embargo forbids citing C1 until the reply period ends (`docs/right-of-reply.md:41-42`), and a release with A01 and A02 open and no verdict has little to show.
- **Not step 6.** The comparison works, and under the rule below one of the eight findings still blocks. A pause would give up a verdict that is about two maintainer stops of rule work and one short phase away.

## 3. Step 1: the rule

Proposed text, for `CLAUDE.md`, "Convergent reviews":

```
**Amendment 1 (reproduced blockers).** For phases opened after its adoption is recorded. It replaces item 1 and adds item 7; items 2 to 6 stay. It changes no safeguard, stop, approval, evidence requirement, verdict or record. The phase gate and pre-adoption blind reviews keep their own rules; a round's final review held before a freeze or a lock classifies its findings by item 1.
1. **Blocking findings.** A finding blocks only as (a) or (b).
   (a) **Established.** It cites the rule and the record (file and line, or the named absent record) showing that, at the reviewed commit, a safeguard of Process diet 2, item 7, a non-negotiable rule, a mandatory stop or approval, or a prerequisite the charter names is breached or unmet, or that evidence the charter names as the basis of a verdict, a PASS or an exit criterion is missing, invalid or unverifiable. It needs no reproduction.
   (b) **Reproduced.** It gives a complete offline test on synthetic fixtures. The test starts from the reviewed commit and from inputs the documented procedure accepts, or from an edit after the lock that the lock must detect; a hand-made output, a planted link, an injected clock or a second independent fault is not such a start. Its failure shows a wrong verdict, row status, coverage count, criterion status or verification status, a registered execution lost, or protected data read out of order. The builder runs it unchanged on the reviewed commit, and it blocks only if it fails for the stated reason (JUnit XML, stored with the review). This grants no execution on real data, data access, rerun or first run of third-party code.
   Every other finding is non-blocking (item 6) and is stored with its test, if any: a scenario with no test, a bound, a hardening, a slip of record-keeping (an erratum). If the reviewer and the builder disagree on (a), or a (b) test cannot run where authorized, the maintainer decides and the affected step stays stopped until then.
7. **Prompt and checklist.** A review prompt has at most 40 lines: the commit, the paths, item 1 quoted, at most 10 lines a charter adds, and this checklist. It asks, in this order, for one verdict line, each checklist answer (yes or no, with file and line), then the findings, each tagged (a) or (b), with a fix of at most two sentences and no redesign. Checklist: (i) each pre-registration step is its own pushed commit, in order; (ii) the lock covers every operative file; (iii) no protected or unexposed data is read before its lock; (iv) every verdict and PASS reports coverage, and zero coverage is INCONCLUSIVE; (v) the verdict table is the charter's; (vi) each exit criterion names its evidence; (vii) every approval the step needs is recorded; (viii) the documented commands run offline from a clean clone.
```

**What it changes**
- The fourth limb of item 1, "a concrete, plausible scenario" (`CLAUDE.md:157-159`), becomes a test that must fail on the reviewed commit.
- The builder runs that test, since reviewers are read-only.
- Fault-injection states no longer block.
- The pre-freeze round review uses the same classification; in v0.5.26 it added four blockers after the freeze (`ROADMAP.md:257-259`).
- The prompt is capped at 40 lines and carries an eight-point checklist.

**What it keeps**
- The three categorical limbs: established breach, missing prerequisite, missing or invalid evidence.
- Items 2 to 6, including the fail-before, pass-after evidence of a fix and the one fix plus one delta round of the freeze.
- The gate, the blind reviews, every stop and approval, and all earlier records and labels. F1 to F8 stay recorded as they were.

**F1 to F8 under this text, as of v0.5.27** (X1's result is not used; one of eight blocks)

| # | Class | Reason |
|---|---|---|
| F1 | not blocking | It needs a planted link, and the refusal still happens; no wrong status results. |
| F2 | not blocking | It needs a hand-made package the comparator never writes. |
| F3 | **blocking (b)** | A synthetic input the procedure accepts makes the one run incomplete: a registered execution lost. |
| F4 | not blocking | The logger cannot produce the out-of-order log, and a missing approval is a second independent fault. It moves to checklist (vii) and the gate. |
| F5 | not blocking | The zero-time start needs an injected clock, and the disk figure is a bound. |
| F6 | not blocking | The private record is not the evidence a verdict or criterion rests on; it is an erratum. |
| F7 | not blocking | It qualifies the evidence of fixes for findings that no longer block; it is an erratum. |
| F8 | not blocking | A slip in the prompt; it is an erratum. |

## 4. The first two steps

### Step 1: the rule change

- **Scope:** the text above, stored as a proposal under a new folder in `docs/plans/`. One blind review in a new read-only Codex conversation on a sparse clone holding the proposal, `CLAUDE.md` and `ROADMAP.md`, with the four questions of 2026-12-10. Then a pull request with the `Lane-Approval` trailer, as Convergent reviews landed (`docs/plans/convergent-reviews/README.md:158-176`).
- **Out:** the gate protocol, the blind-review rule, items 2 to 6, any stop or approval, any reclassification of past findings or labels, and anything in `src/` or `calibration/`.
- **Maintainer stops:** 2 (the go-ahead for the text and its blind review; the adoption citing the tree SHA). A third only if the blind review says not to adopt.
- **Most likely failures:**
  1. The blind review reads (b)'s excluded starts as relaxing tamper or order protection and asks for edits. This is likely, and the adoption stop absorbs it as on 2026-12-10.
  2. Reviewers relabel scenario findings as (a) "missing evidence", so the count of blockers does not fall. The phrase "evidence the charter names" is the guard, so charters must name it.
  3. Disputes over whether a (b) test "fails for the stated reason" land on the maintainer and add stops, or the reproduction tests grow into new machinery.

### Step 2: C1 under a lock, comparison unchanged

- **Scope:**
  - One phase, opened after step 1 is adopted, with the bundle taken from `calibration/v0.5.27/` at `V`.
  - `c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py`, `compare/run_c1.py` and the algorithm of `compare/verdict.py` stay byte for byte. Only the labels and the disclosure grow. A lock precondition checks an empty diff against `V` for those paths.
  - Only what blocks under the new rule is fixed. For F3 the fix goes on the package-check side, with its failing test, so the comparison path stays untouched. The 60-line stop is kept (`docs/plans/v0.5.27-charter.md:97`).
  - The pre-registration cites the six attempts, X1's counts and X-01. It states that the result of the unchanged table is foreseeable and that this is not a blind confirmation.
  - E4, C1 and V1 are named reruns, each with its reason and procedure.
  - Reviews: one freeze review, one fix, one delta round, then the gate.
  - After the run: seal, V1, recount, and the notice and e-mail sent by the maintainer.
- **Out:** any change to rule 4.3, to a manifest row or to the verdict table; `FRAGILE`; any contact with the author before the seal; C2 to C5 and `check1/`; `src/`, dependencies, R11 and R12 in the core; a new recorder or state machine.
- **Maintainer stops:** 6 (opening; lock; run; notice and e-mail in one comment; close; publication after the reply period).
- **Most likely failures:**
  1. The fresh freeze review of the new commit finds reproduced blockers beyond the one fix round: a seventh close without a lock.
  2. The package comes out incomplete on the real files, because the package check and the logger have never run on them. That gives `INCONCLUSIVE` and consumes the one run.
  3. The foreseeable negative verdict is contested: the author's reply shows a procedure question (X-01). That means a second claim and lock, a wait of 30 to 44 days, and a first public result that needs careful wording.

If the maintainer is not willing to send a negative notice on the unchanged rule, step 2 should not open. Changing the rule first is not the alternative.

## 5. What blocks the plan in the current rules and records

- **C1 is paused.** Step 2 needs a new decision in #218 (`docs/validation/v0.5.28/close-v0528-body.md:9`, `ROADMAP.md:141-144`). The authority to confirm on files already read ended with v0.5.27 and must be granted anew (`docs/plans/v0.5.27-charter.md:24-26`).
- **Unexposed data.** `CLAUDE.md:131-134` asks for confirmation on unexposed or prospective data. After X1 the 54 comparison values are exposed, so the basis "no choice of Refute rests on the files" now holds only if the comparison path is byte-identical to `V`. The charter must say this, and a gate may still object.
- **Rerun.** X1 put a status on record for the 54 rows, so the locked run and V1 are reruns under `CLAUDE.md:119-123` and need their reason and exact procedure approved in the charter. The "not a rerun" argument of `docs/plans/v0.5.28-charter.md:19` no longer applies.
- **Rule change.** It needs its blind review first (`ROADMAP.md:69-72`) and binds only phases opened after its adoption (`CLAUDE.md:150-152`). Step 2 cannot open before step 1 is recorded.
- **Lanes on hold** (`ROADMAP.md:112-115`). The `CLAUDE.md` edit lands by pull request with the maintainer's approval of the tree SHA, as on 2026-12-10.
- **Charters that order quotations.** A charter that tells the freeze prompt to quote long sections (as `docs/plans/v0.5.27-charter.md:98` did) conflicts with the 40-line cap. The step 2 charter must cite by section.
- **Step 4** changes the code hash (`docs/backlog/audit-2026-12-12-findings.md:28`). It needs its own phase and cannot run while a C1 lock is open (`CLAUDE.md:222`).
- **Step 5** is ask-first public text (`CLAUDE.md:447-448`) and stays under the embargo until the reply period ends (`docs/right-of-reply.md:41-42,97-98`).
