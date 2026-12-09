# Codex review, block FB, round 2 of at most 3 (same conversation)

The three files in `docs/plans/` of the working directory are refreshed with the fixes of your round 1.
The question and the maintainer's decisions are those of round 1, unchanged.

What changed:
- **Your finding 1 (charter, BLOCKING):** charter section 5, criteria 2 to 4. Criterion 2 now says what
  happens when the rerun is not eligible, keeps sealed diagnostic results, and names what may still
  run (the census). Criterion 3 says what is recorded and what still runs when a claim has no
  verdict. Criterion 4 separates "not run" (with its cause), "not assessed: artifact missing" and a
  diagnostic that should have run and did not (recorded as failed).
- **Your finding 2 (charter, BLOCKING):** charter section 4, last bullet. The one-line raise is limited
  to resource caps (CPU-h, downloads, disk, attempts). The Codex and block caps are not raised, and
  the time box follows ROADMAP.md, Process diet 2, item 3.
- **Your finding 3 (charter, SHOULD):** charter section 3. C1 includes numbers recomputed from printed
  inputs. C2 allows the six parts run directly, offline. "Where it runs" names the checked downloads,
  the read-only verified reference, and the sealed package's content.
- **Your findings 4 and 5 (lock detail):** lock-spec sections 5, 6 and 7. They now have the C3 key
  `["elbadry/dedup"]["by_bodies"]`, six C3 values, a unit of coverage, a per-claim precedence, the
  verified read-only reference, and exit codes kept in the sealed package with neutral step status.
  The two-job variant you described is recorded as an open choice for the lock.
- Charter: 150 lines.

Answer in the same format as round 1:
- the first line `VERDICT: APPROVABLE` or `VERDICT: NOT APPROVABLE`, for the charter as a charter;
- then findings, numbered, each tagged `charter` or `lock detail`; a `lock detail` finding is never
  BLOCKING;
- then the status of block FA's five BLOCKING findings.

Do not reopen the maintainer's decisions. Keep it short. Do not edit files.
