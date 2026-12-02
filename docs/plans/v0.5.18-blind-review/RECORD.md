# v0.5.18 blind review of the F1 correction 5 specification: record

Labels: `exploratory`, `method_status: not_validated`. Block CY, step 2 (#218).

The review charter §7 calls for and OPEN-V0518 item 6(a) authorizes (#218, comment 7349746522): one
fresh read-only Fable session, run by the adviser, of the specification before the measurement.
The files here are byte-for-byte copies, checked by SHA-256 after copying. The `.cache` origins
were deleted only after the committed copies checked.

| | |
| --- | --- |
| Reviewed commit | `60edeb47c4d7b9b633a07a51cb25fd24bb441b93` |
| Prompt | [`prompt.md`](prompt.md), 6,521 bytes, SHA-256 `fcf63dc2911cac3084249550358c8bfbd0f3176815b9c70414ebdbed308447bd` (block CX's package) |
| Manifest | [`MANIFEST.json`](MANIFEST.json), 5,023 bytes, SHA-256 `d16a55b0b59f3bf7d62b0d49a25a4d5cec7f5ff7c4ca2035f86b992a5f0b9e3c`: the commit and the 30 files' SHA-256 |
| Answer, unchanged | [`answer.md`](answer.md), 23,878 bytes, SHA-256 `4c13a54d14de9893248cdbb3a2b2801a05b94a1849b40d52bfcebf974bdaf7c2` |
| Model | Fable, run by the adviser |
| Thread ID | unavailable (not given to the agent) |
| Usage | about 311,000 tokens, as the maintainer reports it (AMEND-V0518-1); exact counts unavailable |
| Verdict | `APPROVABLE_WITH_CHANGES`, with two blocking items (B1, B2) |

The answer states that all 30 files matched the manifest and that the oracle's 26 tests passed
(JUnit XML written outside the checkout).

## Disposition (AMEND-V0518-1, item 1)

- **B1** (the pseudo-inverse self-check's absolute tolerance) and **B2** (§9's full replacement):
  applied verbatim in one dated revision of the specification, with the oracle's two lines and the
  given test.
- **Non-blocking items 1 and 2** (V / true Var(c) per case in the synthetic cells; the self-check
  tolerances stated in §7): adopted.
- **Non-blocking items 3 to 6:** recorded here, not adopted:
  - 3: extend the trend reproduction check to the sample cadences under AM2;
  - 4: where "numerical failure" falls in §7's order (a NaN time under AM2);
  - 5: compare records with a tolerance across platforms;
  - 6: `spectral_negative_fraction` is not a quality flag.

## Process deviations the reviewer declared (answer, "Process notes")

1. **Scratch files outside the checkout:** six scripts and a JUnit file in a work folder outside
   the checkout. The instruction allowed only the answer file. Nothing was written in the
   checkout.
2. **A partial calculation:** one script finished two of its five noise scenarios (τ = 6 h and
   1 h at RMS 1e-3). The others are not reported.
3. **PDFs not re-read:** the two PDFs §11 cites could not be opened. The weights and Pont's
   equations are as the reviewer remembers them, not checked that day.
4. **The test command adapted:** `PYTHONPATH=src python3 -B -m pytest -p no:cacheprovider -o
   addopts="" tests/test_v0518_f1c5.py`, not the prompt's literal command.

## Known results added by this review

Question 5's forecast is now a known result. It comes from the reviewer's deterministic
calculations only, with no draw, no binding stream and no rejection counted. Any later
pre-registration cites it. The forecast:
- correction 5 is likely to pass W and R6, is uncertain in R6 + S1, and is most likely to fail
  R6 + S2 on the null gate, through Σ̂'s one-sector scatter;
- the binding cells (no detrend) are unlikely to be informative about Panel R;
- `met, non-discriminating` is the expected outcome, "or both failing R6 + S2 alike" (the answer,
  lines 301–304; the alternative added in block DA, errata).

A design change made in response to it would be a post-forecast change and must be declared as
one. AMEND-V0518-1 records the forecast as known when the amendment was written.
