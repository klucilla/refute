NOT APPROVABLE (3 blocking findings)

## Checklist

| Item | Answer | Evidence |
|---|---|---|
| (i) Separate pushed commits, in order | Not applicable at this step | `docs/plans/v0.5.29-charter.md:52–55,75,98,103` |
| (ii) Lock covers every operative file | Not applicable at this step | `v0.5.29-charter.md:33–40,60,98`, `v0.5.27-charter.md:81` (C-11) |
| (iii) No premature protected-data access | Yes, for this step | `v0.5.29-charter.md:24–25,33,53`, `v0.5.29-findings-under-amendment-1.md:36–40` |
| (iv) Coverage, PASS evidence and zero coverage | Not applicable at this step | `v0.5.29-charter.md:8,45,76`, `calibration/v0.5.27/compare/verdict.py:81–107` |
| (v) Verdict table matches the charter | Yes, as specified | `v0.5.29-charter.md:7–8,34,45`, `calibration/v0.5.27/compare/verdict.py:5–19,84–98` |
| (vi) Each exit criterion names its evidence | Yes | `v0.5.29-charter.md:73–77`. The failure dispositions have a separate defect below. |
| (vii) Required approvals recorded | Not applicable at this step | `v0.5.29-charter.md:3,22–27,97–100`. Eligibility remains disputed below. |
| (viii) Commands run offline from a clean clone | Not applicable at this step | `v0.5.29-charter.md:39–40,52–55,63–64`. The generated reproduction command has a specification defect below. |

## Blocking findings

### A1. (a) Eligibility after X1 requires an exception

**Rule.** `CLAUDE.md:78–81,114–117,131–137`, `ROADMAP.md:69–77`.

**Record.** `v0.5.29-charter.md:23–27`, `docs/validation/v0.5.28/close-v0528-body.md:5–10`, `docs/validation/v0.5.27/open-v0527-body.md:22–28`.

Item 4 requires unexposed data that did not inform the choices, or prospective data. X1 has already evaluated every comparison. Byte identity establishes independence of the comparison algorithm from X1, but cannot restore unexposed status.

The previous authorization was expressly phase-specific. The alternative recorded in `docs/plans/v0.5.23-charter-review/README.md:33–36` requires applicable authority, and I find none covering previously evaluated outcomes. Rerun approval alone is insufficient.

**Fix.** Require a narrow exception adopted after fresh blind review before opening, unless the maintainer establishes applicable existing authority. The maintainer decides this disagreement under `CLAUDE.md:192`.

### A2. (a) The failure table contradicts the registered sequence

**Rule.** `CLAUDE.md:98–101`, `ROADMAP.md:20–26`, `docs/right-of-reply.md:90–100`.

**Record.** `v0.5.29-charter.md:44,77,89–92,103–104`.

The registered sequence reaches a successful recount, sends the notice and email, observes the required reply period, and then reaches the gate. If the gate cannot establish the log evidence, line 89 records criterion 5 as not run and directs that nothing be sent.

Both communications have already occurred. This produces an incorrect criterion status and contradicts independent assessment, without requiring another fault.

**Fix.** Separate pre-notification recount or operator failure from a subsequent gate finding. For the latter, preserve criterion 5's actual evidence and prohibit publication pending the decision.

### A3. (a) The permitted changes leave the dossier's reproduction command pointing to V

**Rule.** `CLAUDE.md:256–257`, `v0.5.29-charter.md:39,60`, `v0.5.27-charter.md:92` (C-37).

**Record.** `calibration/v0.5.27/dossier.py:62–76,116–134,405–420`, `compare/bundle.py:43–47,265–275`.

Section 5 permits changing the dossier's title only. The generated README separately hardcodes `calibration/v0.5.27/dossier.py reproduce`. Following that command at K invokes the old bundle, which has no lock, and `bundle.load()` refuses it with `lock_absent`.

This is a deterministic conflict between the exhaustive permitted diff and the retained reproduction requirement.

**Fix.** Permit updating the generated reproduction command's phase path as well as its title. Verify the command extracted from the synthetic dossier itself.

## Step 2 classification

**I agree with the classification of the 17 historical findings.** Two qualify under (b) against V. They are already scheduled for correction and are separate from the three charter blockers above.

