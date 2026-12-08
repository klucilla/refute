# General audit of 2026-12-08, A1 (phases): the answer, English translation

Translated by the agent from [`A1-answer.md`](A1-answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `00e35db8bd0674dca078585bfbd8b6656eb6792d86fca04c0f8417846ae13efc`). The original
prevails. Findings are inputs, not decisions (DECISIONS-2026-12-08, #218 comment 7505499448,
item 1); not a verdict of Refute, not a rerun. Numbers, paths, links and code are copied as written;
decimal commas become decimal points and the thousands separator "." becomes ",".

---

VERDICT: the phase-by-phase record is sound and honest (verdicts, hashes and numbers match the
sources; no overstatement of the "confirmed" kind), but README, STATUS and ROADMAP are out of step
with each other, the chain of limits labels has gaps, and since v0.5.6 no phase has produced a
confirmatory result.

## Findings

No P0: I found no verdict, number or SHA that differs from its source.

**P1-1. Public text out of date about the open phase.**
- `README.md:22-23` and `README-pypi.md:22` say "No phase is open"; `ROADMAP.md:91` has v0.5.21 open
  since 2026-12-06. The README was edited within the phase itself (`2c5b0051`) without correcting
  this.
- `docs/STATUS.md:3` opens with "Status on 2026-11-26 … no phase is open" and line 10 promises
  "v0.5.5 to v0.5.12", but the text runs to v0.5.21, with six "no phase is open" sentences stacked
  (lines 36-46).
- It matters because these are the first two pages a visitor reads.

**P1-2. The README presents as an attack what is today only a diagnostic.**
- `README.md:50-52` lists "centroid shifts" in the battery and describes the "Blind holdout" as a
  step of the verdict.
- In `calibration/v0.5.6/claim.yaml:237-241`, `holdout_by_year` and `centroid_shift` are under
  `diagnostic`; `docs/plans/v0.5-plan.md:230` says "The holdout stays a diagnostic".
- The caveat exists only in `docs/STATUS.md:602-603`. It is overstatement by omission: the holdout
  has not decided a verdict since v0.4, and its method failed in v0.2 and was not approved in
  v0.2.1.

**P1-3. The chain of limits labels has gaps.**
- The label of v0.5.11 ("Every later use of version 5 carries it",
  `docs/history/roadmap-archive.md:64`) and that of v0.5.12 (line 33) do not appear in the reports
  of v0.5.13 to v0.5.19, which work on F1 of version 5. `ROADMAP.md:228` carries only those of
  v0.5.13, 16, 17 and 18.
- The F1 note (v0.5.14), published on Zenodo, carries only the generic labels, not that of v0.5.13.
- The v0.5.16 report carries the label of v0.5.13 by reference, not literally (line 6).
- v0.5.21 extends `refute demo` without the label of v0.5.15 (`ROADMAP.md:124`). The defect was
  fixed in 0.5.20 (`CHANGELOG.md`), but there is no rule to retire a label.
- It matters because option (c) of the advance rule depends exactly on carrying these labels.

**P1-4. The gate has stopped blocking.**
- Of the last 10 gates, 8 were `REFUTED` (v0.5.10, 11, 12, 13, 15, 16, 18, 19) and every phase
  closed through option (c).
- `ROADMAP.md:66` still says "a `REFUTED` gate closes nothing"; CLOSE-V0515 (#218, comment
  7322224992) closed without a new gate.
- The "three rounds" of #224 were: one derivation that failed (v0.5.16) and two measurements not
  run (v0.5.18, v0.5.19). `README.md:27` ("three correction rounds without success") suggests three
  measured attempts.

**P1-5. The ROADMAP, the "single source", has gaps.**
- It does not cite the 0.5.20 release, STRATEGY-2026-12-05 or DIRECTION-2026-12-06; the jump
  v0.5.19 → v0.5.21 is left unexplained.
- The "Proposals" section (lines 646-657) treats the two lanes and `refute demo` as not adopted,
  although the demo was built in v0.5.15 and the lanes text is in CLAUDE.md.
- Line 116 says "6 Codex rounds"; the cap is 8 (STOPPT-V0521, comment 7462122416).

**P2.**
- `docs/reports/v0.5.21-report.md:178` says "errata, no entry", but
  `docs/validation/v0.5.21/errata.md` has an entry of 2026-12-06, cited in the report itself.
- `CITATION.cff:10` has `date-released: 2026-12-05`; PyPI received the package on
  2026-12-06T00:44Z.
- The ROADMAP table abbreviates the label of v0.5.10 (the record lists criteria 1-5 and 7-10,
  `roadmap-archive.md:84-86`).
- Broken links: `docs/reports/v0.5.11-report.md:147,234` (file renamed to `v0.5.13-proposal.md`)
  and `docs/showcase/readme-section-draft.md:41`. The v0.5.10 and v0.5.14 gates hold 77 links to
  local paths `C:/Projetos/…`.
- `README.md:79` cites 18.2 s; at the approved SHA it was 18.7 s (already recorded in the v0.5.15
  correction).
- The titles of issues #59 ("v0.3 follow-ups") and #218 ("v0.5 line paused…") do not say that
  they are the backlog and the decision log.

## Table by phase

