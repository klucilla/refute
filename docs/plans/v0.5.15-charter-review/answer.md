NOT_APPROVABLE

1. **blocking** — `docs/plans/v0.5.15-charter.md:19–26,43–46,59–64` leaves the battery and scenario list open after approval. `synthetic.py:714–716,757–763` distinguishes the plain fast plan from the v0.5 battery. Replace lines 25–26, 43–46 and 63–64, respectively:

   > The `src/` diff may only wire the CLI to existing synthetic generation and analysis, render their outputs, and check expectations. Preserve existing search, tests, thresholds, coverage, classification, generators and lock verification.
   >
   > Both demo reports identify the executed `fast_plan_dict()` plan and say `exploratory`, synthetic demonstration, and `method_status: not_validated`. A v0.5-line battery requires prior charter amendment and carries its applicable limits label.
   >
   > update to make the demo pass. Apply the word test in section 4. A timing miss fails the demo criterion.

2. **blocking** — `docs/plans/v0.5.15-charter.md:34–40,92–94` contradicts the required synthetic measurements and logs only timing runs. `CLAUDE.md:119–137,138–142` covers recorded synthetic cases, failed attempts and corrections. Replace lines 34–40 and 92–94, respectively:

   > Generate synthetic light curves in memory using fixed demo cases and seeds. Their outputs illustrate software behavior. Showcase values come only from already published v0.5.6 records, cited by repository path and committed-blob SHA-256. No real inputs, archives, reserved data, new scientific results, locks or calibration. Before re-emitting a recorded case outcome, stop for issue approval of the reason and exact procedure.
   >
   > Keep one phase report linking the append-only `docs/validation/v0.5.15/run-log.jsonl`. For each standalone phase run emitting case outcomes, log machine timestamp, question and choices before launch, then provenance, coverage and all outcomes, including failures and abandoned attempts. Apply Process diet 2 item 5 to errata and corrections.

3. **blocking** — `docs/plans/v0.5.15-charter.md:30–31,47–52` permits misleading verification from current `main` and bans the published stratum’s name. The label is correct. See `src/refute/core/codehash.py:3–8`, `src/refute/core/lock.py:582–589`, and `docs/reports/v0.5.6-report.md:5–14,93–124,133–161`. Replace lines 30–31 and 49–52, respectively:

   > Optional verification uses `uv run --frozen refute verify calibration/v0.5.6/claim.yaml` from the historical lock checkout `fdd87e7`. It checks the lock.
   >
   > Cover matched events, agreement with TFOPWG, stratum differences, both INCONCLUSIVE counts and the sample-only interpretation. Zero tolerance for claiming a confirmed discovery or method validation because neither is established. Test the proposal’s forbidden words in demo output. The showcase may quote “confirmed planets” as the published stratum name.

4. **blocking** — `docs/plans/v0.5.15-charter.md:54–57,67–74` charges routine tooling and makes full CI a separate exit condition. See `CLAUDE.md:64–68` and `ROADMAP.md:20–26`. Replace the caps and exit criteria:

   > Scientific executions only: 3 CPU-h, 0 GB downloads, 2 GB peak disk. No caps ledger. The maintainer records any cap raise in #218 before the covered work.
   >
   > 1. Demo on `main` meets section 6. Record the tested SHA, elapsed time and evidence for each check. If unmet, record each failed or unrun check, omit the command from the README, and continue the showcase.
   > 2. The page and README accurately present the published result and its limits. Record draft SHAs, source-check results and the public-text approval. If unmet, record the failed checks, retain unpublished drafts, and continue the demo.

5. **blocking** — `docs/plans/v0.5.15-charter.md:85–98` omits operational consequences required by `CLAUDE.md:57–63,102–110` and `ROADMAP.md:51–74`. Add to sections 9 and 11, respectively:

   > Stop at 20 budgeted rounds. Standing reviews remain mandatory. Retain every fresh gate review. A `REFUTED` gate closes nothing.
   >
   > At expiry stop execution and record each criterion as met, failed or not run. Extensions require a reason and new deadline recorded before expiry. Only the maintainer records closure under the advance rule. No automatic rescue round.

6. **non-blocking** — The 105-line draft meets the length cap, asks a bounded question, keeps both failure branches independent, and places approval and the reviewed first `src/` commit at stops. The lanes remain on hold. `docs/plans/v0.5.15-charter.md:3–16,66–83,105`; `docs/plans/process-diet-3-impl/hold-comment-7311276904.md:3–6`.