| Finding | Classification | Assessment |
|---|---|---|
| F1, junction variant | **(b)** | Valid single post-lock edit. The destination is another clean clone of K. The real checker returns PASS against the wrong checkout in both cases. |
| F3 | **(b)** | Valid synthetic comparator input. The comparator creates its own outputs, and its package verifier incorrectly refuses the error row. No second fault is introduced. |
| F2, F4, F5, F6, F7, F8 | Non-blocking, item 6 | The documented examples require excluded starting conditions, concern bounds or historical evidence, or refer to obligations that the new charter explicitly qualifies. |
| v0.5.27 build B1, B3, B5, B9 | Non-blocking, item 6 | Their remaining historical aspects are covered by F1, F4, F2, F5 and F7. The reproduced junction variant is counted once under F1. |
| v0.5.26 D1, B1–B4 | Non-blocking, item 6 | The surviving junction issue is counted under F1. The other mechanisms were removed or corrected at V. |

**F1 evidence.** `test_v0529_f1_reproduced.py:30–48`, `junit-f1-on-v.xml:23–24,48–49`, `tests/test_v0527_run.py:873–877,888–910,1190–1193`. Both failures establish the stated wrong verification status. The proposed lexical checkout-root correction addresses the cause.

**F3 evidence.** `test_v0529_f3_reproduced.py:24–35`, `junit-f3-on-v.xml:12–18`, `tests/test_v0527_run.py:103–146`, `compare/run_c1.py:209–220`, `compare/package.py:65–70`. The synthetic snapshot is sufficient to establish the package-verification defect. The JUnit demonstrates that defect directly, although it does not execute the logger or a registered scientific run.

I verified all four stored test and XML hashes against `v0.5.29-findings-under-amendment-1.md:42–48`. The bundle and fixture helpers have no Git diff between V and the reviewed HEAD.

## Additional findings

### N1. Non-blocking, item 6. F3's effect is described too broadly

`v0.5.29-charter.md:24,36,45`, `v0.5.29-findings-under-amendment-1.md:53–55`, `compare/verdict.py:88–98`, `logger.py:281–308`.

Both proposed fixes preserve the specified comparison bytes. Neither changes a computed row status or the comparator's packaged token.

However, F3 changes package acceptance. A `not_recordable` row does not universally imply `INCONCLUSIVE`, because an established checksum mismatch takes precedence. The distinction matters for the logger's effective outcome, although X1 recorded no such mismatch.

**Fix.** Limit the invariant to computed rows and the packaged token, and acknowledge that F3 changes admissibility. Qualify the `INCONCLUSIVE` example by the absence of a higher-precedence integrity finding.

### N2. Non-blocking, item 6. The root-junction inventory status is overstated

`v0.5.29-charter.md:37,41`, `check_bundle.py:187–201`, `tests/test_v0527_run.py:1753–1763`.

V explicitly reports `UNREADABLE` for a redirected bundle root and `TAMPERED` for a redirected internal folder. The proposed F1 test requires rejection but does not distinguish these two statuses.

**Fix.** State both inventory outcomes accurately and retain mandatory refusal in either case. Resolve the literal C-11 terminology before the freeze.

### N3. Non-blocking, item 6. Generated claim metadata remains historical

`v0.5.29-charter.md:12,39`, `gen_claim.py:70,86–90,132–134`.

Changing only the claim ID leaves the generated claim describing five previous attempts, a sixth attempt and OPEN-V0527. The labels update does not replace that text.

**Fix.** Permit the corresponding phase metadata corrections in `gen_claim.py`, including the previous-attempt count and authority reference.

### N4. Non-blocking, item 6. V1 prerequisite failure needs an explicit disposition

`v0.5.29-charter.md:55,85–88,95`, `v0.5.27-charter.md:45–48`, `logger.py:139–173`.

The inherited definition distinguishes a failed prerequisite before a before-entry from an incomplete execution. Line 85 covers that interval for C1, while line 88 leaves the corresponding V1 interval implicit.

**Fix.** Explicitly include failure before V1's before-entry in line 88, preserving the sealed C1 package and recording that V1 did not start.

**Review boundary.** One read-only pass at `c6425088cb7c71b5bf4d575c796089a539d669b8`. No files written, tests rerun, protected inputs opened or scientific executions performed. The JUnit assessment relies on the stored builder evidence.