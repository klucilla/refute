FIX_REQUIRED

1. `HEAD` matched `e2a37129` and was on `main`. B1’s sentence matches after rewrapping, and both Python edits, the test and all of §9 match exactly. The only other edits are the four mandated additions and prose rewrapping (`answer.md:42–78,103–148`, `AMEND-V0518-1.md:4`, `v0.5.18-f1-correction-5.md:18–22,74–79,136–196,212–213`, `f1c5.py:38–39,408`, `test_v0518_f1c5.py:446–455`).

2. Yes. §7 matches the code’s contrast tolerances of relative `1e-9` and absolute `1e-13`, and relative `1e-12` for each weight sum. §8 adds per-case `V / Var(c)` reporting to the synthetic harness. Binding estimators, constants and thresholds are unchanged (`v0.5.18-f1-correction-5.md:135–151`, `f1c5.py:382–384,394–408`).

3. The proof rejects changes to normalized text, but it still returned `ok: true` when I moved the new test’s assertion outside its loop in memory (`cy_texts.py:115–116,183–203`, `applied-proof.json:162–166`). After `cy_texts.py:203`, add this exact check against the independently verified revision:  
   `ok = ok and (ROOT / rel).read_bytes() == subprocess.check_output(["git", "cat-file", "blob", f"e2a37129dce64daa789d7e17014a4d4fcdf76fbd:{rel}"], cwd=ROOT)`

4. Seq 1 is marked with `event: "late"` and `late: true`. It matches the Status on what the toy look informed, with no binding stream or rejection count. The original peek artifacts were unavailable locally, so I verified consistency with the Status (`run-log.jsonl:1`, `v0.5.18-f1-correction-5.md:18–22`).

