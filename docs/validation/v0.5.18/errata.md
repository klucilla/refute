# v0.5.18 errata log

Append-only (Process diet 2, item 5): each entry is dated and gives the source commit, the
correction and its impact. Working exploratory reports are corrected in place with an entry here;
approved, published, locked or hashed records get a separate dated correction file instead.

- **2026-12-02, block CY (AMEND-V0518-1, item 1).** Source: the specification, oracle and tests at
  `60edeb47`. Correction: the pseudo-inverse self-check's absolute tolerance 1e-15 → 1e-12 (the
  blind review's B1; at 1e-15 it reported a false oracle defect on quiet curves under AM2), with
  the reviewer's test; §9 replaced by the review's B2 (signs and four limits added); §7 states the
  self-check tolerances, §8 the per-case V / Var(c) of the synthetic cells. Impact: no measurement
  of this phase existed; the binding cells (no detrend) are unaffected by B1; NR-R5 and R6-dt
  (AM2) would otherwise have lost rows to the false self-check. Record:
  [`docs/plans/v0.5.18-blind-review/`](../../plans/v0.5.18-blind-review/RECORD.md).
- **2026-12-02, block CY (Codex round 4).** Source: the D1 record (revision 1) and its tools at
  `d35787d5`. Correction, with Codex's texts: NR-R5 (a missing expected count is a Stage A gap;
  Stage B uses Stage A's verified arrays; worker failures are gaps; the baseline column comes from
  Stage A; a non-evaluable row's lost reason is its recorded reason); the harness (true variance per
  arm; baseline R1 on every baseline-assessed red row with the geometry's q; the tally counts
  invariance and identity failures); sizing (the 80 % applies to the total spend; only the timing
  output matching its 20-worker receipt is frozen); the launcher (`timing-1` and `nrr5-1` only with
  20 workers outside business hours; `nrr5-1` after `timing-1`; NR-R5's timeout 1,500 s; the disk
  allowance passed to the meter; `geometry-1`'s pin on the functions it ran); the record's sign
  wording, N1/R1 upper bounds and R6-dt texts. Impact: no run that counts existed; `seeds-1` and
  `geometry-1` (non-binding, deterministic) used no changed code (the geometry pin is tested on
  the current file).
- **2026-12-02, block CY (Codex round 5).** Source: `706a7e76`. Correction, with Codex's texts:
  one worker-count snapshot for night launches; `geometry-1`'s pin replaced by the receipt-checked
  complete module AST (only `occurrence` and `tally` bodies exempt, `arm_variances` and its helper
  `cell_quadratic` added undecorated; `seeds.py` pinned); NR-R5's expected counts keep the whole
  per-star record, `submit()` failures are gaps, a Stage B curve-hash difference raises into a gap;
  S1's true variance uses the lifted covariance; a failed invariant sets `joint_pass` to None and a
  failed identity sets that version's `r1_red_pass` to None (`unresolved`). Impact: no run that
  counts existed; the pin holds on the current file (tested).
- **2026-12-02, block CY (Codex round 6).** Source: `0e099858`. Correction: the pin's additions
  must also have no type parameters and only literal defaults (Codex's two lines). Impact: none on
  any record; the pin holds on the current file (tested).
- **2026-12-02, block CY (D1 revision 2).** Source: the D1 record at `8ae6578b` and `timing-1`'s
  output at `edbc12cd`. Correction: none to revision 1's text; section 10 added with the frozen
  numbers (`d1/frozen.json`) and a statement of how revision 1's stops apply to them, written after
  `timing-1`'s result and the projection were known (binding 181.32 CPU-h, above the cap; NR-R5 fits
  one batch). Impact: no binding run; NR-R5 is not affected by the binding projection under
  OPEN-V0518 item 4, charter section 9 and AMEND-V0518-1 items 2 and 3 (to be checked by Codex
  before `nrr5-1`).
- **2026-12-02, block CY (Codex round 7).** Source: the D1 record at `41f1c97e`. Correction: section
  9's bullet "a projection that does not fit." replaced by Codex's text ("a projection that does
  not fit the run about to launch. Carry §4's over-cap projection in the stop report after NR-R5 and
  D1's timing (AMEND-V0518-1, item 3)."), a clarification written after the binding projection
  (above the cap) was known. Codex's verdict: `PROCEED_NRR5`, governed by AMEND-V0518-1 item 3.
  Impact: none on any threshold, case list or number; no binding run; NR-R5 runs once.
- **2026-12-02, block CY (Codex round 8).** Source: `nrr5/gap-1.md` at `373b0b12`. Correction, with
  Codex's texts: what reaching line 448 proves (no recorded Stage A gap; one Stage B entry per star,
  possibly a worker-failure entry); "no case was scored twice with correction 5" (Stage B recomputed
  the embedded F1); the proposed recount is an artifact recount that cannot recover the original
  Stage B inclusion set or controller-side gaps; it is verification, and still needs the
  maintainer's approval past the gap stop. Impact: none on any record value; nothing was run.
- **2026-12-02, block CZ (Codex round 9).** Source: the recount tool at `f72ca5bc`, before it ran.
  Correction, with Codex's texts: seq 5's receipt (single launch, exit 1, the two tool hashes) is
  verified before any per-star artifact is read or the aggregation modules are imported, in the
  launcher before its `before` line and again in the tool; the eligibility rule is replaced (valid
  unique rows; missing Stage B keys equal the input SHA-256 gap keys; embedded-baseline gaps need a
  present row; incomplete or count-mismatched Stage A rows excluded from the baseline and reported;
  artifact eligibility does not establish inclusion in the original controller report); integrity
  failures after launch are exit 3 with no aggregate; four tests added (37 pass with the D1 tools'
  tests). Not returned to Codex: the block allots one round (9 of 10). Impact: none on any record;
  the recount had not run.
- **2026-12-02, block DA (the round's final Codex review, on `e1c7bbf1`).** Corrections and
  disclosures, none changing a number, threshold, case list or verdict:
  - this log: `e2a37129` replaced the placeholder line "(No entry yet.)" with the first entry; no
    substantive entry has been altered since (all later changes are appends);
  - the specification: `46d564e8`, after the toy look of run-log seq 1, changed the Bartlett
    bandwidth B from N_a + 1 to N_a and excluded the fallback cadences from AM2's sample; the
    Status discloses only the choice the look informed (disclosed in the report);
  - Codex round 9's fix changed the recount's eligibility and the order of its evidence checks,
    which under the Process diet goes back to Codex; `recount-1` (seq 6) was launched before any
    follow-up (a process deviation, in the report);
  - the D1 record, §4: the per-case V / true Var(c) and its cell summaries are requirements of the
    unrun measurement; the committed `tools/sim18.py` emits neither (a sentence added); §10: "are
    unchanged" qualified as true at `41f1c97e`, with the clarification of `a5d979e4`;
  - the blind review's `RECORD.md`: the forecast's alternative "or both failing R6 + S2 alike"
    (the answer, lines 301–304) added beside `met, non-discriminating`;
  - the tests (CI red on `main`, found in block DA): `tests/test_v0518_f1c5.py` checks each
    pseudo-inverse with the oracle's `PINV_ATOL` (1e-12, the blind review's B1) instead of 1e-15,
    which failed intermittently on CI's Windows runner; `tests/test_v0518_d1_tools.py` and
    `tests/test_v0518_recount.py` skip off Windows, since `tools/runlog18.py` imports the
    Windows-only `jobrun`. `cy_texts.py`'s proof of block CY (`applied-proof-r3.json`) replayed the
    test file's bytes at that revision and is not affected. Impact: no tool, record or result.
- **2026-12-02, block DA (the check of the final review's fixes, on `42e0a7c3`).** `ROADMAP.md`'s
  opening terms on caps and NR-R5 marked as superseded by amendment 1; the report's residual
  covariance sentence made exact (Codex's text); `nrr5/gap-1.md` gained an "Archive" section (the
  run folder archived to the Drive, checked against its manifest, then deleted locally), since its
  "kept unchanged" no longer describes the project folder. Not applied: moving `runlog18.py`'s
  `import jobrun` (the run log's receipts record that file's bytes). Impact: none on any number.
- **2026-12-02, block DB (CLOSE-V0518, item 6).** The report is approved at `96776473` and is not
  edited. Its corrections are in the separate dated file
  [`docs/reports/v0.5.18-report-correction-2026-12-02.md`](../../reports/v0.5.18-report-correction-2026-12-02.md):
  - NR-R5 beside Panel R's registered rule;
  - the projection with phi = 1;
  - the deleted paths;
  - `sim18.py`'s missing V / Var(c).

  The 120 per-star records of `runs/0005` are committed under `nrr5/runs-0005/nrr5-stars/`, each
  checked against `nrr5/run-0005-manifest.json`. Impact: none on any number, record value or
  verdict.
