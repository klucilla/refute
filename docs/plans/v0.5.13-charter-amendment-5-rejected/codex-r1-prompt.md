# Codex review, one round: a proposed charter amendment to charge gh calls by measured bytes (block Y, item Y3)

You are a read-only reviewer. You must not edit any file and must not run anything that writes or
that uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`.

**The task.** The maintainer asked for a dated amendment to the v0.5.13 charter that charges `gh`
calls by the measured bytes of their response, with the method of measurement, and that declares
the results already known. It is proposed, not applied.

**Read:**
- the draft: `C:\Projetos\refute\.cache\v0513\y3\v0.5.13-charter-amendment-5-gh-bytes.md`;
- the charter, sections 8 and 9: `C:\Projetos\refute\docs\plans\v0.5.13-charter.md`;
- amendment 4, for the form: `C:\Projetos\refute\docs\plans\v0.5.13-charter-amendment-4-checkpoints.md`;
- the meter:
  - `C:\Projetos\refute\docs\validation\v0.5.13\tools\launch_v4.py` and `launch_v1.py` (how
    `transfer.json` and `inbound_estimate_bytes` are charged);
  - `C:\Projetos\refute\docs\validation\v0.5.12\tools\jobrun.py` (the job object's I/O counters);
- the ledger: `C:\Projetos\refute\docs\validation\v0.5.13\caps-ledger.json`;
- the journal: `C:\Projetos\refute\docs\validation\v0.5.13\log.jsonl`.

**Questions:**
1. **The method:**
   - Is the measured bound sound as an upper bound of a gh call's inbound bytes: the max of the job
     counters and gh's stdout and stderr, plus 64 KiB per call?
   - What could it miss? Consider gh subprocesses outside the job, compressed transfer, credential
     helpers, and retries.
2. **The calibration:**
   - Does the pre-registered calibration decide whether the counters include socket reads?
   - Is the criterion strong enough? Would a body read into memory without a socket count be
     indistinguishable?
   - Propose an exact, stronger criterion if needed.
3. **Consistency with the charter:** the reservation before launch, the conservative estimate when
   exact cost is unavailable, the separate recording of reviewer costs, and no change of target or
   stop. Does the amendment stay within them?
4. **The known results:** are the stated counts and totals right against the ledger? Is any
   statement unsourced?
5. **Safety:** is any secret or token at risk? For example, gh's debug logging, which the draft
   keeps off.

**Answer:**
- one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`;
- then the findings, numbered, each with the draft's line, the evidence, and the exact replacement
  text.

Short.
