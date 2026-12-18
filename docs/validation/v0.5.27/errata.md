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

## 2026-12-18: corrections from the round's final review of block 2
- **Source:** `ef3b7af02d56b67b8ab29bd5060770c2e2a7d922` (the report, the backlog, the freeze review's index, the errata and the log's note); the review is
  [round-review](round-review/README.md), conversation `01a28902-1757-71a3-a9fb-8f8f0c6cf301`, findings C1 to C9, all documentary.
- **C1.** The report omitted a limit that the charter's section 2 carries: the two read comments of v0.5.25 were edited before they were final. Added to its declared limits.
- **C2.** The report and the proposed label said that 8 of the build review's findings were fixed. The freeze review found B1, B3, B5 and B9 still open. The text now says
  "corrections attempted for 8", names the four, and qualifies the evidence. The entry on F7 above missed one more case: B5's token test failed on `ROW_ERRORS`, a name that
  only the correction added (`build-review/junit-before.xml`, the case `test_b5_the_row_tokens_are_those_the_comparator_writes`). B5's other four tests did fail for its defect.
- **C3.** The freeze review's summary of the 36 conditions (16 met, 5 not met, 15 due later) does not match its own rows: 17, 5 and 14. The index now gives both. The answer is stored as given.
- **C4, C5.** In the backlog, F1's and F4's reasons said that only a planted link or forged entries could trigger them. Both can happen by accident; the reasons now tell the risk to the
  verdict's numbers from the risk to the rules and to acceptance. F5 is raised from low to medium: by the backlog's own rule, a path to losing the one execution is not low.
- **C6.** F3's origin: the row construction comes from v0.5.25 and v0.5.26, whose checker accepted it; v0.5.27's stricter checker refuses it. `logger.py` is new in v0.5.27.
- **C7.** "More than 60 new non-test lines" is the agent's estimate; no correction was drafted, and the freeze reviewer did not give the figure. The report, the backlog and the
  index now say so. The log is append-only, so a clarification note follows its first entry.
- **C8.** The report now says that v0.5.26's delta round ran in the wrong conversation, that the gate closes nothing by itself, that a later execution needs its own approvals, caps
  and any amendment, and that the right-of-reply procedure does not apply, since no verdict exists.
- **C9.** The local JUnit runs started before `V` was committed (18:05 and 18:08 local time; `V` at 18:10). They ran on the build that was then committed as `V`; the CI receipt is
  the evidence on the exact commit. The two JUnit originals had no CR, so masking the machine's name was the only change to their bytes, not "and the line ends".
- **Impact:** none on any criterion's status. The proposed label changes in the words on the build review.

## 2026-12-18: a commit and push that went on although the memory guard had stopped the link test
- **Source:** `37338d4f1a31dc20726f88b345d8591f9bdd7551`, the round review's fixes.
- **What happened:** the commit's command ran `tests/test_md_links.py` under the memory guard and then committed and pushed. The guard stopped the test at once (free virtual
  memory 19.4 GB, below its 20 GB floor), so the test did not run. The chain went on because its only check was a search of the output that the guard's own line matched. The
  agent's link checker had passed on the same files before. The rule is that a step after a stopped one does not go on.
- **Correction:** the test ran again on the same tree after the maintainer's message of 2026-12-18, under the guard with the 10 GB floor that the maintainer set that day for a
  one-process task: 4 tests, 4 passed, 0 failed, 0 errors, 0 skipped (`.cache/hq/junit-o27u.xml`, not in git). From now on the chain checks the counts of the JUnit XML before a commit.
- **Impact:** none on any record: the test passes on `37338d4f`.

## 2026-12-18: the gate's documentary corrections (G-02 to G-05)
- **Source:** `70c45e902a3804cffd15535502f28ece799a3f5f`, read by the gate ([record](gate/README.md)).
- **Correction:** the report now says the run log holds two notes (G-02); its list of corrections names the untested push and the round review's corrections (G-03); the backlog's
  F7 names B5's failure on `ROW_ERRORS` (G-04); the report says that the table of build-review findings in the bundle's README at `V` is the assessment before the freeze (G-05). The
  report also gains the gate's section, the label with `REFUTED`, and G-01 among its declared limits.
- **Impact:** documentary; no record of an execution exists or changed, and no byte of `V` changed.
