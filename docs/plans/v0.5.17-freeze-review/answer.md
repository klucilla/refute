# v0.5.17 rule freeze review: answer

Reviewed commit: `fd470affae7af429d30afbcaa186e191df3f93a3` (clean checkout, read only). All 25
manifest files matched their SHA-256 before anything else was read.

## Verdicts

- **The gate rule** (`docs/plans/v0.5.17-gates-spec.md`, §5): `APPROVABLE_WITH_CHANGES` (2 blocking items).
- **The pool rule** (`docs/plans/v0.5.17-pool-rule.md`, revision 2): `APPROVABLE_WITH_CHANGES` (2 blocking items).

The derivation and the selection of G = 100 are sound. All four blocking items are wording: each
closes a choice the texts leave open to the later lock.

## What I checked

**Question 1, the gate rule.**

- **Faithful to the charter's §§3 and 4: yes.** `sim17.py` `balance()` implements the maximin with
  ε = 0.05/6, the null tie by the smaller c_N, and the red tie by the smaller D and then the larger
  c_R. It uses the R-a envelopes of the v0.5.16 D1 record, the losses L, the zero-coverage rule and
  c_L = ⌈0.10N⌉ − 1. S2 scales every cutoff by √k and leaves the shift unchanged. S1 is attained at
  every G: each ratio enclosure in `check.json` lies in [3.99992, 4.00008].
- **The derivation table matches `derive.json`** (c_N, c_R, D, c_L and both maximins, all four G).
- **The verification table matches `verify.json`.** I recomputed the 72 one-sided Clopper–Pearson
  bounds at 0.05/48 from the raw tallies, standard library only. They agree with the file to 4e-15,
  and the §4 table agrees at four decimals.
- **The selection is supported.** The grid is complete (16 rows) and `check_ok` is true. G = 20, 40
  and 60 each fail only N1's null decision under S1 (upper bounds 0.0906, 0.0595, 0.0730). G = 100
  holds all 12 decisions; its smallest margins are 0.0164 (N1 under S1) and 0.0443 (the ideal under
  S2). The control and the sd 0.1 rows hold at every G and select nothing.
- **Nothing is tuned to a known result.** The thresholds follow mechanically from the pre-fixed
  rule. They sit far from panel R's recorded rates (null 51 and 79 per 1,000 against
  c_N = 17 per 2,000), so they are not fitted to make a known outcome pass. The post-result choices
  (anchors, the a range, L, S1's law with toy-1's ratios known) are declared.
- **Not checkable here:** that `derive.json` was pushed before the verification. The checkout has
  no git history. The run log is consistent with it: seq 7 and seq 8 have different heads, each
  equal to `remote_main`, 23 s apart.

**Question 2, the pool rule.**

- **Complete against step 7: yes.** Every element is present: sector order and cutoffs before the
  lock, dated release evidence with index absence insufficient, target lists as the sole frame,
  deduplication and sector priority, the exposure inventory with gaps failing closed, the TOI and
  EB exclusions, the hash order with numeric ties, A and the first G per class, and the unmet
  outcomes.
- **The class thresholds match the code.** `s3_screen.py` has `QUIET_BELOW = 1.5` and
  `ACTIVE_FROM = 3.0`; an unusable curve consumes its position.
- **The licence statements are sourced under #34.** The TESS-EBs statement has its URL, date and
  literal excerpt in `docs/plans/sources/`. The TOI statement cites T1 and asserts no licence.
- **Feasibility is handled as the charter requires.** No count was made, the yield is stated as
  unknown in both texts, and a shortfall leaves the check unmet.
- **No outcome can change eligibility, order, class or membership as written**, apart from
  blocking item 4.

**Question 3, together.** The classes, A and the single-sector product agree between the two texts
and with the non-negotiable rules (zero coverage is `INCONCLUSIVE`, nothing is submitted, nothing is
a verdict). The one inconsistency is G, blocking item 3.

## Blocking items

### 1. Gate rule: N is fixed and then reopened

`docs/plans/v0.5.17-gates-spec.md`, lines 113 to 114. The text fixes N = 2,000 and then says the
confirmatory phase "fixes the final F1 SHA, N, seeds". c_N, c_R and c_L are certified for
N = 2,000, G = 100 and m = 20 only. Replace the last sentence of the block quote with:

> The thresholds are certified only under v0.5.17's declared synthetic model (§§1–4), for G = 100,
> m = 20 and N = 2,000; the confirmatory phase changes none of G, m, N, c_N, D, c_R or c_L. It
> fixes the final F1 SHA, its seeds and its single attempt before its lock.

