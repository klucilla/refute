# v0.5.29: eligibility of the locked C1 run as a confirmation after X1 (proposed determination)

> Proposed, not adopted; no phase is open (#218). It goes to one blind review before v0.5.29 opens. Charter: [v0.5.29-charter.md](../v0.5.29-charter.md), section 3.

**The rule it touches.** Process diet 2, item 4 (CLAUDE.md): "Claims, acceptance and verdicts require locked, pre-registered confirmation on targets or data that are unexposed and did not inform the choices, or on prospective data".

**What X1 exposed.** v0.5.28's X1 ran the comparison of V = `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1` once on the author's published files, exploratory only: 54 of 54 rows evaluated, **53 agree, C1-45 disagrees**, 0 not decided. The outcome of every row is known, so the result of the unchanged verdict table is foreseeable. The author's files themselves were read earlier, in v0.5.22 (block GA). The data are therefore exposed, and the locked run would be a rerun on them.

**The basis** (charter, section 3, items 1 to 5):
1. The comparison path is V's, byte for byte: `c1_manifest.csv`, `pins.json`, `expected_inputs.json`, `inputs.py`, `compare/c1.py`, `compare/run_c1.py`, and the table of `compare/verdict.py`; V was pushed before X1 ran.
2. No comparison rule, threshold, comparison predicate, manifest row or verdict-table line changes after X1; C1-45 is untouched.
3. Apart from the labels, phase metadata, documentation and tests enumerated in charter section 5, items 3 to 5, the only code changes are the fixes of F1 and F3, findings recorded at V before X1, tested on synthetic fixtures. Neither changes how a row is computed nor the token the comparator writes. F3 changes which packages are admitted as complete; F1 changes a check, not an output. X1's public record shows no row not decided.
4. X1's private outputs are not opened during the phase.
5. The seven earlier attempts (v0.5.22 to v0.5.28) are cited with their labels.

**The declared limit, literally, in every verdict and report:** "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's. **This is not a blind confirmation.** The comparison rule was fixed on 2026-12-12, after that reading; v0.5.28 (X1) evaluated the 54 rows before this lock: 53 agree, C1-45 disagrees; the fixes of F1 and F3 were chosen after X1."

**The form asked for: a narrow exception to Process diet 2, item 4.**
- *Scope.* One locked execution of C1 (with its named reruns E4 and V1) in v0.5.29 only, on the author's published files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, may yield a C1 paper verdict although those files are exposed and X1 evaluated them.
- *What it is.* A direct replication of a published claim's own checks, whose outcome is foreseeable; its verdict says whether the locked, pre-registered path reproduces the printed numbers, not that a new prediction survived unseen data.
- *No precedent.* It changes no rule text, applies to no other claim or phase, and never to a holdout, a hidden window, a reserved confirmation set or a discovery claim.
- *Nothing else is relaxed:* pre-registration order, the lock, rerun approval, deterministic verdicts, evidence for every PASS, zero coverage as `INCONCLUSIVE`, the author's right of reply, and "results are never tuned to pass a gate" stand as written.

**Conditions that make it fall** (then no verdict, and C1 is paused with no end date, charter, section 4):
- any byte protected by charter section 5's byte-for-byte requirement differs from V's at the lock, or item 2 of the basis fails;
- a change beyond those enumerated in charter section 5, items 1 to 5, or any change to a row's computation or the token the comparator writes;
- X1's private outputs are opened, or any choice of comparison, package admission, fix, exit criterion or failure disposition is shown to have been informed by X1's outcomes, including the recorded summary;
- a new blocking finding that needs any of the above to be fixed;
- the lock is not reached in v0.5.29, or the verdict or a report omits the declared limit, X1's result or X-01.
