OPEN-V0527 8077cf48dbe15c5c7963aed9c244563b6ac28f8a

Opening of v0.5.27 Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search. Each decision has its own approval.

**(a) The charter.**

1. I approve `docs/plans/v0.5.27-charter.md` at commit `8077cf48dbe15c5c7963aed9c244563b6ac28f8a`, SHA-256 `e67bef8efa7d7aa15f11d49143d578165649dbca586ec1a5de6d6ce6dd0e8206` (142 lines). It had one review, by one new, read-only Codex conversation (`docs/plans/v0.5.27-charter-review/`): `NOT APPROVABLE`, 11 blocking findings, each corrected once (B1 also in the tests, commit `ab6c93c123727b5041dde4b076aaf33888c53088`); no second review read the corrections. Twelve findings that do not block are in `docs/backlog/v0.5.27-charter-review-findings.md`, to be settled before the freeze review. This approval includes:
   - the exit criteria and the table of failures of section 11, fixed before any result;
   - the disposition of each of the 36 conditions of v0.5.25 (`docs/plans/v0.5.25-conditions-r2.md`, SHA-256 `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`) in section 8, one by one;
   - E4, once, as a named rerun of E2b's input check, with the reason, command, working directory and trigger of section 7;
   - the log and interruption rule of sections 5.2 and 5.3: no code reads the log to admit, classify or decide; once C1's before-entry is written, a C1 that is not complete is `INCONCLUSIVE` in the private record, with a stop and no dossier;
   - the order of reviews of section 9: the build round's final review before the freeze; then the freeze review with one fix and one delta round in the same conversation, and no lock if a blocking finding is left;
   - the reply period of section 13: 30 days from the recorded sending if the verdict is not `REPRODUCED`, extended once by up to 14 days; the e-mail's draft written by the agent in private.

   **Approved.**

**(b) Going on after five attempts, as a change of approach** (ROADMAP.md, advance rule).

2. v0.5.22, v0.5.23, v0.5.24, v0.5.25 and v0.5.26 closed with the lock not reached and no verdict for C1; their labels go with the claim and every report (charter, section 2). This is the sixth attempt. On the consultation of 2026-12-15 (`docs/plans/consult-2026-12-15/`, where Codex and Claude Fable 5.2 both chose path 1), I choose a change of approach, not an infeasibility record or a pause: verify by recomputing the comparison, not by recording the execution. The recorder, the admission and the reconstruction of an interrupted run are removed, not fixed; `compare/c1.py`, `inputs.py`, the verdict algorithm and `src/` do not change; the verdict's labels gain v0.5.26's. **Approved.**
3. **Advisers.** For a real doubt: one new, read-only Codex conversation and one Claude Fable 5.2 subagent (purpose: a second opinion on that doubt; number: 1 per doubt, at most 2 doubts per block; cost: the Claude plan's usage). C-13 is decided as in OPEN-V0525, item 7. **Approved.**

**(c) The authority to use the author's files already read** (charter, section 3). The authority of OPEN-V0526, item 4, ended with that phase.

4. I authorize a C1 paper verdict in v0.5.27 on the published files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, already read in block GA, as a **direct replication**. My reasons: (1) the 54 checks, their expected values and the printed digits are the author's, fixed before Refute read anything; (2) CLAUDE.md defines `refute replicate` as re-deriving a published claim from public data; (3) no choice of Refute rests on the files, as the audit E1b shows row by row; (4) the five earlier attempts are cited: v0.5.22 (comment 7589265948), v0.5.23 (comment 7594058851), v0.5.24 (comment 7623364534), v0.5.25 (comment 7696911762) and v0.5.26 (comment 7734216994).
   - **Its limits.** This is not a blind confirmation. The comparison rule was itself fixed on 2026-12-12, after that reading. The claim, the verdict and every report, a limits report included, carry the five phases' limits labels and the disclosure "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". They also say that F10 and F11 changed `src/` beyond PACK-V0525 and that I accepted it in CLOSE-V0525, item 6.
   - Before E4, no file of the author's is opened, `SHA256SUMS` in particular. If the basis does not hold, the work stops. This authorizes this phase only, changes no rule, and is no precedent for a claim with hidden data.

   **Approved.**

**(d) The named verification rerun V1** (charter, sections 5.4, 5.5 and 7).

5. I approve V1, once: after C1 is complete and its seal commit is pushed, the same command, interpreter, environment and inputs, from the root of another fresh clean clone of the lock commit K, into its own `run`; the interpreter and environment of the two before-entries must be equal. *Reason:* the verdict is accepted only if a second execution of the locked comparison gives the same four outputs (`c1.json`, `integrity.json`, `verdicts.json`, `provenance.json`) byte for byte as those of the sealed C1 core. V1 yields no result of its own: it confirms the sealed C1 package or voids its acceptance, and it never replaces C1. Its outputs, log entries and equality receipt are an annex of the sealed core. If V1 is not complete, any file differs, the equality evidence is missing, or the annex or its push fails, criterion 4 is unverifiable, no verdict is published, and no third execution runs without its own approval. Equality complements the per-row evidence, the input hashes and the coverage; it replaces none. **Approved.**

**(e) The pause rule** (charter, section 11).

6. If v0.5.27 does not reach the lock, C1 is paused: resuming it needs my decision recorded in #218. **Approved.**

**(f) Time box, caps and blocks** (charter, section 10).

7. **Time box:** 7 calendar days from this comment's time stamp. It shortens no reply period. **Approved.**
8. **Caps,** recorded and not enforced by code: E4, C1 and V1, failed and abandoned ones included; in all 2.4 CPU-h (the bound of three executions of 120 seconds on 24 CPUs), 0 bytes of downloads and 2 GB of peak disk; per execution, 120 seconds of wall time, a 100 MB folder and 4 MiB per output. **Approved.**
9. **Blocks:** 8 agent blocks from this approval to the close, the gate outside. **Approved.**

**Not approved by this comment** (each stays a separate stop): the lock (b1); the run C1 (b2); the notice in issue #1; the e-mail; the close, with the report, the gate's record and the label; each public text, and each publication apart from its text; any rerun other than E4 and V1; any change in `src/` or of a dependency.

**The opening commit.** One commit and one push, with this comment's id in its `Lane-Approval` trailer. It contains:
- this comment stored byte for byte as `docs/validation/v0.5.27/open-v0527-body.md`;
- `ROADMAP.md`, "Current phase": v0.5.27 open since this comment's time stamp, with links to this comment and the charter (commit and SHA-256), the change of approach, the authority of item 4 with its disclosure, V1, the pause rule, the end of the time box, the caps and the five exit criteria, unticked. The record of v0.5.26 stays as it is;
- `docs/STATUS.md`: one line for v0.5.27, open;
- `docs/validation/v0.5.27/run-log.jsonl`, empty, and `docs/validation/v0.5.27/errata.md`, with its header only;
- nothing in `src/`, `calibration/`, `pyproject.toml` or `uv.lock`.

The link test, `tests/test_lane.py`, `tests/test_ci_plan.py` and `tests/test_pypi_readme.py` run before the commit. **Approved.**