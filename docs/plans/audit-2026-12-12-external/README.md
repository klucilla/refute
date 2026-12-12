# External technical audit of 2026-12-12

- **Asked for by:** the maintainer. **Made by:** another AI, which the text does not identify.
- **Commit audited:** `ffc9f462ff3172358a1b1074817e76d0c21f1f17`.
- **The text:** [audit.md](audit.md), in Portuguese, as it was received: 53 285 bytes, SHA-256
  `8884a32adbd8c7363f9913ff5c3148d1660ee54d83dfe82f0a48a47cc9152d12`. It is never edited. Its relative links start at the repository's root, where
  the file was written, so they do not open from this folder. The repository is in English; this text stays in its own language
  because it is kept as evidence, word for word, at the maintainer's request.
- **What it is:** an outside opinion. It is not a gate, a blind review or a round's review, and it changes no verdict.

## The 19 findings and their status

Each was checked by reading the lines it cites, at that commit. None was found not to hold. The open ones are in the
[backlog](../../backlog/audit-2026-12-12-findings.md), with file and line. The corrections and their controls are in
[tools-hn](../../validation/v0.5.25/tools-hn/README.md).

| ID | Finding | Status, 2026-12-12 | Reason |
|---|---|---|---|
| A01 | Comparison of dossiers accepts incomplete results | backlog | The finding holds. In `src/refute/core`, outside the phase's scope. |
| A02 | An invalid coverage may give `SURVIVED` | backlog | The finding holds. In `src/refute/core`, outside the phase's scope. |
| A03 | The TESS dossier may list files that were not analysed | backlog | The finding holds. Outside v0.5.25's scope. |
| A04 | What is verified is read again before its use | corrected in this block for the v0.5.25 tools; the rest in the backlog | The audit (E1b), the page check (E3b), the input check (E2b) and the recorder read each input once and hash what they use, and the recorder compares what an execution used with what it recorded before the start. `core/run.py` is outside the phase's scope, and `c1.run` does not run before the lock. |
| A05 | An incomplete measurement may be read as zero | corrected in this block | A number that is absent, null or not a measurement, and a folder that cannot be listed, are `unknown` and stop the next execution. Nothing was added that guards, limits, reserves, recovers or repeats. |
| A06 | Concurrent writes of records and locks | backlog | The finding holds. Two of its three places are in `src/refute/core`; in `record.py` mutual exclusion would be a guard, which the phase does not add. |
| M01 | The local environment has an older `filelock` than the lock | corrected in this block | `uv sync --locked` changed one package: `filelock` 4.2.4 to 4.3.2, the version approved in OPEN-V0524, item 3. An automatic check is in the backlog. |
| M02 | Repeated YAML keys are accepted | backlog | The finding holds. Outside v0.5.25's scope. |
| M03 | A missing ledger may be valid | backlog | The finding holds. Outside v0.5.25's scope. |
| M04 | Manifests accept repeated paths and no content | backlog | The finding holds. Outside v0.5.25's scope. |
| M05 | Permanent failures are tried again | backlog | The finding holds. Outside v0.5.25's scope. |
| M06 | The ML readers use too much memory | backlog | The finding holds. Outside v0.5.25's scope. |
| M07 | The archive holds whole files in memory | backlog | The finding holds. Outside v0.5.25's scope. |
| M08 | Internal information may reach exported dossiers | backlog | The finding holds. Outside v0.5.25's scope. |
| M09 | An unexpected type in a promotion record breaks the run | backlog | The finding holds. Outside v0.5.25's scope. |
| B01 | The claim and lock are read for each target | backlog | The finding holds. Outside v0.5.25's scope. |
| B02 | Restoring the environment may disturb other threads | backlog | The finding holds. Outside v0.5.25's scope. |
| B03 | The documentation of the offline draw differs from the code | backlog | The finding holds. Outside v0.5.25's scope. |
| B04 | No required static typing or coverage measurement | backlog | The finding holds. Outside v0.5.25's scope. |

A is high, M medium and B low, as the audit has them.

The audit ran the test suite in a copy of its own. It left two folders in `.cache/` (git-ignored, about 697 MB, with junctions),
`qa6d0b3a` and `qatmp6d0b3a`. They were not opened or deleted in this block.
