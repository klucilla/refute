# v0.5.16 Codex round 1 of 12: the D1 record and the tools, before any binding run

Labels: `exploratory`, `method_status: not_validated`. Block CQ, step 3 (#218, comment 7323733167).

| | |
| --- | --- |
| Reviewed | `11c9234fe28ba6211156bebd8dfd6750e11b7d02` (the D1 record revision 1 and the tools), in a clean detached checkout under `.cache/v0516/` |
| Prompt | [`prompt.md`](prompt.md), 3,075 bytes, SHA-256 `82c79fef7af518c226b80e8273b2baccef608398ce5523e189465c3567f88c6a` |
| Answer, unchanged | [`answer.md`](answer.md), 10,315 bytes, SHA-256 `f32cbacaf3de0e8e01e21d528ed8b6421f1d0db8fdd48f6398a5e030a27fb5ef` (its links point into that temporary checkout) |
| Model | `gpt-6.2-sol`, effort `high`; read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a2333c-d654-7c60-bf12-a00aeba779c4` (new) |
| Usage | 909,944 input tokens (805,376 cached), 10,405 output tokens (3,674 reasoning) |
| Verdict | `FIX_REQUIRED`, six blocking items; it ran the two self-tests and did not compute the selection |

**Settled under Working mode, item 2 (OPEN-V0516, item 4):** all six blocking items are applied, as
written where Codex gave text, in the D1 record's revision 2 and the tools, before any binding run.
None changes the charter's section 1 targets or section 3 defects; none needs the maintainer.

1. Both red tails: the two-tail envelopes in `oc_exact.py`, `d2_sim.py` and the record.
2. Valid depths modelled: b > 0 and b + D σ_ref ≤ 0.20, proved uniform in D2's synthetic model;
   a confirmation slot that fails it is a harness loss (record, section 1).
3. Zero coverage: `p_null_pass` counts no pass when no row is assessed.
4. The grid V by integer arithmetic, and Codex's text on what the search establishes (record,
   section 6).
5. The design effect stated (ρ = 0 in D1); D2's null-indicator ρ over all batches; d2f's counts,
   finiteness checks and the (n − 1) standard error.
6. Codex's text on attempts (record, section 7); the launcher rewritten on the v0.5.12 job-object
   meter (`jobrun.py`): attempt IDs, a pushed clean tree for binding attempts, D2 bound to D1's
   output hash, the whole tree's CPU recorded and capped.

Non-blocking points applied: a PSD factor when a correlation is singular, the pool maximum of the
correlations, the red contrast oriented to manifest R's alternating deeper parity, the self-test's
offset seeds enumerated in the seed check, and the chronology in the record. No second round:
the fixes change no rule, threshold or case list beyond what the round itself wrote.
