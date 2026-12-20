# v0.5.29: the run under the lock (RUN-V0529), neutral fields only

Embargo (charter, section 13; C-28): the verdict, the rows and the raw outputs stay out of git until the release; they are kept in `.cache/v0529/`. This record holds only what
RUN-V0529 and the charter require to be pushed or checked.

- **Lock:** K = `1973ad01d9b269bc25a76b19a7746ecf0e943843`, D = `e35abba2bae923aa1a1f9e062105fdb14afe3c0b40c51fd0dad6b36a91020998` ([lock record](../lock-record/README.md)).
- **Approvals:** E4 under OPEN-V0529 (comment 7870234194); C1 and V1 under RUN-V0529 (comment 7877007121, [body](../run-v0529-body.md)); S under SEAL-S-V0529 (comment 7877141073,
  [body](../seal-s-v0529-body.md)).
- **C1**, once, from a fresh clean clone of K at `.cache/v0529/c1`: complete, exit 0, not timed out (its before and after entries in [run-log.jsonl](../run-log.jsonl)).
- **The seal:** the core built at once and sealed; **X = `257bb2e4850d0e2b4e5ccf8fbf86f8b79f58d29ed50340d60114ae35e4cf6fb6`**. **S = `e1d167ab39e2e430245c0be7535a5ac046bc2094`**, empty, one
  parent `0b56d549`, its message carries X; made and pushed by the maintainer (the delay is a declared deviation: [errata](../errata.md)). Its CI push run was created at
  2026-12-20T00:04:22Z, before V1's before-entry (00:08:10.830Z).
- **V1**, once, from another fresh clean clone of K at `.cache/v0529/v1`, its before-entry citing S and X: complete, exit 0, not timed out, **equal: true** (its four outputs equal those of
  the sealed core byte for byte). The command and the environment of C1's and V1's before-entries are equal; they differ only in id, time, question, working folder, S and X.
- **The annex:** written at once in V1's clone; **A = SHA-256 of `ANNEX.json` = `353e5618de78d2d2ba2abb5f5cb9aacd4fc667739cd33fec1df9b67d590bb432`**, pushed at once in the message
  of `01f6b4f60c80872901e5487c7c3607991feecd4a` with V1's log entries.
- **The recount** (`dossier.py recount --commit K --lock-sha256 D --core X --annex A`), read only, from V1's clone: **passed**, no problem. Its receipt is private
  (`.cache/v0529/recount.json`, SHA-256 `a9e6a56e3670b45f46f684fb5c17a21fa9ac7c04db1b18c156d4d0126ee6d93e`).
- **The operator's read of the log** (charter, 5.6): E4, C1 and V1 each began once, in that order, all under K and D, each followed by its after-entry, complete (V1 equal), with
  the approvals above.
- **Caps:** three executions, 1.1 s, 0.52 s and 0.59 s of wall time; at most two clones of K at once (`c1` and `v1`); 0 bytes of downloads.
- **Next:** stop (c), the notice in the target's issue #1 and the e-mail to the author, each on its own approval. Nothing has been sent or published.
