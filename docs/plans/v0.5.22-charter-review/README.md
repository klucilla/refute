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
- Every prompt carried the maintainer's question verbatim: is this charter approvable as a charter?
  Lock detail goes to the lock-spec and is not blocking.
- Codex answered in Portuguese; the files are stored unchanged.

| Round | Files | Verdict | Findings and disposition |
|---|---|---|---|
| 1 | [fb-round-1-prompt.md](fb-round-1-prompt.md), [fb-round-1-answer.md](fb-round-1-answer.md) | `NOT APPROVABLE` | Two charter findings were BLOCKING, both applied:<br>- (1) the criteria lacked outcomes for an ineligible rerun, a missing verdict and an omitted diagnostic;<br>- (2) the one-line raise could reach the Codex cap and the time box.<br>One charter SHOULD was applied: (3) C1 recomputed numbers, C2 parts run directly, and checked downloads.<br>Two lock-detail SHOULDs were applied in lock-spec sections 5 to 7: (4) the C3 key, the unit of coverage and the precedence; (5) the verified read-only reference and sealed exit codes.<br>Codex confirmed the premise that a second job would need a public artifact of raw outputs, and named a job-outputs variant; it is recorded in lock-spec section 7 as an open choice for the lock. |
| 2 | [fb-round-2-prompt.md](fb-round-2-prompt.md), [fb-round-2-answer.md](fb-round-2-answer.md) | `APPROVABLE` | Three SHOULD findings, all applied after the round:<br>- (1, charter) "not assessed: artifact missing" prevails over "not run" for C5;<br>- (2, lock detail) a demonstrated defect's check counts as coverage evidence, and no evaluated unit means `INCONCLUSIVE`;<br>- (3, lock detail) an install failure of the author's wheels keeps a neutral public status.<br>These are wording fixes that change no rule, threshold or case list, so no third round was run. The block's final review reads them. |

**Status of block FA's five BLOCKING findings after round 2** (Codex):
- Finding 5 (caps and CI) is closed.
- Findings 1 to 4 are closed in design, with their detail open in the lock-spec (its section 13).
