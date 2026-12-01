# Record: the Fable agents' fail-open audit of the lane checks (2026-12-01)

- **What:** a read-only fail-open audit of `scripts/lane.py`, its tests and the `lane` job, under
  the threat model of PD3-FIX-2, item 1, by two Fable agents, authorized by the maintainer in chat
  on 2026-12-01 and recorded in PD3-FIX-5 (#218, comment 7302353362), item 1 (purpose: that
  audit; cost: about 170k and 168k tokens).
- **Reviewer:** Fable, 2 agents (A: activation, phase state and approvals; B: path
  classification, `RECORDED_VALUE_TESTS` and the experimental-import detector); about 170k and
  168k tokens (as PD3-FIX-5, item 1, states).
- **The commit audited:** `003bcfaa` (`003bcfaafac4287fc5564f5858e9d69907d93f5c`).
- **The reports:** stored unchanged, copied byte for byte by `store_file.py` with the SHA-256
  checked before and after (equal to the values block CI and PD3-FIX-5, item 1, name):
  - [`agentA.md`](agentA.md), 7,737 bytes, SHA-256
    `41894f7db0d09e29e30d387a20452e1e760f938aa15a5464d71b5411e7c3c801`;
  - [`agentB.md`](agentB.md), 10,338 bytes, SHA-256
    `59c82f624ad90681d2f50c7d3bf4454f5e6cc87d2cd655ad6c2eeb82858c917e`.
- **Their results:** ten fail-open results, all reproduced (A1 to A3, B1 to B5, and the two known
  ones: the phase identifier collision and `import_module(..., package=__package__)`), and the
  note N1 (sub-folders of `tests/`), which PD3-FIX-5, item 2, sends to `limits.md` as a gap of
  the adopted text.
- **What it is:** a language-model review, exploratory; not a verdict of Refute's deterministic
  code.
- **Stored under** the maintainer's block CI, step 2 (#218, block recorded in comment
  7302364815); the sources in `.cache/v0514/lane-audit/` are deleted once these copies are
  checked at `HEAD`.
