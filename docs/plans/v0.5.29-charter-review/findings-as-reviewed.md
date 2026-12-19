# v0.5.29, step 2: the open blocking findings of v0.5.26 and v0.5.27, classified under Amendment 1

> **The builder's classification, a draft for the v0.5.29 charter (#218). It is not a review.** No phase is open. Under CLAUDE.md, Convergent reviews, Amendment 1,
> item 1, a disagreement between a reviewer and the builder on (a) or on a (b) test goes to the maintainer. This changes no earlier record, verdict or label: v0.5.26 and v0.5.27
> closed as recorded, and their findings stay as written in their backlogs.

**The rule.** Amendment 1 applies to phases opened after its adoption (2026-12-19, [#218 comment 7869259369](https://github.com/klucilla/refute/issues/218#issuecomment-7869259369)),
so to v0.5.29. A finding blocks only as (a), established (a rule, a prerequisite or required evidence breached at the reviewed commit, or a complete checkable trace to a wrong status
or a breach), or (b), reproduced (an offline synthetic test, run unchanged on the reviewed commit, that fails for the stated reason). Everything else is non-blocking (item 6).
**The reviewed commit** is V = `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`, the commit the v0.5.29 bundle would start from (`calibration/v0.5.27/` is unchanged on `main`). A
requirement that only a closed phase's charter made is not in force; where V does less than such a requirement said, the v0.5.29 charter states what V does.

**The findings:** 17. v0.5.26: D1 and B1 to B4 ([backlog](../backlog/v0.5.26-freeze-review-findings.md)). v0.5.27: F1 to F8 of the freeze review, and the four build-review findings
it found still open, B1, B3, B5 and B9 ([backlog](../backlog/v0.5.27-freeze-review-findings.md)).

## Result: 2 blocking, both (b); 15 non-blocking

| # | Class | Reason |
|---|---|---|
| **F1** (and build B1) | **(b)** | One edit after the lock, which the lock must detect: in the E4 clone, `compare/` or the bundle folder becomes a junction to the same folder of another fresh clean clone of K. `compare/bundle.py:35,44` takes `TOP` from its resolved place and `check_bundle.py:313` checks `bundle.TOP`, so the whole lock check moves to the other clone and **passes**: a wrong verification status. Test below: 2 of 2 fail on V. The part of F1 as written (the checker imports its own modules before the inventory; the evidence command reads ordinary files) reaches no listed consequence: non-blocking, a declared limit (both advisers agree). |
| **F3** | **(b)** | An input the procedure accepts: an author's integer-valued float (`253.0`) compared `exact` inside a list, the form of C1-02 and C1-10. `run_c1.py:209-220` writes an error row `not_recordable` that keeps `value_type`; `package.py:65-70` refuses it, so the comparator's own package is not complete: C1 `INCONCLUSIVE` in the private record, criterion 4 unmet, the one run lost. Test below: 1 of 1 fails on V. |
| F2 (and build B5) | non-blocking | Every example is a package the comparator never writes: a test needs a hand-made output, which (b) excludes. No rule requires refusing such packages. Hardening. |
| F4 (and build B3) | non-blocking | Interleaved entries, `complete: true` with a timeout or a nonzero exit, missing fields, approvals or E4's copy need a hand-made log or a second fault (`logger.py:268` cannot write `complete` with a nonzero exit; it writes each pair in order). No standing rule makes the recount the check of approvals and order: the charter gives that to the operator and the gate, from the log, and states what the recount checks. |
| F5 (and build B9) | non-blocking | A child started with no time left needs an injected clock or slowed I/O, which (b) excludes; with a 120-second bound and local git no trace reaches it without one. The disk bound is the evidence of a cap: the v0.5.29 charter sets its caps with every clone counted. |
| F6 | non-blocking | The requirement was the v0.5.27 charter's section 5.2, not in force. V1 yields no result by design (build B8), so its private record holds no coverage; E4 writes no provenance. The charter states what each private record holds. |
| F7 (and build B9) | non-blocking | It concerns the before-evidence of fixes already in V. Item 2 asks for evidence of a fix for a blocking finding fixed in the phase; v0.5.29's freeze review reads the whole frozen commit instead. The slip stays in v0.5.27's errata. |
| F8 | non-blocking | The prompt of a closed review. v0.5.29's prompts follow Amendment 1, item 7, and cite by section. |
| D1 (v0.5.26) | non-blocking | Not open at V: fixed in v0.5.27 (build B1, `test_b1_the_whole_lock_check_opens_nothing_behind_a_link`). What remained of it is F1. |
| B1 (v0.5.26) | non-blocking | Resolved at V: `remove_inside`, `test_no_git_clean_in_the_phase_tests`, `test_remove_inside_deletes_only_inside_the_test_folder`, `test_b2_no_test_of_this_file_deletes_but_through_remove_inside`. |
| B2 (v0.5.26) | non-blocking | Its mechanism is gone at V (no admission); the logger refuses to begin beside its own after-record: `test_prerequisites_that_fail_begin_nothing`. |
| B3 and G-01 (v0.5.26) | non-blocking | Gone at V: no code reads a state from entries or records. |
| B4 (v0.5.26) | non-blocking | Gone at V: nothing reads refusals; a call that is not understood writes nothing: `test_a_call_that_is_not_understood_writes_nothing`. |

The four build-review findings are counted once each (B1 with F1, B3 with F4, B5 with F2, B9 with F5 and F7): 5 + 8 + 4 = 17 entries, 2 blocking.

## The two (b) tests, run unchanged on V
Each file is in [v0.5.29-findings-under-amendment-1/](v0.5.29-findings-under-amendment-1/), copied as is into `tests/` of a clean clone of V at `.cache/v0529/v`
(`git rev-parse HEAD` = V, `git status --porcelain` empty), and run there through `scripts/run_tests_affinity.ps1` (CPUs 16 to 31) under the memory guard of `.cache/hq/guard.py`
(floor 20 GB). Synthetic fixtures only, made by the helpers of `tests/test_v0527_run.py` at V; nothing real is read. Counts are from the JUnit XML; in the stored copies the
`hostname` attribute is replaced by `<host>` and nothing else changes.

| Test | SHA-256 | JUnit (tests, failures, errors, skipped) | Failure, as JUnit gives it |
|---|---|---|---|
| [test_v0529_f1_reproduced.py](v0.5.29-findings-under-amendment-1/test_v0529_f1_reproduced.py) | `b40512d6bf4ccd5d82f10303522b878a07d9b5a640f9679ff54f1ba47e3588f4` | 2, 2, 0, 0 ([XML](v0.5.29-findings-under-amendment-1/junit-f1-on-v.xml)) | "the lock check passed a clone whose compare is a junction to another clone", and the same for `.` |
| [test_v0529_f3_reproduced.py](v0.5.29-findings-under-amendment-1/test_v0529_f3_reproduced.py) | `71502acb0ac8601265d3d6a69ea1976372f6aee5137961b64db9350da1abda92` | 1, 1, 0, 0 ([XML](v0.5.29-findings-under-amendment-1/junit-f3-on-v.xml)) | "the comparator's own package is refused: ['row R5: its error does not agree']" |

The JUnit files as written: F1 `a72276d80f680bb8f006a6296a0bbcebf06cf1685966c70e45715cd1b7fcac41`, F3 `777c0c47c53d9633d227948271b58729f75080c771cd23811467b49d43dd7d88`; as stored:
F1 `94fc10a77c2d36a4d09a51c02d1c67fbd9400092061571e2aeddb66a0183484f`, F3 `379ebff9ba2c71afd338df9b843a9438eaa5949dd9ef0bdcc4ac385a4df75194`.

**The smallest fixes, for the v0.5.29 build (nothing is changed now).**
- **F1:** `check_bundle.py` checks the clone it was started from, `Path(os.path.abspath(__file__)).parents[2]`, never the resolved `bundle.TOP`. One line. The junction is then
  refused by `raw_bundle` as it already refuses one. The imports before the inventory stay a declared limit.
- **F3:** on the package side, so that `compare/run_c1.py` stays byte for byte V's: `row_problem` in `compare/package.py` accepts an error row whose token is `not_recordable` and
  that also names a `value_type` other than `int` and `float`. A few lines. The row stays an error, so that package's verdict is `INCONCLUSIVE`, as the comparator wrote it:
  the fix can make such a package complete, never change a row's status or turn the token into another one.

## The consultation (two doubts, one Codex conversation and one Claude Fable 5.2 subagent)
Doubt 1: the class of F1. Doubt 2: C1's eligibility after X1, and whether that needs a blind review. One prompt for both ([prompt](v0.5.29-findings-under-amendment-1/consult-prompt.md)), in a
clean clone of `main` at `c6425088`.
- **Codex**, a new read-only conversation, `01a28ee3-babf-7843-800e-8a0fec330b3e`, read from its events file ([answer](v0.5.29-findings-under-amendment-1/consult-codex-answer.md)):
  F1 non-blocking as written, with one qualification, that a junction for `compare/` can change the checkout examined; doubt 2: a narrow exception to Process diet 2, item 4,
  after a blind review.
- **Fable**, a read-only subagent ([answer](v0.5.29-findings-under-amendment-1/consult-fable-answer.md)): F1 non-blocking as written, but the sibling-clone junction must be tested first;
  doubt 2: the maintainer's authorization (route (a)) is available if no choice made after X1 can change a row or the verdict token.
- **What the builder did with them:** both pointed at the same untested variant; the builder wrote its test, and it fails on V, so F1 is (b). On doubt 2 they disagree; the
  charter's section 3 gives the builder's reading and the alternative, for the maintainer.
