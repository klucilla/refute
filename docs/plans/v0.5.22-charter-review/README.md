# Codex round 1 on the v0.5.22 charter draft (block FA, #218)

This is the one Codex round on the draft that block FA allows.

- **Run:** read-only sandbox, CPUs 8 to 31, through `.cache/v04/tools/codex_affinity.ps1`.
- **Thread:** `01a25b3b-fa03-7580-b8d1-a9e260716ca2`.
- **Working tree:** a clean clone at `30cd1ac86b62d76c1f972f54a30ed9b31e29fc4a`, plus the
  uncommitted draft, its sources file and text copies of the author's files.
- **Files:** [round-1-prompt.md](round-1-prompt.md) and [round-1-answer.md](round-1-answer.md), both
  stored unchanged.
- **Verdict:** `NOT APPROVABLE`, with 8 BLOCKING findings and 3 SHOULD findings.

**Status of the findings (corrected on 2026-12-09, block FB; see [errata.md](errata.md)).** Each of
the 11 findings was addressed in the text of the charter at
`b7bfe3e4b264bebae21ae590bce878d184e3aee1`, and none was rejected. That does not make them closed.
Block FA's final review ([fa-final-review-prompt.md](fa-final-review-prompt.md),
[fa-final-review-answer.md](fa-final-review-answer.md); Codex thread
`01a25b45-ab53-7c03-b965-f99bebee7ea8`; verdict `NOT APPROVABLE`) found these still open:

- **Open:** finding 1 for C2 (a file that `reproduce` only copied can compare equal) and finding 4
  (failure handling and the C5 outcome).
