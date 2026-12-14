OPEN-V0526 5ce75b8bb6248fcbde90fe32ac40aac6f66a839f

Opening of v0.5.26 Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search. Each decision has its own approval.

**(a) The charter.**

1. **The charter.** I approve `docs/plans/v0.5.26-charter.md` at commit `5ce75b8bb6248fcbde90fe32ac40aac6f66a839f`, SHA-256 `7b14b4eec1816819d2c9bdc0f221ae8f464f3d96e8741eae8d4886acfc2fb5f0` (150 lines). It had one review, by one new Codex conversation (`docs/plans/v0.5.26-charter-review/`): `NOT APPROVABLE`, 8 blocking findings, each corrected once; no second review read the corrections. Ten findings that do not block are in `docs/backlog/v0.5.26-charter-review-findings.md`, to be settled before the freeze review. This approval includes:
   - the exit criteria and the table of failures of section 10;
   - the 36 conditions of v0.5.25 (`docs/plans/v0.5.25-conditions-r2.md`, SHA-256 `d002f0a2bdca9a16d18d0382b96074fecfe40d72848ae73f4487d176cf2a92f8`) as section 8 changes them;
   - E4, once, as a named rerun of E2b's input check, with the reason, command and trigger of section 7;
   - the reply period of section 12: 30 days from the recorded sending if the verdict is not `REPRODUCED`, extended once by up to 14 days;
   - the e-mail's draft written by the agent in private, and not by `refute reply-draft`, which serves arXiv papers only.

   **Approved.**
2. **Going on after four attempts** (ROADMAP.md, advance rule: after three correction rounds without success, the maintainer decides). v0.5.22, v0.5.23, v0.5.24 and v0.5.25 closed with the lock not reached. On the consultation of 2026-12-14 (`docs/plans/consult-2026-12-14/`, decision C), I choose a change of approach, not an infeasibility record or a pause: reuse the evidence that is settled, remove what serves an incomplete run instead of fixing it, and change nothing in `src/`. **Approved.**
3. **Advisers and standing choices.** For a real doubt: one new, read-only Codex conversation and one Claude Fable 5.2 subagent (purpose: a second opinion on that doubt; number: 1 per doubt, at most 2 doubts per block; cost: the Claude plan's usage). C-13, the CI setup's use of the network, is decided as in OPEN-V0525, item 7. **Approved.**

**(b) The authority to use the author's files already read** (charter, section 3). I approve it anew; the authority of OPEN-V0525, item 0, ended with that phase.

4. **The authority.** I authorize a C1 paper verdict in v0.5.26 on the published files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, already read in block GA, as a **direct replication**. My reasons: (1) the 54 checks, their expected values and the printed digits are the author's, fixed before Refute read anything; (2) CLAUDE.md defines `refute replicate` as re-deriving a published claim from public data; (3) no choice of Refute rests on the files: only the printed token or the author's script sets a row's predicate, as the audit E1b shows row by row; (4) the four earlier attempts are cited: v0.5.22 (comment 7589265948), v0.5.23 (comment 7594058851), v0.5.24 (comment 7623364534) and v0.5.25 (comment 7696911762).
   - **Its limits.** This is not a blind confirmation. The comparison rule was itself fixed on 2026-12-12, after that reading. The claim, the verdict and every report, a limits report included, carry the four phases' limits labels and the disclosure "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". They also say that F10 and F11 changed `src/` beyond PACK-V0525 and that I accepted it in CLOSE-V0525, item 6.
   - Before E4, no file of the author's is opened, `SHA256SUMS` in particular. If the basis does not hold, the work stops. This authorizes this phase only and changes no rule.

   **Approved.**

**(c) The interruption rule** (charter, sections 5.2, 5.3 and 10). It settles the proposal of CLOSE-V0525, item 4.

5. I approve it, before any result is known:
   - a run that started and did not leave a complete package is `INCONCLUSIVE` in the private record, with a stop: no dossier, no seal, no published verdict; what it wrote stays private and the public log has the SHA-256 of its after-record;
   - a run that left a complete package is always sealed, with any verdict; if its evidence is lost later, criterion 4 is unverifiable, and it does not become an incomplete run;
   - a start that the records do not establish is `unresolved` and a stop, never "not run";
   - the cost, which I accept: a third party cannot check from a sealed file how far an interrupted run went.

   `docs/right-of-reply.md` does not change. **Approved.**

**(d) Time box, caps and blocks** (charter, section 9).

6. **Time box:** 7 calendar days from this comment's time stamp. It shortens no reply period. **Approved.**
7. **Caps,** recorded and not enforced by code: E4 and 1 run, failed and abandoned ones included; in all 0.5 CPU-h, 0 bytes of downloads and 2 GB of peak disk; per execution, 10 minutes, a 100 MB folder and 4 MiB per output. **Approved.**
8. **Blocks:** 7 agent blocks from this approval to the close, the gate outside. **Approved.**

**Not approved by this comment** (each stays a separate stop): the lock (b1); the run (b2); the notice in issue #1; the e-mail; the close, with the report, the gate's record and the label; each public text, and each publication apart from its text; any rerun other than E4; any change in `src/` or of a dependency.

**The opening commit.** One commit and one push, with this comment's id in its `Lane-Approval` trailer. It contains:
- this comment stored byte for byte as `docs/validation/v0.5.26/open-v0526-body.md`;
- `ROADMAP.md`, "Current phase": v0.5.26 open since this comment's time stamp, with links to this comment and the charter (commit and SHA-256), the authority of item 4 with its disclosure, the interruption rule, the end of the time box, the caps and the five exit criteria, unticked. The record of v0.5.25 stays as it is;
- `docs/STATUS.md`: one line for v0.5.26, open;
- `docs/validation/v0.5.26/run-log.jsonl`, empty, and `docs/validation/v0.5.26/errata.md`, with its header only;
- nothing in `src/`, `calibration/`, `pyproject.toml` or `uv.lock`.

The link test, `tests/test_lane.py`, `tests/test_ci_plan.py` and `tests/test_pypi_readme.py` run before the commit. **Approved.**