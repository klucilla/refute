# Stage A of correction 4's calibration: the plan (block BP, #218)

Labels: `exploratory`, `post hoc`, `method_status: not_validated`.

## Status

This is an exploratory, post hoc rerun on exposed data only (Process diet 2, item 4). It runs
only after the maintainer's explicit approval in #218, with its reason and this exact procedure.

**Why correction 4 is not being followed as written.**
- **Its documents are not adopted.** Specification correction 4
  (`docs/plans/v0.5.13-spec-correction-4.md`) and amendment 10, revision 2
  (`docs/plans/v0.5.13-charter-amendment-10-rev2.md`) are proposed, not adopted. Both stay paused
  and unedited.
- **Their blind review** (`docs/plans/v0.5.13-spec-correction-4-blind-review/`, a language-model
  review, not a verdict of Refute) returned `NOT_APPROVABLE` for both, with 6 blocking items.
- **The reviewer's proxy** (exploratory, post hoc, without rule 3's inverse-V_k centring) found
  that no ν₀ of the grid meets the quiet class's gates. Stage A replaces that proxy with the real
  rule.

## The question

Does rule 3 of correction 4, exactly as written in `docs/plans/v0.5.13-spec-correction-4.md`
(SHA-256 `5f11c32761e352e236c8376adae170a7921d58cbf412dd7d66eefad64504d490`), meet the panel's
gates for any ν₀ in the frozen grid {2, 4, 8, 16, 32, 64}?

## The cases

- **Only the 40 stars of manifest R** (`docs/validation/v0.5.13/manifests/s3-manifest-r.json`,
  SHA-256 `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391`). For every evaluable
  slot, the four arms' frozen inputs (null, red, white, alternating) are rebuilt with `s3_panel`'s
  functions and checked against manifest R's SHA-256. Any difference fails closed.
- **The curves** are the cached screened products of the measurement `v0513-s3-screen-2`, checked
  by SHA-256. A missing or different file fails closed.
  - **The cache check before the run:** the cache holds 113 products (a file listing), and every
    one of manifest R's 40 products was read and hash-checked by `bm-diag-v2` (block BO).
  - **No download** is expected. If the run would need one, it fails closed, and nothing is
    downloaded.
- **Nothing from S2.** Stage B is not part of this approval.
- **No DEV-T position from 121 on** is read.

## The procedure

1. **The oracle** (`docs/validation/v0.5.13/tools/c4a_stage_a.py`, outside `src/`) scores each case
   **once**:
   - it repeats the panel's detrend (AM2: `detrend_parts` with the default `DetrendParams`, the
     scheduled windows masked from the fit, the division at every cadence; the trend only, with
     the upper-clip mask not counted);
   - it calls `src`'s F1 (`screen_d5.f1_box`, correction 3, unchanged).
2. **It stores** correction 3's `oe_box` and state, and everything rule 3 needs, computed from the
   same valid set, weights and in-transit selection as `_f1_box`:
   - per parity, the epoch means `m_k` and the weight sums `W_k`, over every epoch with at least
     one valid in-transit point;
   - `V_k = s2/W_k + σ_r²`, with `s2` and `σ_r` from F1's own metrics;
   - the inverse-V_k centres `m̃_p`, ν = K_odd + K_even − 2, Q, and φ.

   **Rule 3 is implemented in full, including the inverse-V_k centring.** As a self-check, the
   oracle's own correction 3 statistic must equal F1's recorded `oe_box` within a relative 1e-9.
   Mismatches are counted and reported.
3. **It applies each grid value by arithmetic** to the stored numbers:
   - φ̂ = max(1, (νφ + ν₀)/(ν + ν₀));
   - both parity variances are multiplied by φ̂;
   - OE_box is recomputed and fails above 3.0;
   - the refusals of correction 4, section 4.1, give `not_assessed`.

   **The decision** uses F1's recorded `oe_box` / sqrt(φ̂), the exact equivalent of inflating both
   parity variances by φ̂. This keeps rule 3 identical to correction 3 at φ̂ = 1.

   **A case that correction 3 leaves `not_assessed`** is `not_assessed` for every ν₀: in the null
   and red arms it disqualifies the value, and in the white and alternating arms it is reported
   only. The table and an exit are always written (Codex BP round 1, item 1).
