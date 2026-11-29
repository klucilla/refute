# v0.5.13 charter: amendment 9, adopted (block BH, BH0, #218)

Labels: `exploratory`, `method_status: not_validated`.

**The amendment:** `docs/plans/v0.5.13-charter-amendment-9-cpu-download.md`, committed alone at `bc7fe81535bfc2302d234fd713fd079d04a1af1a`. Its SHA-256, read from the blob, is `efe362390f45b2d0c051f3543943ae700ed055c5799be29bde798dea2dc74e32`.

**The maintainer's adoption:** https://github.com/klucilla/refute/issues/218#issuecomment-7261313180. It was created and last updated at 2026-11-29T19:28:54Z, so it is unedited, and its first line is the token `APPROVE-BH-AMENDMENT-9`. The comment names the amendment's commit and SHA-256 above.

**The check:** `tools/bh0_check.py` (unit `bh0-check`, committed before its first run) returned `ok: true`. The commit named is the last commit that touched the amendment, and the named SHA-256 equals its blob at that commit, at HEAD and in the working tree (the file clean). Its output is stored byte for byte in `docs/plans/v0.5.13-amendment-9/bh0-check.json`, SHA-256 `fe2802f77cede30f06acbfbda5f6ca5c28309f1a6e4ae5d90c25bf2f71bc302a`.

**What it changes, from this adoption on:**
- the CPU ceiling becomes 50,400 CPU-s;
- the download ceiling becomes 9,000,000,000 bytes;
- a projection fits only if `consumed + 1.1 × (remaining projection + reserves) ≤ ceiling`;
- every unit runs through `docs/validation/v0.5.13/tools/launch_v9.py` (commit `10cff17c24f353eb8d84729c2087a6bde5f92e04`), and nothing more through `launch_v8.py`.

Nothing else changes: rules, thresholds, cells, seeds, stops, reserves, deadlines and past charges stay as they are.

**Read by the tools.** `s3_screen.py` and `s3_panel.py` refuse to freeze, screen or run unless this file is committed and equal to the working tree, and unless the lines below hold the amendment's path and SHA-256, its blob at HEAD has that SHA-256, and the stored check has `ok: true`.

```
amendment: docs/plans/v0.5.13-charter-amendment-9-cpu-download.md
amendment_sha256: efe362390f45b2d0c051f3543943ae700ed055c5799be29bde798dea2dc74e32
approval_comment: https://github.com/klucilla/refute/issues/218#issuecomment-7261313180
check: docs/plans/v0.5.13-amendment-9/bh0-check.json
```
