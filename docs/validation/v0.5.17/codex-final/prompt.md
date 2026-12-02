You are doing the round's final review (Working mode, item 2) of phase v0.5.17, read-only. The checkout `C:/Projetos/refute/.cache/v0517/codex-d1-checkout` is at commit `224bce9d1dfa8456f2ea8178827b3a8173227360` (detached, clean). Do not create, edit or delete files, run no tool of the phase, fetch nothing. Answer in English.

**The round's commits:** `git log --oneline 10141c1c..224bce9d` (from the D1 record through the binding chain to the gate specification). The D1 record and tools were reviewed in Codex rounds 1 to 6 (round 6 `SOUND`); the pool rule in its own round (fixes applied literally).

**Check:**
1. The binding chain as logged in `docs/validation/v0.5.17/run-log.jsonl` (seqs 3 to 8): order, single attempts, prerequisites, the derivation pushed before the verification (compare commit times and the `head`/`remote_main` fields), CPU against the 3 CPU-h cap.
2. `docs/plans/v0.5.17-gates-spec.md`: does every number match `results/check.json`, `derive.json` and `verify.json`? Is the disposition and selection (G = 100) what `verify.json` and the D1 record's selection rule give? Is the proposed correction text (its §5) exact and consistent with the derived thresholds, and are the limits stated?
3. The commits after round 6 (`cf5b578f` onward): anything that changed a tool after the D1 review, or a record that misstates a result.

**Your answer:** a verdict line `SOUND` or `FIX_REQUIRED`, then each finding with file and lines and the exact fix, briefly.
