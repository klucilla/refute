# Step 3 (#224), BF2: the screening manifest's projection does not fit (a stop)

Labels: `exploratory`, `method_status: not_validated`. This is a projection from recorded costs, not a measurement.

## What happened
1. **First freeze.** BF2's first freeze (unit `s3-screen-manifest-r5`, attempt `aa4af0054ccb…`) passed its binding checks and projected a CPU high end of 8,789.1 CPU-s. That fit the 9,345.9 CPU-s left after reserves.
2. **Codex, BF3 round 1** (`codex-bf3-r1-answer.md`, item 4, blocking, tool-only): that high end was not conservative enough.
   - Routine units were taken at 7 CPU-s and 5 MB each, while a Codex round costs 50 MB and about 15 CPU-s.
   - Rereads of the panel's curves were left out.
   - The meter's reservations were left out.
   - The 4 MB per product was not enforced.
3. **The fix** (commit after round 1):
   - the routine units are counted per phase to the panel, each at the highest metered CPU of its last 20 runs and at its declared inbound estimate;
   - the 40 panel curves are counted again;
   - the reservations are checked;
   - the 4 MB bound is enforced by `fetch`.
4. **Second freeze.** It ran once more, as the unit's declared `checker` retry with its reason recorded in the journal (attempt `32bc455a9cb2…`). It refused, writing no manifest, because the high end does not fit.

## The numbers of the refused projection
From the run's stderr, `.cache/v0513/runs/s3-screen-manifest-r5__32bc455a9cb2/stderr.txt`.

**The ledger at the freeze:** 24,903.525 CPU-s and 6,052,437,972 bytes charged.

**CPU (low to high, CPU-s):**

| Item | Low | High |
| --- | ---: | ---: |
| Screening (reads, masks, activity) | 100.0 | 300.0 |
| Sizing | 100.0 | 300.0 |
| Detrending (8,040 × 94.5 ms; high × 3) | 760.0 | 2,280.1 |
| Panel F1 (8,040 × the corrected F1; high × 3 at S2's 172.8 ms per case) | 579.0 | 4,169.0 |
| Manifest R freeze and selection log | 300.0 | 900.0 |
| Routine units, BF3's rest | 529.5 | 1,058.9 |
| Routine units, the screening | 87.2 | 174.4 |
| Routine units, manifest R | 1,001.0 | 2,002.1 |
| Routine units, the panel | 59.4 | 118.9 |
| **Total** | **3,516.2** | **11,303.4** |

The pytest unit's highest recent run is 210.4 CPU-s, an earlier suite run, and it is counted for all 12 planned pytest units.

**Against the cap:** 43,200 − 24,903.5 − 9,000 of reserves leaves **9,296.5 CPU-s**, so the high end does **not** fit (by 2,006.9). The low end fits.

**Downloads (high):**

| Item | Bytes |
| --- | ---: |
| MAST: 123 screened products × 4,000,000 | 492,000,000 |
| MAST: 40 panel curves read again | 160,000,000 |
| Routine units: BF3's rest | 158,000,000 |
| Routine units: the screening | 75,000,000 |
| Routine units: manifest R | 222,000,000 |
| Routine units: the panel | 64,000,000 |
| **Total** | **1,171,000,000** |

**Against the cap, under the two readings of amendment 8, section 2** (its two readings of the 10 % slack):
- **Below 90 % of 8 GB:** the room is 1,147,562,028 bytes, so it does **not** fit (by about 23.4 MB). This is the reading the tool applied.
- **The projection plus 10 % within 8 GB:** 6,052.4 + 1.1 × 1,171 = 7,340.5 MB ≤ 8,000 MB, so it fits.

**The meter's reservations** fit on top of the high end:
- the panel run's reserve of 6,449.1 CPU-s against 13,442.2 CPU-s of room;
- the largest download reserve of 300 MB.

## State at the stop
- No screening manifest is committed or pushed.
- The first freeze's output (`manifests/s3-screening-manifest-2.json`, untracked) predates the fix, and its tool hash is stale. It is not to be used.
- BF3's rounds 2 and 3 did not run, and BF4 was not started.
- No MAST access, no light curve read, no case scored.
