# v0.5.18 block CX: Codex's review of the specification and its oracle (one round)

Labels: `exploratory`, `method_status: not_validated`. Block CX, step 3 (#218): the charter's §7
exploratory round on the specification, before the blind review and before any measurement.

| | |
| --- | --- |
| Reviewed | `46d564e8871f8c7fa91b08e8e47cdba5e44b9326` (the specification, its oracle and its 22 tests), in a clean detached checkout under `.cache/v0518cx/` |
| Prompt | [`prompt.md`](prompt.md), 4,417 bytes, SHA-256 `608737e7d932bba6b6c12aa5d784ed3a49eac7afd6b84b9d40e1d4dc0f4cc680` |
| Answer, unchanged | [`answer.md`](answer.md), 5,156 bytes, SHA-256 `21f96df3d1d81db10626f564f511c05a55f50aa32879eda16662363e90c5aa50` |
| Model | read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (new) |
| Usage | 679,983 input tokens (598,400 cached), 11,609 output tokens (7,099 reasoning) |
| Verdict | `FIX_REQUIRED` |

**Applied, with Codex's texts** (none changes a target, a defect, a cap or a rule; the round
budget's count is 1 of 10):
1. Taper: c(k) = max(0, 1 − k/N_a) γ̂(k) through K, in the specification (§5) and the oracle, with
   a test.
2. h: confirmed; the sentence on evaluation outside the fitted knot range added (§4).
3. Slow component: within the approved text; the disclosure is enough. Nothing to apply.
4. Lag support: the Pont Eq. 5 claim qualified (§5, §9.3 and the test's docstring).
5. Estimator: the cadence-map and bias sentences (§5).
6. `not_assessed`: guards before K (an influence cadence outside the map), at the sample (AM2: a
   rank-deficient knot used by a sample cadence) and before the floor (finite variances and spectral
   sums, a positive spectral sum); §7 rewritten in the oracle's order.
7. D1: the Status says D1 records the estimator choices and fixes the measurement and
   uncertainty-reporting protocol; revisions follow charter §7.
8. Oracle and tests: the pseudo-inverse check's scope and tolerances (§4); input conversion and
   shapes `not_assessed` (§1), with the coercion inside the handler and a test.
9. Records: the closed form attributed to the block CW Codex review (§3, §11); §9.2, §9.4 and §9.6
   reworded.

After these fixes, at `541e7f05`, the oracle's tests were 25, all passing (JUnit XML: tests 25,
failures 0, errors 0, skipped 0). `7ff98e0d` added a test of the off-map guard and §10's list of
tested and untested paths: 26 tests, all passing (JUnit XML: tests 26, failures 0, errors 0,
skipped 0).

## Round 2 (a check of the fixes, the same thread)

| | |
| --- | --- |
| Reviewed | `7ff98e0d6e2de416cfa98a00f4852effe02570ce`, the diff from `46d564e8`, in the same checkout moved to that commit |
| Prompt | [`prompt-r2.md`](prompt-r2.md), 1,589 bytes, SHA-256 `d29b9c9857a29409f4125a014b015d2b24e71785f70211906cab8ec57316fa65` |
| Answer, unchanged | [`answer-r2.md`](answer-r2.md), 2,017 bytes, SHA-256 `604c1c15bd50d26f39966b20d7d1057fea2b53ebbf7c9de33ced2274cebc5690` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 1,485,164 input tokens (1,373,952 cached), 16,061 output tokens (9,545 reasoning) |
| Verdict | `FIX_REQUIRED`, wording only: the guards, their placement and §7's order confirmed; no further change to which cases are assessed or to coverage |

**Applied, with Codex's texts:** §5's "the full span" replaced by "the sample count, which can
differ from the grid span"; §9.3 replaced; §10's taper test and untested-paths sentences replaced.
None changes a rule, a threshold or a case list, so no third round (Process diet). Rounds used: 2
of 10.

## Round 3 (block CY: a check of the blind review's texts, the same thread)

| | |
| --- | --- |
| Reviewed | `e2a37129dce64daa789d7e17014a4d4fcdf76fbd` (AMEND-V0518-1, item 1: B1, B2, non-blocking items 1 and 2, the late run-log entry), the same checkout moved to that commit |
| Prompt | [`prompt-r3.md`](prompt-r3.md), 2,158 bytes, SHA-256 `2cd0580da20cc53040122d8654c0a1b6bfd369fe0e78c86d441e72ee66a22019` |
| Answer, unchanged | [`answer-r3.md`](answer-r3.md), 1,535 bytes, SHA-256 `398a732120f90d308e3f84be0ba6a8a4d882dd848e47345eabdb6442eace0696` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 2,789,332 input tokens (2,537,600 cached), 22,112 output tokens (12,117 reasoning) |
| Verdict | `FIX_REQUIRED`, on the proof tool only: B1, B2 and the mandated items confirmed exact; §7's tolerances equal the code; §8 changes no binding estimator; the late entry is marked late |

**Applied:** item 3 (normalizing whitespace hid Python indentation): Codex's line added verbatim to
`docs/validation/v0.5.18/tools/cy_texts.py` (the file bytes equal the verified revision), and an
unnormalized replay of the reviewer's texts on the oracle's and the tests' old bytes. The rerun
output is [`applied-proof-r3.json`](../../../plans/v0.5.18-blind-review/applied-proof-r3.json)
(`ok: true`); moving the new test's assertion out of its loop now makes it fail. No reviewer text,
rule, threshold or case list changes, so no fourth round. Rounds used: 3 of 10.

## Round 4 (block CY: D1, the same thread)

| | |
| --- | --- |
| Reviewed | `d35787d5f1495f9619a8210b2358bd3eb441261f` (the D1 record, revision 1, its tools and tests, `seed-check.json`, `geometry.json`), the same checkout moved to that commit |
| Prompt | [`prompt-r4.md`](prompt-r4.md), 3,460 bytes, SHA-256 `0155e541ed630fe02f83bdfee764df93d3fcd5167b1596fe569d20f11cd4c664` |
| Answer, unchanged | [`answer-r4.md`](answer-r4.md), 3,492 bytes, SHA-256 `479aa3878e320f038b4397eb09b544c192013a4e9b8475cb5b699051f0615f4c` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 4,693,841 input tokens (4,378,752 cached), 31,724 output tokens (17,782 reasoning) |
| Verdict | `FIX_REQUIRED`: the sizing rule confirmed (135 replicates, 134 passes, joint power 0.887149, obtained independently); the injection identity and S2 confirmed; fixes to NR-R5's gaps, the harness's R1 and tally, sizing and the launcher |

**Applied, with Codex's texts where it gave them** (the D1 record, the errata log's entry of
2026-12-02, `nrr5.py`, `sim18.py`, `size18.py`, `runlog18.py`, the tests: 23 pass, JUnit XML: tests 23,
failures 0, errors 0, skipped 0). One change is
not Codex's text: `geometry-1`'s pin moved from the whole of `sim18.py` to the functions it ran
(the D1 record, section 8), needed because Codex's fixes change `sim18.py` after `geometry-1`.
The fixes touch NR-R5's coverage and the launcher's rules, so they go back to Codex (round 5).
Rounds used: 4 of 10.

