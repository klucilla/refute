# The freeze review of v0.5.25 and its one delta round (stored 2026-12-14)

**The lock is not made.** The review of `1bec8b497b264e9915a65c5420b7ca86769277cc` found 14 blocking points (F1 to F14). Each was fixed once, in
`f47373c06b466c8fe839b2e9f5f25860096da830`. The one delta round closed all 14 and found three new ones (G1 to G3). Under CLAUDE.md, Convergent reviews, item 4,
"a blocking finding that remains, or a new one within that round's scope, means the lock is not made". G1 to G3 are **open**:
[the backlog](../../../backlog/v0.5.25-freeze-review-findings.md).

Both passes are one Codex conversation (`01a27212-672f-7ec3-be96-4e0dd0ba7c4b`, gpt-6.3-astra, effort high, sandbox read-only), each from the detached
commit that it reviewed.

| File | What it is | SHA-256 |
|---|---|---|
| [`freeze-prompt.md`](freeze-prompt.md) | the request for the review of `1bec8b49` | `fb02e6dbad840213f0e35d54833021e588d9ce6756e07472008bf3de55b1564f` |
| [`freeze-answer.md`](freeze-answer.md) | the answer: `NOT APPROVABLE (14 blocking)` | `0f98049959bd866ed61b66f57225d0564027d000cedfa00d8482b67bd6504113` |
| [`delta-prompt.md`](delta-prompt.md) | the request for the delta round on `f47373c0` | `39e93bd204abdbad1735369efa6592bc3cbb22040d530168d4e6d982bee319de` |
| [`delta-answer.md`](delta-answer.md) | the answer: `NOT APPROVABLE (3 blocking)` | `e05692e6034b5157f545d250ff7fa122ae98c2e383f3878bd5937e241a9630a3` |
| [`evidence/README.md`](evidence/README.md) | the evidence as the delta round received it | `c26317533e945c08045a625035ba30605968a0762fd2c3b97a0986b09059325c` |
| [`evidence/cases.csv`](evidence/cases.csv) | case by case: the finding, the outcome before and after, the beginning of the failure's reason (at most 160 characters; whole in the XML) | `63de6d790254f303b64a4420a65dd97835c06f22944b3a89c95b017e2eea716c` |
| [`evidence/junit-before.xml`](evidence/junit-before.xml) | the new tests on the reviewed commit | `82608a19dde2df80f054291feac40c9e58f71b4c8045821884c10737c388e936` |
| [`evidence/junit-after.xml`](evidence/junit-after.xml) | the tests on the fix commit | `e893e42ddca90afccf47e9a665abd4f4328399b73f76c28fb10da55264140ed7` |
| [`src-beyond-the-pack.diff`](src-beyond-the-pack.diff) | what `src/` has beyond the approved PACK-V0525 (below) | `d38eb5fc1a4a3a3dc5465a552ea13a6c6fa48547aa6e48951aa816e4568ab85f` |
| [`reproduce_g1_g2_g3.py`](reproduce_g1_g2_g3.py) | the three open findings, reproduced (below) | `c251fdee82a96dc425680e12bf49276a18badaa54d1824ad058ba1a53bf587a2` |
| [`evidence/junit-reproduction.xml`](evidence/junit-reproduction.xml) | its outcome | `7d2b8ce653b0e6558a26842b94b4722136d07ee1107e4ad1727d8b9c03dd02e5` |

The prompts, the answers, `evidence/README.md` and `evidence/cases.csv` are byte for byte as they were. The XML files differ from the originals in
two things: the machine's name is replaced by `masked`, and the line ends are LF. The cases and their outcomes are the same. The SHA-256 of the originals follow. `evidence/README.md`
and the delta round's prompt cite the first two; the reproduction was made afterwards, in block HR:

| Stored | Original | SHA-256 of the original |
|---|---|---|
| `junit-before.xml` | `junit-before2.xml` | `9b2485b41f8e62f270bf0e9a987b3575612142cf565fd56170d3c2b7d1f164c6` |
| `junit-after.xml` | `junit-final1.xml` | `fd148c646f6a9dddc6e411584e71eeede3b7acc28bc74218c1b6daae9ad7f54b` |
| `junit-reproduction.xml` | `junit-repro2.xml` | `f0d6ecca610249da0228e57b2da0642d3b262f67c30b4b4bbbaee3af445cc5cf` |

