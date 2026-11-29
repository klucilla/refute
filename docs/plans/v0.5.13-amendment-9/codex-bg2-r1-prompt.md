# Codex, BG2 round 1: amendment 9 and the launcher diff

You are a read-only reviewer in the Refute repository (current directory).
- Do not modify any file.
- Do not run any launcher, unit, test or script.
- Do not open anything under `K:\Meu Drive\Pessoal\Segurança`.
- You have no network.

## The decision (block BG, #218; translated)

> BG1. AMENDMENT 9, proposed (docs/plans/v0.5.13-charter-amendment-9-cpu-download.md), in the
> format of amendments 7 and 8:
> - the CPU ceiling from 43,200 to 50,400 CPU-s (+2 CPU-h);
> - the download ceiling from 8 to 9 GB;
> - one single reading of the margin for projections: the remaining projection × 1.1, added to
>   what is consumed, must fit the ceiling (the "90 % of the ceiling" reading stops applying);
> - the known results: S2 approved and passed (e8da552e…), the second freeze's refused projection
>   (11,303 against 9,297 CPU-s; 1,171 MB), the current consumption;
> - nothing else changes: rules, thresholds, cells, stops, reserves, deadlines;
> - the launcher: a launch_v9.py derived from launch_v8.py that changes only the two ceilings,
>   committed before any use, but ONLY used after adoption.
> Commit the amendment alone; then launch_v9.py.
>
> BG2. One Codex round on the amendment and the launch_v8 to launch_v9 diff (only the ceilings
> change). A blocking text finding: fix it and run again (up to 3 rounds), keeping the amendment
> in one commit, the last.

## What to read

The new files are uncommitted; they will be committed after this review:
- the amendment `docs/plans/v0.5.13-charter-amendment-9-cpu-download.md`;
- the launcher `docs/validation/v0.5.13/tools/launch_v9.py`;
- the stored diff `docs/plans/v0.5.13-amendment-9/launch-v8-to-v9.diff`.

Compare them with:
- amendments 7 (`docs/plans/v0.5.13-charter-amendment-7-cpu-cap.md`) and 8 (`...-amendment-8-download-ceiling.md`);
- `tools/launch_v8.py` and `launch_v5.py` to `launch_v7.py`, and `launch_v1.py` (`CAPS`);
- the record `docs/validation/v0.5.13/step3/screen/bf2-projection-stop.md`;
- `docs/validation/v0.5.13/step3/s3-result-s2.json`;
- `docs/validation/v0.5.13/caps-ledger.json`;
- the charter and ROADMAP's v0.5.13 section.

## What to check

1. **Does the amendment change only what BG1 lists?** That is the two ceilings and the one reading of the margin. Does it keep every reservation, rule, threshold, cell, seed, stop and deadline? Is any wording ambiguous? In particular:
   - the reading's definition of "remaining projection", which counts the 9,000 CPU-s of reserves;
   - that the reading applies only after adoption, with no earlier projection or stop re-read.
2. **Are the numbers right?** Check them against the records:
   - BF2's refused projection;
   - S2's SHA-256 and commit;
   - the consumption;
   - the fit table of section 2.
3. **The launcher.**
   - Does `launch_v9.py` change only `CAPS["cpu_s"]` (to 50,400) and the download ceiling (to 9,000,000,000), plus its own tag?
   - Can it change any other behaviour of launch_v8 and below?
   - Does it tag every `before` event with its name and committed SHA-256?
   - Is there any risk in its being committed before adoption, given that the amendment says it is not used until then?
4. **Anything else blocking** for a charter amendment in this repository's rules: CLAUDE.md "Process diet 2", items 1 and 2, and the rules on locks and past charges.

Answer briefly in English: `SURVIVED`, `WEAKENED` or `REFUTED`, then numbered findings. Give each finding:
- blocking or not;
- text-only or touching a rule;
- its file and line.