## Round 5 (block CY: a check of round 4's fixes, the same thread)

| | |
| --- | --- |
| Reviewed | `706a7e76444dea56311f3af8cdc6eb6d201720f4`, the diff from `d35787d5`, the same checkout moved to that commit |
| Prompt | [`prompt-r5.md`](prompt-r5.md), 1,639 bytes, SHA-256 `d8312fb8f34de50eba3d318cbe01c09d188c4ab9675ef3c934bf57a617f407d1` |
| Answer, unchanged | [`answer-r5.md`](answer-r5.md), 2,357 bytes, SHA-256 `7175eca63bff91152d920d8f469320896e459419940d31668df03c64b383138b` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 6,070,078 input tokens (5,730,944 cached), 37,743 output tokens (21,459 reasoning) |
| Verdict | `FIX_REQUIRED`: round 4's sizing, receipt, prerequisite, timeout and disk fixes confirmed; the pin, NR-R5's remaining gaps, S1's variance and the tally's unresolved values to fix |

**Applied, with Codex's texts** (the D1 record, the errata log, `runlog18.py`, `nrr5.py`,
`sim18.py`, the tests: 24 pass, JUnit XML: tests 24, failures 0, errors 0, skipped 0). Not
Codex's text: the helper `cell_quadratic` (S1's variance) is exempt from the pin with
`arm_variances`. The pin is a rule of the order proof, so round 6 checks it. Rounds used: 5 of 10.

## Round 6 (block CY: a final check, the same thread)

| | |
| --- | --- |
| Reviewed | `0e099858ce6014725a3ea3aa6f829bb4d9d77554`, the diff from `706a7e76`, the same checkout moved to that commit |
| Prompt | [`prompt-r6.md`](prompt-r6.md), 1,232 bytes, SHA-256 `64048f4a671faa2ae8ef2ac866993a8331c69fd9e68acf07ecd884f0330399bd` |
| Answer, unchanged | [`answer-r6.md`](answer-r6.md), 1,232 bytes, SHA-256 `054abd8f256b1294ceebd51232cffcea446dfbdf66ca0fa1a98e60328c1f3032` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 7,307,275 input tokens (6,953,728 cached), 41,563 output tokens (23,079 reasoning) |
| Verdict | `FIX_REQUIRED`, one item: round 5 applied; `cell_quadratic` verified independently against a dense covariance on three columns; the pin must also refuse an addition with type parameters or a non-literal default |

