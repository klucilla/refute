# The freeze review of v0.5.27 (stored 2026-12-18)

**The lock is not made.** The review of `V` = `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1` found eight blocking points (F1 to F8). By the agent's estimate (no correction was
drafted), correcting F1 to F6 would need far more than 60 new non-test lines, and F7 and F8 needed the maintainer's decision. So, under the charter's section 9, the work stopped for the maintainer and did not go to the delta
round. The maintainer decided on 2026-12-18: lock not reached, no amendment, no larger correction, no delta round. C1 is paused under OPEN-V0527, item 6. The findings are
**open**: [the backlog](../../../backlog/v0.5.27-freeze-review-findings.md).

**One conversation.** A new Codex conversation, `01a28605-362c-7341-aebd-d1eab5b30dde`, whose id was read from the review's own events file. The model was gpt-6.3-astra, with
effort high and sandbox read-only, on 2026-12-17. It ran from a clean clone at `V` (`.cache/v0527f/clone`) and read the evidence folder `.cache/v0527f/evidence/`. The delta round was not used.

| File | What it is | Bytes | SHA-256 |
|---|---|---|---|
| [`freeze-prompt.md`](freeze-prompt.md) | the request for the review of `V` | 5,435 | `fe81bdc4afdf894be4a45279b54abcb0675f16fa95f90f4b0868a67dcbacc750` |
| [`freeze-answer.md`](freeze-answer.md) | the answer: `NOT APPROVABLE (8 blocking)` | 28,343 | `ccb776421d290a6c115769dc8f9f079c70d0a5ae094c489273f29b8d92fd106d` |
| [`evidence/evidence-receipt-V.json`](evidence/evidence-receipt-V.json) | the receipt of the charter's section 4 check at `V` | 641 | `d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068` |
| [`evidence/junit-V-test_v0527_run.xml`](evidence/junit-V-test_v0527_run.xml) | `tests/test_v0527_run.py` on the bundle of `V`: 347 cases, all passed | 47,432 | `3d7df64a6205102f05484134f1c772719580eb53e096eb2fc42521f8a183d8e0` |
| [`evidence/junit-V-claim_lock_faults-md_links.xml`](evidence/junit-V-claim_lock_faults-md_links.xml) | `tests/test_claim_lock_faults.py` (39) and `tests/test_md_links.py` (4), all passed | 5,836 | `1e84792e65ba2aa417941db5a5499a9ae67dfd158735ebb7544f40713af307e0` |
| [`evidence/ci-evidence-full-V.txt`](evidence/ci-evidence-full-V.txt) | the wait for run 50158536073 and `scripts/ci_evidence.py 6d48396f… --level full`: 32 jobs, exit 0 | 138 | `e5496fef6994742c5a05ba0b55caa2d589abeb228f92b335896dc74deeed46e6` |

The reviewer also read the JUnit of the build review's "before" run, which is stored as [`../build-review/junit-before.xml`](../build-review/junit-before.xml) (the same bytes).

The prompt, the answer and the evidence receipt are byte for byte as the reviewer received or gave them. The two XML files differ from the originals only in the machine's name, which is
replaced by `masked` (the originals had no CR). The cases and their outcomes are the same. They were run locally on the build that was then committed as `V`; the CI receipt is
the evidence on the exact commit. The CI receipt differs from the original only in its line ends, which are LF.

| Stored | Original | SHA-256 of the original |
|---|---|---|
| `junit-V-test_v0527_run.xml` | `junit-o27p-after.xml` (also stored, unmasked, as `../build-review/junit-after.xml`) | `e7e1c4d0fba55e8a63d53e086de7bf600998fb919e631287a8e8e33c51d65993` |
| `junit-V-claim_lock_faults-md_links.xml` | `junit-o27q.xml` | `28c2aa9170241d42fc3dfc8fee951c3bf0636961f896b5d042f96a9696e18a89` |
| `ci-evidence-full-V.txt` | `ci-V.log` | `3454b438eb33a8acc8b56a4f48e3b5a14190675452acb5485687bd952951a676` |

## The prompt's omission (F8)
The charter's section 9 says that "The freeze prompt quotes sections 5.2, 5.3 and 11". The stored prompt tells the reviewer to read the charter and quotes Convergent reviews,
item 1, but it does not quote those three sections. This was the agent's error ([errata](../errata.md)). The reviewer says it read and applied the three sections. The prompt is
stored as it was sent.

## What the review settled and what it did not
- It verified the historical evidence again: 13 of 13 records, 12 of 12 tools and the private transcription; the carried files are identical; there is no difference from `55caa92e` in the
  protected paths; the full CI receipt of `V` is exact.
- It found B2 and B4 of the build review closed, B6 consistent with the charter's section 5.3 and OPEN-V0527, item 2 (the comparison precedence is the approved one), B7 closed in
  the implementation and B8 closed for its original defect. B1, B3, B5 and B9 are open in F1, F4, F2 and F5.
- Its summary of the 36 conditions says 16 met, 5 not met (C-04, C-05, C-22, C-26, C-35) and 15 due later. Its own rows count 17 met, the same 5 not met and 14 due later
  (the round's final review, C3; [errata](../errata.md)). No condition's status changes.