4. **The per-case property:** rule 3's OE_box is at most correction 3's, with equality when
   φ̂ = 1. The tests check it.

## The gates, frozen before the run (per class)

- **The counts:** null fails at most 3, and red fails at least 937, as absolute counts of the
  class's 1,000 planned rows.
- **Zero `not_assessed`, with correction 4's calibration-only exception exactly as written**
  (correction 4, section 4.3, item 2, lines 274 to 282):
  - "A calibration-only exception covers the 23 rows that manifest R records as non-evaluable: they
    are not scored and count neither as fails nor as `not_assessed`."
  - "The exception is identified by manifest R's `(TIC, slot)` pairs: TIC 67512645 slots 39 and 45,
    and TIC 100267480's 21 slots, as manifest R records them."
  - "Every other planned null and red row must be assessed. The white and alternating rows stay
    report-only. A new null or red `not_assessed` disqualifies that value of ν₀."
  - "The exception exists only in the calibration. The follow-up keeps 'zero `not_assessed`'
    without exception."
- **The denominators this implies:**
  - **Quiet:** 998 scored null and red rows (2 excepted). The red gate reads "at least 937 of the
    998 scored rows".
  - **Active:** 979 scored null and red rows (21 excepted). The red gate reads "at least 937 of
    the 979 scored rows".
- **A ν₀ meets every gate** only if both classes meet both gates.

## The choice rule: none

Stage A chooses nothing. It reports:
- the full table, per ν₀ and per class: null fails, red fails and `not_assessed`, with white and
  alternating as report-only;
- `meets_every_gate` per ν₀;
- a post hoc summary of the φ, ν and φ̂ distributions.

## The exits

- **Exit 1.** If no ν₀ meets every gate in both classes, stage A ends there. The table is
  committed as an exploratory, post hoc record, and no other grid, rule or subset is tried in this
  phase.
- **Exit 2.** If one or more values meet every gate, the work stops and nothing is frozen. The next
  step would be correction 4 and amendment 10, revision 3, with the review's replacements, plus
  stage B.

## Caps, machine, single use and log

- **The unit's cap: 3,000 CPU-s.** The basis is the review's 988.719 × 3 = 2,966.2: the first
  panel scored the same 8,000 cases, with their detrends, in 988.719 CPU-s.
  - It sits inside amendment 9: 50,400 CPU-s and 9 GB.
  - **The downloads:** 0 bytes.
  - **The meter** stops the unit if it exceeds its cap; it checks consumption about once a second,
    so the cap can be passed by up to about one second of the workers' CPU.
- **The machine:** the workers follow `s3_panel.workers()` (at most 10 in business hours, 20
  outside), BelowNormal, on processors 8 to 31, in one batch.
- **The single use:**
  - the maintainer's approval record `step3/c4a/rerun-approval.json` (unit `c4a-approval`,
    checker `tools/c4a_approval.py`) is committed and is a metered output;
  - its line is `APPROVE-C4A <this plan's SHA-256>`, and its body names the tool's, unit's and
    checker's SHA-256 and the procedure's commit;
  - the launch is the unit's only one, the meter's child, with no argument, approval or retry;
  - an exclusive marker is created before any curve is read.
- **The append-only phase log:** before the run, the meter's journal (`log.jsonl`) records this
  question and its choices in the unit's `before` entry, with a machine timestamp. The output and
  every refusal follow in its `after` entry.

## The output

`docs/validation/v0.5.13/step3/c4a/c4a-stage-a.json` holds:
- the table, `meets_every_gate` and the exit;
- the φ summary;
- the oracle's self-check;
- the per-case rows (compact; rule 3's states as one string over the grid).

It is labelled exploratory and post hoc, and reported beside the panel's result, which it
replaces and re-scores nothing of. Correction 3's states in it are this rerun's recount, not a
record.
