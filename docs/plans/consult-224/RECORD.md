# CONSULT-224: the record

Labels: `exploratory`, `method_status: not_validated`. Stored under the maintainer's block DC (#218,
block recorded in [comment 7367020849](https://github.com/klucilla/refute/issues/218#issuecomment-7367020849)),
step 2, as DECIDE-224 ([#218, comment 7366993321](https://github.com/klucilla/refute/issues/218#issuecomment-7366993321)),
item 1, states. A language-model opinion, run by the maintainer's adviser: advice only, not a verdict
of Refute, not a rerun, not a phase, and not a correction round of #224 (CONSULT-224, item 3).
Its per-star readings are post hoc and were seen before its questions were fixed. Nothing here
changes a verdict, a limit or a record.

| | |
| --- | --- |
| The prompt, unchanged | [`prompt.md`](prompt.md), 6,569 bytes, SHA-256 `eb0aa5a903ba357b80ff55a376632142e30c4442af5f5a07712df90d97359beb` |
| The answer, unchanged | [`answer.md`](answer.md), 15,029 bytes, SHA-256 `36d9c8e6d59ab760b58769b74f6c7c3f3ddeb7804d2ba0d67a39cec49b0349f3` (Brazilian Portuguese) |
| How they were stored | copied byte for byte by `docs/validation/v0.5.12/tools/store_file.py` from the adviser's files `.cache/consult224/prompt.md` and `.cache/consult224/answer.md`, after their SHA-256 and sizes were checked against DECIDE-224, item 1, and block DC |
| English translation | [`answer-translation-en.md`](answer-translation-en.md), by the agent; the original prevails |
| Model | Fable 5.2 (`claude-fable-5-2`), one fresh read-only session run by the adviser, about 272,000 tokens (DECIDE-224, item 1) |
| Base | a clean checkout of `main` at `341eec55e1f7982f9d23ac519e401570c34e547d` (the v0.5.18 close) |
| Authorization | CONSULT-224 ([#218, comment 7363054566](https://github.com/klucilla/refute/issues/218#issuecomment-7363054566)): at most 400,000 tokens, free internet research, no observational, hidden, held-out or unexposed data |
| Verdict | **`RECOMMEND_COMBINED`**: no F1 correction 6 against Panel R's registered rule as the third round; (B) reformulate the rule with the v0.5.17 gates (§5) and pool rule revision 3 as written, taken to a blind freeze review; (C) in part, F1 abstaining on the active class for now (Path 2), or the six gates as written (Path 1); (A) demoted to exploration on the exposed Panel R; no synthetic §4 measurement |

The consult's draft scripts (`tally.py`, `tails.py`, `arith.py`, `notes.md`) stayed in the adviser's
environment and are not stored here.

The texts of the two decision comments, as the GitHub API returns their bodies (with a final
newline), are copied beside it so that reviewers can read them in the repository:
[`CONSULT-224.md`](CONSULT-224.md) and [`DECIDE-224.md`](DECIDE-224.md). The comments on #218 prevail.

**What follows.** DECIDE-224 records the maintainer's choices made with this answer and the NR-R5
recount known: item 2, #224's third and last round will not be an F1 correction 6 measured against
Panel R's registered rule; item 3, a zero-CPU diagnostic recount of the consult's three readings
(`docs/validation/consult-224/diagnostic/`); item 4, a draft charter of v0.5.19
(`docs/plans/v0.5.19-charter.md`), which binds nothing until the maintainer approves it citing its
SHA.
