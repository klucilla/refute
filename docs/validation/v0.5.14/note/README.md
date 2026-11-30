# The v0.5.14 note: its records

Labels: `exploratory`, `method_status: not_validated`. The note
([`f1-real-noise-note.md`](f1-real-noise-note.md)) is a draft for the maintainer's approval at the
phase's stop 2; it is not submitted anywhere.

**The records it uses** (the charter, item 2), each with the SHA-256 of its committed blob, copied
from `docs/plans/v0.5.14-charter-prep/known-results-r2.md` (generated from git) or from
`make_table.py`'s output (the phase's run log, run 32):

| Record | SHA-256 |
| --- | --- |
| [Panel R result](../../v0.5.13/step3/s3-result-r.json) | `69b98b33875ec88f3c02138a03ac0abb95499ecae7ad5b69e6593259551923da` |
| [Panel R frozen input manifest](../../v0.5.13/manifests/s3-manifest-r.json) | `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391` |
| [BM diagnostic](../../v0.5.13/step3/bm/bm-diagnostic-v2.json) | `4296271f62600a1f452b00cfcf0cd498245f8be1e92e62578761389c6fd06ac6` |
| [BM report BO2](../../v0.5.13/step3/bm/bo2-report.md) | `a496c555db6c7fe9aa8f3fe8ebada0cdc73316a8a9d9864eb786e32e408f49cf` |
| [Stage A record](../../v0.5.13/step3/c4a/c4a-stage-a.json) | `44005540960c5f3b54c82a9bb98d049cdacff12b4fc7b468a9a296b77f5bdf4b` |
| [Stage A note](../../v0.5.13/step3/c4a/note-2026-11-30-stage-a-exit-1.md) | `49dc48dc02b6f5499d33c67ed823aabdfbcb3e9e41112c3c82ea055bf4646d08` |
| [Correction 4's blind review, the answer](../../../plans/v0.5.13-spec-correction-4-blind-review/result/answer.md) | `4387a7f6f97ee768db8728369985c31ca3652df7d4c11120b281e028ce10ffe1` |
| [The gates review (a language-model review)](../../../plans/direction-2026-11-30/gates-review-answer.md) | `cc4d941e0ce9ad6f4d6f60a412cf2686247b8c542ac025ed984f2bd1827b64f8` |

- **Table 1** (`table1.csv`, `table1.md`) is made by `make_table.py` from the first, second and
  fourth records, read from git; it formats recorded values and does direct arithmetic only. Its
  run recorded the commit as given ("HEAD"); the run log's `head` field of run 32 names it.
- **The word count** (`word_count.py`) approximates RNAAS's rule; the editorial office's count is
  final.
- **The two language-model reviews** (correction 4's blind review and the gates review) are cited
  in the records only; the note takes no number from them.
- **LEO-Vetter's code was never run** by Refute; the note says nothing about its behaviour.
- **Sources** (RNAAS, AAS, MAST, the references):
  [`../zenodo/sources/sources-2026-11-30.md`](../zenodo/sources/sources-2026-11-30.md).
