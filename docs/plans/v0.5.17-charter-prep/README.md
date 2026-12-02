# v0.5.17 charter draft: Codex's round

Labels: `exploratory`, `method_status: not_validated`. Block CS (#218, comment 7330036898), step 4:
one Codex round on the draft, in a new conversation. The draft is not approved and opens no phase.

| | |
| --- | --- |
| Reviewed | `docs/plans/v0.5.17-charter.md` at `d1c75ae025f5fdbe2dbbf2367655e0b0b852de15` (138 lines), in a clean detached checkout under `.cache/v0517/` |
| Prompt | [`codex-r1-prompt.md`](codex-r1-prompt.md), 4,197 bytes, SHA-256 `8f3feed9aae18bf5dfbd70be02b1ee44da1ddf59f001d95fbd9433422ef45856` |
| Answer, unchanged | [`codex-r1-answer.md`](codex-r1-answer.md), 16,280 bytes, SHA-256 `4cc45f15fea6591feb7c56a339e716fbf7cf5f7f4e7afaa88d70803b62e68a3f` (its links point into that temporary checkout) |
| Model | `gpt-6.2-sol`, effort `high`; read-only sandbox, CPUs 8 to 31 (`codex_affinity.ps1 -Workdir`) |
| Thread | `01a23411-1bc9-77d2-9393-37042713a22c` (new) |
| Usage | 1,026,715 input tokens (925,312 cached), 15,056 output tokens (5,008 reasoning) |
| Verdict | `NOT_APPROVABLE` (as draft text; it approves nothing), four blocking items with replacement text |

**Applied as written**, by the line ranges Codex named (it sized them to 150 lines): the header;
§2's post-result and single-attempt bullets; §3 and §4 (the balance rule as a one-class maximin
over c_N = 0…N and c_R, D with deterministic ties; S1 as a target of 4 × the base null-indicator ρ
with a valid construction and an attainment check fixed in the D1 record; S2 as a per-star
multiplier on F1's variance, cutoffs × √k; the derivation pushed before verification; the control
with independent signed contrasts; heterogeneity sd 0.1 and 0.2 reported regardless; the pool rule
requiring dated evidence of first release after lock, not index absence alone); §5's exposure
bounds; §6's reviews; the final stop; §8's caps; §9's two criteria with their failure branches;
§10's expiry. The charter has 150 lines. None of these changes the targets or the defects.

**Non-blocking points, recorded for later:**
- **Monte Carlo resolution:** at 20,000 replicates and 0.05/48 a decision certifies only at observed
  rates of about ≥ 0.9547 (ideal) and ≤ 0.0453 (defect); near a target, failure to certify stays
  plausible.
- **Scope:** the result identifies the smallest certified G on the grid, conditional on the model,
  the geometry pool and a filled panel; the stresses are tested separately; the control cannot give
  a universal causal explanation of v0.5.16.
- **The EB catalogue, a point to settle in the pool rule:** Codex names MAST's TESS-EBs v1.0
  (https://archive.stsci.edu/hlsp/tess-ebs) as CC BY 4.0, covering sectors 1 to 26. CLAUDE.md,
  however, lists "TESS-EB" among data under a restricted licence (in the data-publication rule).
  The pool rule must source the catalogue's licence with a dated excerpt (CLAUDE.md's licence rule)
  before using it; this record makes no licence statement.
