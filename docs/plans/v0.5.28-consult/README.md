# The one consultation of 2026-12-18 on the v0.5.28 charter: how to run the comparison without a lock

The maintainer's block message of 2026-12-18 allows one doubt per question with one Codex consultation and one Claude Fable 5.2 subagent, each read-only. The doubt:
both entry points of the C1 comparison of `calibration/v0.5.27/` need a lock (`logger.py`; `compare/run_c1.py`, `main`, through `bundle.load`), and v0.5.28 may make none.

| File | What | Bytes | SHA-256 |
|---|---|---|---|
| [`prompt.md`](prompt.md) | the question, given to both | 2,055 | `534c1e55dbd86e2afeced722deea83623e98339755f37d5e4bbac4acd26dae5c` |
| [`codex-answer.md`](codex-answer.md) | Codex, gpt-6.3-astra, a new conversation `01a28928-d09e-7cd3-9c4c-37e3a0e6662f` (read from its events file), read-only, on a clean clone of `70c45e90` | 3,038 | `1b2a7573ef0b611711310e61905efa8f0bb5656a5def2b08d9ac5f6ecf57600e` |
| [`fable-answer.md`](fable-answer.md) | a Claude Fable 5.2 subagent, read-only, on the same clone (its report, as given) | 3,040 | `fc75f43e342caa1f3c4dfc5c7c04a5766df0647bbcfa4fbb5f8fd6523fcede21` |

**Both chose option A:** a driver outside the bundle calls the package's unchanged comparison function, `run_c1.compare()`, in place of `main()`'s lock check. Neither found that
`compare()` reads the lock. Both reject a local lock (option B). What the charter takes from them:
- the input check is a rerun of E2b (Codex), so the charter names it as RR1, with reason, procedure and trigger;
- the driver must keep `main()`'s other refusals and stay outside `calibration/v0.5.27/`, and the run uses `-I -B`, or a stray file makes `changed_since` true (Fable);
- `verdicts.json` holds a verdict-shaped token that is never cited as a verdict (both);
- the rerun check of the 54 rows: Fable left v0.5.22 and v0.5.26 unchecked. The agent checked them: v0.5.22's report says that no comparison was made and the author's code was never run, and v0.5.26's run log is empty.
