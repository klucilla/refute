FIX_REQUIRED

Reviewed commit `d9450ff1a293a66266c03826b3ec88222b336938` using the committed text and local Git metadata. The rule covers the main inputs required by charter §4 step 7, but the choices below can change panel membership after the lock. Criterion 2 should remain unmet until they are fixed. [Pool rule](C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/plans/v0.5.17-pool-rule.md:16) · [Charter](C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/plans/v0.5.17-charter.md:77)

### Blocking items and exact replacements

**1. §2, lines 18–30. The lock boundary and deadline are underspecified.** A date alone leaves same-day releases ambiguous. A target list can also be public before its sector’s light curves, so the release condition alone does not prevent pre-lock inspection of prospective TICs.

> Before the confirmatory lock, fix ascending numeric sector priority, a UTC release cutoff and a UTC walk-completion cutoff. At the lock, record the lock timestamp and the URL, UTC retrieval timestamp and SHA-256 of the MAST release-note index and TESS target-lists index. Before the lock, prospective work is limited to sector-level metadata. Do not open prospective target-list files, extract or rank their TICs, join their eligibility, or open their products.
>
> A sector must be absent from the locked release-note index and have dated MAST or TESS evidence that its first public SPOC 2-minute light curves were released strictly after the lock and by the release cutoff. The evidence must date the product release itself. Record its URL, retrieval timestamp and SHA-256. Index absence alone is insufficient. If the evidence cannot place the release on the required side of both boundaries, eligibility remains unresolved. No eligible sector by the cutoff leaves the check unmet.

**2. §3, lines 34–39. “Current when retrieved” makes the TIC frame depend on retrieval timing.** A changed version can add or remove candidates and change which sector supplies a duplicate TIC.

> At the release cutoff, capture the official TESS target-lists index using the acquisition window and retry schedule fixed in the lock. For each eligible sector, freeze the highest numeric `v<n>` of `all_targets_S<sector>_v<n>.csv` linked in that capture. Record the exact URL, version, UTC retrieval time and SHA-256 of the captured file before any product is opened. Use those bytes as that sector’s sole TIC frame. A later version or a change to the bytes at the same URL never replaces the frozen file. If the prescribed list for an eligible sector cannot be frozen, the frame is unresolved and the check is unmet.
>
> Match TICs as integers after stripping a `TIC` prefix and leading zeros. Deduplicate across the frozen lists and assign each TIC to its earliest eligible sector in the locked order. Use only that sector’s product.

**3. §4, lines 43–49. The exposure inventory catches parse failures in listed files but can miss entire sources or incomplete coverage.** TIC-only extraction is sound when the rule also accounts for those gaps.

> Freeze the union of every prior pool and every TIC with prior product or case-level exposure. Before the lock, enumerate the permitted ledgers, manifests, run logs and other permitted ID records that cover each earlier phase and pool. Use a committed extractor that reads only TIC identifier fields. Use permitted identifier manifests for protected material. Record each source’s path or identifier, SHA-256, distinct TIC count and coverage. Record missing, inaccessible, incomplete and unparseable sources as gaps, including the scope of each gap. A TIC is eligible only if the frozen inventory establishes that it is outside every prior pool and has no recorded prior exposure, and every gap can be ruled out for that TIC. An unbounded gap makes every potentially affected TIC ineligible.

**4. §5, lines 63–72. The text leaves hash order versus sector order, admission to a full class, and undefined activity open to interpretation.** This replacement uses one global hash order and an empty transit mask. The mask choice fixes which cadences enter A while preserving the v0.5.13 formula and thresholds.

> Fix the literal seed, G, product lookup and version priority, and retry limits in the lock. After the release cutoff, freeze the eligible deduplicated TICs and their assigned sectors. Commit one global walk order before opening any light curve. Sort by ascending SHA-256 of the UTF-8 bytes of `<seed>/<TIC>`, with TIC written as canonical decimal. Break hash ties by ascending numeric TIC. Sector priority determines the assigned product only.
>
> Walk each TIC once in that order. Apply the v0.5.13 SPOC quality filtering, normalization, positive-error requirement and activity statistic A, with an empty transit mask for every TIC. A finite A below 1.5 is quiet, a finite A of at least 3 is active, and other finite values are intermediate. A missing or unreadable product, an unusable curve, or an undefined or nonfinite A consumes its position. Log the reason and continue. Do not substitute a product from another sector.
>
> Admit the first G distinct quiet TICs and the first G distinct active TICs in walk order. Intermediate TICs and TICs from an already full class consume their positions without admission. Log every position and product read, and record every walked TIC as exposed for future pools. Stop when both quotas are full, the frame is exhausted, or the walk-completion cutoff is reached, whichever comes first. Either quota still short leaves the check unmet. Freeze the panel before running F1 or examining confirmatory outcomes. Those outcomes cannot change eligibility, order, class or membership.

### Non-blocking findings

- **EB licence and use.** The committed `sources/` record supplies the MAST URL, the 2026-12-02 UTC retrieval date and a short literal CC BY 4.0 excerpt. That meets the documentary requirements of #34 and OPEN-V0517 item 5. The rule names the exact TESS-EBs v1.0 file and states its Sectors 1–26 coverage. Using TIC identifiers only for exclusion and redistributing no catalogue rows is consistent with the repository precaution. [MAST source record](C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/plans/sources/v0.5.17-tess-ebs-licence-2026-12-02.md:9) · [TESS-EB precaution](C:/Projetos/refute/.cache/v0517/codex-d1-checkout/calibration/v0.2/eb_snapshot/DATA_LICENSE.md:22)
- **ExoFOP.** The full TOI export is dated and hashed at the confirmatory lock. Its exclusion coverage is the TOIs present in that snapshot. The cited T1 record documents a data-use policy and states that the page gives no licence. Historical exposure IDs and catalogue exclusion IDs are lock inputs. Prospective candidate inspection, eligibility joins, ranking and classification belong after the lock. [ExoFOP source record](C:/Projetos/refute/.cache/v0517/codex-d1-checkout/docs/sources/third-party-data-2026-11-06.md:16)