**Applied:** Codex's two lines verbatim in `runlog18.module_shape`, with a test (an eager default
refused, a literal one accepted). Tests: 24 pass (JUnit XML: tests 24, failures 0, errors 0,
skipped 0). As the prompt stated, this fix changes no binding threshold or cell list, so no further
round. Rounds used: 6 of 10.

## Round 7 (block CY: whether the binding projection stops NR-R5, the same thread)

| | |
| --- | --- |
| Reviewed | `41f1c97ed9af9db9db11e3e80c1b22807d6871a5` (`d1/frozen.json`, the D1 record's section 10, timing-1's record), the same checkout moved to that commit |
| Prompt | [`prompt-r7.md`](prompt-r7.md), 1,573 bytes, SHA-256 `bc2df02ea1b8cee3a0bb81a4ef20d88ec4ac733bc4dbe94f31716f91fc22327b` |
| Answer, unchanged | [`answer-r7.md`](answer-r7.md), 1,096 bytes, SHA-256 `c52184c3f77aa066bb4b2758e6b9e061aed5cb56e35acf80afa2f464219b4d0c` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 8,619,588 input tokens (8,244,864 cached), 44,902 output tokens (24,244 reasoning) |
| Verdict | `PROCEED_NRR5`: the over-cap projection stops §4's binding run; `nrr5-1` runs once under its launch checks; section 10 matches the frozen figures; the launcher refuses before its `before` line and keys only on `nrr5_fits_one_batch` |

**Applied:** Codex's replacement of the D1 record's section 9 bullet, verbatim, with an errata
entry. No rule, threshold or case list changes, so no further round. Rounds used: 7 of 10.

## Round 8 (block CY: the NR-R5 gap record and the proposed recount, the same thread)

| | |
| --- | --- |
| Reviewed | `373b0b12f2bb9591a7978a5063dad9f681f33944` (`nrr5/gap-1.md`, `nrr5/run-0005-manifest.json`, run-log seq 5), the same checkout moved to that commit; the per-star records' values were not read |
| Prompt | [`prompt-r8.md`](prompt-r8.md), 1,908 bytes, SHA-256 `e837b785d3ad7637e8370c345b77c9cda80e48393b7de9559d8660df5d4d31fd` |
| Answer, unchanged | [`answer-r8.md`](answer-r8.md), 1,684 bytes, SHA-256 `28e110707e0e7ffa55ef760b2cc1f396f01c61fd481dcceb42ba4e6b02c32ec4` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 10,320,439 input tokens (9,924,480 cached), 48,361 output tokens (25,511 reasoning) |
| Verdict | item 1 `FIX_REQUIRED` (wording); item 2 `NOT_FAITHFUL` (the recount cannot recover the original Stage B inclusion set; reported as an artifact recount); item 3 `VERIFICATION`, with the maintainer's approval still needed past the gap stop |

**Applied:** Codex's three texts in `nrr5/gap-1.md`, with an errata entry. No rule, threshold or
case list changes, so no further round. Rounds used: 8 of 10.

## Round 9 (block CZ: the recount tool before it runs, the same thread)

| | |
| --- | --- |
| Reviewed | `f72ca5bc13095e8712d9fd549174feb5a72b5885` (`tools/nrr5_recount.py`, the `recount-1` launcher entry, `tests/test_v0518_recount.py`), the same checkout moved to that commit; the per-star records' values were not read |
| Prompt | [`prompt-r9.md`](prompt-r9.md), 2,443 bytes, SHA-256 `3cd3e11c33919c8880491c70a9e5708071f999f4d9db33a0557cab562f68c287` |
| Answer, unchanged | [`answer-r9.md`](answer-r9.md), 2,228 bytes, SHA-256 `a988c0d0f684f2ddfa9a51f836e50fdf980856ef5b75760481ec17289ac04da0` |
| Thread | `01a23765-2ff2-7371-b700-5462a2baba37` (resumed) |
| Usage, as the resumed run reports it | 11,843,168 input tokens (11,428,864 cached), 53,863 output tokens (29,149 reasoning) |
| Verdict | `FIX_REQUIRED`: the receipt checked first (tool and launcher); the eligibility rule replaced; integrity failures exit 3 with no aggregate; four tests |

**Applied, with Codex's texts** (`tools/nrr5_recount.py`, `tools/runlog18.py`, the tests: 37 pass
with the D1 tools' tests, JUnit XML: tests 37, failures 0, errors 0, skipped 0). The rule change is
Codex's own text; the maintainer's block allots one round (9 of 10), so it is not sent back.
Rounds used: 9 of 10.
