# The freeze review of v0.5.26 and its one delta round (stored 2026-12-15)

**The lock is not made.** The review of `85fc99cba0e96aea79f380957a7db02a76e83b83` found eight blocking points (F1 to F8). Each was corrected once, in
`6160b5c8ff2d010aa067cd4d356dfa5dba8b32f0`. The one delta round closed all eight and found one new blocking point within its scope (its "G1", called D1 in these records so as not to confuse it with v0.5.25's G1): the raw-bytes inventory that the
correction of F7 added to the lock check reads an unexpected file link in the bundle folder before the bundle is refused, so a file of the author's could be opened
before E4. Under CLAUDE.md, Convergent reviews, item 4, "a blocking finding that remains, or a new one within that round's scope, means the lock is not made". It is **open**:
[the backlog](../../../backlog/v0.5.26-freeze-review-findings.md).

**Two conversations, not one.** The review ran in a new Codex conversation, `01a276d2-aa50-77a1-b173-8b7cd585089c`. The delta round was sent by mistake to
`01a27452-c5b6-7cb0-bcb5-ef34465f9fb8`, the conversation of the consultation on this phase's scope, and not to the review's own; the
reviewer noticed it. It was not done again ([errata](../errata.md)). Both: gpt-6.3-astra, effort high, sandbox read-only, from a clean clone at the commit that each reviewed.

| File | What it is | Bytes | SHA-256 |
|---|---|---|---|
| [`freeze-prompt.md`](freeze-prompt.md) | the request for the review of `85fc99cb` | 4,651 | `5b4a8e5aced2bf86accde9f844dd163f2ed482361835befa4547c79f8fe353f0` |
| [`freeze-answer.md`](freeze-answer.md) | the answer: `NOT APPROVABLE (8 blocking)` | 31,046 | `104f499749667163fbff64da9621391552de6d5baa59e1ab0577fa067b2d6b0d` |
| [`delta-prompt.md`](delta-prompt.md) | the request for the delta round on `6160b5c8` | 4,101 | `f2638c310ea59b4375a590d92c2028584bf937e6e6e8d97f8ec2a1ab2f4682c5` |
| [`delta-answer.md`](delta-answer.md) | the answer: `NOT APPROVABLE (1 blocking)`; F1 to F8 closed | 11,410 | `2030479e20e03a6648f56583990595d434d072a32842dcb57d5c596bc99a40d5` |
| [`evidence/f1-f8-cases.csv`](evidence/f1-f8-cases.csv) | case by case: the 66 cases of F1 to F8 on both commits, the first line of each failure | 22,599 | `69c2048d26a8cb706a173c46bd32c9125c0c739bca96fce5513232bf5329cd00` |
| [`evidence/junit-before.xml`](evidence/junit-before.xml) | tests/test_v0526_freeze_findings.py on the bundle of `85fc99cb` | 117,169 | `9623dabb01dd6560f0f67e03be748b63be9ef1661191da1e59f89871ca93b8fd` |
| [`evidence/junit-after.xml`](evidence/junit-after.xml) | the same file, tests/test_v0526_regressions.py and tests/test_md_links.py at `6160b5c8` | 13,357 | `a88666724bc9731d0c7b8c20517211774031a81f40165695ba35d0be79bc6039` |
| [`evidence/g1-g3-cases.csv`](evidence/g1-g3-cases.csv) | case by case: v0.5.25's G1 to G3 on the v0.5.25 code and at the corrected commit | 2,085 | `54f51850ca7589474745713e34e14a34eb9cac107644d1a7c335b9f581f0abcc` |
| [`evidence/junit-g1-g3.xml`](evidence/junit-g1-g3.xml) | their JUnit, with `--runxfail` | 15,536 | `3944600d98152d447da61a767ed9072c95dada39682c505b2bc71d1159346bbd` |
| [`evidence/ci-evidence-full.txt`](evidence/ci-evidence-full.txt) | `scripts/ci_evidence.py 6160b5c8 --level full`, with its commit, command and exit code | 200 | `982e3bfb840d7d090b69333f1e20c163b711bdd3e070fc9ba20124dfabf884fc` |
| [`evidence/evidence-check.json`](evidence/evidence-check.json) | the receipt of the charter's section 4 check at the corrected commit | 641 | `d0dc3c44f3ec9173ff4d5e6f9a89445f03b3ebaa36fa35c8ecd873cf2f59b068` |

The prompts, the answers, the two CSV files and the evidence receipt are byte for byte as the reviewers received or gave them. The XML files differ from the originals in two
things: the machine's name is replaced by `masked`, and the line ends are LF. The cases and their outcomes are the same. The CI receipt differs from the original only in its line ends, which are LF.

| Stored | Original | SHA-256 of the original |
|---|---|---|
| `junit-before.xml` | `findings-before-85fc99cb.xml` | `c5783a24d7d0ffc4a82304ca0225e2825d2bf2aea43c14c95d5e1c35519b507e` |
| `junit-after.xml` | `findings-regressions-links-after.xml` | `5b2d0d3a8078d98780c478250e09efe42669db03489ef15dcd163e88099fa86b` |
| `junit-g1-g3.xml` | `g1-g3-before-and-after.xml` | `0f25fa2e15bc4cbfe5592d315201e2652b59c937e799a05bb6ad78b36fc334a1` |
| `ci-evidence-full.txt` | `ci-evidence-full.txt` | `eea91ca9c66580fe91ef82ed75eb2f45e4349722a59dabe9d0bdcb475ddafd00` |

## F1 to F8, before and after
Counts from the JUnit XML: on the bundle of `85fc99cb`, 66 cases, all 66 failed, each for the reason of its finding; at `6160b5c8`, the same 66 passed, none skipped. For the first run the
test files of `6160b5c8` were copied into a clean clone at `85fc99cb`; nothing else in it was changed. The seven reproductions of v0.5.25's G1 to G3 still fail on the v0.5.25 code and pass at
`6160b5c8`. The 453 cases of `tests/test_v0526_run.py` passed at `6160b5c8`, and the full CI matrix passed there: 32 jobs,
[run 49422983286](https://github.com/klucilla/refute/actions/runs/49422983286).

## After the delta round
The round's final review of block 1 ([record](../round-review-1/README.md)) found four more blocking points, B1 to B4, and they are open too.
