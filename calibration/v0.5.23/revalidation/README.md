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
  - 13 rows carry the reason their written form differs from the bare digits: numbers written as words
    (C1-09, C1-10, C1-12, C1-20, C1-27, C1-30, C1-31, C1-36), superscript exponents (C1-33, C1-43), and
    block GA's translations (C1-08, C1-23, C1-49).
  - 3 rows read the significant digits of an integer with trailing zeros (C1-39, C1-46, C1-48).
- **Digit boundaries:** a printed value counts as written only as a whole number. C1-30's 0 is not the
  0 of "10 000", and C1-36's 7 is not the 7 of "TYC 7188"; both are words in the text.