| Phase | Outcome | Record consistent? | Problems |
|---|---|---|---|
| v0.1 | gate WEAKENED; self-claim FAIL (0 of 3 FPs) | yes | — |
| v0.2 | WEAKENED; FAIL (4 of 10 planets refuted) | yes | — |
| v0.3 | WEAKENED; 5 papers, only 1 with claims decided | yes | — |
| v0.2.1 | not approved; 11 criteria deferred | yes | — |
| v0.4 | 1st gate REFUTED, 2nd SURVIVED | yes | the table omits the 1st gate |
| v0.5 | 1st REFUTED, 2nd WEAKENED; D1, D2, D4, T2a fail | yes | same |
| v0.5.1 to v0.5.3 | not approved, no gate | yes | — |
| v0.5.4, v0.5.5 | pause; line closed with limits | yes | — |
| v0.5.6 | SURVIVED; claim SURVIVED (17/150 against 1/150, p = 4.7e-05, recomputed) | yes | P1-2 |
| v0.5.7 | limits (pilot 8 of 10) | yes | — |
| v0.5.8, v0.5.9 | WEAKENED | yes | — |
| v0.5.10 | REFUTED (only 1 of 10 criteria) | yes | label abbreviated |
| v0.5.11, v0.5.12 | REFUTED | yes | labels not carried later; links |
| v0.5.13 | REFUTED (F1: 51 and 79 of 1,000 rejections) | yes | P1-3 |
| v0.5.14 | WEAKENED; note and Zenodo | yes | note without the v0.5.13 label |
| v0.5.15 | REFUTED (bytecode) | yes | no rule to retire a label |
| v0.5.16 | REFUTED | yes | label by reference |
| v0.5.17 | WEAKENED | yes | — |
| v0.5.18, v0.5.19 | REFUTED; measurement did not run | yes | P1-4 |
| 0.5.20 | release outside a phase | no | absent from the ROADMAP |
| v0.5.21 | open; criteria 1-3 met, 4 pending | partial | README, Codex cap, errata |

## What Refute has established, and what it has not

**Established:**
- A recording mechanism that works: hash lock, drand draw, `TAMPERED` and published failures. The
  ten hashes of charters, reports and the public page that I recomputed match.
- One locked result: in the v0.5.6 sample, the battery agrees with TFOPWG in aggregate, and decides
  little (201 of 300 `INCONCLUSIVE`).
- One exploratory finding: the 3σ odd-even rule rejects 5.1 % and 7.9 % of equal signals on 40 real
  stars, against 0.27 % expected.
- A synthetic demonstration that runs offline.

**Not established:**
- No validated method, nor a candidate.
- No F1 correction measured on real data.
- Battery v5 was not calibrated; Part B remains blocked.
- The blind holdout never worked as a decisive test.
- Paper replication decided only 1 of 5.
- No outside person has run anything yet (criterion 4).

## Improvements designed

1. **Label registry** (1 block). Create `docs/labels.json` with phase, literal text, "uses the work
   of" and state (active, or cause fixed at SHA). A new test, `tests/test_labels_carried.py`, fails
   if a report or charter does not contain the active labels of the phases it depends on. Decide
   once whether v0.5.13+ must carry the labels of v0.5.11 and v0.5.12.
2. **Generated STATUS** (1 block). A `scripts/make_status.py` builds part 1 from the ROADMAP table,
   one line per phase and a single current-phase sentence. A test compares the README's open-phase
   sentence with the ROADMAP.
3. **README, public text** (2 hours plus approval). One sentence in `README.md:50-52` saying that
   holdout and centroid are diagnostics and do not change the verdict. Replace "No phase is open"
   with a link without state. Rewrite line 27: "one attempt failed and two measurements did not
   run".
4. **ROADMAP** (1 hour, with `Lane-Approval`). One line "0.5.20: engineering release, there was no
   phase v0.5.20"; one line with the next phase decided; update "Proposals" and the cap of 8.
5. **Plain-language scoreboard** at the top of STATUS (1 hour): 25 phases closed, 2 SURVIVED,
   8 WEAKENED, 8 REFUTED and 7 without a gate; 1 locked claim surviving.

## Next steps

1. By 2026-12-13 11:35 UTC: record criterion 4 in #218; fix the errata line and spend Codex round 8
   on the report; then the gate.
2. At the close of v0.5.21, apply items 3 and 4 in the same commit.
3. Before the charter of the `replicate` phase: the label registry (item 1), so that the charter is
   born with the right labels.
4. Next: generated STATUS and scoreboard (items 2 and 5), broken links and `CITATION.cff`.
5. Decide in writing what "gate REFUTED" means under option (c), or remove the sentence from
   `ROADMAP.md:66`. It is a rule change and calls for a blind review.

## What I did not verify

- I did not run tests or `refute demo`: there is no `.venv` here.
- I did not recompute phases v0.1 to v0.5.5 nor v0.5.7 to v0.5.19; I checked records, gates and
  headline numbers.
- The Zenodo records: the API did not return JSON.
- The live site and the site repository (scope of another auditor).
- The full body of the #218 comments before 2026-12-05, except those cited.
- The levels of `ci_evidence.py`; I only saw that the CI of `71b0a1a2` is green.

Out of scope, one line: the availability of Gaia DR4, on which the next phase depends, needs to be
confirmed in an official source.

## Sources

Repository at `/home/claude/refute` (`71b0a1a2`):
- `ROADMAP.md`, `README.md`, `README-pypi.md`, `CHANGELOG.md`, `CITATION.cff`
- `docs/STATUS.md`, `docs/history/roadmap-archive.md`
- `docs/reports/` and `docs/gates/`
- `docs/plans/v0.5.21-charter.md`, `docs/plans/v0.5-plan.md`
- `docs/validation/v0.5.21/`, `docs/validation/v0.5.14/note/`
- `docs/showcase/v0.5.6.md`, `docs/releases/v0.5.20-publication.md`
- `calibration/v0.5.6/`, `calibration/v0.3/main/gate/README.md`, `calibration/POSTMORTEM.md`

External, read on 2026-12-08:
- GitHub REST API, `repos/klucilla/refute`: issue #218 (comments 7429470983 to 7462633014 and
  7322224992, 7362198766), comments of #59 and #224, state of the issues, CI runs.
- https://pypi.org/pypi/refute/json
