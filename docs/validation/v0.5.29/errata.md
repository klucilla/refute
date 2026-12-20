# v0.5.29: errata and declared deviations (append-only)

## 2026-12-20: the delay between the seal and the push of S (declared deviation)

- **What:** RUN-V0529, item 2 ([body](run-v0529-body.md)), asks that the core's SHA-256 X be pushed "alone, at once, as an empty commit S" after the seal. C1 ended at 2026-12-19T23:56:45.755Z (its
  after-entry in [run-log.jsonl](run-log.jsonl)); the core was built and sealed at once, X = `257bb2e4850d0e2b4e5ccf8fbf86f8b79f58d29ed50340d60114ae35e4cf6fb6`. S could not be made by the
  agent: `scripts/commit_checked.py` refuses `--allow-empty` ("it could commit unchecked content"), and the session's guard refuses a direct `git commit`. The agent stopped, as item 2
  requires when the seal or its push fails, and did not improvise.
- **Decision:** SEAL-S-V0529 ([body](seal-s-v0529-body.md), #218 comment 7877141073, 2026-12-20T00:03:41Z): the maintainer made S with the prepared message, on top of
  `0b56d54988b9b4d3723e256bb17ae1cf93dd1fce` with nothing staged, and pushed it as a fast-forward. S = `e1d167ab39e2e430245c0be7535a5ac046bc2094`, committed at 2026-12-19 21:04:08 -0300
  (2026-12-20T00:04:08Z), about 7 minutes after C1's after-entry.
- **Checked before V1:** S is on `origin/main`, its one parent is `0b56d549`, it changes no file, and its message carries X; the sealed core at `.cache/v0529/dossier` gives the same X
  again (`refute.core.seal.core_sha256`) and `verify_seal` reports no problem. The core was not changed between the seal and the push.
- **Impact:** none on any output, row, coverage or verdict; the order E4, C1, seal, S, V1 holds. The C1 entries of the log are committed with this erratum, after S.
