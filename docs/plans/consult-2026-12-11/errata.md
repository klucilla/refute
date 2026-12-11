# Consultation of 2026-12-11: errata

Append-only. The README of this folder is not edited; corrections are recorded here.

## 2026-12-11: "No phase is open"

- **Source:** [README.md](README.md), last line, as committed at
  `85bc2fc9ef08c18c3dcdc4321bc1a012f8af5085`: "No phase is open and no charter exists; nothing here
  starts work."
- **Correction:** when that commit was made, v0.5.24 was still the current phase in `ROADMAP.md`. It
  was closed by CLOSE-V0524
  ([#218, comment 7623364534](https://github.com/klucilla/refute/issues/218#issuecomment-7623364534)),
  recorded in commit `63ddc1e7705e265e2b989978f3da0e7dc3fe19fe`. "No phase is open" holds only from
  that commit on. "No charter exists" means no charter for the design discussed here.
- **Impact:** none on the stored reports. The Codex R0 noted the discrepancy
  ([r0-answer.md](r0-answer.md), its opening paragraph) and treated the future phase as hypothetical.
  The A1 and A2 files are unchanged.