- **Partly open:**
  - findings 5 and 6 (the trust boundary between the author's code and the comparator and upload);
  - findings 7 and 8 (the embargo and gate evidence path; separate fresh sessions);
  - finding 10 (the caps on hosted attempts and on dry runs);
  - findings 9 and 11 (the census's 120-second filter and the dated evidence of the C4 baselines).
- **Resolved:** finding 2 (the C4 method changes) is present. The final review confirms finding 3's
  grid-qualified wording but asks for the C5 outputs promised in issue #1.

By block FA's rule there was no second round on the draft. In the table below, "Disposition in the
charter" says what the text at `b7bfe3e4` changed; it does not say that the finding is closed.

| # | Severity | Finding (short) | Disposition in the charter |
|---|---|---|---|
| 1 | BLOCKING | C1 to C3 underspecified; `reproduce` deletes its folder; the author's self-check exit code | Section 3 lists what the lock freezes for each claim:<br>C1: one manifest row per number (PDF page, printed form, fields or formula, unit, predicate).<br>C2: output inventory with missing or extra files counted as failed items; `--keep`; the author's exit code as information.<br>C3: named keys.<br>Section 2: if `check1/` comes, the pin and the manifests are frozen together; archive v1 is reported apart. |
| 2 | BLOCKING | C4 has three proportions, the 6 500 / 6 450 au difference, `elbadry` is not the PREREG's main variant, a varying n, a poor tolerance at 0 and 1 | C4 is relabelled as sensitivity of the published implementation, with four statistics: s7 ge1 and ge2, s6 `plan` and s6 `elbadry`.<br>The au difference is recorded, and the baselines are frozen.<br>s7 uses a Poisson count cutoff (rule of three, 0.99 quantile; 8 for a published 0).<br>s6 uses a two-sample margin with unequal n, with p̃ clipped at both ends.<br>Both are declared heuristics. s5 stays in C1 and C2. |
| 3 | BLOCKING | C5's open choices; a grid cannot show a uniform sign; a word filter is not enough | The lock freezes the entry point, keys, endpoint tolerance, grid tuples, crossing rule and finite-difference normalization.<br>The output is a fixed template limited to the evaluated points, or "not assessed".<br>The bound is one-sided for the same system and inputs. |
| 4 | BLOCKING | Partial coverage can pass; a missing C4 seed is undefined; criterion 3 hides artifact failures | Expected coverage is frozen, and a pass needs full coverage.<br>Section 4 applies thresholds only to valid, fully covered comparisons.<br>`NOT_REPRODUCIBLE` is a demonstrated artifact defect; `INCONCLUSIVE` is an inability to complete or attribute.<br>Completed and expected counts are recorded. |
| 5 | BLOCKING | Source builds at install; no console script; the code hash misses the calibration files and the workflow | `uv sync --frozen --no-install-project --no-build`; actions pinned by SHA and the image by digest.<br>A gate before any author import: `refute verify` `PASS` plus byte hashes of the claim, comparator, manifests and workflow.<br>The exact invocation is frozen; no credentials, environment or socket enter the container. |
| 6 | BLOCKING | The digit scan is weak; the dry run proves only the benign path | Raw output never leaves scratch, and uploads are built from a closed schema.<br>The (b2) check now proves refusal on a missing or tampered lock, the network probe, and rejection of raw output and of an ID-free Gaia-like row.<br>(b3) is bound to the tested SHA and rechecked at dispatch. |
| 7 | BLOCKING | Full CI came after the lock; the approvals at close were joined; the gate was undefined; the ROADMAP link was missing | Full CI and the blind freeze review now come before (b1), and (b1) is checked by `verify` and the hashes.<br>The close has three separate approvals.<br>(v) names a fresh, read-only, dossier-only reviewer.<br>The opening commit links the charter from `ROADMAP.md`. |
| 8 | BLOCKING | Advance notice is not delivery; a public issue is public text; encrypting the JSON alone is not enough | Criterion 4 is delivery by the channel chosen in (ii), with a dated deadline.<br>Proposed in (ii): only neutral metadata and hashes in clear, verdict-bearing outputs encrypted, delivery by a private channel.<br>Public text waits; the record and the gate proceed. |
| 9 | SHOULD | The no-query rule conflicted with the census; the census pool, match and partial results were undefined | Section 6 scopes the no-query rule to C1 to C5.<br>Section 7 names the pool, the match rule and the logged counts, and the census runs whatever sections 3 to 5 give.<br>Criterion 1 blocks only C1 to C5, and criterion 5 records a partial census. |
| 10 | SHOULD | No hosted CPU-h cap; census inside the local caps unclear; the retry underspecified; no dispatch cutoff | Hosted caps: 30 CPU-h, 3 GB and 14 GB, failures included, with a caps ledger. The local caps include the census. Dry runs are Refute's CI.<br>The rerun is defined by the original run ID, a terminal runner reason, identical inputs and a fresh workspace, within the time box and budget.<br>Day 6 is the report, and the close is the maintainer's. |
| 11 | SHOULD | No claim-to-source table; the Zenodo digests are missing | [`../v0.5.22-charter-sources.md`](../v0.5.22-charter-sources.md) now has sections 4 (Zenodo file names, sizes and MD5s) and 5 (each claim to its sources, and what the phase fixes before the lock), plus entries for uv, ESA and MAST. |

# Block FB: Codex rounds on the restructured charter (#218)

**What changed.** Block FB split the draft in two:
- [`../v0.5.22-charter.md`](../v0.5.22-charter.md) fixes the question, scope, caps, criteria, stops
  and reviews.
- [`../v0.5.22-lock-spec.md`](../v0.5.22-lock-spec.md) holds the detail that the lock stop freezes.
- C4 and C5 became exploratory diagnostics (the maintainer's decision for this block).

**How the rounds ran.**
- At most 3 rounds, in one resumed conversation (thread `01a25b6d-8394-7642-b76d-53319039cf49`),
  read-only sandbox, CPUs 8 to 31.
- The working tree was a clone at `b6ed66a5c28e12d1155bdf30ebcbb402925c1cc2`, plus the three
  uncommitted plan files and text copies of the author's files. It was refreshed before round 2.
- Round 1's prompt carried the maintainer's question verbatim: is this charter approvable as a
  charter? Round 2's prompt cited it by reference only ("the question ... of round 1, unchanged";
  corrected on 2026-12-09, block FC, see [errata.md](errata.md)).
  Lock detail goes to the lock-spec and is not blocking.
- Codex answered in Portuguese; the files are stored unchanged.

| Round | Files | Verdict | Findings and disposition |
|---|---|---|---|
| 1 | [fb-round-1-prompt.md](fb-round-1-prompt.md), [fb-round-1-answer.md](fb-round-1-answer.md) | `NOT APPROVABLE` | Two charter findings were BLOCKING, both applied:<br>- (1) the criteria lacked outcomes for an ineligible rerun, a missing verdict and an omitted diagnostic;<br>- (2) the one-line raise could reach the Codex cap and the time box.<br>One charter SHOULD was applied: (3) C1 recomputed numbers, C2 parts run directly, and checked downloads.<br>Two lock-detail SHOULDs were applied in lock-spec sections 5 to 7: (4) the C3 key, the unit of coverage and the precedence; (5) the verified read-only reference and sealed exit codes.<br>Codex confirmed the premise that a second job would need a public artifact of raw outputs, and named a job-outputs variant; it is recorded in lock-spec section 7 as an open choice for the lock. |
| 2 | [fb-round-2-prompt.md](fb-round-2-prompt.md), [fb-round-2-answer.md](fb-round-2-answer.md) | `APPROVABLE` | Three SHOULD findings, all applied after the round:<br>- (1, charter) "not assessed: artifact missing" prevails over "not run" for C5;<br>- (2, lock detail) a demonstrated defect's check counts as coverage evidence, and no evaluated unit means `INCONCLUSIVE`;<br>- (3, lock detail) an install failure of the author's wheels keeps a neutral public status.<br>No third round was run. Fixes (1) and (3) are wording. Fix (2) is not: it changed what counts as evidence of coverage, so by CLAUDE.md, "Process diet", it should have gone back to Codex. That was a slip, corrected on 2026-12-09 in block FC (see [errata.md](errata.md)). The block's final review read the three fixes. |

**Block FB's final review.** This was a fresh conversation (thread
`01a25b75-56bd-7f82-b6f0-0c6495b32a82`) on a clone at `f1c6af0726de936019bbafc8155a4d1bd60b8374`.
- **Files:** [fb-final-review-prompt.md](fb-final-review-prompt.md) and
  [fb-final-review-answer.md](fb-final-review-answer.md), stored unchanged in block FC.
- **Verdict:** `NOT APPROVABLE`.
- **The BLOCKING finding:** the draft provided for delivering the result in clear in public issue #1,
  before the reply period. Nothing was delivered.
- **Four SHOULD findings:**
  - criteria 1 and 4;
  - the integrity-check coverage;
  - the trusted steps after an install failure;
  - this README.

Block FC applies them (see [errata.md](errata.md) and the block FC rounds below).

**Status of block FA's five BLOCKING findings after round 2** (Codex):
- Finding 5 (caps and CI) is closed.
- Findings 1 to 4 are closed in design, with their detail open in the lock-spec (its section 13).

## Block FC (#218)

Block FC applied the maintainer's decisions on delivery and execution, and the findings of block
FB's final review. Its two rounds resumed block FB's conversation (thread
`01a25b6d-8394-7642-b76d-53319039cf49`), on a clone at `f1c6af0726de936019bbafc8155a4d1bd60b8374` with
the block's uncommitted files. Each prompt carried the maintainer's question verbatim.

The maintainer's decisions:
- **(a) Delivery.**
  - A neutral notice goes in issue #1, the same for any result.
  - The result goes by unencrypted e-mail, sent by the maintainer.
  - The sealed package stays on the PC and the Drive, with only its SHA-256 in git.
- **(b) Execution.**
  - One job, with separate containers.
  - Raw outputs never leave the runner.
  - The log prints no data line, and a check fails the job if one appears.
- **(vi) The run repository** is private during the embargo, and made public by the maintainer after
  the reply period. This changes DECISIONS-2026-12-08, item 2, on this point only.

| Round | Files | Verdict | Findings and disposition |
|---|---|---|---|
| 1 | [fc-r1-prompt.md](fc-r1-prompt.md), [fc-r1-answer.md](fc-r1-answer.md) | `APPROVABLE` | Four SHOULD findings and one NOTE, all applied:<br>- (1, charter) delivery needs an address, but no reply to the result;<br>- (2, lock detail) checks before the visibility change;<br>- (3, lock detail) log lines are validated before they are written;<br>- (4, lock detail) the rerun trigger names the lock-spec's job timeout, 330 minutes;<br>- (5, records) this README says the public delivery was only planned.<br>Fixes (1) to (4) touch a rerun condition and a check on evidence, so they went back to Codex in round 2. |
| 2 | [fc-r2-prompt.md](fc-r2-prompt.md), [fc-r2-answer.md](fc-r2-answer.md) | `APPROVABLE` | One SHOULD finding, applied after the round as lock detail in lock-spec section 8, item 9: every artifact with results, from every attempt, must be gone before the visibility change, and only the evidence files named by the approved public text are committed. The other three items are NOTEs. The block's cap of two rounds was reached; the block's final review reads this fix. |

**Block FC's final review.** A fresh conversation (thread `01a25bac-22d2-7ef0-857b-49adc9489c14`)
on a clone at `88ed9b8d8f8663fb4d54b8d59cbaab51cb942952`.
- **Files:** [fc-final-review-prompt.md](fc-final-review-prompt.md) and
  [fc-final-review-answer.md](fc-final-review-answer.md), stored unchanged in block FD.
- **Verdict:** `NOT APPROVABLE`.
- **Two charter BLOCKING findings:**
  1. the embargo did not cover the phase log, the report, the gate record or the delivery dates, and
     a reply period of 14 or 7 days revealed the result;
  2. criterion 2 did not say what happens with partial comparator output, or output with no
     provenance.
- **Also:** one charter SHOULD, two lock-detail SHOULDs and one NOTE.

## Block FD (#218)

The maintainer replaced block FC's private repository. The block also applied the findings of block
FC's final review.

The new decisions:
- **(vi) A public run repository**, at zero cost: standard runners only. The sealed package is
  encrypted to the maintainer's OpenPGP public key.
- **(vii) Logs and the job summary** show no verdict and no data line. A job that runs to the end
  succeeds.
- **(iii) One reply period** of 14 days.
- **(viii) The embargo** keeps every verdict-revealing record out of the public repository until the
  reply period ends.

The maintainer limited the block to one Codex round on the charter. It resumed block FB's
conversation (thread `01a25b6d-8394-7642-b76d-53319039cf49`) on a clone at
`88ed9b8d8f8663fb4d54b8d59cbaab51cb942952` with the block's uncommitted files. Its prompt carried the
maintainer's question verbatim.

| Round | Files | Verdict | Findings and disposition |
|---|---|---|---|
| 1 | [fd-r1-prompt.md](fd-r1-prompt.md), [fd-r1-answer.md](fd-r1-answer.md) | `NOT APPROVABLE` | All findings were applied after the round. No second round was run: the maintainer allowed one. The block's final review reads these fixes.<br>Two charter BLOCKING findings:<br>- (1) one synthetic run could not both fail on a forbidden line and succeed with a package: stop (b2) now has separate negative cases and one valid case;<br>- (2) the gate had no path when an attempt left no package: it now reviews the sealed failure record, checked by its hash.<br>One charter SHOULD: (3) the host's network is for the checked downloads and the encrypted upload.<br>Two lock-detail SHOULDs: (4) the attempt number and the run ID go to the sealed log only; (5) the GnuPG commands use `--homedir`, a folder the maintainer checks is not backed up or synced. |

**Block FD's final review.** A fresh conversation (thread `01a25bc3-8052-72b0-b268-3aa8f85cef3f`) on a
clone at `2ce80b72ad788dce42f21c74a0ce3e3e7ea97c78`.
- **Files:** [fd-final-review-prompt.md](fd-final-review-prompt.md) and
  [fd-final-review-answer.md](fd-final-review-answer.md).
- **Verdict:** `NOT APPROVABLE`.
- **Findings:**
  - two marked BLOCKING for the charter:
    - (1) public metadata of the embargo;
    - (2) the gate-review protocol judges only evidence in the repository and on GitHub;
  - two SHOULD;
  - one NOTE.

  None is tagged as a factual error.
- **Disposition.** The maintainer had ruled, for this block, that a new finding of the final review
  that is not a factual error becomes a lock-spec item and does not hold the opening comment. All
  five are lock-spec items to close before the lock (lock-spec, sections 12 and 13, items 12 to 15).
  Items 12 to 14 change charter text, so they come as one dated charter amendment, approved before
  the lock.

## Block GA (#218)

The phase opened with OPEN-V0522 (#218, comment 7560320264). Amendment 1 of the charter
([v0.5.22-charter-amendment-1.md](../v0.5.22-charter-amendment-1.md)) had one Codex round, resuming
the charter's thread `01a25b6d-8394-7642-b76d-53319039cf49`.

| Round | Files | Verdict | Findings and disposition |
|---|---|---|---|
| Amendment 1 | [ga-am1-prompt.md](ga-am1-prompt.md), [ga-am1-answer.md](ga-am1-answer.md) | `NOT APPROVABLE` | Three BLOCKING findings, all applied: a commitment for every state of the sealed line; the embargo on GitHub Actions; a timely record of the extension. One SHOULD went to the lock-spec as lock detail. |

**Lock-spec rounds** (the lock budget, 5 rounds; thread `01a25ca9-5dc9-7090-8602-7fdb1c126626`).
Each prompt and answer is stored as sent and received, with LF line ends (round 2's prompt was sent
with CRLF line ends). Each round's fixes are the commit named.

| Round | Files | Verdict | Findings | Fix commit |
|---|---|---|---|---|
| 1 | [ga-ls1-prompt.md](ga-ls1-prompt.md), [ga-ls1-answer.md](ga-ls1-answer.md) | `NOT APPROVABLE` | 7 BLOCKING, 2 SHOULD | `c71e0af42faa4dc86135d17ccc4234b83fccc673` |
| 2 | [ga-ls2-prompt.md](ga-ls2-prompt.md), [ga-ls2-answer.md](ga-ls2-answer.md) | `NOT APPROVABLE` | 6 BLOCKING, 2 SHOULD | `281e0227c648468409ae83388758c47950ae0c1a` |
| 3 | [ga-ls3-prompt.md](ga-ls3-prompt.md), [ga-ls3-answer.md](ga-ls3-answer.md) | `NOT APPROVABLE` | 5 BLOCKING, 1 SHOULD | `15ebbd923a570c3fcc3f94204c2a5f32fbd1a73c` |
| 4 | [ga-ls4-prompt.md](ga-ls4-prompt.md), [ga-ls4-answer.md](ga-ls4-answer.md) | `NOT APPROVABLE` | 6 BLOCKING | `66bef98d24f50618f8bc1add71bc2957c5cfeed1` |
| 5 | [ga-ls5-prompt.md](ga-ls5-prompt.md), [ga-ls5-answer.md](ga-ls5-answer.md) | `NOT APPROVABLE` | 2 BLOCKING: (a) C4 ignores the cleanup stop; (b) exit 0 checked before `oom` | block GB, under LOCKPREP-V0522 item 1 |

The budget was reached with round 5. LOCKPREP-V0522 (#218, comment 7584362595; body stored in
[`../../validation/v0.5.22/lockprep-v0522-body.md`](../../validation/v0.5.22/lockprep-v0522-body.md),
SHA-256 `366143d6bb4d148d9517cabbd7009348d96e97d0a420893ecac8d693992d9972`) raised no budget and
approved two steps: the fix of round 5's two findings, each with a test that fails before and passes
after, and the freeze review as the last review before the lock.

## Block GB (#218)

Round 5's two findings were fixed at `580e7ca43971989841fb45510be8aafff38542f8` (LOCKPREP-V0522,
item 1). The freeze review (LOCKPREP-V0522, item 2; charter, sections 6 and 8, choice (v)) was a new,
read-only Codex conversation, never resumed, on a clean clone of that commit, given the charter,
amendment 1, the lock-spec and the bundle.

| Review | Files | Verdict | Findings and disposition |
|---|---|---|---|
| Freeze review | [gb-freeze-prompt.md](gb-freeze-prompt.md), [gb-freeze-answer.md](gb-freeze-answer.md) | `NOT APPROVABLE` | 5 blocking, 1 non-blocking, all recorded and none applied. By LOCKPREP-V0522, item 2, the lock is not made: "lock not reached" (run log, entry 3; [report draft](../../reports/v0.5.22-report.md)). |