### 2. Gate rule: lost rows, σ_ref and the pass condition are not pinned

Same file, lines 105 to 111. The text says "rows lost" and "σ_ref" without saying what they are.
A later choice of the σ_ref estimator moves a = σ_real/σ_ref, and with it the red gate. A later
choice of which rows count as lost moves the coverage gate. The inherited records already fix both
(the v0.5.16 charter, §3; its D1 record, §§1 and 2); the rule must say so. Replace the sentences
from "Null gate:" to "R-b stays unresolved." with:

> A row is **lost** when it is not assessed, from any cause: an exhausted slot geometry, a slot
> that fails the valid-depth rule at sizing (both parity depths in (0, 0.20]), a missing sizing
> reference, or F1's own `not_assessed`. Each lost row counts once; harness losses are reported
> apart from F1's. Null gate: pass iff at most **c_N = 17** rejections among the assessed rows and
> at least one row assessed; zero assessed rows is not a pass (`INCONCLUSIVE`). Red control gate:
> R-a injection adding **2.00 × σ_ref** (D = 2.00) to the designated deeper parity, on top of the
> slot's common depth b = s × σ_ref in Manifest R's bands; σ_ref is Manifest R's sizing reference,
> computed with no F1 output, and the lock names its estimator by file and SHA-256 and may not
> replace it; pass iff at least **c_R = 61** rejections among the N rows, a lost row contributing
> no red rejection. Coverage (`not_assessed`) gate: pass iff at most **c_L = 199** rows lost in
> **each** gated arm per class (A1 fails by logic). The check passes only if all six gates pass
> (three per class) on a filled panel; a class with fewer than 100 stars leaves it unmet, with the
> gates unchanged. The ideal, the defects N1, R1, A1, the a range [1, 1.5] and R-a are those of the
> v0.5.16 charter (§3) and D1 record (§§1–2); the certification assumes 1 ≤ σ_real/σ_ref ≤ 1.5 on
> every row, which the measurement does not check. R-b stays unresolved.

I did not read Manifest R (it is not in the list). The wording above takes its content only from
the v0.5.16 charter and D1 record; check the phrase "Manifest R's sizing reference" against it.

### 3. Pool rule: G is left to the lock

`docs/plans/v0.5.17-pool-rule.md`, line 72. The pool rule never states G = 100; it says the lock
fixes G. The gate rule's thresholds hold only for 100 stars per class. Replace the first sentence
of §5 with:

> Fix the literal seed, the product lookup and version priority, and the retry limits in the lock.
> G is 100 per class, as the gate rule fixes it (`docs/plans/v0.5.17-gates-spec.md`, §5); the lock
> restates it and cannot change it.

### 4. Pool rule: an unresolved sector has no stated consequence

Same file, lines 30 to 32. §3 says what an unfrozen list does (the check is unmet). §2 does not say
whether a sector with unresolved eligibility is dropped or stops the check, nor when that is
decided. With the seed locked, that choice decides the frame and so the walk order. Replace the
last two sentences of §2 with:

> If the evidence cannot place the release on the required side of both boundaries, eligibility
> remains unresolved: the sector is not eligible, contributes no TIC, and none of its products is
> opened. Each candidate sector's eligibility is decided and committed with its evidence at the
> release cutoff, before any TIC is extracted from the capture of §3. No eligible sector by the
> cutoff leaves the check unmet.

## Non-blocking items

**Gate rule**

- **Limits paragraph (lines 116 to 119) is incomplete.** Add: the a range is assumed and not
  measured; the loss law L is a post-result scenario; contrasts are Gaussian; the certification is
  conditional on one 400-star synthetic geometry pool, shared by derivation and verification; D =
  2.00 is the smallest D by the tie rule, so the red gate is weak in absolute terms (61 of 2,000).
- **c_N and c_R are sample extremes.** On the plateau, c_N is the largest ideal null count and c_R
  the smallest ideal red count among 20,000 class samples. The D1 record declares this. The
  certification does not depend on it, because the verification tests the proposed values on
  independent streams. But c_N differs by one count between G = 60 (18) and G = 100 (17), and N1
  under S1 is the binding decision, so the selection of G = 100 is not robust to a redraw of the
  derivation. Say so in the limits.
- **The current F1 would fail these gates** on panel R's recorded rates. That is expected (F1
  correction 5 is planned), but correction 5 will be developed with the thresholds known. Only the
  prospective pool protects the confirmation; the pre-registration should cite this.
- **Cosmetic:** `sim17.py`'s docstring cites D1 "revision 3"; the record is revision 6.

**Pool rule**

