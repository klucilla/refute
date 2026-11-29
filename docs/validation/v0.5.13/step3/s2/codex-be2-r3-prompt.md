# Codex, BE2 round 3 (the last): the corrections of round 2, the manifest and the freeze

Same rules: read only; do not run the freeze, the run, the decision, any test or pytest, or
anything that builds or scores an S2 case; do not open anything under
`K:\Meu Drive\Pessoal\Segurança`; no network. This is the last round BE2 allows: a blocking
finding here is a stop.

## The corrections of your round 2 (now committed, with the tools, in HEAD)

1. **Finding 2:** the manifest records every record by its committed blob (`rec_sha`, `git show
   HEAD:<path>`; `sha256_rule` in the binding), and the XMLs also by the bytes as written
   (`sha256_as_written`, which BE1's and AZ1's own hashes refer to); `exception_problems`
   parses `commit <hex>` and `run <digits>` from the title and compares the full run id.
2. **Finding 3:** the meter's command line is split with `CommandLineToArgvW`
   (`split_cmdline`), and `launcher_cmdline_problems` requires the arguments after
   `launch_v8.py` to be exactly `[<the run unit's spec>]`, with only interpreter options
   before the script; any option, abbreviated (`--app=`), empty or not, is refused.
3. **Finding 5:** `ci_evidence.py` runs with `-X pycache_prefix=<the run's prefix>`, and
   `scripts/ci_plan.py` and `scripts/ci_shard.py` are in `CODE` (`code_sha256`).
4. Also: before any case is built, the freeze requires every file it reads or pins (the
   catalogue's records, `CODE`, the correction, the adoption, the test seeds, Part S's tool,
   the approved patch, revision 4) committed and clean; the run and decision units are in
   `CODE`, so their argv, env, reserve and timeout are pinned. The run unit's reserve is now
   10,000 CPU-s: revision 4, section 7 projects S2's run at about 2,600 to 7,700 CPU-s (36,000
   cases at 71 to 212 ms); at 10 workers the upper end is about 13 minutes, inside the 25-minute
   cutoff and the 1,800 s timeout. The manifest records this under `single_use`.

Tests: 18 of 18 through the meter (do not run them).

## The freeze (run once through `launch_v8.py`, unit `s3-synth2-freeze`, 526.5 CPU-s)

- **stdout:** `.cache/v0513/runs/s3-synth2-freeze__a68910cd882d/stdout.txt`:
  36,000 cases, 0 collisions, 0 duplicates, no overlapping range, 0 prior seeds inside S2's
  range, catalogue counts 36,000 / 6,000 / 13,200, `cap_ok` true, explorations rebuilt
  9,100 / 9,100 / 31,200 cases, no binding problem, `ok` true.
- **The manifest:** `docs/validation/v0.5.13/manifests/s3-manifest-s2.json` (uncommitted;
  3,026,628 bytes, SHA-256 `3b2c065ee869cbd509125dce7f7ab01ade259e3073f877a91b485e3424787ebd`),
  and the tool diff `docs/validation/v0.5.13/step3/s2/s3-synth2-vs-s3-synth.diff`.

## What to check

1. The round-2 corrections, and anything they broke.
2. The manifest: the seeds and their range, the disjointness record (including
   228,000,000 to 228,003,999), the catalogue counts, the cap check (1 in every B6 case, 0 in
   every U case, by cell), the binding (revision 4's SHA-256, `774ce6e8`, AY0, AY2 with AZ1's
   exception, BE1's JUnit), the earlier attempts (Part S, AU3, AV1), the four limits in revision
   4's words, `single_use`, and `code_sha256` (equal to the committed files).
3. Whether S2, as now frozen and as the run would launch, is single-use, with no F1 call before
   the marker, and whether anything here is a rerun or needs an unapproved procedure.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings, each
blocking or not, with file and line.