## F1 to F14, before and after
Counts from the JUnit XML: before, 277 cases, 181 passed and 96 failed, 0 skipped; after, 731 cases, all passed, 0 skipped. A case that passed before is a
control. Three failures before are not counted as proof of a finding (`evidence/README.md` names them).

| Finding | Cases | Failed before | Passed after |
|---|---|---|---|
| F1 | 12 | 7 | 12 |
| F2 | 27 | 10 | 27 |
| F3 | 2 | 2 | 2 |
| F4 | 19 | 19 | 19 |
| F5 | 17 | 9 | 17 |
| F6 | 12 | 8 | 12 |
| F7 | 25 | 8 | 25 |
| F8 | 4 | 4 | 4 |
| F9 | 2 | 2 | 2 |
| F10 | 14 | 8 | 14 |
| F11 | 2 | 2 | 2 |
| F12 | 11 | 11 | 11 |
| F13 | 3 | 3 | 3 |

F14 asked for the recorded outcomes themselves: they are these files.

## G1 to G3, reproduced
Synthetic data only: no real input is read and no row of the real manifest is evaluated (the fixture copies the bundle's files and puts a synthetic manifest and synthetic inputs in their place).
The logs and the after-records are written by the cases in the recorder's form; the recorder itself does not run in them. The seven cases pass when the defect is there; at `f47373c0` **all seven
pass** (0 skipped). The file is not a test of the suite. To run it, from the project's root:

```
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run_tests_affinity.ps1 -Junit .cache/g/junit.xml -Tests docs/validation/v0.5.25/freeze-review/reproduce_g1_g2_g3.py
```

| Finding | What the case does | What comes out | What should |
|---|---|---|---|
| G1, a false defect of the author | `SHA256SUMS` names one file twice, as `x` with a wrong digest and as `./x` with the right one | `NOT_REPRODUCIBLE`, one mismatch | `INCONCLUSIVE`: the list contradicts itself |
| G1, a contradiction not seen | the same two lines, with the digests exchanged | `REPRODUCED`, no mismatch, every input checked | `INCONCLUSIVE` |
| G1, a mismatch not seen | the only line for the file is `./x`, with a wrong digest | `REPRODUCED`, the file said to be "unlisted" | never "unlisted": a mismatch, or malformed |
| G2 | a run that ended, its outputs and its after-record; the log given is one from before it, with E4's two entries and none of the run | state `not_run`, no stop, exit code 0 | `unresolved`, a stop, exit code 4 |
| G3, lost | one recorded partial output is deleted before the dossier is built | the dossier is built and `refute check-dossier` accepts it | no dossier |
| G3, changed | one recorded partial output is replaced | the same | no dossier |
| G3, provenance | the partial `provenance.json` is replaced by one that names a file nobody read | the same, and that file is listed as a verified input | no dossier |

In G3 the verdict stays `INCONCLUSIVE`. What fails is the dossier's certification: it accepts files that are not the recorded ones. The cases do not run `refute seal` or
the recount.

## What `src/` has beyond PACK-V0525
PACK-V0525 approved one diff, and `0f8a3c4a86d3a4e1da935259ea6d9b17583536b0` is that diff, byte for byte. The fixes of F10 and F11 then changed two of its files
in `f47373c06b466c8fe839b2e9f5f25860096da830`: `src/refute/core/claim.py` (19 lines added, 4 removed) and `src/refute/core/codehash.py` (29 and 6). No other commit after the pack touches
`src/`, `pyproject.toml` or `uv.lock`. **The maintainer has not approved these two changes;** the errata has them
([the entry of 2026-12-13, "the code of PACK-V0525 changed after the freeze review"](../errata.md)). The diff above is:

```
git diff --full-index 0f8a3c4a86d3a4e1da935259ea6d9b17583536b0 f47373c06b466c8fe839b2e9f5f25860096da830 -- src pyproject.toml uv.lock
```
