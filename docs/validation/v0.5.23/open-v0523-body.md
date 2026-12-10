OPEN-V0523 5f903916a5da393ab786e605b31182d48cef4d6e

Opening of v0.5.23 Replicate C1 only: the printed numbers of the TYC 7188-1606-1 search. Each decision has its own approval.

**0. Precondition: the authority for a C1 verdict on the already exposed files** (charter, section 3 and choice (0)).
- **Branch (a), chosen.** I authorize a C1 paper verdict in v0.5.23 on the published files at the pin `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, already read in block GA. My authority and reasons: (1) CLAUDE.md defines `refute replicate` as re-deriving a published claim from public data, so the files of a published claim are public and exposed by nature; (2) Process diet 2, item 4, requires unexposed data for claims that Refute's own exploration picks, while here the claims, their values and their digits are the author's, printed before Refute read anything, and no choice of Refute rests on the files (charter, section 3); (3) OPEN-V0522, item 1 (comment 7560320264), already approved a C1 paper verdict re-read from these same files, and the GA reading is disclosed in v0.5.22's lock-spec, section 1. Conditions: the revalidation of section 3 evaluates no expression; all 54 row IDs stay expected; the verdict and the report carry the disclosure "the author's files were read before the lock (v0.5.22, block GA); the checks and printed values are the author's". This authorizes this phase only and changes no rule. **Approved.**
- **Branch (b):** not chosen.

**1. Charter.** I approve the charter `docs/plans/v0.5.23-charter.md` at commit `5f903916a5da393ab786e605b31182d48cef4d6e`, SHA-256 `71358d0b7c250d13ba4a2cdcab72fdc47c1fbd8bc6a51f6e350bb9f0da34a33f` (149 lines), Codex round 3 `APPROVABLE` (`docs/plans/v0.5.23-charter-review/`). **Approved.**
- **The lock-spec is not approved here.** `docs/plans/v0.5.23-lock-spec.md` is written after the opening, within its own budget of at most 3 Codex rounds, and is frozen at the lock stop (b). It carries round 3's open non-blocking finding: the public before-entry of a rerun cites the first attempt's entry by SHA-256 only; the rerun's reason stays in the sealed log.
- **Opening and time box:** the phase opens with this comment under branch (a); the seven-day time box (ROADMAP.md, "How phases work", item 3) starts at its time stamp.

**2. Choices** (charter, section 9).
- **(i)** The C1 manifest of block GA (`calibration/v0.5.22/c1_manifest.csv`, 54 rows) is reused after the revalidation of charter section 3, not written anew. **Approved.**
- **(ii) A neutral notice in issue #1** of the target repository, the same for any result ("The result is ready; which e-mail would you like it sent to?"), posted by me, approved on its own at stop (c). **Approved.**
- **(ii) The e-mail with the result, sent by me**; the agent prepares the text and the attachment; approved on its own at stop (c), separately from the notice. **Approved.**
- **(iii) A reply period of 14 days** from the delivered e-mail, if the verdict is not `REPRODUCED`. **Approved.**
- **(iv) Zenodo inputs limited to the preprint** (10.5281/zenodo.24843857); the archive record 10.5281/zenodo.24843286 is not fetched, and its identity check against tag `v1` is out of scope. **Approved.**
- **(v) The embargo** of charter section 10: from the run to the release, the public repository holds the before-entries and only SHA-256 values for later records; release after a recorded delivery, when the verdict is `REPRODUCED` or 14 days have passed. **Approved.**
- **(vi) The freeze review and the gate** in fresh, separate, read-only Codex conversations. **Approved.**

**3. Not approved by this comment** (each stays a separate stop under the charter, section 6): the `replicate` pack in `src/` and `pyproject.toml` (its own decision, with Codex's review of the diff, before the first `src/` commit); the lock (b1); the run (b2); the notice in issue #1; the e-mail to the author; the report and the gate record; any dependency change; any other public text or publication.

**4. Caps** (charter, section 4): 4 agent blocks from this approval to the close (the gate outside); Codex at most 3 rounds for the lock-spec (the freeze review, the gate and reviews a standing rule requires outside); scientific executions, pre-lock fetches and failures included: at most 2 runs, 1 CPU-h, 0.2 GB of downloads, 1 GB of peak disk; 7 calendar days. **Approved.**

**5. Opening commit.** The agent links the charter from `ROADMAP.md`, "Current phase", in the opening commit, citing this comment and the record of item 0.