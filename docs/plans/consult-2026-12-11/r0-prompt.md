R0: conditions for approval, before any code exists. A new, separate, read-only conversation. Answer in English only.

Repository: the working directory, a clean clone of `klucilla/refute` at
`85bc2fc9ef08c18c3dcdc4321bc1a012f8af5085`. No phase is open and no charter exists. Do not modify any
file. Do not use the network.

Read these files (SHA-256 of each file's bytes at this commit):
- `CLAUDE.md` (the binding rules): `70e9b06fd5f119bba35b2272667a6b4b8919f01a130709bd1610efec3052d182`
- `ROADMAP.md` (how phases work, the advance rule, the phase records): `f5cc158d353a845d341572abd556a0b699d31de2cc17ce58e442136959b29947`
- `docs/plans/consult-2026-12-11/A2-minimal-design.md` (the design and its charter skeleton, section 4):
  `bedf6e1e71f33a2000964dda7e4a9d4da746c70cf9ca64a9e1cc2862f974f22d`
- `docs/plans/consult-2026-12-11/A1-diagnosis.md` (context only: a diagnosis of the three earlier
  attempts): `30fed7f04919f621f95f569105d1d80a5da4a757ac7349f8753de381c10c0891`
- The findings of the earlier attempts:
  - `docs/backlog/v0.5.22-freeze-review-findings.md`: `d4622cb5d9ba6b272a6e86c6d43396cbb810ef4bfc9dc14e7213f5b20faa4d85`
  - `docs/backlog/v0.5.23-lock-spec-findings.md`: `4d639dd0056246cc6d865404a84f2d096259ded1040ad2fc1ddcc974fc17e103`
  - `docs/backlog/v0.5.24-lock-spec-findings.md`: `f3e5b3159e5be637dd7dfcb5e9aeb128f416171e7b22ae1e5bf94edf4f851556`

You may read any other file of the repository that these cite (charters, lock-specs, review answers,
the v0.5.24 bundle under `calibration/v0.5.24/`) to quote it exactly.

The question:

A future phase would implement the design of A2, option B, with the charter skeleton of its section 4. Before any code is written, list every condition you would need in order to return APPROVABLE for its lock-spec and its freeze review. For each condition: an ID, the rule or charter line it enforces (quoted), the deterministic check or record that would show it, and the scenario it prevents. Then list separately: (1) anything in the design that a binding rule forbids, quoted; (2) the verdict-level risks you consider still open. Do not review code; none exists yet.

Output format:
- First, the conditions, numbered C-01, C-02, ..., grouped by topic; each with the four fields asked.
- Then "(1) Forbidden by a binding rule": each item with the design text and the rule text, both quoted
  with file and line; or "none found".
- Then "(2) Open verdict-level risks": each in one or two lines.
- End with the count of conditions and, in one line each, the five you consider weightiest.
