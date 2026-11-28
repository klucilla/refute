# Step 3 (#224): the approval of the plan (AM)

The maintainer's decision AM (#218, recorded at comment 7245767949), 2026-11-28. Labels:
`exploratory`, `method_status: not_validated`.

- **AM1: the plan approved.** `docs/validation/v0.5.13/step3/plan-proposed.md`, commit `7c1877f9`,
  SHA-256 `8e11e884dd17f091c214251a77b7ea6ea3b43d76bf3e3e4f3110d8de2be2da07`. Before its use, the
  meter checked that the blob on `main` has this SHA-256 (unit `bytes-vs-head`, equal).
- **AM2: the detrending.**
  - `detrend_parts`, with the default `DetrendParams`; the flux is divided by the trend at EVERY
    cadence, and no cadence is removed.
  - Recorded per star and per class (quiet and active): how many points the default `detrend`'s
    upper clip would have removed.
  - The declared limit, in manifest R and in the report, as written by the maintainer: "the
    production pipeline (battery and discover) uses the default detrend, which removes points
    above its upper clip; step 3 keeps every cadence, as the charter requires. Keeping flares is
    argued to be the stricter case for the null and the controls, but this is not demonstrated."
- **AM3: this commit is the approval commit.**
  - Its full ID gives the base seed: the SHA-256 of the lowercase hexadecimal commit ID, encoded
    as ASCII (the plan, section 8, item 4; the charter's step 3).
  - The initial measurement ID is `v0513-s3-initial`.
  - The base seed is computed by a committed tool through the meter, never typed.
- **AM4: the order.**
  1. the cost probe, with its small manifest and order proof;
  2. the tools and units, with tests;
  3. manifest S and the screening manifest;
  4. Codex's review (a new conversation, up to 3 rounds);
  5. the push with `CI: order-proof`;
  6. **the stop at the pre-registration.**

  It stops earlier if:
  - the measured projection does not fit the 10,445.5 CPU-s left after the reserves;
  - the exposed panel does not have 20 quiet and 20 active eligible stars;
  - Codex's third round is not `SURVIVED`.
