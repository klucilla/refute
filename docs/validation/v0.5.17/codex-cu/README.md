# v0.5.17 block CU: the round's single Codex review (Working mode, item 2; outside the budget)

Labels: `exploratory`, `method_status: not_validated`. Block CU, step 5 (#218, comment 7339936754).

| | |
| --- | --- |
| Reviewed | `633c8295c9edf9189ba62aec4ee63614d5894764` (the round's commits `fd470aff..633c8295`: the freeze review stored and applied, the report draft), in a clean detached checkout under `.cache/v0517/` |
| Prompt | [`prompt.md`](prompt.md), 1,796 bytes, SHA-256 `e1df0b7f12cf051f78c72910fdcb7c6b9b0e37c183c526f85fe6438093d25a98` |
| Answer, unchanged | [`answer.md`](answer.md), 4,812 bytes, SHA-256 `0667402355d43cb5dc6eb2ea93afe5c81aff87baf93b8a77c5089b3c9b2cae20` (its links point into that temporary checkout) |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a235f4-814d-7c02-a395-48d56f8ee75c` (new) |
| Usage | 897,496 input tokens (791,552 cached), 10,104 output tokens (3,050 reasoning) |
| Verdict | `FIX_REQUIRED`; verified: the literal application, the Manifest R check, the report's numbers, labels and chronology; criterion 1 met at G = 100 under the declared synthetic model |

**Applied** (the charter's §6: a direct fix where no target, defect, cap or standing rule changes):

- **Proof scope:** `RECORD.md` states what the comparison covers and can miss, and the anchor note.
- **Freeze-review record:** a note that the answer's S1 interval is slightly too narrow (all eight
  enclosures within [3.99991, 4.00009]); the review's thread ID marked unavailable to the agent.
- **Executed code provenance:** the report and the errata say two docstrings and one comment
  changed, seqs 1–2 record `sim17.py` at `7a503017`, seqs 3–8 and the results at `cf5b578f`
  (checked against the run log and the three result files).
- **Report limits:** the Gaussian statement made exact; the selection "potentially sensitive" to
  a redraw, unmeasured; the F1 comparison as Codex worded it; the pool file's exact size instead of
  "peak disk".
- **Adoption and next phase:** the `APPROVABLE` condition stated as outstanding; F1 correction 5
  the planned next phase, under its own charter and authorization.

**Not applied, put to the maintainer:** the pool seed's wording. The pool rule's §5, as applied
literally from the freeze review, says "Fix the literal seed" in the lock and "The seed is the
SHA-256 of the lock commit's lowercase hex ID". Codex proposes "Fix the seed derivation", with the
seed recorded after the lock commit and before any TIC is ranked. Changing the rule beyond the
reviewer's text would undo the literal application that block CU required and would need a new
review of the exact text, so the report's "What it leaves" lists it and criterion 2 is recorded
met with this finding open.
