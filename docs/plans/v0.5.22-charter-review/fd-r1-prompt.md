# Codex review, block FD, round 1 of 1 (same conversation as blocks FB and FC)

The working directory is a new clone at `88ed9b8d8f8663fb4d54b8d59cbaab51cb942952` (main's tip, block
FC). Block FD's uncommitted changes are in:
- `docs/plans/v0.5.22-charter.md`;
- `docs/plans/v0.5.22-lock-spec.md`;
- `docs/plans/v0.5.22-charter-sources.md`.

Block FC's final review is stored in
`docs/plans/v0.5.22-charter-review/fc-final-review-answer.md` (a fresh conversation, NOT APPROVABLE,
with 2 charter BLOCKING findings). Read it.

## The maintainer's question (verbatim)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

## The maintainer's new decisions in block FD

These replace block FC's private repository. Zero cost is an absolute requirement. Check their
implementation only; do not reopen them.

- **(vi) The run repository is public.**
  - `klucilla/refute-replications` is created by the agent at stop (b2), under that stop's explicit
    approval only. The maintainer confirms it is public and has no secrets.
  - Only standard GitHub-hosted runners, never larger runners, so there is no minutes quota in the
    charter.
  - The sealed package leaves the runner encrypted to the maintainer's OpenPGP public key.
    - The maintainer generates the key at the lock stop, with the GnuPG that ships with Git for
      Windows. The lock-spec gives the exact commands.
    - Only the public key enters the lock-spec and the bundle.
    - The private key never leaves the maintainer's PC and never enters automatic archiving.
  - Artifacts have a short retention.
- **(vii) Logs.** The log and the job summary show no verdict and no data line, with a failing check.
  A job that runs to the end succeeds, whatever the verdicts.
- **(ii) The e-mail** to the author stays unencrypted and is sent by the maintainer. The notice in
  issue #1 and the e-mail are approved separately.
- **(iii) Reply period.** There is one reply period, of 14 days, for any result.
- **(viii) The embargo.** Until the reply period ends, the public run log and the commits carry only
  hashes, seal times and "result sealed". The report, the gate record and the verdicts are committed
  after it. The gate runs locally on the sealed package, checked by its hash.
- **Criterion 2.**
  - Partial output, or output with no provenance, makes the affected claims `INCONCLUSIVE` with the
    reason.
  - C1 can still be judged from the published files.
  - Nothing reruns without rerun approval.

The earlier decisions stand:
- only C1 to C3 get verdicts;
- C4 and C5 are exploratory diagnostics;
- the caps;
- the three stops;
- the remaining choices.

## What changed, against block FC's final review

- **Finding 1 (BLOCKING), the embargo:**
  - charter, section 10 and choices (iii) and (viii);
  - lock-spec, section 8, items 6, 7 and 11: a sealed log, whose entries' hashes go into the public
    run log and whose lines are appended to it after the reply period.
- **Finding 2 (BLOCKING), criterion 2:**
  - charter, criterion 2;
  - lock-spec, section 7: the comparator fails or writes partial output.
- **Finding 3 (charter SHOULD):** charter, section 3 ("a trusted host step uploads"), stops (b2) and
  (c), and choice (ii).
- **Findings 4 and 5 (lock SHOULD):** open items in lock-spec, sections 12 and 13.
- **Finding 6 (NOTE):** for the opening commit.
- **Decision (vi):**
  - charter, section 3, choice (vi) and stop (b2), whose check now includes a local decryption by the
    maintainer;
  - lock-spec, sections 1, 7 and 8, item 9 (the key commands);
  - the sources file, section 2.
- **Charter length:** 150 lines.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter.
- **Findings,** numbered. Each gives:
  - its severity (BLOCKING, SHOULD or NOTE);
  - its tag (`charter`, `lock detail` or `records`);
  - the file and line;
  - the smallest fix.

  A `lock detail` finding is never BLOCKING.
- **Then the status** of block FC's final-review findings 1 to 6.

This is the only round of the block. Keep it short. Do not edit files.
