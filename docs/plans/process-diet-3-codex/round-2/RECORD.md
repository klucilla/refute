# Record: Codex's round 2 on Process diet 3, fidelity only (2026-11-30)

- **What:** one read-only Codex round on the fidelity of
  [`process-diet-3-final.md`](../../process-diet-3-final.md) to its sources, under the maintainer's
  block CC, item 8 (#218, block recorded in comment 7292898199). A new thread; no earlier round
  resumed.
- **Model:** `gpt-6.2-sol`, reasoning effort `high` (the Codex configuration); sandbox read-only,
  CPU affinity 8 to 31, through `.cache/v04/tools/codex_affinity.ps1` with `-Workdir` set to a
  clean detached checkout in `.cache/v0514/pd3-fid-checkout`.
- **Thread id:** `01a22e7d-310c-7771-a6ef-1185d31fefad`.
- **Usage:** 600,885 input tokens (516,096 cached), 6,718 output tokens (2,405 reasoning), as the
  events file reports.
- **The commit reviewed:** `c0430f23782c4d663d95fd12c005f5a4d323fd4b`.
- **The prompt:** [`prompt.md`](prompt.md), 2,948 bytes, SHA-256
  `b2905cccde9fd785b4693046559424d02d50e54a0846d5efdba374a450d60aea` (v0.5.14's run log, run 126).
- **The answer:** [`answer.md`](answer.md), stored unchanged, 4,140 bytes, SHA-256
  `d9353b97500d68468e578a16704272f4642c5bc67608a8af4bcd6ead5ebb1cf0` (run 133).
- **Its verdict:** `FAITHFUL_WITH_FIXES`.

## What was done with each finding (not reviewed again: one round per item)

1. **B5's bold "public":** restored as the review gives it ("or **public** targets already
   exposed"); open point P14 now asks only whether the bold stays in `CLAUDE.md`.
2. **The semicolon after the guarded-change bullet:** removed.
3. **Placements already fixed in the diff:** a note before the `## Two lanes` block says its order
   is one reading only, not decided, and names open points P9, P11 and P13; the wording is
   unchanged.
4. **B7's merge sentence against S7-a:** added as open point P15.
5. **Section 10's map of D:64-66:** corrected (row 8's text in section 3, step 4's in section 6).
6. **`ROADMAP.md:84-85`:** open point P10 now names the reviewed commit at which those lines held
   the quoted text (checked: run 128); the quote itself is unchanged.

**On the scripted check** (`fidelity_check.py`), after Codex's remarks: check F now accepts only
whitespace, table pipes and rules, bullet markers and a period as residue (no `,`, `;` or `:`),
and check H looks for each hash in the header only. Codex's other remarks stand as limits of the
script: checks A to D find each text anywhere in the file, not at its prescribed place; check G
uses fixed line ranges and does not verify what section 10 says of them; the script has no anchor
check (the anchors were read by hand and by Codex). The script's report is
[`fidelity-report.json`](fidelity-report.json), from the final text as committed with these
fixes (v0.5.14's run log, run 134).
