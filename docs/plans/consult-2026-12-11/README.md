# Consultation of 2026-12-11: why the C1 lock was never reached, and a minimal design

A consultation authorized by the maintainer (#218): two Fable agents, read-only on a copy of the
repository, each answering one question. Nothing in the repository was modified and no repository code
was run by either agent. Both reports are exploratory advice; neither is a verdict, a charter or an
approval. They are stored here byte for byte as delivered.

| File | Request | SHA-256 | Bytes |
|---|---|---|---|
| [A1-diagnosis.md](A1-diagnosis.md) | Diagnose why the C1 lock was never reached in v0.5.22, v0.5.23 and v0.5.24: classify every blocking finding of the lock-spec, freeze and v0.5.24 charter reviews by what it concerns (enforcement machinery, C1 verdict risk, procedure, project-wide, introduced by a fix), quantify, name what generates them, and judge whether another attempt of the same kind would converge. | `30fed7f04919f621f95f569105d1d80a5da4a757ac7349f8753de381c10c0891` | 25,981 |
| [A2-minimal-design.md](A2-minimal-design.md) | Propose a minimal design for C1 that keeps only what a binding rule requires: separate charter promises from rules, compare options, describe a "requirements first" review protocol, and give a charter skeleton with the open risks. | `bedf6e1e71f33a2000964dda7e4a9d4da746c70cf9ca64a9e1cc2862f974f22d` | 21,144 |

The requests are described from each report's own scope; their prompt texts are not stored here.

## One line each

- **A1:** of 101 distinct blocking findings, about half concern enforcement machinery the charters
  promised and 70% of later-round findings sit in code an earlier fix added; another attempt of the same
  kind is unlikely to converge, and two verdict-side items stay open (R3-B8 and the gate's G-2).
- **A2:** recommends option B, the locked comparator run once as a `workflow_dispatch` job on a
  GitHub-hosted runner in a private repository, with caps enforced by the platform and the gate's local
  recount as the second execution, dropping `launch.py`; it needs no rule change but a change of approach
  decided by the maintainer, and gives a 72-line charter skeleton.

## Codex R0

One new read-only Codex conversation on this folder's commit lists the conditions it would need to
return `APPROVABLE` for a lock-spec and freeze review of A2's option B. Its prompt and answer are stored
in this folder as `r0-prompt.md` and `r0-answer.md`, added in a later commit.

No phase is open and no charter exists; nothing here starts work.
