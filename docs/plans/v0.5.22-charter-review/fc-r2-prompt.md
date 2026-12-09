# Codex review, block FC, round 2 of 2 (same conversation)

The uncommitted files in the working directory have been refreshed with the fixes of your block FC
round 1.

## The maintainer's question (verbatim)

"Is this charter approvable AS A CHARTER (question, scope, caps, criteria, stops, reviews)? The lock
detail lives in v0.5.22-lock-spec.md and is frozen at the lock stop with its own budget of at most 5
rounds; findings that only ask for more lock detail go to the lock-spec as items, and are not
blocking for the charter."

The maintainer's decisions are those listed in round 1 of block FC. They are unchanged; do not
reopen them.

## What changed since round 1

These went back to you because they touch a rerun condition and a check on evidence.

1. **Finding 1 (charter, criterion 5).** Delivery needs an address from the author, but no reply to
   the result.
2. **Finding 4 (charter, section 7, and lock-spec, section 7).** The rerun trigger now reads "the job
   timeout of the lock-spec" instead of "6 h timeout". The lock-spec says that timeout is
   `timeout-minutes: 330`, below GitHub's 6 h limit. The 675 minutes are an estimate for two attempts
   and the synthetic check.
3. **Finding 3 (lock-spec, section 7, "Log check").**
   - The status printer validates each line against the grammar and the upload-scan rule before it
     writes the line. A failing line is never written, and the job fails.
   - The agent's scan of the real log after the run is a second check, and a hit blocks making the
     repository public.
   - The test at (b3) now checks the real log of the synthetic run.
4. **Finding 2 (lock-spec, section 8, item 9). Partly applied.**
   - Before the visibility change, four checks are recorded:
     - the copies match the package's SHA-256;
     - the artifact has expired or been deleted;
     - the retained logs pass the log rule;
     - the history holds only the locked workflow files.
   - Committing the package's files after the reply period is kept, but only as part of the approved
     public text. The files hold no Gaia row, and until then only the SHA-256 is in git. The reason:
     the report must be able to cite its results once the reply period has ended and the public text
     is approved.
5. **Note 5 (records).** The README now says that block FB's draft provided for public delivery, and
   that nothing was delivered. The ROADMAP alignment with choice (vi) is left for the opening commit.

Charter: 150 lines.

## Answer format

- **First line:** `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter.
- **Findings:** numbered, each with a tag (`charter`, `lock detail` or `records`). A `lock detail`
  finding is never BLOCKING.

This is the last round of the block. Keep it short. Do not edit files.
