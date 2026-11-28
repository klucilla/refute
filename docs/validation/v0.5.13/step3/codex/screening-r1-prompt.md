# Codex review, round 1: the screening manifest of step 3 (#224)

This is a fresh conversation, for the screening manifest only, with up to 3 rounds. You are a read-only reviewer. Do not edit any file, and do not run anything that writes or uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança` or any other Drive path.

## Read
- **The manifest under review:** `C:\Projetos\refute\docs\validation\v0.5.13\manifests\s3-screening-manifest.json`.
- **Its source:** `docs\validation\v0.5.13\step3\pools.json`, the output of the run of `tools\s3_pools.py` (unit `units\s3-pools.json`).
- **The tools:**
  - `docs\validation\v0.5.13\tools\s3_pools.py`;
  - `tools\s3_screen.py` (the manifest builder and the screening that runs only after approval);
  - `tools\s3_drive_evidence.py` and its outputs `step3\drive-evidence.json` and `step3\drive-inventory.json`.
- **The tests:**
  - `tests\test_v0513_s3_pools.py`;
  - `tests\test_v0513_s3_screen.py`;
  - `tests\test_v0513_s3_drive_evidence.py`.
- **The approved plan:** `docs\validation\v0.5.13\step3\plan-proposed.md`, sections 3 and 8; where section 8 differs, it governs.
- **The charter:** `docs\plans\v0.5.13-charter.md`, step 3 and section 6.
- **The inputs:**
  - `calibration\v0.4\runs\reproduce_archives.json` (`stage1.members`);
  - `calibration\v0.4\selection\selection.json`;
  - `calibration\v0.5\inputs.json`;
  - `calibration\v0.5\inputs\toi.csv`;
  - `docs\validation\v0.5.10\cleanup\manifest.json`.

  You may read the local `.cache\v04\pilot\stage1\funnel-s1\` folders.

## The maintainer's decisions in force (#218), as given
- **AN1/AN2:** five Drive archives, each authorizing products only if its SHA-256 equals its repository record. Per-product evidence is taken from `data/manifest.json` members.
- **AO1:** read the two route (d1) census files at the Drive path recorded in the v0.5.10 cleanup manifest, each valid only if its SHA-256 equals the record.
- **AO2:** the local stage-1 folders count only if their `verdict.json` has the SHA-256 recorded in `stage1.members`; only then is the folder's `data/manifest.json` product evidence.
  - The declared limit: "the stage-1 data manifests have no recorded hash of their own; they are anchored only through their folder's verdict.json".
- **AO3:** DEV-H's EB check is the v0.4 selection record of each star; a star without it is out.
- **AO4:** the protected identifiers, failing closed:
  - the TIC in either (d1) list, all rows;
  - a (TIC, sector) in a hidden window or holdout not yet revealed;
  - a sector above the last one recorded as available (107).
- **AO5,** a new rule adopted by the maintainer: the DEV-H stars from the v0.4 funnel have a periodic signal recorded in `verdict.json`.
  - It is masked as the plan masks DEV-T transits, within one recorded duration either side of each predicted centre.
  - A star with an incomplete ephemeris is skipped.
- **AO6:** alternatives that change the plan or charter are closed.
- **AO7:** manifest S goes in parallel, in its own Codex conversation.

## Questions
1. Does the manifest implement the approved plan and AO1 to AO5 exactly?
   - the pools;
   - the exposure per exact product;
   - the protected identifiers;
   - the masks;
   - the order;
   - the 40 + 40 cap;
   - DEV-T only for a class shortfall;
   - the lowest eligible sector and the product tie-breaker.

   Name any deviation, omission or invented rule.
2. Is any identity resolved weakly where it should fail closed? Consider:
   - the "revealed" test for hidden windows;
   - the d1 check;
   - the TOI, CTOI and host snapshots;
   - the stage-1 anchor;
   - the evidence of the Drive archives.
3. Is the screening code consistent with the plan's activity statistic? That covers the bins, the 45-cadence and 24-bin rules, `A`, the classes, the reads, the error rule, the mask before the statistic, logging before each access, the refusal on a different file hash, and the resumption.
4. Does anything let a read happen outside the manifest, or a result inform a choice before it is frozen?
5. Anything that blocks the pre-registration.

## Answer
One verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then numbered findings with file and line, the evidence, and the exact fix. Say for each whether it blocks. Short.
