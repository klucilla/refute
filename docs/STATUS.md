# Refute: status and history

No method of Refute is validated (`method_status: not_validated`); the current phase is in
ROADMAP.md. Nothing here is a confirmed discovery: Refute produces candidates and verdicts,
never certainties. The single source of truth for phases is [ROADMAP.md](../ROADMAP.md); its
closed-phase records are in [history/roadmap-archive.md](history/roadmap-archive.md).

This file has two parts:

1. **The phases since the README's last status** (v0.5.5 onward), below.
2. **The README as it was on 2026-11-26** (commit `65e83be`), moved here literally by the
   maintainer's decision of 2026-11-26 (#218, comment 7203695669, item A3), so that no recorded
   result or failure is lost. `scripts/check_moved_text.py` checks that every line of that
   README is in the new README or here. Its relative links were re-prefixed on 2026-11-26 to
   work from this folder (#218, comment 7204660147, item M2); only their targets changed.

## 1. The phases since the README's last status

The README's last status (part 2) stops at v0.5.4 and the pause of 2026-11-13. The phases after it,
each with the label its record gives:

| Phase | Closed | Result | Record | Report |
|---|---|---|---|---|
| v0.5.5 Core resolution | 2026-11-21 | paused, not approved; the v0.5 line closed with declared limits: 'WEAKENED; does not meet D1, D2, D4, T2a' | [archive](history/roadmap-archive.md#v055-core-resolution-change-of-approach-after-the-pause) | [pause record](plans/v0.5.5-v05-line-pause-record.md) |
| v0.5.6 Apply with declared limits | 2026-11-23 | gate `SURVIVED`; part B's claim `SURVIVED` (agreement with TFOPWG dispositions, not independence), under the v0.5 limits label | [archive](history/roadmap-archive.md#v056-apply-with-declared-limits) | [report](reports/v0.5.6-report.md) |
| v0.5.7 The TOI's own signal | 2026-11-23 | closed at the pilot gate (8 of 10 against 9 required), with declared limits | [archive](history/roadmap-archive.md#v057-the-tois-own-signal) | [report](reports/v0.5.7-report.md) |
| v0.5.8 Output stability | 2026-11-23 | gate `WEAKENED` | [archive](history/roadmap-archive.md#v058-output-stability) | [report](reports/v0.5.8-report.md) |
| v0.5.9 Ephemeris entry: exploratory prototype | 2026-11-24 | gate `WEAKENED` | [archive](history/roadmap-archive.md#v059-ephemeris-entry-exploratory-prototype) | [report](reports/v0.5.9-report.md) |
| v0.5.10 Census and feasibility | 2026-11-24 | declared limits (gate `REFUTED`) | [archive](history/roadmap-archive.md#v0510-census-and-feasibility) | [report](reports/v0.5.10-report.md) |
| v0.5.11 Battery version 5: specification and software | 2026-11-25 | declared limits (gate `REFUTED`: criterion 6 not demonstrated) | [archive](history/roadmap-archive.md#v0511-battery-version-5-specification-and-software) | [report](reports/v0.5.11-report.md) |
| v0.5.12 Battery version 5: corrections before calibration | 2026-11-26 | declared limits (gate `REFUTED`: criteria 2 and 6 not met) | [archive](history/roadmap-archive.md#v0512-battery-version-5-corrections-before-calibration) | [report](reports/v0.5.12-report.md) |

The v0.5 line's failed targets stay listed and unmet: D1 (EB1 and EB2), D2, D4 and T2a. Every later
result that uses its battery carries the label 'WEAKENED; does not meet D1, D2, D4, T2a'. v0.5.13
(Part A) closed on 2026-11-30 with declared limits (gate `REFUTED`: criteria 3 to 6 not met; #224
not met: F1 fails the real-curve null gate and the zero not_assessed requirement; criterion 6: X8
and X2-r21 recorded late; steps 4 and 5 not run) (#218, comment 7281328672); no phase is open
([ROADMAP.md](../ROADMAP.md)).
v0.5.14 (The F1 real-noise finding: research note and data record) closed on 2026-11-30: 'closed; gate WEAKENED (two important findings tracked in #59: the deletion guard of bz2_delete.py; CI's network-dependent setup)' (#218, comment 7292872697); its data record is Zenodo DOI 10.5281/zenodo.24697706; no phase is open.
v0.5.15 (`refute demo` and the v0.5.6 showcase) closed on 2026-12-01: 'closed with declared limits (gate REFUTED: criterion 1 not met: `refute demo` can write Python bytecode outside --out; criterion 2 met)' (#218, comment 7322224992); the README section and the showcase page stay as approved (#218, comment 7320700446); the bytecode finding is tracked in #59; no phase is open.
v0.5.16 (Sizing #224's real-noise gates by derivation) closed on 2026-12-01: 'closed with declared limits (gate REFUTED: criterion 1 not met: no gate design in V was certified under the declared model; criterion 2 not run)' (#218, comment 7325834853); no gate specification is adopted; #224 stays open and unmet and Part B stays blocked; the gate's important findings are tracked in #59; no phase is open.
v0.5.17 (#224's real-noise gates with margin: a single sizing round) closed on 2026-12-02: 'closed; gate WEAKENED (A1 tracked in #59: the pool rule's seed instruction)' (#218, comment 7345770289); both exit criteria met (G = 100 under the declared synthetic model; the pool rule written); no rule is adopted, both go to the confirmatory phase's rule freeze review; #224 stays open and unmet and Part B stays blocked; the planned next phase is F1 correction 5; no phase is open.
v0.5.18 (F1 correction 5 (red-noise-aware): a single design round) closed on 2026-12-02: 'closed with declared limits (gate REFUTED: criterion 1 not run by the maintainer's decision; criterion 2 met; correction round 2 of 3 on #224)' (#218, comment 7362198766); criterion 1 not run (the maintainer's decision D2), criterion 2 met; #224's count is 2 of 3; the 120 NR-R5 per-star records are committed and the report's correction sets NR-R5 beside Panel R's registered rule (correction 5 would meet it in neither class); the gate's four important findings are tracked in #59; #224 stays open and unmet and Part B stays blocked; no phase is open.
v0.5.19 (#224's third and last round: one confirmatory measurement of F1 on fresh stars) opened on 2026-12-03 (#218, comment 7379077007, OPEN-V0519); a terminal non-success spends #224's round 3 of 3; #224 stays open and unmet and Part B stays blocked until its success; current phase ([ROADMAP.md](../ROADMAP.md)). On 2026-12-03 (block DD) the port of correction 5 waits, uncommitted, at the charter's stop before the first commit in `src/` (section 6.2); the harness is committed; Codex rounds 1 to 3 of 20: [codex-port](validation/v0.5.19/codex-port/README.md), round 3 `APPROVABLE`. On 2026-12-04 the maintainer ended the measurement as 'not run' (#218, comment 7425888757, END-V0519): it never started (no lock, seed, ordering, frame or target list exists for it); the reason is recorded as procedural (the lock's preparation did not converge; the probe that would decide the inverted catch-all exceeds the charter's §7 caps); #224's round 3 of 3 is spent, #224 stays open and unmet and Part B stays blocked; the phase is not closed yet: the report, the gate and the maintainer's final comment follow ([ROADMAP.md](../ROADMAP.md)).
v0.5.19 (#224's third and last round: one confirmatory measurement of F1 on fresh stars) closed on 2026-12-05: 'closed with declared limits (gate REFUTED: criterion 1 not run, END-V0519, procedural; criterion 2 met; #224 round 3 of 3 spent; #224 paused; charter §7 download cap breached in block DN)' (#218, comment 7429470983, CLOSE-V0519); criterion 1 not run (END-V0519), criterion 2 met (the frozen package); the report's correction records both content scans of block DN and the cap breach; the gate's two important findings are tracked in #59; #224 is paused (no further round; reopening needs a new charter with a change of approach) and stays open and unmet; Part B stays blocked; no phase is open.
v0.5.21 (The visual side of `refute demo`) opened on 2026-12-06 (#218, comment 7456706960, OPEN-V0521) and closed on 2026-12-09: 'closed with declared limits (gate REFUTED: criterion 4 not met, no record of an outside run, END-V0521, item 1; criteria 1 to 3 met; G21-1 to G21-3 important and G21-4 minor, tracked in docs/backlog/v0.5.21-gate-findings.md)' (#218, comment 7550285032, CLOSE-V0521); exploratory, synthetic data only, no lock and no scientific verdict; `refute demo` also writes a report page and a six-scene animation, in English and Brazilian Portuguese; criteria 1 to 3 met at `64cee073`, criterion 4 (an outsider ran it) not met for missing evidence; the report is [docs/reports/v0.5.21-report.md](reports/v0.5.21-report.md); no phase is open ([ROADMAP.md](../ROADMAP.md)).
v0.5.22 (Replicate: the TYC 7188-1606-1 search) opened on 2026-12-09 (#218, comment 7560320264, OPEN-V0522) and closed on 2026-12-10: 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE with 5 blocking findings, LOCKPREP-V0522, item 2; gate REFUTED: criteria 1, 2, 3 and 5 not met, criteria 4 and 6 met; no verdict for C1 to C3; census exploratory: 362 of 715 matched Gaia DR4 vari_planetary_transit sources with a SPOC 2-minute light curve; findings tracked in docs/backlog/v0.5.22-freeze-review-findings.md)' (#218, comment 7589265948, CLOSE-V0522); no lock, no run of the author's code and no paper verdict; the exploratory census counted 362 of 715 matched sources with a SPOC 2-minute light curve; the report is [docs/reports/v0.5.22-report.md](reports/v0.5.22-report.md), corrected by [report-correction-2026-12-10.md](validation/v0.5.22/report-correction-2026-12-10.md); no phase is open ([ROADMAP.md](../ROADMAP.md)).
v0.5.23 (Replicate C1 only: the printed numbers of the TYC 7188-1606-1 search) closed on 2026-12-10 (#218, comment 7594058851, CLOSE-V0523): 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 7/7/6 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (C1-33 exponent sign), criteria 2 to 5 not met; revalidation 54 of 54 unchanged; no verdict for C1; findings tracked in docs/backlog/v0.5.23-lock-spec-findings.md)' ([ROADMAP.md](../ROADMAP.md)). No phase is open.
v0.5.24 (Replicate C1 only, second attempt: the printed numbers of the TYC 7188-1606-1 search, under Convergent reviews) opened on 2026-12-10 (#218, comment 7599554004, OPEN-V0524) and closed on 2026-12-11 (#218, comment 7623364534, CLOSE-V0524): 'closed with declared limits (lock not reached: lock-spec budget spent, 3 rounds NOT APPROVABLE, 12/10/8 blocking; gate REFUTED: criterion 1 UNVERIFIABLE (page match across a line break, G-2), criteria 2 to 5 not met (2: lock not reached; 3 to 5: not run); revalidation 54 of 54 unchanged (check-3); no verdict for C1; findings tracked in docs/backlog/v0.5.24-lock-spec-findings.md)' ([ROADMAP.md](../ROADMAP.md)). No phase is open.
v0.5.25 (Replicate C1 only, local offline, verdict first: the printed numbers of the TYC 7188-1606-1 search) opened on 2026-12-12 (#218, comment 7644914696, OPEN-V0525) and closed on 2026-12-14 (#218, comment 7696911762, CLOSE-V0525): 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 14 blocking findings fixed, 3 new ones open after the one delta round, G1 to G3; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); E1b and E3b 54 of 54 rows, none unresolved; no verdict for C1; findings tracked in docs/backlog/v0.5.25-freeze-review-findings.md)' ([ROADMAP.md](../ROADMAP.md)). No phase is open.
v0.5.26 (Replicate C1, complete packages only: the printed numbers of the TYC 7188-1606-1 search) opened on 2026-12-14 (#218, comment 7698385166, OPEN-V0526) and closed on 2026-12-15 (#218, comment 7734216994, CLOSE-V0526): 'closed with declared limits (lock not reached: freeze review NOT APPROVABLE, 8 blocking findings fixed once, 1 new one open after the one delta round (D1) and 4 more found by the round's final review (B1 to B4); gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; findings tracked in docs/backlog/v0.5.26-freeze-review-findings.md)'. No phase is open ([ROADMAP.md](../ROADMAP.md)).
v0.5.27 (Replicate C1, verified by recomputation: the printed numbers of the TYC 7188-1606-1 search) opened on 2026-12-17 (#218, comment 7803884543, OPEN-V0527) and closed on 2026-12-18 (#218, comment 7841237682, CLOSE-V0527 and OPEN-V0528): 'closed with declared limits (lock not reached: build review 9 blocking findings, corrections attempted for 8 and B6 kept as approved, 4 still open at the freeze; freeze review NOT APPROVABLE with 8 blocking findings (F1 to F8), no correction or delta round by the maintainer's decision; gate REFUTED: criteria 1 and 2 met, criteria 3 to 5 not met (3: lock not reached; 4 and 5: not run); no scientific execution; no verdict for C1; C1 paused (OPEN-V0527, item 6); findings tracked in docs/backlog/v0.5.27-freeze-review-findings.md)'. C1 is paused; it may be looked at again only as exploration. No phase is open ([ROADMAP.md](../ROADMAP.md)).
v0.5.28 (C1 explored: one run of the comparison of v0.5.27, exploratory only) opened on 2026-12-18 (#218, comment 7841237682, CLOSE-V0527 and OPEN-V0528) and closed on 2026-12-19 (#218, comment 7858778373, CLOSE-V0528): 'closed, exploratory only (exit criteria 1 and 2 met: RR1 ran once, inputs equal byte for byte; X1 ran once, exit 0, 54 of 54 rows evaluated: 53 agree, 1 disagrees (C1-45), 0 not decided; integrity 10 of 10; comparator_errors empty; gate SURVIVED, 2 minor documentary findings corrected; declared limit: a physical disk peak of about 1.08 GB during RR1 with the driver review's clone present, above the 1 GB cap on the conservative reading, about 540 MB for the scientific executions alone; post hoc, method_status: not_validated; no lock, no verdict, no claim; C1 paused for confirmatory work; finding tracked in docs/backlog/v0.5.28-exploratory-findings.md)'. C1 stays paused for confirmatory work. No phase is open ([ROADMAP.md](../ROADMAP.md)).
v0.5.29 (Replicate C1, the last attempt: the printed numbers of the TYC 7188-1606-1 search, under Amendment 1) opened on 2026-12-19 (#218, comment 7870234194, OPEN-V0529): the seventh and last confirmatory attempt on C1; the comparison path of v0.5.27 byte for byte, with the fixes of F1 and F3; eligibility as a confirmation after X1 by a narrow exception to Process diet 2, item 4, adopted after one blind review, for this phase only; declared limit: not a blind confirmation; if the lock is not reached, C1 is paused with no end date.

## 2. The README as it was on 2026-11-26 (moved literally)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img alt="Refute banner: a star crossed by a small planet above a light curve whose brightness dips during the transit. Tagline: Find signals. Try to kill them. Keep what survives. Pipeline: claim, lock, gauntlet, blind holdout, dossier, verdict." src="assets/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/klucilla/refute/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/klucilla/refute/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://doi.org/10.5281/zenodo.23301000"><img alt="DOI 10.5281/zenodo.23301000 (all versions of the software)" src="https://zenodo.org/badge/DOI/10.5281/zenodo.23301000.svg"></a>
  <a href="../LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-blue.svg"></a>
  <a href="../pyproject.toml"><img alt="Python 3.12 | 3.13 (tested in CI)" src="https://img.shields.io/badge/python-3.12%20%7C%203.13-3776AB.svg"></a>
  <a href="../ROADMAP.md"><img alt="Status: v0.5 Stronger tests closed as WEAKENED; method not validated" src="https://img.shields.io/badge/status-v0.5%20closed%20WEAKENED%2C%20not%20validated-orange.svg"></a>
  <a href="../CONTRIBUTING.md"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg"></a>
</p>

<p align="center">
  <b>Refute is an open-source framework that attacks scientific claims before anyone believes them,<br>
  whether the claim is a new discovery or a published result. Agents propose; deterministic tests decide.</b>
</p>

> [!IMPORTANT]
> **Status (v0.5.0).** No method of Refute is validated (`method_status: not_validated`).
> - **v0.5 Stronger tests** closed as `WEAKENED`
>   ([closing record](../calibration/v0.5/results/closing-record.md);
>   [gate reviews](../calibration/v0.5/gate/)). The TESS battery now says INCONCLUSIVE when a test
>   could not have failed: fewer spurious signals survive, and many more planets end
>   INCONCLUSIVE (synthetic planets kept: 96.8 % with the v0.4 battery, 53.8 % with v0.5). The
>   targets D1 (synthetic eclipsing binaries), D2, D4 and T2a failed and are recorded as results.
> - **The v0.5 line is paused** by the maintainer's decision of 2026-11-13
>   ([pause record](validation/v0.5.4/pause-record.md)). No target was relaxed and none was
>   declared infeasible; v0.5 stays `WEAKENED`.
>   - The three correction rounds allowed by the advance rule of the [ROADMAP](../ROADMAP.md) closed
>     as not approved: [v0.5.1](validation/v0.5.1/closing-record.md),
>     [v0.5.2](validation/v0.5.2/closing-record.md) and
>     [v0.5.3](validation/v0.5.3/closing-record.md).
>   - v0.5.4 Information checks, a change of approach and not a fourth round, closed on 2026-11-13
>     without passing or failing a target
>     ([first half](validation/v0.5.4/h1-stop-report.md),
>     [second half](validation/v0.5.4/h2-stop-report.md)).
>   - Under the advance rule, no new capability phase starts while the failed targets of v0.5
>     stay outstanding.
> - **v0.4 Discover** closed as a pilot of complete, auditable cases for `refute discover`
>   ([results](../calibration/v0.4/results/README.md); dossiers:
>   [10.5281/zenodo.23898648](https://doi.org/10.5281/zenodo.23898648)). Its gate verdict,
>   `SURVIVED`, is about the completeness of the phase, never about a candidate.
> - **v0.3 Replicate papers** closed with a gate review `WEAKENED`
>   ([gate record](../calibration/v0.3/main/gate/README.md)).
> - **v0.2.1 Gauntlet fixes** ended as not approved
>   ([closing record](validation/v0.2.1/closing-2026-10-27.md)).
> - **The v0.2 and v0.1 self-claims** were locked, run and failed
>   ([v0.2 post-mortem](../calibration/v0.2/POSTMORTEM.md),
>   [v0.1 post-mortem](../calibration/POSTMORTEM.md)).
>
> Nothing here is a confirmed discovery. Refute produces candidates and verdicts, never
> certainties.

## Why

AI agents can now download data, write analysis code, fit models and make plots in hours.
That is powerful, and dangerous: an agent that wants to find something usually finds it.

Refute flips the question. Instead of asking *"is this real?"*, it throws every attack it
has at the claim, trying to prove that it is **not**: deterministic falsification tests and
a blind holdout today, independent reviewer agents from v0.2. Only claims that survive are
worth a human's attention.

**Agents propose. Deterministic tests decide.** No LLM output is ever the final verdict.
Verdicts come only from deterministic, versioned, reproducible code.

## What Refute is, and what it is not

| Refute is | Refute is not |
|---|---|
| A **falsification engine**: it attacks a claim instead of confirming it. | A discovery machine. It produces candidates and verdicts, never confirmed discoveries. |
| **Pre-registration with teeth**: the claim, its targets and the code are hashed before any hidden data is seen. Any later edit is `TAMPERED`. | An AI oracle. No language-model output ever decides a verdict. |
| **Reproducible**: every verdict ships in a dossier with data hashes, plots, the environment and the commands to rerun it. | A submission bot. Refute never submits anything to a scientific body; any submission is made by a human. |
| **Domain-agnostic**: the engine knows no science; domain packs do. | A judge of people. Verdicts are about claims, never about their authors. |
| **Honest about its limits**: a failed self-claim is published, not tuned away. | A volunteer computing network, yet. Refute@Home is planned for v0.8. |

## The idea in 30 seconds

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/transit-dark.svg">
    <img alt="Diagram: a planet passes in front of its star at positions 1, 2 and 3. Below, the star's brightness over time is flat at positions 1 and 3 and dips at position 2, while the planet blocks part of the star. The dip repeats one orbital period later. The depth of the dip is about the square of the planet-to-star radius ratio." src="assets/transit-light.svg" width="720">
  </picture>
</p>

When a planet passes in front of its star, the star dims slightly. That is a **transit**.
NASA's TESS satellite measures the brightness of much of the sky, and the data are public.
A real planet makes the dip repeat at regular intervals, with a consistent depth and duration.

Many things can imitate that dip: two stars eclipsing each other, a neighbouring star
leaking into the aperture, instrument systematics, plain noise. Refute's job is to throw
those explanations at a signal and see whether it survives. In v0.1 it tests for eclipsing
binaries (odd/even depths, secondary eclipse, implausible size) and for noise (signal-to-noise,
blind holdout). v0.2 adds attacks on nearby-star contamination (centroids and apertures in
the pixel data), period aliases, instrument systematics and eclipsing-binary catalogs
([gauntlet v0.2](gauntlet-tess-v0.2.md)); its self-claim was locked, run and failed
([results](#calibration-results-v02)).

The sharpest attack is the **blind holdout**. Hide an entire year of observations. Fit the
orbit using only the other years. Predict when the transits should appear in the hidden
year, each with an uncertainty window; everything decided up to here uses only the other years
and the hidden sectors' time spans. Then, in a round that reaches the measurement, the whole
hidden year is detrended once, with each predicted window masked out to the inner edge of its
baseline band; that step is not logged,
and its outlier clipping can drop hidden cadences. After it, the test reads the hidden year only
inside the predicted windows, their baseline bands and control windows at the opposite phase
(with the v0.2.1 corrections switched on, replica spans placed away from the windows are also
masked in that step and then read, to measure the hidden year's noise), and every such read is
logged. The test checks whether the predicted signal recurs in the hidden
year. Insufficient validity or capacity makes a round inconclusive.

## How a TESS signal claim moves through Refute

```mermaid
flowchart LR
    A["Claim<br/>claim.yaml"] --> B["Lock<br/>SHA-256 of claim,<br/>targets and code"]
    B --> C["Gauntlet<br/>deterministic<br/>falsification tests"]
    C --> D["Blind holdout<br/>predict the<br/>hidden year"]
    D --> E["Independent review<br/>fresh read-only agents<br/>(from v0.2)"]
    E --> F["Dossier<br/>data hashes, plots,<br/>environment, commands"]
    F --> G["Verdict<br/>SURVIVED · WEAKENED<br/>REFUTED · INCONCLUSIVE"]
```

<sub>In the code, the blind holdout runs as the last gauntlet test, and the verdict is
computed before the dossier is written; reviews are attached to the dossier afterwards and
never change the verdict.</sub>

<details>
<summary><b>The steps in detail</b></summary>

1. **Claim spec.** The hypothesis, data sources, test plan and pass/fail criteria are
   written to `claim.yaml` ([spec](claim-spec.md)).
2. **Lock.** The resolved claim, its attachments and the source tree are hashed (SHA-256)
   and recorded in an append-only history (append-only by convention; its git history is the
   evidence) **before** the data are analyzed. Editing any of
   them afterwards makes `refute verify` return `TAMPERED` ([lock format](lock-format.md)).
3. **Gauntlet.** Domain-specific falsification tests written as deterministic code. For
   TESS v0.1: signal-to-noise, odd/even depths, secondary eclipse, physical plausibility
   ([gauntlet v0.1](gauntlet-tess-v0.1.md)). v0.2 adds centroid shift, aperture
   depth, nearby contamination, period alias, systematics and catalog cross-match
   ([gauntlet v0.2](gauntlet-tess-v0.2.md)).
4. **Blind holdout.** Each observing year is hidden in turn and must be predicted from the
   others. In a round that reaches the measurement, the whole hidden year is detrended once,
   with each predicted window masked out to the inner edge of its baseline band (not logged;
   its clipping can drop hidden cadences). After that, the code can only open the predicted
   windows, their local baseline bands and the phase-0.5 control windows (with the v0.2.1
   corrections switched on, also replica spans placed away from the windows, to measure the
   hidden year's noise), and every read is logged.
5. **Independent review** *(from v0.2)*. Fresh, read-only agent sessions receive
   only the dossier and try to refute it ([protocol](reviewer-protocol.md)). Their
   reports are attached to the dossier with `refute review attach`. They can raise
   objections; they never set the verdict.
6. **Dossier and verdict.** Every file is hashed in a manifest, and the dossier contains the
   commands that reproduce it ([dossier](dossier.md), [verdicts](verdicts.md)).

</details>

## Two modes, one engine

| Mode | What it does | Status |
|---|---|---|
| `refute replicate` | Re-derives a **published claim** from public data, then attacks it. | Run on known TESS planets and false positives in the v0.1 and v0.2 calibrations, and on five machine-learning papers in v0.3. |
| `refute discover` | Searches public data for **new signals**, then attacks them. | Piloted in v0.4 on TESS data (two controls and a funnel of 100 stars); `method_status: not_validated`. |

Same engine, same rigor. A discovery is just a claim nobody has tried to refute yet.
A third command, `refute calibrate`, runs Refute's own self-claim (below). It is
implemented and runs once the self-claim is locked.

## Verdicts

| Claim type | Possible verdicts |
|---|---|
| Discovery claims | `SURVIVED` · `WEAKENED` · `REFUTED` · `INCONCLUSIVE` |
| Paper claims (from v0.3) | `REPRODUCED` · `FRAGILE` · `NOT_REPRODUCED` · `NOT_REPRODUCIBLE` · `INCONCLUSIVE` |

For a paper claim, `INCONCLUSIVE` means Refute could not decide, for reasons on its own
side such as an exhausted budget or the hang guard; it is never a failure of the paper's
artifact. There is no `TRUE`. How test results combine into a verdict:
[docs/verdicts.md](verdicts.md).

## Refute tests itself first

Before Refute is trusted with anything new, it has to recover what is already known. v0.1
starts with a claim about Refute itself, which must be locked before the first calibration
run (status below):

> *Refute recovers at least 9 of 10 known TESS planets (period within 0.1% of the
> published value), flags at least 2 of 3 known false positives, and gives the
> verdict `REFUTED` to at most 1 of the 10 known planets.*

The last condition stops a gauntlet that refutes everything from passing. The result is
published below, pass or fail. If it fails, we publish the post-mortem. One development
target, excluded from the claim, may be analyzed before the lock to find crashes and I/O
errors, as the protocol allows; thresholds are never changed because of it.

### Calibration scope (v0.1)

The calibration targets are drawn by a seeded procedure written down before selection
([calibration/PROTOCOL.md](../calibration/PROTOCOL.md)) from an **easy regime**: orbital
periods of 0.5 to 10 days, transit depths of at least 1000 ppm, TESS magnitude 12 or
brighter, single-planet systems, and SPOC 2-minute data in at least two calendar years
spanning at least 300 days. The result of the self-claim says nothing about longer periods,
shallower transits, fainter stars, multi-planet systems or other data products.

### Calibration results (v0.2)

> *Refute recovers at least 9 of 10 known TESS planets (period within 0.1% of the
> published value), flags at least 6 of 10 known false positives by analyzing
> their signals, and gives the verdict REFUTED to at most 1 of the 10 known
> planets.*

Targets drawn with the seed of drand round 6537566 after the protocol was published
([calibration/v0.2/PROTOCOL.md](../calibration/v0.2/PROTOCOL.md)), in the same easy regime
as v0.1, excluding the v0.1 targets.

<!-- CALIBRATION-V0.2:START -->
**Self-claim result: FAIL.** At least one criterion failed.

| Criterion | Value | Requirement | Passed |
|---|---|---|---|
| recovered planets | 10 of 10 | >= 9 | yes |
| flagged false positives (without eb_catalog) | 7 of 10 | >= 6 | yes |
| refuted planets (degeneracy guard) | 4 of 10 | <= 1 | no |

Run `20261009T155044Z-c9f341d2` from commit [`cc9d104027ed`](https://github.com/klucilla/refute/commit/cc9d104027edbc000f40f0e62a2a8e07da6775c7) (2026-10-09T15:57:37+00:00). [summary](../calibration/v0.2/results/20261009T155044Z-c9f341d2/summary.md) · [post-mortem](../calibration/v0.2/POSTMORTEM.md)

| Item | Value |
|---|---|
| Claim | [`calibration/v0.2/self_claim.yaml`](../calibration/v0.2/self_claim.yaml) |
| Claim SHA-256 | `c9f341d29bea4ec0d125adf3f0822fae4b593beabbdd19aeb339613e7a6b34a8` |
| Code SHA-256 | `2cd8b5c16c9ded3e32335cd95d8b68f46e0676d5183f3129a6cef4e8dfbd1752` |
| Locked from commit | [`e176ac3d21ca`](https://github.com/klucilla/refute/commit/e176ac3d21ca6e2efeb5085a8acb44d69624d520) |
| Locked at (UTC) | 2026-10-09T15:29:55Z |
| `refute verify` | TAMPERED on this branch; locked code at tag [`v0.2.0-calibration-lock`](https://github.com/klucilla/refute/tree/v0.2.0-calibration-lock) |
| Evidence | [lock file](../calibration/v0.2/self_claim.lock.json) · [lock history](../calibration/v0.2/LOCK_HISTORY.md) |

> [!NOTE]
> `refute verify` returns **TAMPERED** for this claim in this checkout because
> the code here differs from the code it was locked with. The code at
> tag [`v0.2.0-calibration-lock`](https://github.com/klucilla/refute/tree/v0.2.0-calibration-lock) has the locked code hash (recomputed from git
> objects). Verify the lock there:
>
> ```bash
> git checkout v0.2.0-calibration-lock
> uv sync --frozen
> uv run refute verify calibration/v0.2/self_claim.yaml
> ```
<!-- CALIBRATION-V0.2:END -->

From version 0.2.0 on, the code differs from the code locked with the v0.2 claim: the
version number is part of the code hash, so `refute verify` at the commits after the
version change reports `TAMPERED` for this claim. To verify the v0.2 claim, use tag
`v0.2.0-calibration-lock` (commit `cc9d104`), where `refute verify` returns `PASS`. The
v0.1 claim is verified the same way at tag [`v0.1.0`](https://github.com/klucilla/refute/tree/v0.1.0).
In the same way, from version 0.4.0 on, the v0.4 pilot claim (`calibration/v0.4/claim.yaml`)
is `TAMPERED` on `main`; it is verified at tag
[`v0.4.0-pilot-lock`](https://github.com/klucilla/refute/tree/v0.4.0-pilot-lock) (commit
`65e4363`); from version 0.5.0 on, the v0.5 calibration claim (`calibration/v0.5/claim.yaml`)
at tag [`v0.5.0-calibration-lock`](https://github.com/klucilla/refute/tree/v0.5.0-calibration-lock)
(commit `b6249b5`); and the five v0.3 claims at tag
[`v0.3.0-main-lock`](https://github.com/klucilla/refute/tree/v0.3.0-main-lock).
`scripts/verify_locked_tags.py` checks every lock at its tag.

Independent reviews: 17 of the 20 dossiers (every false positive, the 4 refuted planets
and 3 planets drawn with drand round 6542966), one fresh reviewer session per dossier;
reviews never change a verdict. Reproduction: 2 of the 20 dossiers were reproduced from
fresh clones, both with key results reproduced. Details: [run log](../calibration/v0.2/RUNS.md)
and [post-mortem](../calibration/v0.2/POSTMORTEM.md).

### Discover pilot (v0.4)

`method_status: not_validated`. Two controls and a funnel of 100 TESS stars, with at most
three promoted cases. The five stage-2 cases (the two controls and the three promoted stars)
each have a complete dossier, an independent review and a reproduction (2026-11-01, commit
`95cd7d9`). The verdicts, the human reading of each case and their caveats are in the
[results comment on #177](https://github.com/klucilla/refute/issues/177) and in
[calibration/v0.4/results/](../calibration/v0.4/results/README.md). The five stage-2 dossiers are
in [10.5281/zenodo.23898648](https://doi.org/10.5281/zenodo.23898648), and the inputs a
clone needs to reproduce them in
[10.5281/zenodo.23874043](https://doi.org/10.5281/zenodo.23874043). A candidate that survives
the declared battery is only a candidate, never support for a new object.

### Stronger tests (v0.5)

`method_status: not_validated`. A battery whose fatal and warning tests pass only with the power
to fail, measured against the v0.4 battery on the same curves, pre-registered and locked, and
reported as it came out: a synthetic population (2,400 curves), the 100 real curves of the v0.4
pilot (both batteries, paired) and 16 newly drawn real controls (8 known planets from the NASA
Exoplanet Archive and 8 catalogued eclipsing-binary false positives). Fewer spurious signals
survive and many more planets end INCONCLUSIVE; the targets D1 (synthetic eclipsing binaries),
D2, D4 and T2a failed. The battery has no decisive centroid test: the per-sector centroid failed
its own acceptance and stayed a diagnostic
([#200](https://github.com/klucilla/refute/issues/200)). Results: [calibration/v0.5/runs/](../calibration/v0.5/runs/), the
[closing record](../calibration/v0.5/results/closing-record.md) and the
[gate reviews](../calibration/v0.5/gate/) (`WEAKENED`); the open findings are #201 to #206. One
C3 dossier was reproduced in a clean clone with one recorded deviation (the TESS-EB table placed
from an official VizieR mirror while the CDS did not answer).

### Calibration results (v0.1)

<!-- CALIBRATION:START -->
**Self-claim result: FAIL.** At least one criterion failed.

| Criterion | Value | Requirement | Passed |
|---|---|---|---|
| recovered planets | 10 of 10 | >= 9 | yes |
| flagged false positives | 0 of 3 | >= 2 | no |
| refuted planets (degeneracy guard) | 1 of 10 | <= 1 | yes |

Run `20261007T221214Z-5701c54c` from commit [`821b0d791c81`](https://github.com/klucilla/refute/commit/821b0d791c81d0c3c61d333d93b286b78321dba3) (2026-10-07T22:15:02+00:00). [summary](../calibration/results/20261007T221214Z-5701c54c/summary.md) · [run log](../calibration/results/20261007T221214Z-5701c54c/RUNS.md) · [post-mortem](../calibration/POSTMORTEM.md) · dossier archive SHA-256 `6f67781dbd3790cae767ff215bb0d7ee5cfed0763112304a3b318a3e987c993d`

| Item | Value |
|---|---|
| Claim | [`calibration/self_claim.yaml`](../calibration/self_claim.yaml) |
| Claim SHA-256 | `5701c54cb088f1d33895f73d98244d0ea214ddb3f861340d8261b817e189a53f` |
| Code SHA-256 | `624f5f900334abcdc614a679a3fdc4ce9c9e8a465f2d3e553d71b24c199f4cfa` |
| Locked from commit | [`5214f2e29de9`](https://github.com/klucilla/refute/commit/5214f2e29de98803aafff3094733ca424ae3dbde) |
| Locked at (UTC) | 2026-10-07T21:42:15Z |
| `refute verify` | TAMPERED on this branch; locked code at tag [`v0.1.0`](https://github.com/klucilla/refute/tree/v0.1.0) |
| Evidence | [lock file](../calibration/self_claim.lock.json) · [lock history](../calibration/LOCK_HISTORY.md) |

> [!NOTE]
> `refute verify` returns **TAMPERED** for this claim in this checkout because
> the code here differs from the code it was locked with. The code at
> tag [`v0.1.0`](https://github.com/klucilla/refute/tree/v0.1.0) has the locked code hash (recomputed from git
> objects). Verify the lock there:
>
> ```bash
> git checkout v0.1.0
> uv sync --frozen
> uv run refute verify calibration/self_claim.yaml
> ```
<!-- CALIBRATION:END -->

## Quickstart

Refute uses [uv](https://docs.astral.sh/uv/) 0.12.24 and Python 3.12+ (CI tests 3.12 and 3.13).
`pyproject.toml` pins the uv version (`required-version = "==0.12.24"` in `[tool.uv]`, from tag
`v0.3.0-main-lock` on; earlier tags pin none). With any other version, uv exits with an error
([uv settings](https://docs.astral.sh/uv/reference/settings/#required-version), read 2026-11-03),
so a reproduction resolves and installs with the same uv as CI. To install that version
([uv installation](https://docs.astral.sh/uv/getting-started/installation/), read 2026-11-03):

```bash
curl -LsSf https://astral.sh/uv/0.12.24/install.sh | sh    # macOS and Linux
```

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.12.24/install.ps1 | iex"    # Windows
```

```bash
git clone https://github.com/klucilla/refute.git
cd refute
uv sync --frozen                                 # install exactly what uv.lock pins
uv run pytest                                    # synthetic data only, never the network
uv run refute packs                              # installed domain packs
uv run refute verify calibration/self_claim.yaml # 0 PASS, 1 FAIL, 2 TAMPERED
```

On `main`, `refute verify` returns `TAMPERED` (exit code 2) for the v0.1 self-claim.
This is expected: the code changed after v0.1 closed, and the lock covers the code.
The self-claim was locked with the code at tag `v0.1.0`, where it returns `PASS`:

```bash
git checkout v0.1.0
uv sync --frozen
uv run refute verify calibration/self_claim.yaml # PASS
git checkout main && uv sync --frozen            # back to the current code
```

<details>
<summary><b>Run the calibration, check a dossier</b></summary>

```bash
# Runs only where refute verify returns PASS for the claim (for the v0.1 self-claim:
# a checkout of tag v0.1.0, see above). Downloads public TESS
# light curves from MAST into .cache/ and analyzes every calibration target in
# parallel (CPU count - 2 workers by default).
uv run refute calibrate --out dossiers

# Verify a dossier's manifest, or compare a re-run with the original.
uv run refute check-dossier dossiers/<run_id>/TIC-<id>
uv run refute check-dossier repro/repro/TIC-<id> --against dossiers/<run_id>/TIC-<id>

# Deterministic zip of a run, with its SHA-256.
uv run refute archive dossiers/<run_id>
```

Every dossier contains a `REPRODUCE.md` with the exact commands for that target. All
commands are documented in [docs/cli.md](cli.md).

</details>

## Domain packs

The engine knows nothing about any science. Each pack implements five attack pieces (a
**data adapter**, a **search**, a **gauntlet**, a **holdout strategy** and an **exporter**)
plus a claim schema, an analyzer and a calibrator ([interface](../src/refute/core/pack.py)).
Packs are discovered through Python entry points, so they can live in their own repositories.

| Pack | What it attacks | Status |
|---|---|---|
| Exoplanet transits (TESS) | Transit signals in SPOC 2-minute light curves | ![v0.1 released](https://img.shields.io/badge/-v0.1%20released-blue) self-claim FAIL ([post-mortem](../calibration/POSTMORTEM.md)) |
| Full TESS false-positive battery | Centroids, apertures, aliases, known binaries | ![v0.2 released](https://img.shields.io/badge/-v0.2%20released-blue) self-claim FAIL ([post-mortem](../calibration/v0.2/POSTMORTEM.md)) |
| Paper replication (ML) | Published results with public code and data | ![v0.3 closed](https://img.shields.io/badge/-v0.3%20closed-blue) gate `WEAKENED` ([gate record](../calibration/v0.3/main/gate/README.md)) |
| Discover pilot (TESS) | New signals in TESS light curves, through a two-stage funnel | ![v0.4 pilot closed](https://img.shields.io/badge/-v0.4%20pilot%20closed-blue) `method_status: not_validated` ([results](../calibration/v0.4/results/README.md)) |
| Stronger tests (TESS) | A battery that says INCONCLUSIVE when a test could not have failed, and attacks noise and stellar variability; its per-sector centroid test is a diagnostic only ([#200](https://github.com/klucilla/refute/issues/200)) | ![v0.5 closed, WEAKENED](https://img.shields.io/badge/-v0.5%20closed%2C%20WEAKENED-yellow) `method_status: not_validated` ([closing record](../calibration/v0.5/results/closing-record.md), [gate reviews](../calibration/v0.5/gate/)); the v0.5 line is paused since 2026-11-13 ([pause record](validation/v0.5.4/pause-record.md)) |
| Variable stars (TESS) | Eclipsing binaries and pulsating stars | ![planned](https://img.shields.io/badge/-planned-lightgrey) v0.6 |
| Mathematics | Conjectures, by verifiable counterexample search | ![planned](https://img.shields.io/badge/-planned-lightgrey) v0.7 |
| Your field | Anything with public data and falsifiable claims | ![proposals welcome](https://img.shields.io/badge/-proposals%20welcome-brightgreen) pack SDK in v1.0 |

## Refute@Home

> [!NOTE]
> **Planned for v0.8. None of this exists yet.** Today everything runs on your own machine.

Searching years of public survey data for signals, and then attacking every one of them,
is the kind of work that volunteer computing made possible for projects such as
SETI@home and Einstein@Home. The plan for Refute@Home
([scope and exit criteria](../ROADMAP.md#v08-refutehome-swarm)):

- **Work units** handed out by a lightweight coordinator to volunteer machines, each unit
  computed by **two independent workers** whose results must agree, with signed results.
- **CPU and GPU workers**, with GPU-accelerated search where it actually pays off.
- **AI-assisted triage** to prioritize what humans look at. It never decides a verdict.
- An honest evaluation of **BOINC**, the open-source platform behind SETI@home and
  Einstein@Home, against a small custom coordinator.

## Roadmap

| Phase | Focus | Status |
|---|---|---|
| v0.1 Calibration | Replicate published TESS planets, blind holdout, dossiers | ![closed, self-claim FAIL](https://img.shields.io/badge/-closed%2C%20self--claim%20FAIL-red) [release](https://github.com/klucilla/refute/releases/tag/v0.1.0) |
| v0.2 Gauntlet | Full false-positive battery, independent reviewers | ![closed, self-claim FAIL](https://img.shields.io/badge/-closed%2C%20self--claim%20FAIL-red) [release](https://github.com/klucilla/refute/releases/tag/v0.2.0) |
| v0.2.1 Gauntlet fixes | Fixes from the v0.2 post-mortem, new pre-registered calibration | ![ended, not approved](https://img.shields.io/badge/-ended%2C%20not%20approved-lightgrey) on 2026-10-27, no exit criterion met ([closing record](validation/v0.2.1/closing-2026-10-27.md)) |
| v0.3 Replicate papers | ML papers with public code and data, right of reply | ![closed, gate WEAKENED](https://img.shields.io/badge/-closed%2C%20gate%20WEAKENED-yellow) [gate record](../calibration/v0.3/main/gate/README.md) |
| v0.4 Discover | New candidates in TESS data (a pilot) | ![closed, pilot](https://img.shields.io/badge/-closed%2C%20pilot-yellow) gate `SURVIVED` on the phase's completeness; `method_status: not_validated` ([gate reviews](gates/v0.4-review.md), [release](https://github.com/klucilla/refute/releases/tag/v0.4.0)) |
| v0.5 Stronger tests | Tests that report their power; refute noise and variability (the per-sector centroid stayed a diagnostic, [#200](https://github.com/klucilla/refute/issues/200)); paired calibration against the v0.4 battery | ![closed, WEAKENED](https://img.shields.io/badge/-closed%2C%20WEAKENED-yellow) gate `WEAKENED` on the phase's completeness; `method_status: not_validated` ([gate reviews](../calibration/v0.5/gate/), [release](https://github.com/klucilla/refute/releases/tag/v0.5.0)) |
| v0.5.1 to v0.5.3 Battery corrections | Three correction rounds on the failed targets of v0.5 (synthetic eclipsing binaries that survive; planets lost to INCONCLUSIVE), by the advance rule | ![closed, not approved](https://img.shields.io/badge/-closed%2C%20not%20approved-lightgrey) no target passed or was declared infeasible ([v0.5.1](validation/v0.5.1/closing-record.md), [v0.5.2](validation/v0.5.2/closing-record.md), [v0.5.3](validation/v0.5.3/closing-record.md)) |
| v0.5.4 Information checks | Cheap checks of what blocks the failed targets, before any new estimator; not a correction round | ![closed](https://img.shields.io/badge/-closed-lightgrey) on 2026-11-13; **the v0.5 line is paused** by the maintainer's decision of that day, with no target relaxed and none declared infeasible ([pause record](validation/v0.5.4/pause-record.md)) |
| v0.6 Variable stars | Same TESS data, new science | ![planned](https://img.shields.io/badge/-planned-lightgrey) |
| v0.7 Mathematics | Counterexample search | ![planned](https://img.shields.io/badge/-planned-lightgrey) |
| v0.8 Refute@Home | Volunteer computing with double verification | ![planned](https://img.shields.io/badge/-planned-lightgrey) |
| v1.0 Stable | Stable spec, pack SDK, community packs | ![planned](https://img.shields.io/badge/-planned-lightgrey) |

One phase at a time. Phase transitions normally require evidence and an independent review; the maintainer's explicit exception for v0.2.1 → v0.3 is recorded in [ROADMAP.md](../ROADMAP.md#current-phase).

## Contributing

Refute exists to attack claims, so contributions that find weaknesses in Refute itself are as welcome as new features.

- **Attacks on Refute**, any time: lock bypasses, holdout leaks, verdicts that should not
  survive. Open an issue, or report security problems privately ([SECURITY.md](../SECURITY.md)).
- **Reproduction.** The v0.1 dossiers are in [release v0.1.0](https://github.com/klucilla/refute/releases/tag/v0.1.0): rerun them on
  your machine and report any difference.
- **Gauntlet tests** for the current phase, each with a synthetic case that passes and one
  that fails. Tests never touch the network.
- **Ideas for later phases**: new domain packs, new attacks, computation. Open an issue to
  discuss them now; pull requests for future-phase work wait for that phase. Community
  packs arrive with the pack SDK (v1.0); volunteer computing is planned for v0.8.

Start with [CONTRIBUTING.md](../CONTRIBUTING.md) and [ROADMAP.md](../ROADMAP.md): work happens only on the current phase.

## How AI is used in this project

AI agents take part in the work in this repository. A human maintainer decides.

**What the agents do**, as recorded in the repository:

- write code, tests and documentation, and propose plans, claims and run commands, in
  sessions run by the maintainer; in the repository history, commits written with an
  agent carry a `Co-Authored-By` trailer that names it, except merge commits created
  on GitHub;
- run analyses, tests and checks in those sessions, within the work the maintainer
  approved;
- review dossiers as independent reviewers, in fresh read-only sessions that never saw
  how the claim was built, with Claude as the primary reviewer
  ([reviewer protocol](reviewer-protocol.md)); the protocol also provides for a
  second reviewer from another model family (Codex) for some dossiers;
- review plans and documents as a second agent (Codex, read-only). From v0.3 on, the
  procedure records its objections, the answers and the decision taken in the pull
  request.

**What the maintainer decides:**

- every pre-registration step, lock and run of a claim;
- releases, each approved individually;
- merges, each approved individually unless covered by the limited standing approval
  recorded in [CLAUDE.md](../CLAUDE.md) ("GitHub operations");
- the work that agents carry out: they commit, push and update issues only within
  the work the maintainer approved;
- every message to the authors of a paper: agents never send email, and nothing is
  ever submitted to a scientific body by an agent;
- the machine where third-party paper code will run: a local Hyper-V VM managed through versioned scripts (scripts/vm/). Hyper-V operations use a restricted local endpoint, with each operation previewed and approved by the maintainer before execution; no third-party paper code runs until every WP6 acceptance test passes.

**What the agents never do: decide the verdict on a claim.** Claim verdicts come only
from deterministic, versioned code, with the claim and its thresholds locked before the
hidden data are revealed ("Agents propose. Deterministic tests decide."). A reviewer
raises objections; it never sets or changes a verdict. Using AI does not make a result
more or less true: the evidence is in each dossier, which can be checked with the
commands it contains.

## Code of conduct for verdicts

- Verdicts are about **claims, never about authors**. "Not reproduced" does not mean misconduct.
- Before a negative result on a paper is published, its authors get a **right of reply**
  (paper replication starts in v0.3).
- Refute **never submits** anything to scientific bodies. Any submission is made by a human.
- Out of scope: medical or diagnostic claims, and dual-use biology or chemistry.

Community participation follows the [Contributor Covenant](../CODE_OF_CONDUCT.md).

## FAQ

<details>
<summary><b>Does Refute discover planets?</b></summary>

No. In v0.1 Refute only re-examines planets and false positives that are already known, to measure
how well its attacks work. Candidate search was piloted in v0.4, and even there a signal that
survives is only a **candidate**: confirming a planet takes follow-up observations and expert vetting. A dossier
cannot be sent to ExoFOP as a community candidate: since 2026-08-19 ExoFOP accepts community
candidates only after they are published in a peer-reviewed journal (or in a Research Note of the
AAS that cites a peer-reviewed methodology), and only with its approval
([guidelines](https://exofop.ipac.caltech.edu/tess/candidate_help.php)). Each dossier's `export/`
sheet only gathers the parameters a person would need for that later step. Refute never submits
anything; the planned publication path is tracked in
[klucilla/refute#18](https://github.com/klucilla/refute/issues/18).

</details>

<details>
<summary><b>Is this SETI@home?</b></summary>

No. Refute@Home (planned for v0.8) is inspired by volunteer computing projects such as SETI@home and
Einstein@Home, and BOINC, the platform behind them, is one of the options we will evaluate. Refute
does not search for extraterrestrial intelligence, and no volunteer network exists yet: today
everything runs on your own machine.

</details>

<details>
<summary><b>Why not just trust the AI?</b></summary>

Because an agent that wants to find something usually finds it. In Refute, agents may propose claims
and write code, but the verdict comes only from deterministic, versioned tests whose thresholds were
locked before the data were seen. The blind holdout fits the orbit without the hidden year. After
one unlogged detrending step, it reads the hidden year only in registered spans and logs every
such read ("The idea in 30 seconds" lists them). In v0.4 claims the holdout is a diagnostic and
never changes the verdict. Every dossier
is built to be rerun with the commands it contains, and `refute check-dossier` compares the results.

</details>

## Citation

If you use Refute, please cite it via [CITATION.cff](../CITATION.cff) (GitHub's "Cite this repository" button):

```bibtex
@software{refute,
  author  = {Lucilla, Klauber},
  title   = {Refute: find signals, try to kill them, keep what survives},
  version = {0.5.0},
  year    = {2026},
  url     = {https://github.com/klucilla/refute},
  doi     = {10.5281/zenodo.23301000},
  license = {Apache-2.0}
}
```

The releases are archived on Zenodo. The concept DOI
[10.5281/zenodo.23301000](https://doi.org/10.5281/zenodo.23301000) covers all versions;
version 0.5.0 is [10.5281/zenodo.24397840](https://doi.org/10.5281/zenodo.24397840), and version 0.4.0 is
[10.5281/zenodo.23905113](https://doi.org/10.5281/zenodo.23905113).

The v0.4 pilot's data have their own records: the five stage-2 dossiers,
[doi:10.5281/zenodo.23898648](https://doi.org/10.5281/zenodo.23898648), and the reproduction
inputs, [doi:10.5281/zenodo.23874043](https://doi.org/10.5281/zenodo.23874043).

## Data and acknowledgments

Refute stands on public data and open-source software. The texts below are the
acknowledgment and citation requests of each source, copied verbatim from the official
pages listed (retrieved 2026-10-07; whitespace and line wrapping normalized).

<details>
<summary><b>Official acknowledgment texts</b></summary>

**TESS mission** (light curves): <https://heasarc.gsfc.nasa.gov/docs/tess/publications.html>

> This paper includes data collected by the TESS mission. Funding for the TESS mission is
> provided by the NASA's Science Mission Directorate.

**MAST** (TESS data archive): <https://archive.stsci.edu/publishing/mission-acknowledgements>

> This paper includes data collected with the TESS mission, obtained from the MAST data
> archive at the Space Telescope Science Institute (STScI). Funding for US Institutions for
> the TESS mission is provided by the NASA Explorer Program. STScI is operated by the
> Association of Universities for Research in Astronomy, Inc., under NASA contract
> NAS5–26555.

**NASA Exoplanet Archive** (published planet parameters):
<https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html>

> This research has made use of the NASA Exoplanet Archive, which is operated by the
> California Institute of Technology, under contract with the National Aeronautics and
> Space Administration under the Exoplanet Exploration Program.

The Archive also asks to cite Christiansen et al. (2025),
[doi:10.3847/PSJ/ade3c2](https://doi.org/10.3847/PSJ/ade3c2), and to acknowledge directly
any specific literature reference whose data you use. Each calibration target keeps its
reference in [`calibration/targets.yaml`](../calibration/targets.yaml); the references of the values
used by the v0.4 and v0.5 planet targets are in
[`calibration/v0.4/inputs-references/`](../calibration/v0.4/inputs-references/) and
[`calibration/v0.5/inputs-references/`](../calibration/v0.5/inputs-references/).

**ExoFOP** (TOI dispositions): <https://exofop.ipac.caltech.edu/tess/>

> This research has made use of the Exoplanet Follow-up Observation Program (ExoFOP; DOI:
> 10.26134/ExoFOP5) website, which is operated by the California Institute of Technology,
> under contract with the National Aeronautics and Space Administration under the Exoplanet
> Exploration Program.

**Lightkurve** (TESS data access): <https://lightkurve.github.io/lightkurve/about/citing.html>

> This research made use of Lightkurve, a Python package for Kepler and TESS data analysis
> (Lightkurve Collaboration, 2018).

Reference: [2018ascl.soft12013L](https://ui.adsabs.harvard.edu/abs/2018ascl.soft12013L).

**Astropy** (Box Least Squares, constants): <https://www.astropy.org/acknowledging.html>

```latex
This work made use of Astropy: \footnote{https://www.astropy.org} a community-developed core Python package and an ecosystem of tools and resources for astronomy \citep{astropy:2013, astropy:2018, astropy:2022}.
```

References: [doi:10.1051/0004-6361/201322068](https://doi.org/10.1051/0004-6361/201322068),
[doi:10.3847/1538-3881/aabc4f](https://doi.org/10.3847/1538-3881/aabc4f),
[doi:10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74).

**Astroquery** (TESS Input Catalog queries): <https://astroquery.readthedocs.io/en/latest/>.
The documentation asks:

> If you use astroquery, please cite the paper Ginsburg, Sipőcz, Brasseur et al 2019.

Reference: [2019AJ....157...98G](https://ui.adsabs.harvard.edu/abs/2019AJ....157...98G),
[doi:10.3847/1538-3881/aafc33](https://doi.org/10.3847/1538-3881/aafc33) (from astroquery's
[CITATION file](https://github.com/astropy/astroquery/blob/main/astroquery/CITATION)).

**TESS Input Catalog** (stellar parameters and nearby stars, queried from MAST through
astroquery): Stassun et al. (2019), The Revised TESS Input Catalog and Candidate Target List,
AJ 158, 138, [doi:10.3847/1538-3881/ab3467](https://doi.org/10.3847/1538-3881/ab3467)
(retrieved 2026-11-03). Source record: [docs/sources/tic-credit-2026-11-03.md](sources/tic-credit-2026-11-03.md).

**Gaia DR3** (eclipsing-binary candidates, from v0.2): credit and citation instructions
<https://gea.esac.esa.int/archive/documentation/GDR3/Miscellaneous/sec_credit_and_citation_instructions/> (retrieved 2026-10-08)

> This work has made use of data from the European Space Agency (ESA) mission Gaia
> (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis
> Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for
> the DPAC has been provided by national institutions, in particular the institutions
> participating in the Gaia Multilateral Agreement.

The same page asks to cite the Gaia mission paper and the Gaia DR3 release paper:
Gaia Collaboration, Prusti et al. (2016), The Gaia mission, A&A 595, A1,
[doi:10.1051/0004-6361/201629272](https://doi.org/10.1051/0004-6361/201629272);
Gaia Collaboration, Vallenari et al. (2023), Gaia Data Release 3: Summary of the
content and survey properties, A&A 674, A1,
[doi:10.1051/0004-6361/202243940](https://doi.org/10.1051/0004-6361/202243940).
The eclipsing-binary table is described in Mowlavi et al. (2023), Gaia Data Release 3:
The first Gaia catalogue of eclipsing-binary candidates, A&A 674, A16,
[doi:10.1051/0004-6361/202245330](https://doi.org/10.1051/0004-6361/202245330).
Gaia data are distributed under the
[CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/) license
(<https://www.cosmos.esa.int/web/gaia-users/license>, retrieved 2026-10-08), with
credit to ESA/Gaia/DPAC; files in this repository and its releases that contain
Gaia rows keep that license, not Apache-2.0.

**TESS Eclipsing Binary catalog** (from v0.2): Prsa et al. (2022), TESS Eclipsing
Binary Stars. I. Short-cadence Observations of 4584 Eclipsing Binaries in Sectors
1-26, ApJS 258, 16,
[doi:10.3847/1538-4365/ac324a](https://doi.org/10.3847/1538-4365/ac324a), retrieved
through VizieR (table J/ApJS/258/16/tess-ebs,
[doi:10.26093/cds/vizier.22580016](https://doi.org/10.26093/cds/vizier.22580016)) on
2026-10-09 (UTC). The CDS asks (<https://cds.unistra.fr/vizier-org/licences_vizier.html>,
retrieved 2026-10-08):

> This research has made use of the VizieR catalogue access tool, CDS, Strasbourg,
> France (DOI : 10.26093/cds/vizier). The original description of the VizieR service was
> published in 2000, A&AS 143, 23

Refute also builds on NumPy, Matplotlib, pydantic, Typer and PyYAML.

</details>

Refute is not affiliated with or endorsed by NASA, STScI, Caltech/IPAC, ESA, CDS or any of the projects above.
All artwork in this repository is original ([docs/assets/build_assets.py](assets/build_assets.py)).

## License

The code is licensed under [Apache-2.0](../LICENSE).

Some data files are not code and keep the terms of their sources; no single license covers the
repository's data. Every third-party data file of the repository, in all phases, is listed with
the record that states its terms in [docs/third-party-data.md](third-party-data.md). The
records are [calibration/DATA_LICENSE.md](../calibration/DATA_LICENSE.md) (content no phase record
covered, such as the v0.1 and v0.2 pool snapshots), [calibration/v0.2/eb_snapshot/DATA_LICENSE.md](../calibration/v0.2/eb_snapshot/DATA_LICENSE.md),
[calibration/v0.4/DATA_LICENSE.md](../calibration/v0.4/DATA_LICENSE.md) with its
[addendum](../calibration/v0.4/DATA_LICENSE-addendum-2026-11-06.md), and
[calibration/v0.5/DATA_LICENSE.md](../calibration/v0.5/DATA_LICENSE.md).

The input tables of the calibrations and the pilot (sources read on 2026-11-06:
[docs/sources/third-party-data-2026-11-06.md](sources/third-party-data-2026-11-06.md)):

| Data | Terms |
|---|---|
| ExoFOP-TESS TOI table (whole, with its `Comments` column): `calibration/pool_snapshot/`, `calibration/v0.2/pool_snapshot/`, `calibration/v0.4/inputs/`, `calibration/v0.5/inputs/`; and the community candidate table (CTOI, whole): `calibration/v0.4/inputs/ctoi.csv` | no formal license stated; ExoFOP asks for its standard acknowledgment (DOI [10.26134/ExoFOP5](https://doi.org/10.26134/ExoFOP5)) and a citation of the article behind any published value ([policy](https://exofop.ipac.caltech.edu/tess/pcp.php)); data supplied by a user remain theirs. Redistributed on the maintainer's acceptance of 2026-11-01, extended to the whole TOI table and the whole CTOI table on 2026-11-06 |
| NASA Exoplanet Archive, Planetary Systems Composite Parameters (`pscomppars`): the same folders, and the references of the values used by the v0.4 and v0.5 planet targets in `calibration/v0.4/inputs-references/` and `calibration/v0.5/inputs-references/` | no formal license stated on the archive's [acknowledgment page](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html); it asks for its acknowledgment, a citation of Christiansen et al. (2025), [doi:10.3847/PSJ/ade3c2](https://doi.org/10.3847/PSJ/ade3c2), and of the literature reference of each value used |
| TESS target lists page (TESS Science Office, MIT): `calibration/v0.4/inputs/` and `calibration/v0.5/inputs/target_lists.html` | **unconfirmed as of 2026-11-06**: the [page](https://tess.mit.edu/public/target_lists/target_lists.html) states no terms; credit the TESS Science Office (MIT) |

The catalogs of eclipsing binaries:

| Data | Terms |
|---|---|
| Gaia DR3 rows: `calibration/v0.2/eb_catalog.csv` (written by the v0.2 selection), the same file of `calibration/v0.4/` and `calibration/v0.5/`, and the Gaia snapshot `gaia_dr3_vari_eclipsing_binary.csv` published as a release asset | [CC BY-NC 3.0 IGO](https://creativecommons.org/licenses/by-nc/3.0/igo/): non-commercial use, with credit to ESA/Gaia/DPAC |
| TESS-EB catalog (Prsa et al. 2022) | **not redistributed**, as a precaution (a conflict between the publisher's and the CDS's terms is not demonstrated by the sources checked on 2026-10-10; an earlier statement about the CDS terms was withdrawn as unconfirmed, see [erratum E1](../calibration/v0.2/ERRATA.md)). The repository keeps the download script, URL, date and SHA-256, and identifiers in `eb_catalog.csv`; besides these, it contains the 4 TESS-EB periods quoted in four review reports of the v0.2 calibration and the record of the search for TESS-EB values (see "Search record" in [DATA_LICENSE.md](../calibration/v0.2/eb_snapshot/DATA_LICENSE.md)). The file is downloaded and its hash checked on every run. Four records appear, with citation, in the v0.2 calibration dossiers, which were published with [release v0.2.0](https://github.com/klucilla/refute/releases/tag/v0.2.0) on 2026-10-11. |

**The v0.4 pilot's dossiers and reproduction archives** (the Zenodo records
[10.5281/zenodo.23898648](https://doi.org/10.5281/zenodo.23898648) and
[10.5281/zenodo.23874043](https://doi.org/10.5281/zenodo.23874043)) hold third-party values
under per-component terms: Gaia DR3 rows (CC BY-NC 3.0 IGO), TESS-EB records (CC BY 4.0) and
TOI values from ExoFOP (no formal license stated; accepted with the acknowledgment). This is an
exception to the rule above, restricted to v0.4 by the maintainer's decision of 2026-11-01.
Terms, credits and sources: [calibration/v0.4/DATA_LICENSE.md](../calibration/v0.4/DATA_LICENSE.md)
and [its sources](../calibration/v0.4/sources/data-licenses-2026-11-01.md).

> **Correction (decided 2026-10-10, applied 2026-10-11).** Until 2026-10-11 this table
> said that the CDS gives TESS-EB CC BY-NC terms with a link to BY-NC-ND. That
> statement, added in `16e880d`, could not be confirmed and is withdrawn; see
> [erratum E1](../calibration/v0.2/ERRATA.md).
