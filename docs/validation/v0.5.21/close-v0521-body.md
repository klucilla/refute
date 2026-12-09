CLOSE-V0521 92a64987157c5a1968e969d39d81e945f758cb8b

v0.5.21 (the visual side of `refute demo`): the gate and the close. Each decision below has its own approval.

1. **The report.** `docs/reports/v0.5.21-report.md` is approved as committed at `92a64987157c5a1968e969d39d81e945f758cb8b` (END-V0521, item 2, with its three corrections; SHA-256 `a9170488292e70641e89aaba61c03a9df01b7eff6fe58cde79b0595367cce8b7`, 25,286 bytes). It is not edited after this; any later correction goes in a separate dated file. **Approved.**
2. **The gate, as run under END-V0521, item 4.** The deterministic check passed first (`git diff --stat d60705be..92a64987`: `ROADMAP.md`, the report, `tests/v059/test_prototype.py` and four new files under `docs/validation/v0.5.21/`). Then one new read-only Codex conversation (Codex CLI 0.167.0-alpha.3.2, `gpt-6.2-sol`, effort high, thread `01a25aa3-dbfb-7e82-b737-e08fd1f3a58e`) ran on a clean clone of `92a64987`, outside the round budget. Prompt: the gate-review protocol with the phase name `v0.5.21` (SHA-256 `b733c0729dadfd89ec363614cdf82da7d62b194531e17fe5d4f89689ee4f57ab`, 4,853 bytes). Answer: SHA-256 `ba9b54daae6d9d74e27ca68c908392a76aad6cf85ed34e2cd7efaf9777030aff`, 8,504 bytes. Result: `REFUTED`. Criteria 1, 2 and 3 MET; criterion 4 NOT MET. One critical finding (the missing record of criterion 4), three important (G21-1 to G21-3), one minor (G21-4). **Approved.**
3. **The findings.**
   - The critical finding is criterion 4 itself: it stays not met. Resuming it needs a new decision of mine.
   - G21-1: the first `src/` commit (`3eb997a3`) entered while a condition of STOPA-V0521, item 3, was still open; the coverage-unit exception came later, in STOPPT-V0521, item 4. It is recorded as a deviation. No result depends on it.
   - G21-2: the README's summary of the blind holdout says more than the access log covers. The hidden year is detrended first, and only the window and band measurements are logged. Its correction is public text and needs its own approval.
   - G21-3: the timed CLI run and its workers are not network-blocked; only the pytest process is. To be fixed in engineering work.
   - G21-4 (minor): run 1's peak disk was not measured. The clone cleanup listed roots and counts, not files.
   - This comment is their record. The closing commit also adds them, one entry each with this comment's id, to a new file `docs/backlog/v0.5.21-gate-findings.md` (the backlog split adopted in DECISIONS-2026-12-08, item 6, starts here); nothing is posted in #59.

   **Approved.**
4. **The close.** v0.5.21 is closed under the advance rule, case (c), with the label: 'closed with declared limits (gate REFUTED: criterion 4 not met, no record of an outside run, END-V0521, item 1; criteria 1 to 3 met; G21-1 to G21-3 important and G21-4 minor, tracked in docs/backlog/v0.5.21-gate-findings.md)'. The demo runs `fast_plan_dict()`, not a v0.5-line battery, so no earlier phase's label is carried. No phase is open after this. **Approved.**
5. **The closing commit**, one commit and one push, the last records of block 8 (END-V0521, item 3); no cap changes. It contains:
   - this comment stored byte for byte under `docs/validation/v0.5.21/`;
   - the review stored unchanged in `docs/gates/v0.5.21-review.md`, with its prompt, its record (model, thread id, prompt, SHA) and an English translation;
   - `docs/backlog/v0.5.21-gate-findings.md`, as item 3 says;
   - `ROADMAP.md`:
     - "Current phase": no phase open;
     - v0.5.21 moved to "Previous phase record", with this label; criteria 1 to 3 ticked and criterion 4 left unticked;
     - a row in "Closed phases";
   - `docs/STATUS.md`: the v0.5.21 line updated to closed, with the label;
   - `tests/test_lane.py` and the link test run before the commit.

   **Approved.**