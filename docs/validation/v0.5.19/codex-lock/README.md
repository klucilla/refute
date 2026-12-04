# v0.5.19 block DF: Codex on the lock draft and the runner

Labels: `exploratory`, `method_status: not_validated`. Block DF, step 5 (#218, #224): at most three
Codex rounds on the lock draft (`../lock/protocol-draft.md`) and the L3/L4 runner
(`../tools/runner19.py`). These are rounds 6, 7 and 8 of the charter's budget of 20
(`docs/plans/v0.5.19-charter.md`, section 8; rounds 1 to 3 are in
[`../codex-port/`](../codex-port/README.md), rounds 4 and 5 in
[`../codex-freeze-package/`](../codex-freeze-package/README.md)); 12 remain. Codex ran read only
(sandbox read-only), on CPUs 8 to 31, through `.cache/v04/tools/codex_affinity.ps1 -Workdir`, in the
clean detached checkout `.cache/v0519dd/codex-co` at the commit named in each round. Rounds 2 and 3
resume round 1's thread. Round 3 is the last round the block allows for the lock draft.

| Round | Reviewed | Prompt | Answer, unchanged | Verdict |
| --- | --- | --- | --- | --- |
| 1 (budget 6) | `d96e3d6c` | [`prompt-r1.md`](prompt-r1.md), 5,473 bytes, SHA-256 `ac771eb1b3f238e8e94acddb87c12bd1a33cf79aac1ca11e2309643243c479fe` | [`answer-r1.md`](answer-r1.md), 12,795 bytes, SHA-256 `338207cf6f0fe8b14378cb14a844eeacd5428eb02c859b620ebd2f95229856f0` | `NOT_APPROVABLE` (7 blocking) |
| 2 (budget 7) | `eae10fa4bb0b31bf044ac1817f30176534fc2261` | [`prompt-r2.md`](prompt-r2.md), 6,911 bytes, SHA-256 `dece6d0df537894e9e260fe5092647676e7ff2e0b1e786d1f598ab53f4642678` | [`answer-r2.md`](answer-r2.md), 10,404 bytes, SHA-256 `f2c65a7176a619de9441b0384a03f7fbaab65bd32fa3bfe4dbcb89caa0cdbcac` | `NOT_APPROVABLE` (6 blocking) |
| 3 (budget 8) | `4e69333898e984b3800c8c0e71868eb13ff71454` | [`prompt-r3.md`](prompt-r3.md), 6,729 bytes, SHA-256 `21d52378b0f28e83925f09060247259aa04d0c06035773cf06d9734e51045b56` | [`answer-r3.md`](answer-r3.md), 8,862 bytes, SHA-256 `b19b441242ee30d9d9610aaeb79acff6faac9c5b91020b8e44288032568d7838` | `NOT_APPROVABLE` (8 blocking) |
| 4 (budget 9; block DG) | `a63d06343942763dd2f3fa244cb840d912333d29` | [`prompt-r4.md`](prompt-r4.md), 6,335 bytes, SHA-256 `21e4236b40f12fbdc0ef85a09402d1c0eaa3003d3aad9b99890b348765c64016` | [`answer-r4.md`](answer-r4.md), 8,367 bytes, SHA-256 `6438328ba9f16f89f39e875971d3e40831529aa2a48a3871ab1eae475b050547` | `NOT_APPROVABLE`, `Q1: NO` (7 blocking) |
| 5 (budget 10; block DH) | `d7f3e2a3ccb1843c842a6fdfeb35409cffbd5afd` | [`prompt-r5.md`](prompt-r5.md), 5,775 bytes, SHA-256 `5e66e5280d728d1d6ed952796eaf13031d2c8449c998657dbde10cbdbbd90d9d` | [`answer-r5.md`](answer-r5.md), 8,341 bytes, SHA-256 `f3f85cca32b035e51db2f95d054fb9cffa4ad3f88e8f3cc5d5411ac04b988d8c` | `NOT_APPROVABLE`, `Q1: NO` (7 blocking) |
| 6 (budget 11; block DH) | `b1c9058d07a758691f4c48e40c2406066574439f` | [`prompt-r6.md`](prompt-r6.md), 6,012 bytes, SHA-256 `e1f98b70629790bad917025d85e06cb76fc16339db8b0104f359a56f68917ce8` | [`answer-r6.md`](answer-r6.md), 5,529 bytes, SHA-256 `d6f077322b1645090213cf3e2095a80396f9d2370c92c9c4edf3d610bffae0ff` | `NOT_APPROVABLE`, `Q1: NO` (4 blocking) |
| 7 (budget 12; block DH) | `0fd6e5d3847235e60d83398dc049da3c2ac38d7b` | [`prompt-r7.md`](prompt-r7.md), 5,280 bytes, SHA-256 `f05739a184a21a22ccdc4dd8ea4fa6d34f37572f99d341fcab873cf421fd959c` | [`answer-r7.md`](answer-r7.md), 4,114 bytes, SHA-256 `6f8082ccf08c500e7a9d2856b359631e670b8d8bd44ab2a9993cc66a2a15133a` | `NOT_APPROVABLE`, `Q1: NO` (2 blocking) |
| 8 (budget 13; block DI) | `0c3c446da80d368d0b426cb4dc1b8d5378dd4d25` | [`prompt-r8.md`](prompt-r8.md), 7,780 bytes, SHA-256 `2090c7fb4cf033c2131b1841b3fb1f57fba951a695189545412d3e49b65c6b40` | [`answer-r8.md`](answer-r8.md), 5,954 bytes, SHA-256 `7d48a636657a375b43984bd9036ebf0e907fdc49c93755e4d7caea600c947620` | `NOT_APPROVABLE`, `Q1: NO`, `Q1h: NO` (4 blocking) |
| 9 (budget 14; block DJ) | `429fb696b26b635dc1a0d2acf8b9a5e12f4cda30` | [`prompt-r9.md`](prompt-r9.md), 9,148 bytes, SHA-256 `dcd3eed8b09f0fadf27fbea3404d0beecdfe25a967e47ccdca78dede32c57d79` | [`answer-r9.md`](answer-r9.md), 7,307 bytes, SHA-256 `ef9b8d55a5fb079721979847e8a61c8a6f5b22c1b4520d8309330024c8e68255` | `NOT_APPROVABLE`, `Q1a: NO`, `Q1b: NO`, `Q1: NO` (4 blocking) |
| 10 (budget 15; block DJ) | `b0eef6cd92aac5b21e154dce2930b0a4b72345ee` | [`prompt-r10.md`](prompt-r10.md), 4,170 bytes, SHA-256 `e95a1edb2cf979f83b146f1c088bbafa5d35a86b95da415d3019aef4d1276e60` | [`answer-r10.md`](answer-r10.md), 9,724 bytes, SHA-256 `8d2c3dc87b072848fc634adc986710f9c22e41855455d09388bd70d739e47d2d` | `NOT_APPROVABLE`, `Q1: NO`, `Q2: NO`, `Q3: YES` (3 blocking) |
| 11 (budget 16; block DK) | `0a7eae50f37e05ad19b21e7aa46fa09a1036f08b` | [`prompt-r11.md`](prompt-r11.md), 6,487 bytes, SHA-256 `b551af382076659da022f13bae3fc4cad35c16dd8dd136a0ca5dbfe5da6df0c0` | [`answer-r11.md`](answer-r11.md), 10,880 bytes, SHA-256 `f89816a32518af5c2c2e89eac94aa37336c47dc5bd25769289f4ef2ff2052f45` | `NOT_APPROVABLE`, `Q1: YES`, `Q2: NO`, `Q3: NO`, `Q4: YES` (6 blocking) |
| 12 (budget 17; block DK) | `9a5979c5d0cb9409231e19c3f60a2abf322c3f5f` | [`prompt-r12.md`](prompt-r12.md), 3,105 bytes, SHA-256 `acb3d333160a95e51cba38493633dea0669b92d25285751d41a727662f97da68` | [`answer-r12.md`](answer-r12.md), 3,993 bytes, SHA-256 `d3351675aa5693fc8dc0d4a39adca416ca9a54d035fc7b4303df977f666254e0` | `NOT_APPROVABLE`, `Q1: NO`, `Q2: YES`, `Q3`: no separate blocker (2 blocking) |
| 13 (budget 18; block DL) | `975ed56b78afc568e5c507e8c8f4aba41ce995fb` | [`prompt-r13.md`](prompt-r13.md), 5,267 bytes, SHA-256 `9d613009bf217286a36a96d8f04108a93b201333e6012382f5a0c88aec9f9c77` | [`answer-r13.md`](answer-r13.md), 7,714 bytes, SHA-256 `f049ef2336704d9f4f9e05f0140a6290d60a33e63601fc7f0b38d0616bfbbb04` | `NOT_APPROVABLE`, `Q1: YES`, `Q2: NO`, `Q3`: no separate defect in the texts (4 blocking) |
| 14 (budget 19; block DL) | `a128e5ade16b12e06ee6f5750a940a7a1caa3cb3` | [`prompt-r14.md`](prompt-r14.md), 3,525 bytes, SHA-256 `c52bfbe3309aa7ad8371611f018da0920c2fb726f63bb2fc6e80b19dadf2a6f4` | [`answer-r14.md`](answer-r14.md), 7,225 bytes, SHA-256 `dcf324e1def77fe21bda7315f398bdf3c2c5e872cf4d7b84171f984d85afe03f` | `NOT_APPROVABLE`, `Q1: NO`, `Q2: NOT_ACCEPTABLE`, `Q3`: no separate defect in the texts (4 blocking) |
| 15 (budget 20; block DL; the last) | `81724ec6935afd02fe673dd006c06c176cef844a` | [`prompt-r15.md`](prompt-r15.md), 4,763 bytes, SHA-256 `fbb45c5506afd8a60b15753ab4e2b280aeafe322fadb101ad4efa99cafaee6c9` | [`answer-r15.md`](answer-r15.md), 6,029 bytes, SHA-256 `c682f0abf563d906d8aa6890bcc4966e9df9b3983ad361915d55b799fe07f3ad` | `NOT_APPROVABLE`, `TEXTS: SOUND`, `RUNNER: NOT_READY`, `Q1: NO`, `Q2: NOT_ACCEPTABLE`, `Q3`: no separate blocker for adoption of the texts (3 blocking, not applied) |
| 16 (budget 21; block DM) | `ee72b18d6f8b5e6202366f6ffc894d9446896615` | [`prompt-r16.md`](prompt-r16.md), 7,151 bytes, SHA-256 `d4d0310031b2910d2dc2d420ee7aac97c845506220f27151ff40384c8f8124e7` | [`answer-r16.md`](answer-r16.md), 5,808 bytes, SHA-256 `62e7d97efd64f438001a780e3b20bd4d8ec2631d44fcc950f9f53f2f56ef7f7f` | `NOT_APPROVABLE`, `TEXTS: SOUND`, `RUNNER: NOT_READY`, `Q1: NO`, `Q2`: E1, E4, E5 acceptable, E2, E3 not, `Q3`: no defect in the adopted texts (2 blocking, applied) |
| 17 (budget 22; block DM) | `6cd8f1d8c0826de891b235c74093e24414a7165b` | [`prompt-r17.md`](prompt-r17.md), 3,292 bytes, SHA-256 `e6aa8a73fbadebf2129d62d0789da45a078fc932353fc188f3d7be022bcc255a` | [`answer-r17.md`](answer-r17.md), 5,751 bytes, SHA-256 `ea9b6faee5881fd53ff1d4ea13c24036ca54ae6555d2a7b7e18330ac11490d21` | `NOT_APPROVABLE`, `TEXTS: SOUND`, `RUNNER: NOT_READY`, `Q1: NO`, `Q2: YES` (4 blocking, applied) |
| 18 (budget 23; block DM; the last ADOPT2-V0519 allows) | `a40bec6a39afcab04fad2af42ebfca1ba52ad183` | [`prompt-r18.md`](prompt-r18.md), 4,907 bytes, SHA-256 `7ae67da6f94e8e99317fa84d8cc1b66be43316ae696745679ea61541c2447579` | [`answer-r18.md`](answer-r18.md), 3,125 bytes, SHA-256 `899dc476049ac25579184488e747ef32c9dea98d004ce763810a9cfd5599d4ac` | `APPROVABLE`, `TEXTS: SOUND`, `RUNNER: READY`, `Q1: YES`, `Q2`: E6 to E9 acceptable, `Q3`: no further blocker (0 blocking, 1 non-blocking applied) |
| 19 (budget 24; block DN) | `08b356c7034791b5afef621c7787653cf7e98a36` | [`prompt-r19.md`](prompt-r19.md), 6,663 bytes, SHA-256 `4843bb82d2075f202bb79cbfb7ebf82ff3d4be7997aa2d490814486a215fcc5b` | [`answer-r19.md`](answer-r19.md), 13,744 bytes, SHA-256 `646c3074f1411f50e5e8a4bea6dff6a7280d1d37f2c231e03a427b37ab8014a9` | `NOT_APPROVABLE`, `INPUTS: DEFECT`, `BUILD: NOT_READY`, `Q1: NO`, `Q2`: E10 maintainer decision, E11 to E13 not acceptable, E14 acceptable, `Q3`: partly, `Q4: YES` (7 blocking, applied) |
| 20 (budget 25; block DN; the last PREPLOCK-V0519 allows) | `9387ab5f67fa8d993fc997f36c06a162bf0156ce` | [`prompt-r20.md`](prompt-r20.md), 5,209 bytes, SHA-256 `1a0b1767362ed78ec85274480aa4ffffef5b67bdc9f8d01dadf65ee83d86a172` | [`answer-r20.md`](answer-r20.md), 13,714 bytes, SHA-256 `b18b475a575f656961472fa45da2978f6399c6b37515213193fca3c62b229ee6` | `NOT_APPROVABLE`, `INPUTS: DEFECT`, `BUILD: NOT_READY`, `Q1: NO`, `Q2: YES`, `Q3: YES` (8 blocking, 2 non-blocking, none applied: the last round of the block) |

Thread `01a23ca0-ace9-79f0-ba89-302e5a3ce1f9` (new in round 1, resumed in every later round). Usage as
each run reports it (a resumed run reports the thread's running total): round 1, 997,420 input
tokens (893,312 cached), 8,675 output (1,849 reasoning); round 2, 2,399,400 (2,240,256 cached),
14,843 output (3,899 reasoning); round 3, 3,827,567 (3,622,784 cached), 20,344 output (5,584
reasoning); round 4, 5,597,537 (5,134,592 cached), 27,058 output (8,900 reasoning); round 5,
7,403,801 (6,637,056 cached), 33,076 output (11,410 reasoning); round 6, 9,420,723 (8,631,552
cached), 38,940 output (14,482 reasoning); round 7, 10,485,252 (9,680,512 cached), 42,741 output
(16,488 reasoning); round 8, 12,391,337 (11,208,704 cached), 48,444 output (19,097 reasoning);
round 9, 15,799,905 (14,199,552 cached), 56,364 output (22,206 reasoning); round 10, 17,558,820
(15,870,976 cached), 65,744 output (25,031 reasoning); round 11, 19,990,412 (18,152,576 cached),
80,945 output (31,330 reasoning); round 12, 21,094,680 (19,238,784 cached), 88,117 output (34,420
reasoning); round 13, 23,310,932 (21,412,736 cached), 100,479 output (39,414 reasoning); round 14,
24,825,794 (22,905,216 cached), 107,877 output (42,572 reasoning); round 15, 26,777,456
(24,830,208 cached), 115,982 output (46,758 reasoning); round 16, 29,972,469 (27,978,496 cached),
127,206 output (52,799 reasoning); round 17, 32,070,429 (30,059,520 cached), 136,031 output
(57,731 reasoning); round 18, 34,280,739 (32,256,000 cached), 143,222 output (61,321 reasoning);
round 19, 37,966,252 (35,512,192 cached), 153,853 output (66,514 reasoning); round 20, 40,238,034
(37,223,552 cached), 165,384 output (71,003 reasoning).

The answers' file links name the review checkout or the main folder; the files are the same as in
the commits named above.

**Reformatted for CI (block DM, ADOPT2-V0519 item 4, 2026-12-04).** `ruff format` (0.16.9) formats
Python code blocks inside Markdown, and two stored answers failed CI's format check. Only the
whitespace inside one code block of each changed: `answer-r11.md` (`rounds[i + 1:]` to
`rounds[i + 1 :]`; now 10,881 bytes, SHA-256
`e8117a184789b75c7613c8e9c40777f478aa95e5272b2c69f84b500318d7bdaf`) and `answer-r13.md` (two lines of
a generator expression joined into one; now 7,707 bytes, SHA-256
`4ccdc17d56bc6a46b098999fb96fc808bc8777fd969e153cd7f6f48d716938b5`). The table's sizes and SHA-256
are those of the answers as received; those bytes are the blobs at `1ccc5618` (round 11) and
`a128e5ad` (round 13).

## Rounds 1 and 2: applied

Round 1's findings were applied in `eae10fa4` (revision 2), round 2's in `4e693338` (revision 3);
each prompt lists the changes per finding.

## Round 3: not applied

Round 3 is the last round. Its findings are not applied: a fix could not be reviewed by Codex again
within the block, and every one of them touches evidence, order or coverage. They go to the
maintainer with the draft at the lock-approval stop (charter §6.4). Codex labels them:

| # | Label | Subject |
| --- | --- | --- |
| 1 | maintainer decision | what establishes a product-specific failure (404s from a failing delivery route, an HTTP 200 error page) under the pool rule §5 |
| 2 | missing external evidence | authoritative MAST or TESS evidence that CAOM `t_obs_release` dates first public availability of the SPOC 2-minute light curves, and that the `dataRights` filter excludes non-public rows; without it the sector is unresolved, and a recorded acceptance of the proxy does not supply it |
| 3 | code defect | evidence receipts: any 64-character string accepted as a digest; `http_head` writes no digest; `capture` dates a GET before reading its body |
| 4 | code defect | caps and batch limit: a socket timeout is per operation, not a total deadline; the batch deadline not rechecked before a position; scoring and sizing CPU not bounded before they run; a `"NaN"` cap raise passes |
| 5 | maintainer decision | a durable attempt record witnessed before scoring, stale-lock recovery, and when lost or rolled-back state forces interruption |
| 6 | code defect | the journal's `finished` record not compared with the replayed walk, nor the panel with it, before the first scorer call |
| 7 | code defect | `step_lock_record` pins the working tree's `src/` code hash rather than the lock tree's; the claim's authorization URL checked for shape only; `step_close` accepts any text |
| 8 | code defect | a gap disposition accepted without evidence of its bound; the inventory accepted without schema, provenance or required-source checks |

Non-blocking: L7 (draft section 9) should say the `metrics.v` distribution uses completed stars only.
Codex also notes (R3) that section 10 should add the lock-tree and authorization checks, cap and
evidence enforcement before execution, an authorized terminal path when an integrity stop prevents
a finished walk or panel, and tighter wording of items 2, 4 and 5.

## Round 4 (block DG): the eligibility stop

Block DG applied the maintainer's LOCKPREP-V0519 (#218, comment 7388615839) in `a63d0634`
(revision 4; the prompt lists the changes). Block DG allowed rounds 9 to 11 of the budget, with the
blocking criterion of LOCKPREP item 5 (a finding that could change a recorded outcome, admit an
exposed or ineligible star, allow a second attempt or lose a record).

Codex answers `Q1: NO`: the pre-lock zero count plus the bulk script's Last-Modified does not
satisfy the pool rule §2 as written. The count does not cover the interval from the query to the
lock (a release inside it, absent from the locked index, followed by a script rewrite after the
lock, would pass), and a Last-Modified does not by itself date the first public release by the
cutoff. Under LOCKPREP item 2 the candidate sectors (110 and 111) are therefore unresolved and the
block stops; rounds 10 and 11 are not used and no round-4 finding is applied. Codex names what
would make Q1 YES: a dated MAST or TESS release record, or an archive publication log, identifying
the matching SPOC 2-minute light curves and placing their first public availability strictly after
the lock and by the cutoff (a bulk-script timestamp only if MAST establishes those semantics).

| # | Harm | Subject |
| --- | --- | --- |
| 1 | admit an ineligible star | eligibility reaches `eligible` from the three proxy checks alone (Q1) |
| 2 | change a recorded outcome | `product_failure` catches every exception of the FITS checks, so a validator error can consume a position |
| 3 | change a recorded outcome | `get` can accept a body whose final EOF read comes after the transfer deadline; the last star's CPU is checked only before it runs |
| 4 | change a recorded outcome | `results` tests the start record by local file name; a pushed start lost locally could give `not run` instead of `interrupted` |
| 5 | change a recorded outcome | the panel's star list is not compared with the replayed admissions before the start record |
| 6 | change a recorded outcome | the phase deadline does not refuse a new measurement start |
| 7 | admit an exposed star | a gap's exclusion TICs are a separate list, not read from its authenticated record; required sources checked loosely |

No non-blocking finding needs the backlog (#59): Codex's one non-blocking note confirms the zero-count
request and the L7 wording.

## Round 5 (block DH): ELIG-V0519 applied, findings applied

Block DH applied the maintainer's ELIG-V0519 (#218, comment 7390566088) and round 4's findings in
`d7f3e2a3` (revision 5; the prompt lists the changes). Block DH allows rounds 10 to 12 of the
budget, with the same blocking criterion. Codex answers `Q1: NO`: the implementation could forget
a verified positive count, accept a later zero and leave the chronology unchecked; separately, a
*first* public availability under the pool rule §2 needs evidence that visibility in the anonymous
API is monotonic (MAST confirmation or dated API history). The seven blocking findings are applied
in the next commit (revision 6); the monotonic-visibility point is listed in protocol section 10,
item 1, for the maintainer.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | admit an ineligible star | a positive count is discarded when its companion query fails; `PUBLIC=5`, unfiltered `0` accepted |
| 2 | admit an ineligible star | the count commits' order and the zero's and public count's chronology and push witnesses not checked |
| 3 | lose a record | `caom_query` drops HTTP error bodies and non-UTF-8 bytes |
| 4 | change a recorded outcome | `results` decides a start from local history, not pushed history |
| 5 | change a recorded outcome | the deadline is checked before preflight; no push witness of the start before scoring |
| 6 | admit an exposed star | `exposed_tics.py` is loaded without a runtime pin |
| 7 | lose a record | a sizing stop on the CPU cap is not recorded |

Non-blocking (to #59): check the release cutoff before each count POST, not once per round.

## Round 6 (block DH): findings applied

Codex answers `Q1: NO`, split as asked: (a) one implementation gap remains (finding 1 below), and
(b) the monotonic-visibility evidence stays a separate gap; declaring it as an assumption documents
it, while MAST's confirmation or a dated API history would close it (protocol section 10, item 1,
for the maintainer). The four blocking findings are applied in the next commit (revision 7). The
non-blocking item (cutoff before each POST) stays in #59.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | admit an ineligible star | a verified positive count with unusable times is dropped and cannot block a later zero |
| 2 | lose a record | `caom_count_of` can raise on an odd body and abort a round; a truncated read's bytes are dropped |
| 3 | lose a record | the unscored reason of a start without a timely witness is not recorded |
| 4 | lose a record | a second `panel` command sizes again before it is refused |

Commit `c4a36d5a` applies them (revision 7); `0fd6e5d3` closes two paths of the same class found
before round 7 (a truncated HTTP error body; a measurement journal committed but not pushed).

## Round 7 (block DH): the last round; the block stops

Round 7 is the last round block DH allows (budget 12 of 20; 8 remain in the charter's budget). Codex
answers `Q1: NO`: (a) no implementation gap remains in the eligibility bracket; (b) the
monotonic-visibility evidence remains a gap, and section 10 item 1 states it accurately. To Q1b it
answers that, with (b) the only open point, the draft and runner would be approvable as a basis for
the lock approval, with that evidence required before any sector is accepted as eligible. Two
blocking findings in the finalization (`step_results`) keep the verdict `NOT_APPROVABLE`. They are
**not applied**: no Codex round is left in the block to review a fix, so the block stops for the
maintainer (block DH, step 6). The runner, the draft and the tests are unchanged since `0fd6e5d3`.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | lose a record | `step_results` reads the start's push witness before the journal; while the witness stays unavailable, the interrupted result omits the pushed closure reason and the journal's SHA-256 |
| 2 | change a recorded outcome | the `NotPushed` stop runs only after the working-file check and the witness lookup; a missing or differing local journal whose closure commit was never pushed falls into the lost-state branch, and the results push would carry that commit |

Codex also asks (Q4) that the draft qualify its statement that the first post-lock count covers the
interval before it: a qualifying post-lock zero gives that boundary only with the evidence of
section 10 item 1. Non-blocking (to #59): a trailing blank line in the stored `answer-r6.md` (kept
unchanged as stored).

## Round 8 (block DI): the historical control fails; no lock is proposed

Block DI applied the maintainer's EVID-V0519 (#218, comment 7396910293) and round 7's two findings
in `0c3c446d` (runner schema `refute-v0519-runner-6`, draft revision 8; the prompt lists the
changes and the evidence). EVID-V0519 item 2 asks Codex, before any lock, whether MAST's data
release notes date the public release of the SPOC 2-minute light curves, on an already released
and exposed sector. Codex answers `Q1: NO`: Sector 107's note (DRN 145) shows only an unlabelled
cover date, which it does not identify as the release of the light curves, and Sector 108 has no
linked note (the guessed URL gave HTTP 404) although its light curves are public. To the
informational question on the holdings page's dated history it answers `Q1h: NO`: the timestamps
date page edits, and no comment states when the matching SPOC 2-minute light curves became
public. Under EVID-V0519 item 2 the agent stops and proposes no lock; round 14 is not used (budget
13 of 20; 7 remain in the charter's budget). Round 7's two findings are resolved (Q2). The four
new blocking findings are **not applied**; they are prerequisites if lock preparation resumes.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | admit an ineligible star | `DRN_STATEMENT` can match a negated statement ("were not publicly available on ...") and requires neither SPOC nor a first release |
| 2 | admit an ineligible star | the release-date consistency check uses the later completion of the two queries, not the `PUBLIC` response's own completion |
| 3 | change a recorded outcome | the eligibility step captures the release-note index with `capture`, whose GET rejects the index's observed HTTP 200 response without `Content-Length` |
| 4 | change a recorded outcome | `step_results` can publish `complete` from the pushed journal while the working journal is missing or differs; LOCKPREP item 3 requires `interrupted` |

Non-blocking (to #59): the draft's section 8 should say of Sector 108 only that the captured index
links no note and the guessed URL returned 404, not that no note is published; the history's
timestamps are shown without a time zone.

## Round 9 (block DJ): `t_obs_release` does not date the release; no lock is proposed

Block DJ applied the maintainer's SOURCE-V0519 (#218, comment 7398690642) in `429fb696` (runner
schema `refute-v0519-runner-7`, draft revision 9): the DRN code removed, MAST's `t_obs_release` as
the release evidence with the counts as a guard, and round 8's findings 2 and 4. SOURCE-V0519 item
1 makes `t_obs_release` the evidence only if Codex finds, from MAST's schema or documentation and
IVOA ObsCore, that it is the date the product became publicly available at MAST. Codex answers
`Q1a: NO`: MAST's schema and field page describe a "release date" or "Dataset release date" but no
recorded MAST text maps the field to ObsCore's `obs_release_date` or says it records first public
access; MAST's `ivoa.obscore` view exposes neither `obs_release_date` nor `data_rights`; the
Sector 107 and 108 controls carry midnight dates that precede the planes' first database load
(about 20 and 44 hours), which supports a nominal date without establishing first public access;
no recorded count brackets either release. `Q1b: NO`: the rule cannot turn an unproven field into
evidence of first public release. Under SOURCE-V0519 item 2 no lock is proposed; the agent drafts
the dated amendment of pool rule §2 and its blind-review package, which round 10 (budget 15, the
last of this block) checks. Round 8's findings 2 and 4 are resolved (Q2). The four new blocking
findings are **not applied** (the `t_obs_release` path is not used while Q1 is NO); they are
tracked in #59.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | admit an ineligible star | the release date is compared with the positive count's local `PUBLIC` completion, not with its round's GitHub push witness, which can precede the date within the clock tolerance |
| 2 | change a recorded outcome | `tap_get` ignores a `Content-Length` the server supplies |
| 3 | change a recorded outcome | `tap_release_of` accepts a finite but unrepresentable MJD and non-ASCII digits, which raise in the UTC or integer conversion instead of leaving the sector unresolved |
| 4 | lose a record | `tobs_evidence.py` overwrites a fixed output path: the first run's (02:18Z) successful Sector 108 `PUBLIC` count is absent from the retained record, which holds the second run's timeout |

Non-blocking (to #59): `release_of_record` does not itself check the capture window or the
successful attempt.

## Round 10 (block DJ): the amendment and its package; the last round; the block stops

Round 10 (budget 15 of 20; 5 remain in the charter's budget) checks pool rule amendment 1
(`docs/plans/v0.5.19-pool-rule-amendment-1.md`, `4859ca75`) and its blind-review package
(`docs/plans/v0.5.19-amendment-review/`, `b0eef6cd`). Codex answers `NOT_APPROVABLE`. `Q1: NO`:
(a) the old text is exact and the replacement keeps the bracket's parts, the push witnesses and the
cutoffs, but "the first pair" can be read as the first complete positive pair, and the raw responses'
retention is not stated; (b) the declaration is accurate; (c) all nine rounds are cited with
matching hashes, but Sector 109 was in the sector priority of rounds 2 and 3, and round 7's "no
implementation gap" holds for the eligibility bracket only; (d) the limits are right, but the 20- and
44-hour figures compare nominal dates with first plane loads, not first anonymous visibility.
`Q2: NO`: the 18 sizes and SHA-256 match `4859ca75`, but the prompt, the amendment and the verbatim
decision records disclose earlier review conclusions, so the review would not be blind. `Q3: YES`:
the charter pins revision 3 by SHA-256, so a dated charter amendment is needed before a lock may use
the replacement. This is the last round of the block: the findings are **not applied** and the
package is **not** handed to the adviser; they go to the maintainer at the stop.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | the review would not be blind | the prompt states the builder's conclusion and points to a table of earlier verdicts; the amendment's header and §2 and the verbatim SOURCE-V0519 record disclose earlier answers. Codex's fix: a reviewer copy `amendment-blind.md` (the rule text, the declaration and the limits, earlier methods and observations without verdicts) and `decision-extracts.md` (the operative clauses), a neutral prompt paragraph, regenerated hashes, and a check at adoption that the reviewed text equals the authoritative amendment |
| 2 | admit an ineligible star | "the first pair whose `PUBLIC` count is above zero" lets a verified `PUBLIC` positive with a failed companion be skipped for a later complete pair; no explicit raw-response retention or unresolved disposition. Codex gives the exact replacement text (answer, finding 2) |
| 3 | admit an ineligible star under a rule the charter has not authorized | amendment §5 leaves the charter amendment optional; Codex's text makes a dated charter amendment, approved by its commit SHA, a precondition of any lock that uses the replacement (a prerequisite for adoption, not for the review) |

Non-blocking: "never a candidate" for Sector 109 becomes "removed from sector priority before round
4"; round 7's summary is qualified; §4.2 describes the controls as recorded, with no measured
interval to first public visibility; §5 says that dropping the `t_obs_release` path retires round
9's findings 1 to 3, while finding 4 stays an archive gap (the overwritten Sector 108 `PUBLIC`
response cannot be reproduced).

## Rounds 11 and 12 (block DK): the corrected package; `NOT_APPROVABLE` on the runner, two findings open

Block DK applied the maintainer's AMENDPREP-V0519 (#218, comment 7409573501; stored in
`../lock/sources/amendprep-v0519.json`) in `0a7eae50`: pool rule amendment 1 revision 2, its
reviewer copy `amendment-blind.md`, `decision-extracts.md`, charter amendment 1, the package built
and checked by `../lock/tools/amendment_package.py`, runner revision 10 (schema
`refute-v0519-runner-8`) and draft revision 10. AMENDPREP item 4 allows two rounds (budget 16 and
17); 3 remain in the charter's budget of 20 (30 if charter amendment 1 is approved).

Round 11 (budget 16) answers `NOT_APPROVABLE`: `Q1: YES` (the package is blind and complete; the
evidence records' `authority` fields may stay); `Q2: NO` (limits 3 and 4 overstate what the
controls show); `Q3: NO` (which zero qualifies, a zero after the first public count, a missing
pre-lock zero labelled "not eligible", lost bytes of failed responses, an unprotected integer
conversion and a padded Content-Length); `Q4: YES` (the draft cited an earlier SHA-256 of the
charter amendment). Its six blocking and four non-blocking findings are applied in `9a5979c5`, each
with Codex's exact text (the round-12 prompt lists them).

Round 12 (budget 17, the last AMENDPREP item 4 allows) answers `NOT_APPROVABLE`: `Q1: NO`,
`Q2: YES` (the package is blind and complete, its 17 exported files match `9a5979c5`, the shared
blocks are byte-identical, and the charter amendment's SHA-256 matches the manifest and the draft),
`Q3`: no separate blocker. Round 11's findings 1, 2, 3, 5 and 6 are resolved; finding 4 is
resolved only in part. The two blocking findings are in the runner only, and finding 1 is a
regression introduced by the fix of round 11's finding 4 in `9a5979c5` (the former `resp.read()`
raised `IncompleteRead` on a short body; `read1` does not). They are **not applied**: their fixes touch evidence retention and
could not be reviewed by Codex again within the block (as in round 3). They are prerequisites of a
lock, not of the blind review, which covers the two texts.

| # | Harm | Subject |
| --- | --- | --- |
| 1 | change a recorded outcome | `read_body` reads count responses with `read1`, which can reach EOF before a declared length; a truncated but valid-looking `COMPLETE` body would count as verified. Codex's fix: compare the bytes with the response's declared `length` and raise `BodyReadError` when they differ |
| 2 | lose a record | `tap_get` reads an HTTP error's body with one `exc.read(bound + 1)`; a read that consumes a prefix and then times out without `.partial` loses it. Codex's fix: one bounded, deadline-checked `read_into` loop for both the response and the error body |

Non-blocking: the draft should say that `tap_get` accepts bodies up to 100,000 bytes and retains up
to 100,001 bytes per attempt to record overflow.

## Rounds from 13 (block DL): the blind review applied, the runner fixed

The adviser's blind review ran on the package exported from `9a5979c5` (record:
`docs/plans/v0.5.19-amendment-review/RECORD.md`). The maintainer's APPLY-V0519 (#218, comment
7410725904; stored in `../lock/sources/apply-v0519.json`) applies B1, N1, N2, N4, N5, N7, N8 and N9
verbatim (item 2), adds the N6 sentence (item 4), has round 12's two runner findings fixed
(item 5) and allows rounds 18 to 20 of the budget (item 6). `975ed56b` applies items 2 and 4
(`../lock/tools/review_apply.py` derives and checks the diff since `9a5979c5`) and item 5 with the
count-query retry (runner revision 11, schema `refute-v0519-runner-9`).

Round 13 (budget 18) answers `NOT_APPROVABLE`: `Q1: YES` (Codex reconstructed the three files from
`9a5979c5`, the stored answer and APPLY-V0519, byte for byte; N6's placement is right); `Q2: NO`
(round 12's two transfer findings are fixed; the retry is not bounded enough); `Q3`: no separate
defect in the adoption texts (the stale runner reference in the amendment's §5 is outside the
change block and can be corrected separately). Its four blocking findings are applied with its
exact code; its non-blocking item on the lock checklist is applied to the draft's §10; the stale §5
sentence is left for the maintainer (changing it would add a change APPLY-V0519 does not name).

| # | Harm | Subject and fix |
| --- | --- | --- |
| 1 | allow an attempt outside the locked window | a count request could start at or after the cutoff; `caom_query(..., cutoff=)` takes one clock reading right before the POST and sends nothing at or after the cutoff; a query not sent is left out of its round; a round with none is refused |
| 2 | admit an ineligible star | a recorded earlier verified positive followed by a repeat could vanish; `checked_counts` now sees it first, with unusable times |
| 3 | change a recorded outcome | `retries_ok` accepted a zero-second retry and an unrelated request; it now checks the same locked request and URL, every request before the cutoff and the `COUNT_WAIT_S` wait |
| 4 | allow a second attempt | `step_eligibility` could repeat the supporting requests; it is refused once the eligibility is written or committed, and each sector's finished capture is kept and reused on a restart |

Round 14 (budget 19) answers `NOT_APPROVABLE`: `Q1: NO` (round 13's findings 1 to 3 are fixed;
finding 4 is partial); `Q2: NOT_ACCEPTABLE` (N6 caps the attempts of a request across a restart:
each attempt's start must be kept before it is sent and its outcome before the next one); `Q3`: no
separate defect in the amendment texts (both exact-text checks pass). The prompt stored as
`prompt-r14.md` states wrongly that `Run` has no `pushed` (it has, and Codex corrected it in
finding 3); the prompt is kept unchanged as sent. The four blocking findings are applied in the
runner and the draft's section 4, with Codex's wording for the supporting request; both
non-blocking items are applied (the test fixture's sequential times, the expiry reason).

| # | Harm | Subject and fix |
| --- | --- | --- |
| 1 | allow a second attempt | an interrupted TAP capture got a fresh retry budget; each sector's supporting request now has an attempt ledger (`open_ledger`: an exclusive chained journal under the run's cache, bound to the lock commit, the sector, the exact URL and the window): the start is kept before the GET and the whole outcome before any wait or return; a restart reuses an accepted answer, resumes after failures with the remaining limit, the window and the wait, and sends nothing after a start with no outcome |
| 2 | admit an ineligible star | a stored capture from outside its window could qualify; `release_of_record` now checks 1 to 6 attempts, the accepted one last, every earlier one failed, every start and completion inside the cutoff's window and the wait between attempts |
| 3 | allow a second attempt | the guards ignored the pushed history; `recorded()` adds `run.pushed`, and a count missing locally but committed or pushed refuses |
| 4 | lose a record | a count round saved its queries only at the end; each query now has its attempt ledger as in 1, and a restarted round keeps its number, reuses verified answers and records an interrupted query unfinished |

Known limit, stated in the draft: the ledgers stay in the run's local cache until the step is
committed, so a lost cache cannot be detected before then.

Round 15 (budget 20, the last APPLY-V0519 item 6 allows) answers `NOT_APPROVABLE` with
`TEXTS: SOUND` and `RUNNER: NOT_READY`: `Q1: NO` (round 14's findings 2 and 3 are resolved;
1 and 4 remain open through a lost or rolled-back ledger); `Q2: NOT_ACCEPTABLE` (two of the
declared limits go further than N6 permits); `Q3`: no separate blocker for the adoption of the
texts, which are unchanged since `975ed56b`; the runner and the draft need a later lock review
before use. As the prompt stated, its findings are **not applied** in block DL: they are open,
for the maintainer, in the draft's section 10 (item 6) and in #59.

| # | Harm | Open finding (Codex's exact fix in `answer-r15.md`) |
| --- | --- | --- |
| 1 | allow a second attempt | a lost, emptied or rolled-back local ledger resets N6 finality (a valid prefix passes the chain check); an authoritative attempt record outside the disposable run cache is needed, and without continuity no request is sent |
| 2 | allow an attempt outside the locked window | the reservation write sits between the clock check and the dispatch (`caom_query`, `capture`); reserve first, read the clock right before dispatch, and close a reservation as `not sent` when the window has closed |
| 3 | admit an ineligible star | an unfinished count (a start with no outcome) can be skipped while a later round supplies the bracket; an explicit `attempt_state: unfinished` must leave the sector unresolved and stop its polling |
| n1 | (non-blocking) | `chain_of` should refuse a JSON scalar line as a `JournalError` (`if not isinstance(rec, dict) or rec.get("prev") != last:`) |

All four were applied in block DM under ADOPT2-V0519 item 4 (runner revision 12, `e062ced6`).

Round 16 (budget 21; block DM, ADOPT2-V0519 item 4) answers `NOT_APPROVABLE` with
`TEXTS: SOUND` and `RUNNER: NOT_READY`: `Q1: NO` (round 15's findings and the `chain_of` fix are
applied, but two paths still undermine the authoritative record); `Q2`: E1, E4 and E5
`ACCEPTABLE`, E2 and E3 `NOT_ACCEPTABLE` (findings 1 and 2); `Q3`: no defect in the adopted
texts. Applied in block DM:

| # | Harm | Applied (Codex's exact fix in `answer-r16.md`) |
| --- | --- | --- |
| 1 | lose a record | `open_ledger` restored a missing file before `Journal` took the writer's lock; the lock is now taken first (`take_lock`, `Journal(..., held=True)`), and a contender that cannot take it leaves the file untouched |
| 2 | lose a record | `git_publish` committed and pushed `HEAD:main` without requiring `HEAD` to be the fetched `origin/main`, so a later publication could carry an earlier failed outcome push; it now fetches, requires `HEAD` equal to `origin/main` and a clean index, checks the commit's parent and changed paths, and pushes that commit as a fast-forward; the count and eligibility steps refuse a checkout with a commit not on origin before any record or request (`fetched`) |
| n1 | (non-blocking) | E1 made explicit in the draft's section 4 with Codex's text |

Round 17 (budget 22; block DM) answers `NOT_APPROVABLE` with `TEXTS: SOUND` and
`RUNNER: NOT_READY`: `Q1: NO` (round 16's fixes hold, two concurrency paths remain); `Q2: YES`
(two more). Applied in block DM:

| # | Harm | Applied (Codex's exact fix in `answer-r17.md`) |
| --- | --- | --- |
| 1 | lose a record | a header refusal released a held lock twice (`Journal` and `open_ledger`); with `held=True` only the caller releases it |
| 2 | allow a request before its reservation is pushed | `git_publish` had no checkout-wide mutex, and its no-change branch read the local `HEAD`; one publication lock (`PUBLISH_LOCK`) is held from before the fetch to the last check, and with nothing staged `HEAD` must still be the fetched tip and each path's bytes its blob there |
| 3 | publish a record outside the authorized step | the commit was compared with the whole staged index; the staged paths must now be among the requested ones before the commit |
| 4 | change a recorded outcome | `Run.write` checked absence, then overwrote; a step present locally, committed or pushed refuses, and the file is created with `open("xb")` |
| n1 | (non-blocking) | `take_lock` closes the descriptor in `finally` |

Also in block DM before round 18 (`a40bec6a`): `Journal.close` is one-shot, a test drives the
real `Run` wiring on real git (a local bare repository as origin), and the draft declares the
run's operating conditions.

Round 18 (budget 23, the last ADOPT2-V0519 item 4 allows) reviewed `a40bec6a` and answers
`VERDICT: APPROVABLE`, `TEXTS: SOUND`, `RUNNER: READY`: `Q1: YES`; `Q2`: E6 to E9 `ACCEPTABLE`
under the declared single-runner operating conditions; `Q3`: no further runner or text blocker
(the lock still needs the maintainer's §6.4 approval, full CI evidence on the exact pushed
commit and the inputs of the draft's section 10). No blocking finding. Its one non-blocking
finding (class (d), hardening: when a foreign push is detected) is applied verbatim to the
draft's section 4; `runner19.py` is unchanged after `a40bec6a`.

## Block DN: the lock inputs (rounds 19 and 20, budget 24 and 25)

Block DN (PREPLOCK-V0519) allows at most two rounds, budget 24 and 25 of 30. Round 19 reviewed
the lock-input tools and the draft at `08b356c7` and answered `NOT_APPROVABLE`, `INPUTS: DEFECT`,
`BUILD: NOT_READY` with seven blocking findings, all applied in the commit after it. Each case it
names is reproduced by a synthetic test in `tests/test_v0519_lock_build.py` (round 19, finding n).
`runner19.py`, `harness19.py`, its pinned files, `src/` and `exposed_tics.py` are unchanged.

| Finding | Class | Change |
| --- | --- | --- |
| 1 | (a), (b) | a resumed scan is bound to the folders' state: each shard records its listing's digest (names, sizes, modification times, subfolders) before and after its scan; `merge` takes the plan and every listing again and stops on a difference; a superset must carry its merged scan's root, listing digest and unread-file digest (`build_lock.check_superset`, also in `draft_inputs`) |
| 2 | (a) | CSV and TSV through one `csv.reader` over the whole stream (quoted fields across lines); a byte-order mark is read before the name (UTF-16 decoded, then read by its name's rule); a JSON member that does not parse gets every integer; PDF hex strings of the file and of its streams, and a filter other than Flate, DCT or JPX is residual; integers of any length, and JSON's `0`-`9` escapes; a FITS file whose name gives a TIC is also read by content (`also_read`) |
| 3 | (a) | no object is skipped as already read elsewhere: each git object store is read once (deduplicated by its common directory, this repository's own included), Zenodo zip members are all read; temporary repositories and bundle files are private (`mkdtemp`, `mkstemp`) |
| 4 | (a) | the secret rule runs on the path and its resolved path before any read, hash, extraction or download: in `scan_shard` (listed as not opened), in `one_file`, for git blobs (a secret-named path's blob is never requested) and for Zenodo keys (never downloaded) |
| 5 | (a) | bounds are never read from a name: `structured` bounds (disk images, native software, images and fonts, installed package files, the v0.5.12 demo) are attached only by the reader that verified them, as `{member, bound, evidence}`; package files need the RECORD's SHA-256 and a pin in the environment's `uv.lock`, tracked and unmodified in its git checkout; the population cases are read (their metadata holds the case's TIC; the array sizes must close the file); `.pyc`, git indexes and pack indexes are read for tokens; the bounds `synthetic-population` and `git-metadata` are gone |
| 6 | (b) | the TESS-EBs link must equal the stored page record's one link, the catalogue must be answered from it (no redirect); TOI and EB tables are read strictly (one identifier header, every row as wide as the header) |
| 7 | (b), (c) | the state folder must be `.cache/v0519-lockbuild*`, new or a resume of the same approved parent; every input is staged and checked (git storage, the runner's own functions) before anything is written; `origin/main` is fetched and the preflight repeated just before installing; `verify --lock-commit` checks a lock commit's parent and bytes |

Not applied (maintainer decisions, listed in the draft's section 10): E10 (the lock inputs'
size against the 5 MB rule), the image-pixel and native-code limits of the verified bounds, the
path bounds of the v0.3 ML reproductions and the v0.5.2 plasmode shards, the secret files never
opened, and the label of section 5a (round 19's longer wording is shown beside it).

Round 20 reviewed `git diff 08b356c7 9387ab5f` (the tools after round 19, one further fix and the
regenerated draft) and answered `NOT_APPROVABLE`, `INPUTS: DEFECT`, `BUILD: NOT_READY`. It was the
last round PREPLOCK-V0519 allows, so its findings are recorded and **not applied**; `9387ab5f` is
not lock-ready, and no lock is proposed. Its eight blocking findings, in short (the exact changes
are in `answer-r20.md`):

| Finding | Class | Defect |
| --- | --- | --- |
| 1 | (a) | the shard listing (names, sizes, modification times) misses same-size content changes with a restored time; the draft's dispositions read a saved merge while the inventory re-merges; `check_superset` accepts an empty `files` list; the build's state folder is excluded with no limit on its other contents |
| 2 | (a) | UTF-16 text files take the frozen extractor or `stream_text` and skip the byte-order-mark reader; structured NumPy fields, deep pickles and PDF octal escapes return neither a TIC nor a residual; the malformed-file fallback drops integers over 100 digits |
| 3 | (a) | a root with only `also_read` FITS files gets no content gap, so the supplemental read reaches no disposition |
| 4 | (a) | git blobs are named by one path only (a renamed CSV loses its rule); index-only paths; the main repository's own store is read only if reached through another path; Zenodo records named only in history are not discovered |
| 5 | (b) | content readers outside the secret guard: the frozen inventory's git body reads, `git grep HEAD` in `zenodo_superset.mentioned`, direct reads in `dispose`, and a blob whose other alias is secret-named |
| 6 | (a) | a local `.dist-info/RECORD` does not establish package origin; the disposition keeps only counts, not the per-file evidence |
| 7 | (b) | `column_tics` reads physical lines with a permissive `csv.reader`: an unterminated quote hides a TIC row |
| 8 | (b) | `verify` takes the parent and the file set from the commit it verifies: a commit with only the build record passes |

Non-blocking: the EB request follows redirects and checks only the final URL; an installation
failure can leave a partial set (refused by the next preflight), so the draft's "nothing written"
wording should be narrowed.
