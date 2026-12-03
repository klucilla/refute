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

Thread `01a23ca0-ace9-79f0-ba89-302e5a3ce1f9` (new in round 1, resumed in rounds 2 and 3). Usage as
each run reports it (a resumed run reports the thread's running total): round 1, 997,420 input
tokens (893,312 cached), 8,675 output (1,849 reasoning); round 2, 2,399,400 (2,240,256 cached),
14,843 output (3,899 reasoning); round 3, 3,827,567 (3,622,784 cached), 20,344 output (5,584
reasoning).

The answers' file links name the review checkout or the main folder; the files are the same as in
the commits named above.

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
