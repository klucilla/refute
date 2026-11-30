# v0.5.14 errata log (append-only)

Process diet 2, item 5: working records corrected in place, with one dated entry each (source
commit, correction, impact). Labels: `exploratory`, `method_status: not_validated`.

## 2026-11-30: the run-log tool formatted after its first runs
- **Source:** `docs/validation/v0.5.14/tools/run.py`, first used (runs 1 to 4) before `ruff format`
  rewrote its layout (run 5); committed in `e0fdebd15e6f446b8f47511128dfa27e123ae149`.
- **Correction:** none needed; each run-log entry records the tool's SHA-256 at its run.
- **Impact:** none on any output.

## 2026-11-30: Table 1's run recorded the commit as "HEAD"
- **Source:** `make_table.py`'s output (run 32) holds `"commit": "HEAD"`, the argument as given.
- **Correction:** not re-run; the run log's `before` entry of run 32 names the commit in its `head`
  field, and the note's README says so.
- **Impact:** none on the table's bytes; provenance is in the run log.

## 2026-11-30: the publication check formatted after its run
- **Source:** `docs/validation/v0.5.14/zenodo/check_published.py`, run once (run 88) before
  `ruff format` changed its layout (run 91).
- **Correction:** none; the logic is unchanged, and its outputs are stored with their SHA-256 beside
  the dated record.
- **Impact:** none on any output. The report's `description_ok: false` reflects only the four
  newlines that the maintainer then accepted (block CC, continuation).

## 2026-11-30: the note and the Zenodo draft revised under Codex's round
- **Source:** the drafts at `d09c168fbeb3d6ec9e4898dbd24b62605a5cc247`.
- **Correction:** Codex's six blocking items applied (the procedure; the bounded title, abstract,
  diagnostic and discussion; stage A's calibration-only exception; LEO-Vetter's publication and the
  data-availability text; the two licenses with their sources; the provenance and reproduction
  text). Its LEO-Vetter citation and the license excerpts were read again at the source before use.
- **Impact:** the deposit README changed, so the manifest was regenerated as
  `MANIFEST-sha256-r2.json`; the first `MANIFEST-sha256.json` is superseded and kept as the record
  (a deletion outside `.cache/` needs the maintainer).
