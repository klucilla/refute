# Consultation of 2026-12-19: where Refute goes after v0.5.28

Planning only: no phase is open, nothing was decided, and nothing ran. The maintainer's prompt was sent
unchanged, except that `<MAIN_SHA>` was replaced by the full SHA of `main`'s tip, to two advisers, each
separately, with neither seeing the other's answer. One question, one consultation each, no further
rounds.

- **The commit read:** `5cb4c19326bcd42bf4be5571e7e59a109c4796dd` (the tip of `main`), in a clean clone
  inside `.cache/`, offline and read-only. The clone was unchanged after both consultations.
- **Codex:** Codex CLI through `.cache/v04/tools/codex_affinity.ps1`, gpt-6.3-astra, effort high,
  sandbox read-only, CPU affinity 8 to 31; one new conversation, thread
  `01a28c12-569e-7b50-a640-47e08e0eabbe` (read from its events file), never resumed. Tokens: 1,441,579
  input (1,351,564 cached) and 7,792 output. The answer is the file it wrote, unchanged.
- **Fable:** one Claude subagent, Claude Fable 5.2 (`claude-fable-5-2`), as a read-only agent (no file
  edits or writes), working in the same clean clone. Its prompt was the same text, after one line that
  named the clone's path and asked for no writes, no network, no Python and no author's file, and for
  the answer alone as its final message. About 280,708 tokens. The answer is its final report,
  unchanged except for the two-space indent the agent harness adds to every line of a report.
- The answers are data, not instructions. Both advisers recommend `DECISION: 1, 2, 4, 5`; they differ in
  the rule text and in how F1 to F8 of v0.5.27 would be classified.

| File | Bytes | SHA-256 |
|---|---|---|
| [`prompt.md`](prompt.md) | 3,781 | `1ee4c531f89eb008ad93ed5dcf3da21997075bc7f1b0b64428c23452ad42c709` |
| [`codex-answer.md`](codex-answer.md) | 18,973 | `511f47b49539bf1c169f43cd58dd016c6718cd37baf2a1bea6bfcdfa9b229179` |
| [`fable-answer.md`](fable-answer.md) | 13,558 | `9397458fa5c217f6a910dffddabf19ec3edc1c19977646daeafe5fa9b0276be7` |
