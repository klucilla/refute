# Codex rounds on the v0.5.19 charter draft (DECIDE-224, item 4; block DC, step 4)

Three read-only rounds, the most DECIDE-224 allows, through `.cache/v04/tools/codex_affinity.ps1`
(CPUs 8 to 31), each on a clean detached checkout of the commit named in its prompt. Rounds 2 and 3
resumed round 1's conversation (thread `01a23a1a-0f34-7b11-930c-82f42e041156`). Prompts and answers
are stored byte for byte.

| Round | Checked commit | Verdict | Prompt (bytes, SHA-256) | Answer (bytes, SHA-256) | Usage reported after the round (input / cached / output) |
|---|---|---|---|---|---|
| 1 | `c5e044d2` | FIX_REQUIRED (5 fixes) | 4,046, `5973e3f0cdc6e39de40539fafe9b31bfe52ef1926987ac068be2a95420cbf848` | 6,099, `0a07d63123f9fe7e1bd91ce62e7e9d43bc7a0cd77279fccc130fccd44118988e` | 1,331,643 / 1,230,080 / 8,868 |
| 2 | `9e76cfd0` | FIX_REQUIRED (5 fixes) | 1,437, `0d5c2e472bcc92b207048cb228b172f505ccbfccf727754fd2e9f6b931c4b29f` | 3,608, `10b89964bc3cfc815aa66951a535ed8199a6e28f158ed4c843d364906c3ce12b` | 1,854,310 / 1,737,216 / 12,762 |
| 3 | `e0d2c350` | APPROVABLE | 1,002, `eebbafd41fb5c5af785dca857777e9048aab250d0f7bae8488c58f0870ef2eca` | 1,259, `7cb539530c4eac705bc28fc252dad02f975cb16fee0a27620a005ab22f82d1cd` | 2,287,176 / 2,160,256 / 14,116 |

The usage figures are as the event stream reported them after each round; they grow across the
resumed thread and are not summed here. Round 1's and round 2's fixes were applied in Codex's words
(commits `9e76cfd0` and `e0d2c350`), except line rewrapping and "§§2-5" for "§§2 to 5", which round
3 accepted. The charter reviewed in round 3 is the draft that goes to the maintainer: 150 lines,
unchanged since `e0d2c350`. It is a DRAFT: it binds nothing and opens no phase until the maintainer
approves it in #218 citing its commit SHA.
