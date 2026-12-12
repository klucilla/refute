**Model:** Fable 5.2, model ID `claude-fable-5-2`. Read-only: I ran no code and evaluated no manifest expression, by hand or otherwise, so nothing below depends on which reading passes.

## Recommendation: neither (i), (ii) nor (iii) alone, but one fixed precedence applied to all 54 rows

Fix this in the charter before the hand read and before any new manifest:

1. **Token-forced.** If the printed token admits exactly one predicate, use it (a decimal keeps its printed decimals; `135`, `8 × 10^−5` and `5 × 10^35` have one significant-digit reading; a printed range is its two signed bounds).
2. **Author's check, verbatim.** If the token admits more than one reading, the predicate is the author's own check at the cited line: its literal and its comparison rule, transcribed statically.
3. **Otherwise no decision.** The row keeps its ID, is marked `unresolved` or out of the verdict with its reason, and the denominator is reported (for example 53/54).

Refute's interpretation never decides a row. The six rows then fall out of the rule instead of being picked one by one.

## Why not the listed options alone

- **(i) cannot apply to every row.** `2000` (C1-29), `41540` (C1-22) and `39294` (C1-21) are integers compared `exact`. Typography cannot tell a count ending in zeros from a rounded quantity; only the author's check can. So (i) needs a second Refute judgment.
- **The discretion is visible in the checker.** `check_rows.py:164` accepts any `sig:k` with `len(t.rstrip("0")) <= k <= len(t)`. For `6450`, `780` and `300 000`, the values 3, 2 and 1 were picks from an admitted set, made in block GA after the files were read.
- **(ii) for every row** discards the printed token where it is unambiguous.
- **(iii)** is the honest fallback, not the first move.

## Authority (requirement b)

Process diet 2, item 4: "Claims, acceptance and verdicts require locked, pre-registered confirmation on targets or data that are unexposed and did not inform the choices".

No predicate rule makes the files unexposed. `docs/plans/v0.5.22-lock-spec.md:45-46` records that the agent "knows, informally, whether most rows hold". The only available basis is the direct-replication one of OPEN-V0524, item 0, reason (2): "the claims, their values and their digits are the author's, printed before Refute read anything, and no choice of Refute rests on the files". That decision also says "This authorizes this phase only and changes no rule".

So v0.5.25 needs a fresh item-0 decision, and it is true only if every predicate has a source that predates the reading. The precedence delivers that; the current `sig` picks and the C1-08 translation do not. The disclosure stays in every verdict and report, and the pre-registration cites v0.5.22 to v0.5.24.

One fact helps the record: C1-39, C1-46, C1-48 and C1-49 contain no `J`/`ROWS` call. They are arithmetic on the script's literals and read no exposed file. Only C1-08 and C1-23 do.

## The six rows

| Row | Handling under the rule |
|---|---|
| **C1-39** (`6450`) | Ambiguous token, so the author's line 104 decides. If its literal and comparison transcribe statically, that is the predicate; `sig:3` survives only if it is identical. |
| **C1-46** (`780`) | Same, line 118. The printed "near" must be read on the page, including whether it also governs 135 and 300 000. |
| **C1-48** (`300 000`) | Same, line 120. |
| **C1-08** | The token is the word "one more pair"; the author's check is `plan/bound_pairs = 253`. Use the author's check. The printed difference then follows from C1-06 (`= 252`) by printed arithmetic, recorded as a dependency. Decidable; this is attribution, not a verdict risk. |
| **C1-23** | `99.6%` forces one decimal. Keep `round:1` at scale 100 only if the author's check at line 71 is that same rounding of that same quantity. If it is a different comparison (say a tolerance on 0.996), the author's governs. |
| **C1-49** | Keep it as the author's range-only check, labelled as such. It computes one point and tests that it lies in the range, so it reproduces none of 0.04, 0.39 or 0.17. List 0.17 as "printed, not compared, no author check"; add no row, and do not let the verdict text say all printed numbers were compared. |

## What the maintainer must read by hand (dated records)

- **The `check()` definition** in the pinned script: signature, comparison, tolerance. I searched `docs/plans` and `calibration/v0.5.2*` and found no record of it; `script_literal` captures only the expected literal. Step 2 is unusable until this is read.
- **Script lines 55, 71, 104, 118, 120 and 132**, including the Boolean and endpoint operators (`<` or `<=`) at 132.
- **The six page tokens**, with their qualifiers ("about", "near") and the percent sign.
- **For all 54 rows**, a C-34 origin column: token-forced, author's check, or no source.

## Order and form (requirements a and c)

1. The charter fixes the precedence.
2. The maintainer does the hand read.
3. A new v0.5.25 manifest is written with the origin column and a dated note of which results were known.

The v0.5.24 manifest is a record and is not edited. All 54 IDs stay expected. A changed predicate is a recorded pre-lock change under the same ID. If the author's tolerance cannot be expressed as `exact`, `round`, `sig` or `range`, a new predicate is a reviewed pre-lock code change, not a reason to approximate.

## `unresolved`

I would not pre-mark any row: the deciding source is not in the clone. The charter should fix the triggers instead:

- the author's check cannot be transcribed statically into a predicate; or
- the printed token and the author's check name different quantities with no printed arithmetic linking them; or
- the page token is ambiguous on the hand read.

C1-39, C1-46 and C1-48 are the rows at risk, pending the `check()` read. C1-08, C1-23 and C1-49 should be decidable.