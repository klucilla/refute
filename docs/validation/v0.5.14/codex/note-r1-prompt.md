# Codex, one round: the v0.5.14 note and its Zenodo draft (read only)

You are a read-only reviewer for the Refute repository (this checkout, `main` at
`d09c168fbeb3d6ec9e4898dbd24b62605a5cc247`). Change nothing. Answer in English.

## What to review (both products together)

1. **The note:** `docs/validation/v0.5.14/note/f1-real-noise-note.md`, with `README.md`,
   `table1.md`, `table1.csv`, `make_table.py` and `word_count.py` in the same folder.
2. **The Zenodo draft:** `docs/validation/v0.5.14/zenodo/` (`deposit/` with its seven files,
   `MANIFEST-sha256.json`, `metadata.json`, `build_deposit.py`, `sources/sources-2026-11-30.md`).

The rules: the approved charter `docs/plans/v0.5.14-f1-note-charter.md` (above all its item 2, the
scope and attribution text, and item 3, the products), `CLAUDE.md` (non-negotiable rules; the
legal-statement rule with `sources/`; never "confirmed" or "discovery"), `docs/data-publication.md`
(only Refute's own results; no restricted data; a license in every record). The records the note
uses are listed with their SHA-256 in the note's `README.md`.

## Questions

1. **Faithfulness:** is every number in the note and in Table 1 equal to the committed records
   (`docs/validation/v0.5.13/step3/s3-result-r.json`, `step3/bm/bm-diagnostic-v2.json`,
   `step3/bm/bo2-report.md`, `step3/c4a/c4a-stage-a.json` and its note)? Does `make_table.py` stay
   within "formatting and direct arithmetic"?
2. **Claims:** does the note claim more than the records show (a population rate, a cause, anything
   about LEO-Vetter's own code or behaviour, a validation)? Are the post hoc parts labelled? Is the
   description of the procedure correct against the v0.5.13 charter's step 3 and the panel tool
   (`docs/validation/v0.5.13/tools/s3_panel.py`) and F1 (`src/refute/packs/tess/screen_d5.py`)?
3. **Form:** RNAAS (at most 1,500 words with title, headers, captions and references; 150 words for
   the abstract; one table; first person singular), the AAS disclosure of LLM use, the
   acknowledgement, and the references (are they real and correctly cited, per the sources record?).
4. **The deposit:** only Refute's own results? Any third-party rows (for example ephemerides,
   catalogue values beyond identifiers) inside the three records? Do the README, metadata and
   manifest agree with each other and with the files? Is every legal or license statement backed
   by the `sources/` record, and marked unconfirmed where it should be?
5. Anything else blocking.

## The answer's form

1. **Verdict:** `APPROVABLE` or `NOT_APPROVABLE` (as drafts; approval is the maintainer's).
2. **Blocking items:** file, line, problem, exact replacement text.
3. **Non-blocking items.**
4. **What you checked and did not check.**
