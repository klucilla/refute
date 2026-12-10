# v0.5.23 revalidation of the 54 C1 rows (block HB, 2026-12-10)

Charter section 3; lock-spec section 3. No manifest expression was parsed or evaluated.

- **Inputs:**
  - `.cache/v0522/inputs/pdf/tyc7188.pdf`, SHA-256 `cd8457178bd7e6fc05220e70a590d826c42a20414163771785a53bab71eef8c5`
    (the pin);
  - `check_paper_numbers.py` at the pinned commit `5c1808b2979a8e8eb5b6e98c7fa8295d675609e2`, git blob
    `be6b4e87209f729b81c9a9a545186ff70fc70268`, read from `.cache/v0522/inputs/repo` (HEAD the pin,
    clean);
  - `../c1_manifest.csv`, SHA-256 `c3b4a925793d7160de15ce38707ad049acae32c442ba46138633434cf5e7a9be`.
- **Commands:**
  - `python -I -B pdf_pages.py tyc7188.pdf pages.txt` wrote the page text (kept in `.cache/hb/`,
    never in git), SHA-256 `4e380a8e6927e3d4907e7c68588b4b67c9013091ffb69ab7af45be94829940a7`;
  - `python -I -B check_rows.py pages.txt ../c1_manifest.csv check_paper_numbers.py revalidation.csv`,
    exit code 0.
- **Result:** [`revalidation.csv`](revalidation.csv), 54 rows, all `unchanged`, none `unresolved`, none
  changed.
  - Every row meets all four checks of `check_rows.py`; no check is waived. Each exception is a positive
    condition that replaces exactly one check:
    - **Written as a word** (`WORDS`; the word must be in the excerpt): C1-08, C1-09, C1-10, C1-12,
      C1-20, C1-27, C1-30, C1-31, C1-36.
    - **C1-08's literal:** the recorded 253 of block GA's translation (`TRANSLATED`), with scale 1.
    - **C1-49, a range row:** the script's literal is `True`, with scale 1; the range's bounds are
      compared with the written values as signed decimals.
  - **Scale:** every literal is compared after multiplying by the row's scale. That is 100 for C1-23
    (0.996 becomes 99.6) and 1 for every other row, so a wrong scale leaves the row `unresolved`.
  - **Signs:** a negative printed value counts as written only with its minus sign before it; no
    printed value of the manifest is negative.
  - `NOTES` also explains the superscript exponents (C1-33, C1-43) and the significant digits of
    integers with trailing zeros (C1-39, C1-46, C1-48).
- **Digit boundaries:** a printed value counts as written only as a whole number. C1-30's 0 is not the
  0 of "10 000", and C1-36's 7 is not the 7 of "TYC 7188"; both are words in the text.