- **The seed.** As I recall, TESS target lists are public before a sector's MAST release, so a
  prospective sector's TICs can exist before the lock; I could not confirm this without the
  network. If so, a freely chosen literal seed rests only on §2's conduct rule. Deriving it from a
  value the locker does not choose (the SHA-256 of the lock commit's hex ID, as v0.5.17's own seed
  base, or a drand round named in the lock) costs nothing. Suggested text for §5: "The seed is the
  SHA-256 of the lock commit's lowercase hex ID."
- **Pin the statistic.** Name `activity(t, f, s)` of `s3_screen.py` at SHA-256 `8b6802d7…` and the
  SHA-256 of `read_spoc_lightcurve`'s module in the lock; state that fewer than 24 two-hour bins of
  at least 45 cadences is `unusable`.
- **TOI and EB inputs.** The export URL, the format and the TIC column of each file are left open;
  fix them in the lock, and say that a failed retrieval leaves the check unmet. "Retrieved at the
  lock" should read "retrieved before the lock commit, which records its hash".
- **Licences.** Say for the TOI export what is said for the EB catalogue: TIC numbers only, no row
  redistributed, no licence stated on the page (T1). The target lists' terms are unconfirmed (T5 of
  `third-party-data-2026-11-06.md`); the rule freezes their bytes and should say so.
- **Walk stops.** A resource cap fixed in the lock and a resume rule after an interruption are not
  listed. A cap raised mid-walk changes neither order nor membership, so this is safe, but state it.
- **EB coverage** stops at Sector 26 (declared). Residual binaries raise null counts, which is
  conservative for a pass.

## Files read and SHA-256 checked

All 25 files of the manifest were hashed with `python3 -I` (hashlib) and matched:

| File | SHA-256 (first 12) | Read |
| --- | --- | --- |
| `docs/plans/v0.5.17-gates-spec.md` | `e828b1afbcd3` | in full |
| `docs/plans/v0.5.17-pool-rule.md` | `d73bd009546d` | in full |
| `docs/plans/v0.5.17-charter.md` | `c1152da40ec2` | in full |
| `docs/validation/v0.5.17/d1/d1-record.md` | `5a9eb0e196bb` | in full |
| `docs/validation/v0.5.17/tools/sim17.py` | `6711a5c09455` | in full |
| `docs/validation/v0.5.17/tools/seeds17.py` | `d0abcbe351ae` | lines 1 to 70 |
| `docs/validation/v0.5.17/tools/runlog17.py` | `8d05a5d1cf73` | function list and chain only |
| `docs/validation/v0.5.16/tools/d2_sim.py` | `3ce9fabe59c5` | geometry, constants, `factor` |
| `docs/validation/v0.5.17/run-log.jsonl` | `c479c87f2d6e` | all 16 entries, key fields |
| `docs/validation/v0.5.17/results/check.json` | `687532bce746` | parsed in full |
| `docs/validation/v0.5.17/results/derive.json` | `0b64e7e984ee` | in full |
| `docs/validation/v0.5.17/results/verify.json` | `53f7380ac9d5` | parsed in full, bounds recomputed |
| `docs/validation/v0.5.17/errata.md` | `9d4a8e3b5ebe` | in full |
| `docs/validation/v0.5.16/d1/d1-record.md` | `0dd2f19b7993` | in full |
| `docs/plans/v0.5.16-charter.md` | `c2a3341f38ac` | in full |
| `docs/plans/sources/v0.5.17-tess-ebs-licence-2026-12-02.md` | `8bab1f5a83fb` | in full |
| `docs/sources/third-party-data-2026-11-06.md` | `c9209d889938` | in full |
| `docs/data-publication.md` | `c2093080ff19` | lines 1 to 35 and the TESS-EB mentions |
| `calibration/v0.2/eb_snapshot/DATA_LICENSE.md` | `f589406e8d4d` | in full |
| `docs/validation/v0.5.13/tools/s3_screen.py` | `8b6802d7f72c` | the activity statistic, classes and its call site |
| `docs/plans/v0.5.14-charter-prep/known-results-r2.md` | `09446ec0f164` | in full |
| `docs/plans/v0.5.16-gates-spec.md` | `8efecb9a13c0` | in full |
| `docs/reports/v0.5.16-report-correction-2026-12-01.md` | `22d1a00f0841` | in full |
| `CLAUDE.md` | `12e46f913cdc` | in full |
| `ROADMAP.md` | `f7530ae4a668` | lines 20 to 144 ("How phases work", "Current phase") |

Nothing was written inside the checkout, no network was used, and no file outside the list was
opened.
