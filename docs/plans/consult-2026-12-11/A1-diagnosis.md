# Diagnosis: why the C1 lock was never reached (v0.5.22, v0.5.23, v0.5.24)

**Summary**
1. I counted 101 distinct blocking findings in the lock-spec, freeze and v0.5.24 charter reviews; 50 (49.5%) concern enforcement machinery (caps, guards, recovery, sealing, embargo, hosted containment), and only 21 (20.8%) concern whether the C1 verdict could be wrong.
2. 42 of the 60 later-round findings (70%) sit in code or text that an earlier fix of the same phase added; in the v0.5.24 lock-spec it is 16 of 18 (89%).
3. Each fix enlarged the reviewed surface: `launch.py` grew 620 → 1,161 → 1,431 lines in three rounds while the comparator `c1.py` stayed at 362.
4. The machinery comes from charter commitments (measured and enforced caps, sealed Drive copies, a conditional rerun), which Convergent reviews, item 1, turns into blocking findings; no rule requires most of it for a one-second job.
5. Another attempt with the same kind of design is unlikely to converge. The verdict-side findings are nearly closed: two remain open (R3-B8, and the gate's G-2 on the page match).

All paths are relative to `/home/claude/refute`. Nothing was modified and no repository code was run.

## 1. Method and categories

- **Counted:** v0.5.22 lock-spec rounds 1 to 5 and freeze (7/6/5/6/2 + 5 = 31; `docs/plans/v0.5.22-charter-review/README.md:182-188,205`); v0.5.23 lock-spec (7/7/6 = 20; `docs/plans/v0.5.23-lock-spec-review/README.md:9-11`); v0.5.24 charter (15, then 4 new, then 1 new = 20 distinct; the recorded 15/10/5 count re-opened findings; `docs/plans/v0.5.24-charter-review/README.md:21-23`); v0.5.24 lock-spec (12/10/8 = 30; `docs/plans/v0.5.24-lock-spec-review/README.md:33,79,102`).
- **Not counted:** the pack review (3 blocking, fixed; `docs/plans/v0.5.24-lock-spec-review/pack-review/r1-answer.md:5-9`) and gate findings, which mostly repeat the above. The gate's G-2 and G-3 of v0.5.24 appear in section 6.
- **Categories:** (a) to (e) as asked. Each (e) row also carries its topic, for example `e/a`. Two categories are added:
  - **(f)** a verdict risk for C2, C3 or C4 only. These are real, but the claims were dropped after v0.5.22 (`docs/plans/v0.5.23-charter.md:33-35`).
  - **(g)** a defect in the before/after test evidence that Convergent reviews, item 2, requires (`CLAUDE.md:161-167`). The rule itself opened this finding surface.
- **"Fix-born" column:** Y = the defect is in code or text added by an earlier fix in the same phase (class e); R = residue of an earlier finding in pre-existing code; N = new, in untouched code; – = round 1.
- **Basis and limits:** Y/R/N rests on the answers' own cross-references plus about 35 `git show <commit>:<file> | grep` checks of identifiers at the reviewed commits (for example `guard` 0 hits at `72e6b547`, 41 at `e3f63d7d`). It is not a line-level blame. Several findings are mixed; I assigned the dominant consequence. A different analyst could move roughly 5 to 8 rows between (a), (b) and (c) without changing the picture.

## 2. Table of blocking findings

### v0.5.22 lock-spec and freeze
Sources: `docs/plans/v0.5.22-charter-review/ga-ls1-answer.md:3-15`, `ga-ls2-answer.md:3-13`, `ga-ls3-answer.md:3-11`, `ga-ls4-answer.md:3-13`, `ga-ls5-answer.md:3-5`, `gb-freeze-answer.md:5-9`.

| ID | Rd | Summary | Target | Class | Fix-born |
|---|---|---|---|---|---|
| 22-LS1-1 | 1 | Runner accepts a changed `claim.yaml`, ignores the locked code hash | `bundle_check.py`, `replicate.yml` | b | – |
| 22-LS1-2 | 1 | Host follows symlinks out of scratch | `host.py`, `c4_patch.py` | a | – |
| 22-LS1-3 | 1 | Synthetic gate passes without evidence of each rejection | `host.py`, `b3_check.py` | a | – |
| 22-LS1-4 | 1 | One invalid result turns all three verdicts `INCONCLUSIVE`; scan violations deleted | `host.py` `complete_results` | f | – |
| 22-LS1-5 | 1 | C2 regeneration credited to the wrong command; integer comparison | `host.py`, `c2.py`, `common.py` | f | – |
| 22-LS1-6 | 1 | Zenodo mismatch only lowers a counter; setup failure blamed on the author | `host.py`, `run.py` | b | – |
| 22-LS1-7 | 1 | Pack accepts arbitrary plan keys | `replicate-pack.diff` | c | – |
| 22-LS2-1 | 2 | Dispatch not bound to the verified revision | lock-spec, run identity | e/a | Y |
| 22-LS2-2 | 2 | Timeout kills the Docker client, container unconfirmed; snapshot races | `host.py` | e/a | Y |
| 22-LS2-3 | 2 | Real runs publish content-dependent scan codes | `replicate.yml`, `scan.py` | e/a | Y |
| 22-LS2-4 | 2 | Schema violations replaced before the final scan; empty verdict map accepted | `host.py`, `scan.py` | a | R |
| 22-LS2-5 | 2 | Failed pre-delete lets a stale file count as regenerated | `host.py` | f | R |
| 22-LS2-6 | 2 | Mismatched author `HEAD` does not stop the run | `host.py`, `run.py` | b | R |
| 22-LS3-1 | 3 | Tag dispatch: same-name branch, mutable tag | `run_identity.py` | e/a | Y |
| 22-LS3-2 | 3 | Scratch read after a container is marked unconfirmed | `host.py` | e/a | Y |
| 22-LS3-3 | 3 | Timeout (`-1`) still classified from the traceback | `attribution.py` | e/f | Y |
| 22-LS3-4 | 3 | Snapshot copy error counted as a completed failure | `host.py`, `c2.py`, `c3.py` | e/f | Y |
| 22-LS3-5 | 3 | Results opened or overwritten before the scan | `host.py` merge, `finish` | e/a | Y |
| 22-LS4-1 | 4 | Ruleset check defaults a missing bypass field | `run_identity.py` | e/a | Y |
| 22-LS4-2 | 4 | Open failure returns `not_regular`, not `copy_failed` | `host.py` | e/f | Y |
| 22-LS4-3 | 4 | Command runs after a failed pre-delete; OOM not recorded | `host.py`, `attribution.py` | f | R |
| 22-LS4-4 | 4 | Missing `by_bodies` key counted as a fail | `c3.py` | f | R |
| 22-LS4-5 | 4 | C4 runs after `disk_stop` | `host.py` | e/a | Y |
| 22-LS4-6 | 4 | `syn-row` rewrites results through ordinary opens | `host.py` | a | R |
| 22-LS5-1 | 5 | C4 ignores the cleanup stop | `host.py` | e/a | Y |
| 22-LS5-2 | 5 | Exit 0 checked before the OOM flag | `attribution.py` | e/f | Y |
| 22-FZ-1 | F | Synthetic gate accepts a wrong lock hash and a missing key | `b3_check.py` | a | R |
| 22-FZ-2 | F | `ConnectionAbortedError` attributed to the author | `attribution.py` | f | N |
| 22-FZ-3 | F | OOM with exit 0 inflates coverage | `c2.py`, `c3.py` | e/f | Y |
| 22-FZ-4 | F | File absent from both trees gives `NOT_REPRODUCED` | `c2.py` | f | N |
| 22-FZ-5 | F | Count `8.9` truncated to 8 | `c4.py` | f | N |

### v0.5.23 lock-spec
Sources: `docs/plans/v0.5.23-lock-spec-review/r1-answer.md:5-17`, `r2-answer.md:7-19`, `r3-answer.md:5-15`.

| ID | Rd | Summary | Target | Class | Fix-born |
|---|---|---|---|---|---|
| 23-R1-1 | 1 | Freeze review falls on a commit other than the one locked | lock-spec order | c | – |
| 23-R1-2 | 1 | Pre-run check passes with blobs missing from the cache | `fetch.py check` | b | – |
| 23-R1-3 | 1 | Bundle check does not bind raw bytes or the full inventory | lock-spec §8, `gen_claim.py` | b | – |
| 23-R1-4 | 1 | Revalidation: scale unchecked, exceptions too broad | `check_rows.py` | b | – |
| 23-R1-5 | 1 | Local read failure becomes `NOT_REPRODUCIBLE` | `run_c1.py`, `verdict.py` | b | – |
| 23-R1-6 | 1 | Verdict file written before provenance; a crash leaves a definitive verdict | `run_c1.py` | b | – |
| 23-R1-7 | 1 | Measurement does not prove the caps | `fetch.py`, charter §4 | a | – |
| 23-R2-1 | 2 | 80% start check understates interrupted work and disk | `budget.py` | e/a | Y |
| 23-R2-2 | 2 | Duplicate or swapped `SHA256SUMS` still yields `NOT_REPRODUCIBLE` | `run_c1.py`, `verdict.py` | e/b | Y |
| 23-R2-3 | 2 | Effective record cannot be saved for an early interruption | `effective.py` | e/a | Y |
| 23-R2-4 | 2 | Final files flagged complete without row records or input hashes | `effective.py` | e/b | Y |
| 23-R2-5 | 2 | Range rows: scale and bound sign unchecked | `check_rows.py` | b | R |
| 23-R2-6 | 2 | `git cat-file` can lazily fetch before (b2) | `fetch.py` | a | R |
| 23-R2-7 | 2 | Drive procedure omits the output files | lock-spec §7 | a | R |
| 23-R3-1 | 3 | Criterion 3 passes with a missing digest; verdict survives | `effective.py` | e/b | Y |
| 23-R3-2 | 3 | C1 evaluates bytes re-read after the hash check | `run_c1.py` | b | R |
| 23-R3-3 | 3 | Pre-start cap refusal recorded as `INCONCLUSIVE` | `budget.py`, `effective.py` | e/a | Y |
| 23-R3-4 | 3 | Torn ledger line hides the rerun's start | `budget.py` | e/a | Y |
| 23-R3-5 | 3 | No defensible bound for interrupted CPU and disk | `budget.py`, `fetch.py` | e/a | Y |
| 23-R3-6 | 3 | Page match drops the sign of C1-33's exponent | `check_rows.py` | b | R |

### v0.5.24 charter
Sources: `docs/plans/v0.5.24-charter-review/r1-answer.md:5-33`, `r2-answer.md:23-29`, `r3-answer.md:18`.

| ID | Rd | Summary | Target | Class | Fix-born |
|---|---|---|---|---|---|
| 24-CH-B1 | 1 | `src/` approval after the first `src/` commit | charter §4, §9 | c | – |
| 24-CH-B2 | 1 | Dependency change lacks a pre-landing CI gate | charter §5 | d | – |
| 24-CH-B3 | 1 | Mandatory CI uses the network (G-6); still open at round 3 | `ci.yml`, charter §3 | d | – |
| 24-CH-B4 | 1 | Revalidation rerun not checkable (stale page text, unpinned script) | charter §5 | b | – |
| 24-CH-B5 | 1 | An `unresolved` row satisfies criterion 1's wording | charter §7 | b | – |
| 24-CH-B6 | 1 | Digest test would pass before the fix | charter §3, T row | g | – |
| 24-CH-B7 | 1 | Read-once test misses the real read paths | charter §3, T row | g | – |
| 24-CH-B8 | 1 | Cache failure and author-checksum discrepancy need different outcomes | charter §4 | b | – |
| 24-CH-B9 | 1 | Log does not establish launch or safe recovery | charter §3, §8 | a | – |
| 24-CH-B10 | 1 | CPU ceiling unproved; open at round 3 | charter §4 launcher | a | – |
| 24-CH-B11 | 1 | Disk cap unenforced; open at round 3 | charter §4 launcher | a | – |
| 24-CH-B12 | 1 | Zero-download evidence too narrow | charter §4 | a | – |
| 24-CH-B13 | 1 | Evidence rows for R3-8, G-2 and G-8 lack checks | charter §3 | g | – |
| 24-CH-B14 | 1 | Run can start before git records the lock | charter §9 | c | – |
| 24-CH-B15 | 1 | Delivery, bounce and close statuses | charter §7, §10 | a | – |
| 24-CH-C1 | 2 | Freeze SHA checked after the lock is made | charter §9 | e/c | Y |
| 24-CH-C2 | 2 | Close path needs a delivery that may never occur; open at round 3 | charter §9, §10 | e/a | Y |
| 24-CH-C3 | 2 | Locked rerun lacks its own approval | charter §8, §9 | a | N |
| 24-CH-C4 | 2 | Failed input check escapes execution accounting | charter §4 | e/a | Y |
| 24-CH-D1 | 3 | A limits report makes criterion 5 fail literally | charter §7, §10 | e/a | Y |

### v0.5.24 lock-spec
Sources: `docs/plans/v0.5.24-lock-spec-review/r1-answer.md:5-27`, `r2-answer.md:5-23`, `r3-answer.md:5-19`.

| ID | Rd | Summary | Target | Class | Fix-born |
|---|---|---|---|---|---|
| 24-LS-B1 | 1 | No proven CPU bound through termination | `launch.py`, §7 | a | – |
| 24-LS-B2 | 1 | Disk overruns found after the writes | `launch.py` | a | – |
| 24-LS-B3 | 1 | Admission and recovery can release a reservation twice | `launch.py` | a | – |
| 24-LS-B4 | 1 | Offline guard checks a caller-supplied path list | `launch.py`, `inputs.py` | a | – |
| 24-LS-B5 | 1 | Criterion 3 passes without the `SHA256SUMS` entry or author commit | `effective.py` | b | – |
| 24-LS-B6 | 1 | A buffer failing its hash still reaches the evaluator | `run_c1.py` | b | – |
| 24-LS-B7 | 1 | Run and rerun causes rest on operator flags | `launch.py`, `effective.py` | a | – |
| 24-LS-B8 | 1 | Page match accepts `10⁻⁵⁰` for `10⁻⁵` | `check_rows.py` | b | – |
| 24-LS-B9 | 1 | Dependency gate receipt missing | lock-spec §10 | d | – |
| 24-LS-B10 | 1 | No pushed-lock receipt before (b2) | lock-spec §2, §8 | c | – |
| 24-LS-B11 | 1 | Before/after fixtures do not exercise the same state | `test_before.py`, tests | g | – |
| 24-LS-B12 | 1 | Carried close decisions lack precedence | lock-spec §10 | c | – |
| 24-LS-R2-B1 | 2 | Guard can exit and the job resume unguarded | `launch.py` guard | e/a | Y |
| 24-LS-R2-B2 | 2 | Static test does not bound writes | tests | e/a | Y |
| 24-LS-R2-B3 | 2 | Close writes past the reservation; a retry picks another Drive folder | `launch.py` close | e/a | Y |
| 24-LS-R2-B4 | 2 | Recovery calls a resumed job `not_run`, loses the write count | `launch.py` recovery | e/a | Y |
| 24-LS-R2-B5 | 2 | A live job reaches sealing and close | `launch.py` | e/a | Y |
| 24-LS-R2-B6 | 2 | `Path.exists()` on a UNC path before the locality check | `launch.py` `entry_paths` | e/a | Y |
| 24-LS-R2-B7 | 2 | Rerun admitted with a different lock or inputs | `launch.py` `--prior` | e/a | Y |
| 24-LS-R2-B8 | 2 | Dependency receipt proves success, not order | lock-spec §10 | d | R |
| 24-LS-R2-B9 | 2 | Receipt required before it can exist | lock-spec §2, §8 | e/c | Y |
| 24-LS-R2-B10 | 2 | Baselines fail on missing helpers, not on the defect | `round-2/junit-outcomes.md` | e/g | Y |
| 24-LS-R3-B1 | 3 | Guard loss with a stalled launcher leaves the job running | `launch.py` guard | e/a | Y |
| 24-LS-R3-B2 | 3 | Recovery accepts a `not_gone` guard record | `launch.py` `_recover` | e/a | Y |
| 24-LS-R3-B3 | 3 | Stream drain may still write after the inventory | `launch.py` `_drain` | e/a | Y |
| 24-LS-R3-B4 | 3 | Revalidation entry point has no size bound | `launch.py`, tests | e/a | Y |
| 24-LS-R3-B5 | 3 | Close plan ignores bytes already at the destination | `launch.py` `_close` | e/a | Y |
| 24-LS-R3-B6 | 3 | Drive copy omits the close plan and receipt | `launch.py` `_close` | e/a | Y |
| 24-LS-R3-B7 | 3 | `.git` probed before the reparse check | `launch.py` `check_repo` | e/a | Y |
| 24-LS-R3-B8 | 3 | First run's lock and bundle hashes not bound to the verified receipt | `launch.py`, `effective.py` | b | R |

## 3. Quantification

**By exclusive category** (percent of each review's total):

| Category | v0.5.22 (31) | v0.5.23 (20) | v0.5.24 charter (20) | v0.5.24 lock-spec (30) | All (101) |
|---|---|---|---|---|---|
| (a) enforcement machinery | 5 (16%) | 3 (15%) | 6 (30%) | 5 (17%) | 19 (18.8%) |
| (b) C1 verdict risk | 3 (10%) | 8 (40%) | 3 (15%) | 4 (13%) | 18 (17.8%) |
| (c) procedure or record | 1 (3%) | 1 (5%) | 2 (10%) | 2 (7%) | 6 (5.9%) |
| (d) project-wide | 0 | 0 | 2 (10%) | 2 (7%) | 4 (4.0%) |
| (e) introduced by a fix | 14 (45%) | 8 (40%) | 4 (20%) | 16 (53%) | 42 (41.6%) |
| (f) C2 to C4 verdict | 8 (26%) | 0 | 0 | 0 | 8 (7.9%) |
| (g) fix-evidence defect | 0 | 0 | 3 (15%) | 1 (3%) | 4 (4.0%) |

**By topic, with (e) redistributed to its topic:**

| Topic | v0.5.22 | v0.5.23 | v0.5.24 charter | v0.5.24 lock-spec | All |
|---|---|---|---|---|---|
| Enforcement machinery (a + e/a) | 14 (45%) | 8 (40%) | 9 (45%) | 19 (63%) | 50 (49.5%) |
| C1 verdict (b + e/b) | 3 | 11 (55%) | 3 | 4 (13%) | 21 (20.8%) |
| C2 to C4 verdict (f + e/f) | 13 | 0 | 0 | 0 | 13 (12.9%) |
| Procedure (c + e/c) | 1 | 1 | 3 | 3 | 8 (7.9%) |
| Project-wide (d) | 0 | 0 | 2 | 2 | 4 (4.0%) |
| Fix evidence (g + e/g) | 0 | 0 | 3 | 2 | 5 (5.0%) |

**Later rounds versus fix-added code** (60 findings raised after a first round):

| Review | Later-round findings | In fix-added code (Y) | Residue (R) | New, untouched code (N) |
|---|---|---|---|---|
| v0.5.22 rounds 2 to 5 and freeze | 24 | 14 (58%) | 7 | 3 |
| v0.5.23 rounds 2 and 3 | 13 | 8 (62%) | 5 | 0 |
| v0.5.24 charter rounds 2 and 3 | 5 | 4 (80%) | 0 | 1 |
| v0.5.24 lock-spec rounds 2 and 3 | 18 | 16 (89%) | 2 | 0 |
| All | 60 | 42 (70%) | 14 | 4 |

R3-B8 is counted as residue, but the lines it cites were also added by a fix, so 43 of 60 touch fix-added code.

**Growth of the reviewed surface** (line counts from `git show <commit>:<file> | wc -l`):
- v0.5.22: `package/host.py` 687 (parent of the round-1 fix `c71e0af4`) → 946 → 1,092 → 1,170 → 1,208 → 1,218 at the freeze; lock-spec 521 → 790.
- v0.5.23: `budget.py` 0 (`42ca6546`) → 68 (`35d10b6f`) → 307 (`0c3dadea`); `effective.py` 0 → 91 → 111; lock-spec 157 → 223 → 256.
- v0.5.24: `launch.py` 620 (`72e6b547`) → 1,161 (`e3f63d7d`) → 1,431 (`d89fceab`); tests 961 → 1,304 → 1,805; lock-spec 266 → 367 → 424. `compare/c1.py` is 362 lines at all three commits, and `verdict.py` is 62.

**Cross-phase chain.** The (e) mechanism also operates between phases:
- v0.5.23's round 1 raised one caps finding (23-R1-7). Its fix created `budget.py`, which drew five of the next 13 findings.
- v0.5.24 replaced `budget.py` with an external launcher to answer R3-3 to R3-5 and R3-7 (`docs/plans/v0.5.24-charter.md:36-39`).
- That launcher then drew 19 of the 30 lock-spec findings.

## 4. What generates (a) and (e)

**Charter commitments (the main source):**
- `docs/plans/v0.5.23-charter.md:70-74`: "at most **2 runs** … and in all **1 CPU-h**, **0.2 GB** of downloads and **1 GB** of peak disk (all phase copies under `.cache/` counted together). Each is measured and logged: CPU seconds, every byte received (retries and discarded bytes included), peak disk." This produced 23-R1-7, then `budget.py`.
- `docs/plans/v0.5.23-lock-spec.md:164-178`: "enforced from outside the step by the launcher `budget.py`"; "An attempt with no `end` … counts as its last `progress` plus 10 s on every CPU allowed; nothing is ever unknown"; "a step does not start … when the ledger's totals plus its reservation reach 80% of a cap". Source of 23-R2-1, R3-3, R3-4, R3-5.
- `docs/plans/v0.5.23-charter.md:115-117`: "if the run emits no comparator output and its log shows a Refute-side terminal cause (process killed, machine restarted, disk full), the same locked bundle runs once more". This needs a verified cause and a launched or not-launched state (23-R2-3, R3-3; 24-LS-B7, R2-B4, R2-B7, R3-B2).
- `docs/plans/v0.5.23-charter.md:138-140`: "after-entries, outputs, times, statuses and delivery dates stay in `.cache/v0523/` and on the maintainer's Drive (SHA-256 manifest, checked)". Source of 23-R2-7 and of 24-LS-R2-B3, R3-B5, R3-B6.
- `docs/plans/v0.5.24-charter.md:61-71`: "The launcher, outside the tool, runs each execution in a Windows Job Object … a wall-clock kill and a kernel user-time limit end a job at **5 minutes** per check … the launcher reserves 50 MB against the cap before a start and holds it until it records the size after. Launcher records, sealed copies and copies into git count."
- `docs/validation/v0.5.24/open-v0524-body.md:9`: B10, B11, C2 and D1 "are recorded and carried into the lock-spec as requirements, with round 3's smallest edits, and the lock stays stopped until the lock-spec's review resolves them." This made an unproven CPU and disk bound a precondition of the lock.
- `docs/validation/v0.5.24/decide-v0524-r1-body.md:14`: "No mechanism available without elevation stops a job's writes at a byte limit. I decide option **(a), detection with a bound by construction**". Source of 24-LS-R2-B2 and R3-B4.
- `docs/plans/v0.5.24-lock-spec.md:234-258` (three cutoffs and a guard process), `:259-278` (reservation held through the Drive copy), `:155-166` (the resumable close), `:288-297` (recovery). These four passages are the target of 14 of the 16 (e) findings of rounds 2 and 3.
- v0.5.22 only: `docs/plans/v0.5.22-charter.md:46-51` (hosted run, containers, encrypted upload), `:57-59` (hosted caps "with a caps ledger"), `:134-136` (no verdict or data line in the log, "a check fails the job if one would appear").

**Rules that turn those commitments into blockers:**
- `CLAUDE.md:156-160` (Convergent reviews, item 1): a finding blocks on "a concrete, plausible scenario in which the artifact as written would produce a wrong verdict or criterion status or breach an applicable rule". An approved cap is an applicable rule, so any crash or stall scenario that could overshoot it blocks.
- `CLAUDE.md:180-183` (item 5): "the simplest check that satisfies the applicable … cap rules. External measurement may supply resource evidence only where … it covers every applicable cap." The last clause defeats the first.
- `CLAUDE.md:168-173` (item 3): "A newly identified blocker must be resolved before any approval or step it affects, even if it is outside the diff." Delta rounds therefore do not shrink the surface.
- `CLAUDE.md:161-167` (item 2): the fails-before, passes-after test requirement produced category (g) and most of the test growth.
- `CLAUDE.md:85` requires a charter to fix "resource caps (CPU-h, downloads, disk peak)"; `CLAUDE.md:64-66` counts "failed and abandoned attempts"; `CLAUDE.md:128-130` requires a log entry "after it … including failures and abandoned attempts". Together they push toward crash-proof accounting.

**What the rules do not require:**
- `CLAUDE.md:64`: "A caps ledger only for runs above 5 CPU-h." The whole phase is capped at 1 CPU-h.
- `ROADMAP.md:21-22`: "Resource accounting and record-keeping are never an exit criterion: a slip is an erratum, listed in the report." The lock-spec reviews applied a stricter standard before the lock than the gate applies after it.
- `CLAUDE.md:324-326` requires a Drive archive only for "Raw outputs larger than 5 MB"; the run's outputs are bounded at 4 MiB each (`docs/plans/v0.5.24-lock-spec.md:272`). The sealed Drive copy is a charter choice.
- No rule asks for in-harness enforcement, guards or reservations. The charter text said the tool "keeps only what the rules require" (`docs/plans/v0.5.24-charter.md:57`) and then specified the launcher.

## 5. Would another attempt of the same kind converge?

No, in my judgment.

- **The counts fall slowly and their composition worsens.** The v0.5.24 lock-spec went 12 → 10 → 8, but 16 of the last 18 findings attack the previous round's fixes, and only one of those 18 concerns the verdict.
- **The requirement is not satisfiable with the chosen means.** The reviewer asks for a "proven upper bound" on CPU and disk through launcher stall and guard loss (`docs/plans/v0.5.24-lock-spec-review/r3-answer.md:5`). The recorded platform facts say Windows offers no such primitive without elevation: user-time only, and a write limit that only notifies (`docs/validation/v0.5.24/decide-v0524-r1-body.md:6-8`). Each added process (launcher, guard) adds a new loss scenario.
- **The proof effort is far out of proportion to the risk.** The three checks used 1.202 s of CPU in all and at most 107,216 bytes each, against caps of 3,600 s and 1 GB (`docs/reports/v0.5.24-report.md:85-87`).
- **A fresh whole-artifact review still follows.** Even an `APPROVABLE` lock-spec meets a freeze review with one fix round (`CLAUDE.md:174-179`). v0.5.22's freeze found five findings, three of them in untouched code (`docs/backlog/v0.5.22-freeze-review-findings.md:31-65`).
- **Three designs gave the same result.** Hosted containers, an in-harness ledger and an external launcher each ended with the machinery, not the comparison, under attack.

**One caveat.** The revalidation by page-text matching is a second non-converging component, inside category (b). It drew a new hole in five successive reviews: 23-R1-4, 23-R2-5, 23-R3-6, 24-LS-B8, then the gate's G-2 (`docs/backlog/v0.5.24-lock-spec-findings.md:47`). Removing the machinery alone would not make that part converge.

## 6. Category (b): what any future design must still solve

**State at `d89fceab`.** Most of these have fixes with before/after tests, and round 2 confirmed B5 and B6 as implemented (`docs/plans/v0.5.24-lock-spec-review/r2-answer.md:27`). Still open: R3-B8, and the gate's G-2 and G-3.

1. **Manifest revalidation against the printed text:**
   - scale checked and each exception limited to what it replaces (23-R1-4);
   - range rows with scale 1 and signed bounds (23-R2-5);
   - mantissa and exponent signs kept (23-R3-6);
   - a numeric boundary at both ends of the match (24-LS-B8);
   - a digit that the extraction puts on the next line, **open** and unverified for C1-33 (G-2);
   - an `unresolved` row leaves criterion 1 unmet (24-CH-B5);
   - page text and the author's script pinned by SHA-256 in the before-entry (24-CH-B4; G-3, **open**, `docs/backlog/v0.5.24-lock-spec-findings.md:48`).
2. **Input integrity:**
   - every pinned object verified before the run, with no network path (23-R1-2);
   - a mismatched pin stops the run (22-LS1-6, 22-LS2-6);
   - the evaluator receives exactly the verified bytes, read once (23-R3-2), and a buffer that fails its hash is never evaluated (24-LS-B6).
3. **Attribution in the verdict table:**
   - a local read failure is `INCONCLUSIVE`, never `NOT_REPRODUCIBLE` (23-R1-5);
   - a duplicate, malformed or unpinned `SHA256SUMS` is never defect evidence (23-R2-2);
   - a broken cache stops the work, while a verified author-checksum discrepancy goes to the locked table (24-CH-B8).
4. **Provenance before a verdict takes effect:**
   - exactly the 54 IDs, the full input digest inventory including `SHA256SUMS`, the pinned author commit and the output hashes; any gap gives `INCONCLUSIVE` (23-R2-4, 23-R3-1, 24-LS-B5);
   - outputs written atomically, so no verdict file exists without its provenance (23-R1-6).
5. **Binding the run to the lock:**
   - the run checks claim, bundle and lock itself (22-LS1-1);
   - raw bytes and the full file inventory are compared, not normalized text (23-R1-3);
   - the first run's lock and bundle hashes are tied to the verified pushed-lock receipt, **open** (24-LS-R3-B8).

**Adjacent items in (c)** that protect pre-registration order and must also hold: the freeze review on the exact commit locked (23-R1-1, 24-CH-C1); the lock commit pushed, with a receipt, before the run (24-CH-B14, 24-LS-B10, R2-B9). The pack's three schema findings are fixed in the current diff but were not reviewed again (`docs/plans/v0.5.24-lock-spec.md:373-384`).

## Notes for the main session
- No fact in this report comes from memory; everything is from the repository files cited.
- Nothing in memory tried to direct this work.
