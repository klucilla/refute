**OPEN-V0529** (one decision, six separate approvals)

**(a) The charter.** I approve [`docs/plans/v0.5.29-charter-final.md`](https://github.com/klucilla/refute/blob/93ac53cffb920f2a0c04e7334db272b27bb215b8/docs/plans/v0.5.29-charter-final.md) at commit `93ac53cffb920f2a0c04e7334db272b27bb215b8`, SHA-256 `298a7ce869dbf4e05b4bebebaf9c4394aa4097709068f7ea85a0418651c51cb1`, 106 lines: the charter draft of commit `d9c36e10df2b3b47c2d76f8af4c8896fbba4e1e4` with the blind review's edits 3 to 5 applied verbatim. With it, the builder's classification under Amendment 1 ([`docs/plans/v0.5.29-findings-under-amendment-1.md`](https://github.com/klucilla/refute/blob/93ac53cffb920f2a0c04e7334db272b27bb215b8/docs/plans/v0.5.29-findings-under-amendment-1.md): F1 in its junction form and F3 blocking under (b), the other 15 non-blocking). v0.5.29 opens under Process diet 2 and Convergent reviews with Amendment 1.
**Approved.**

**(b) C1 resumed for confirmatory work, as the last attempt.** The pause of CLOSE-V0528, item (b) (and of OPEN-V0527, item 6), is lifted for this phase only. v0.5.29 is the seventh and last confirmatory attempt on C1 under this approach. Its pre-registration cites v0.5.22 to v0.5.28 with their labels literally, X1 and X-01 (charter, section 2).
**Approved.**

**(c) Eligibility as a confirmation after X1: a narrow exception to Process diet 2, item 4.** The round's final review of the charter (`docs/plans/v0.5.29-charter-review/`, finding A1, tagged (a)) read this eligibility as needing an exception after a blind review; I did not take route (a). One blind review of the determination ran on 2026-12-19 (`docs/plans/v0.5.29-eligibility/blind-review/`: Codex, a new read-only conversation, thread `01a28efa-9594-7fc1-9ad9-baa9c4e42d40`, which saw only `CLAUDE.md`, `ROADMAP.md`, the charter and the determination at commit `7a18394065d20c578a8cd4dde78f51db6e637228`; prompt SHA-256 `011d751ec64287957138f7ac0354696d39325a44579bd29501bffa475adcf208`, answer SHA-256 `ab94b8f1dec570effe9dc1eed3cc2f30f01adf0e3c8dac62594218f88b3030bd`; verdict ACCEPTABLE WITH THESE EDITS). Its five edits were applied once, verbatim. I adopt the narrow exception as written in [`docs/plans/v0.5.29-eligibility/determination-final.md`](https://github.com/klucilla/refute/blob/93ac53cffb920f2a0c04e7334db272b27bb215b8/docs/plans/v0.5.29-eligibility/determination-final.md) (SHA-256 `1ed77f7fe5e98c0d9dd51d17857d9a4e251b7c38a4f37ea8dac0a853cef85323`), with the disagreement on A1 named here: one locked execution of C1 in v0.5.29 only, on the author's published files at the pin, may yield a C1 paper verdict although those files are exposed and X1 evaluated them. It excepts only the exposure requirement of Process diet 2, item 4; it changes no rule text, creates no precedent, applies to no other claim or phase and never to a holdout, a hidden window, a reserved confirmation set or a discovery claim, and it does not waive the advance rule. It is subject to that determination in full, including its conditions of withdrawal; the charter's section 3 refers to the determination file the reviewer read, and the text adopted here is its final version.
I approve as named reruns, each once, with the reason, exact procedure and trigger of the charter's section 7:
- E4, the input check, a rerun of E2b;
- C1, the locked run, a rerun of X1's comparison;
- V1, the verification rerun of C1.
Every verdict and report carries the declared limit of section 3, "This is not a blind confirmation", with X1's 53 agreements and C1-45's disagreement. If the basis fails or a condition of withdrawal of the determination holds, there is no verdict and C1 is paused as in (e).
**Approved.**

**(d) The authority to use the author's files.** I authorize a C1 paper verdict in v0.5.29 on the published files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2` as a **direct replication**. The files were already read in block GA and already evaluated exploratorily by X1 in v0.5.28. The authority holds for this phase only, changes no rule, and is no precedent for a claim with a holdout or a hidden window. Before E4, nobody opens a file of the author's. No author code runs. The authority of OPEN-V0527, item 4, ended with that phase.
**Approved.**

**(e) The pause rule.** If v0.5.29 does not reach the lock, C1 is paused with no end date. Resuming it needs my decision recorded in #218, and there is no eighth attempt without that decision.
**Approved.**

**(f) Time box, caps, blocks and advisers.** These are recorded and not enforced by code.
- **Time box:** 7 calendar days from this comment's time stamp to the notice and the e-mail. It shortens no reply period.
- **Caps:**
  - executions: E4, C1 and V1, failed and abandoned ones included, each with a 120-second bound;
  - CPU: 2.4 CPU-h;
  - downloads: 0 bytes;
  - disk: 4 GB at the physical peak, counting every clone held at once, the review clones included.
- **Blocks:** 8 agent blocks from this approval to the close, the gate outside.
- **Advisers:** for a real doubt, one new read-only Codex conversation and one Claude Fable 5.2 subagent. Purpose: a second opinion on that doubt. Number: 1 per doubt, at most 2 doubts per block. Cost: the Claude plan's usage.
- **Codex budget:** 20 rounds. The reviews of the charter's section 9 are outside it.
**Approved.**

**The opening commit.** Its last trailer block carries `Lane-Approval: <this comment's id>`. It makes these changes:
- `ROADMAP.md`, "Current phase": v0.5.29 open since this comment's time stamp, with links to this comment and to the charter (commit and SHA-256), the last-attempt and pause rules, the eligibility with its declared limit, the named reruns E4, C1 and V1, the authority of (d), and the caps, time box and blocks of (f).
- This comment, stored byte for byte as `docs/validation/v0.5.29/open-v0529-body.md`.
- `docs/STATUS.md`.

No other record changes. Nothing changes in `src/`, `calibration/`, `pyproject.toml` or `uv.lock`, and nothing runs. The build in `calibration/v0.5.29/` begins after this commit.