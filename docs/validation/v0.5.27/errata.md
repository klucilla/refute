# v0.5.27 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

## 2026-12-18: the freeze prompt did not quote the charter's sections 5.2, 5.3 and 11 (F8)
- **Source:** `.cache/v0527f/freeze-prompt.md`, sent on 2026-12-17 to conversation `01a28605-362c-7341-aebd-d1eab5b30dde`, stored as
  [freeze-review/freeze-prompt.md](freeze-review/freeze-prompt.md) (SHA-256 `fe81bdc4afdf894be4a45279b54abcb0675f16fa95f90f4b0868a67dcbacc750`).
- **What happened:** the charter's section 9 says "The freeze prompt quotes sections 5.2, 5.3 and 11". The prompt told the reviewer to read the charter, and it quoted only
  Convergent reviews, item 1. The agent wrote it from its own draft and did not check it against section 9. The reviewer found it (F8) and says that it read and applied the three sections.
- **Correction:** none. The prompt is stored as it was sent, and the review is not done again: the maintainer decided that the lock is not reached.
- **Impact:** a breach of the review procedure. The review's findings stand. No verdict depends on it.

## 2026-12-18: the reviewed build had no hash, and three "before" tests failed only in part for their finding's reason (F7)
- **Source:** the build review of 2026-12-17 (conversation `01a283da-7617-7053-b53d-958aad4fbaf1`) and its evidence in [build-review/](build-review/README.md), at `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`.
- **What happened:** the review read a clean clone of `c29513ad` with the untracked build copied in (`.cache/v0527b/clone`). No SHA-256 of those files was recorded then, so the
  "before" bytes are not bound to a commit or a hashed snapshot. In the "before" run, B9's test failed with `AttributeError: module 'logger' has no attribute 'STARTED'`: it
  patched a name that only the fix introduced, so it never reached the timeout behaviour. B7's test stopped at the interpreter command before its environment comparison, and B8's
  stopped at C1's labels before V1's outcome. The build review's README calls this evidence "a test that fails on the reviewed build and passes after the fix", which is too broad for these three.
- **Correction:** none in the stored records, which are hashed and were reviewed. The clone is kept in `.cache/` until the cleanup of this block decides on it. The gap is in
  [the backlog](../../backlog/v0.5.27-freeze-review-findings.md) (F7).
- **Impact:** C-05 is not met for B7, B8 and B9. The other fixes keep their before and after evidence. Either way the lock is not made.

## 2026-12-18: the line ends of three evidence files made a second candidate commit
- **Source:** `e510a70cb6d1b20764ff2811e438d4d7ed6a134c`, the first candidate commit.
- **What happened:** `build-review/junit-before.xml`, `b2-before.txt` and `b2-after.txt` were written with CRLF line ends, and the README gave the SHA-256 of those bytes. Git stores
  them with LF (`.gitattributes`), so the stored bytes did not have the digests that the README gave.
- **Correction:** `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1` gives the digests of the stored LF bytes and says so; no other change. That commit is `V`. Both were pushed together.
- **Impact:** none on any outcome: the cases and the counts are the same. The candidate is the second commit, not the first.

## 2026-12-18: a path removed from the stored copy of a JUnit file
- **Source:** `build-review/junit-before.xml` at `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`; its original is `.cache/hq/junit-o27m-before.xml` (SHA-256
  `73912c5c870a6b6608f2c649a2e0aca0664e90840511a65c32aa81f713801783`), which is not in git.
- **What happened:** pytest's temporary folder was outside the project, under the user's own temporary folder, and 11 failure messages held its full path, with the Windows user name.
- **Correction:** in the stored copy that prefix is written `TEMP` (the build review's README says so), and the line ends are LF. Nothing else changed: 38 cases, 18 failed, 20 passed.
- **Impact:** none on any outcome.

## 2026-12-18: the machine's name in two stored JUnit files
- **Source:** `build-review/junit-before.xml` and `build-review/junit-after.xml` at `6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1`.
- **What happened:** both keep the attribute `hostname` with the machine's name. v0.5.26 replaced it with `masked` in the files that it stored, and these two were not treated the same way.
- **Correction:** none: they are hashed records of `V`, and history is not rewritten. The copies stored after them, in [freeze-review/evidence/](freeze-review/README.md), have `masked`.
- **Impact:** none on any outcome. The name is the machine's, not the user's.

## 2026-12-18: test runs stopped by the memory guard
- **Source:** block 1, the local test runs through `.cache/hq/guard.py` (free virtual memory at least 20 GB).
- **What happened:** on 2026-12-17 at 09:07 and 09:10 the guard stopped the "before" run (`o27m-before`) at once, with free virtual memory at 19.8 GB and 19.4 GB. The memory was
  taken by the maintainer's programs during the day. The maintainer paused the block until the machine was free.
- **Correction:** the same run started again at 18:00 and finished (`o27m-before`, 38 cases); the guard's own record is `.cache/hq/guard.jsonl`, which is not in git.
- **Impact:** none: a test run is not a scientific execution, and the counts come from the JUnit XML.
