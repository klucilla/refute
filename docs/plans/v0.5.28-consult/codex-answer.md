## 1. Recommendation

**Choose A, with an explicit charter definition of the entry point.**

`run_c1.compare()` is the package’s actual comparison function. `main()` provides the locked execution wrapper. Calling the former preserves the comparison implementation byte for byte.

Describe this as **“the unchanged comparison function, invoked through an external exploratory driver.”** Avoid claiming the official locked execution procedure was followed.

Reject B. Even an unpublished lock violates the stated prohibition and changes the bundle.

## 2. Technical implications of A

I checked the pinned implementation at V.

| Component | Assessment |
|---|---|
| `snapshot.lock` | Unused by `compare()`. |
| `snapshot.parent` | Unused by `compare()`. |
| `lock_sha256=None` | Serializes as JSON `null`. Honest, although outside the declared `str` type. |
| `snapshot.digests()` | Correctly hashes every non-lock file. |
| `bundle.changed_since()` | Works without a lock. Compares the complete snapshot against disk. |
| `verdict.c1_verdict()` | Executes unconditionally and produces a verdict-shaped record. |

Use `bundle.committed()`, `bundle.on_disk()` and `bundle.difference()` directly. Preserve locality checks, clean-clone verification and exclusive output creation.

**The principal risk is semantic.** Preserve all four raw outputs privately, unchanged. An external record must classify `verdicts.json` as an exploratory algorithm output without adjudicative authority. Never promote its classification into a project verdict.

Sources: [run_c1.py at V](https://github.com/klucilla/refute/blob/6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1/calibration/v0.5.27/compare/run_c1.py#L225-L313), [bundle.py at V](https://github.com/klucilla/refute/blob/6d48396fd5898c5aa0f6ee4aeb39ba52a3b539b1/calibration/v0.5.27/compare/bundle.py#L167-L300).

## 3. Charter requirements

**Important distinction:** C1 can be a first execution, but the input check is a rerun of E2b. The previous charter explicitly recognizes this.

Require the charter to specify:

- Explicit maintainer authorization in #218 to resume C1 for exploration only.
- Separate named approval for the input-check rerun, including reason, procedure and trigger.
- Evidence that no previous execution produced these C1 comparison outputs. Any uncertainty invokes the rerun rule.
- Exact V, cached inputs, external driver, offline environment, resource caps and hash-equality prerequisite.
- One comparison attempt, consumed at its timestamped before-entry, including interruption or failure. No retries.
- Append-only before/after records, provenance, coverage, failures and prior exposure disclosures.
- `exploratory`, `post hoc`, hypothesis generation only. No lock, scientific verdict, acceptance, seal, publication or submission.

[CLAUDE.md, items 1–4](https://github.com/klucilla/refute/blob/70c45e90/CLAUDE.md#L83-L137)

**A charter cannot redefine an actual rerun as a first execution.**

Review was static. No commands were run and no author files were opened.