GPT-6

## Findings

All paths below are relative to `docs/validation/v0.5.25/` unless otherwise indicated.

1. **Blocking | `reading-sheet-b.md:91-95`**  
   **The instruction for answering yes is too permissive.** It allows a yes if Refute asks the same question of the same data **or** the transformation is fair to the printed number. These are separate requirements. For example, in C1-23, the maintainer could agree that the same fraction is being examined while disagreeing with the replacement of the author's tolerance, yet still answer yes under the first alternative. That would conceal a disagreement that charter §4.4 requires to make the row `unresolved`, potentially producing an incorrect criterion 2 status.
   
   **Smallest fix:** Require agreement with the source data, expression and every stated transformation under §4.3. Explicitly say that disagreement with any component means no.

2. **Non-blocking | `reading-sheet-b.md:101-107,114,128,135`**  
   **The author's tolerance column conflates zero tolerance with exact equality.** All 31 calls using the default tolerance are labelled `exact`. The actual definition in `e1b/summary.json:71` allows an absolute difference of `1e-12` for numeric operands. The definition row and transformation notes correctly explain this, but the individual cells contradict that explanation, particularly for C1-08, C1-22 and C1-29, where preserving the distinction was the purpose of HL-1.
   
   **Smallest fix:** Replace `exact` in the author's tolerance column with `0.0 (default)`. Reserve `exact` for Refute's predicate. Keep the distinction between numeric comparison and equality for lists and strings.

3. **Non-blocking | `reading-sheet-b.md:28-30,66`**  
   **The PDF reading is primed toward agreement.** Announcing that E3b matched all 54 rows before the human reading creates an expectation of success. For C1-33, the sheet additionally says that the new rule resolves it, while the actual reading row omits the terminal full stop and following numbered heading, precisely the boundary that caused E3's failure. The linked README discloses the history fairly, and the general instructions request inspection of what follows the value, so the evidence remains accessible.
   
   **Smallest fix:** Move the aggregate outcome after the reading table. Ask the maintainer specifically to determine whether C1-33 ends with the exponent, whether the point terminates the sentence, and whether the following `3.3.` begins a separate heading. Retain the disclosure that the rule was written with the layout known.

4. **Non-blocking | `reading-sheet-b.md:104,106`**  
   **The descriptions of `J` and `ROWS()` overstate equivalence.** Refute rejects duplicate JSON keys, non-finite JSON constants, duplicate CSV headers and irregular CSV row lengths (`calibration/v0.5.25/compare/c1.py:48-81`). The author's ordinary loaders do not necessarily reject them. E2b establishes input identity, without establishing that every input satisfies these parsing restrictions.
   
   **Smallest fix:** Qualify the equivalence as applying to inputs accepted by Refute's stricter readers, and name those restrictions once.

5. **Non-blocking | `e2b/README.md:11-12`**  
   **The count of expression inputs is imprecise.** The manifest's expressions name ten files, comprising nine summaries and `candidates_final.csv`. `SHA256SUMS` is added separately by the input check (`calibration/v0.5.25/inputs.py:193`). All eleven recorded hashes are correct.
   
   **Smallest fix:** Say “the ten files named by the manifest's expressions and `SHA256SUMS`.”

## Checked and correct

The five commits and six appended entries (`run-log.jsonl:13-18`) establish the approved order, one recorded attempt each, commit `96f8ddf4`, approval `7673938630`, exit codes 0, known consumption, matching recorded input hashes and disk bounds below 0.853 GB. All six committed output hashes and sizes verify. E1b has 54 rows, zero unresolved and no manifest changes. E2b retains all eleven E2 hashes and adds only three provenance fields. E3b matches 54 rows with E3's recorded transcription hash. All 54 sheet excerpts, values, page numbers, line locations and expressions agree with the committed evidence, and all transformations are represented. The READMEs preserve the earlier attempts and literal limits labels, and describe C1-33's post hoc rule fairly. ROADMAP's caps and deadline agree with the approval. The errata correctly disclose the prior HN deletion deviation and sheet replacement. No additional HO breach of `CLAUDE.md` was established. External approval, CI, original inputs, private transcription and runtime cleanup cannot be independently verified from this clone. Both human readings remain outstanding.
