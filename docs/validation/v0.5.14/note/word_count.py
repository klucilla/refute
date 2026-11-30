"""The v0.5.14 note's word count and table check (RNAAS form: R1, R2 and R4 of the phase's sources
record).

    word_count.py <note.md> <table1.md>

Read only. It counts the words that RNAAS counts: the title, headers, abstract, text, the table's
caption and the references (whitespace-separated tokens, markdown markers removed), and leaves out
the table's rows (R4: "table contents do not count") and HTML comments. It also counts the
abstract alone (150 words are reserved for it, R2) and checks that the table rows in the note are
byte-equal to ``table1.md``. The editorial office's count is final; this is an approximation.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def main() -> int:
    note = Path(sys.argv[1]).read_text(encoding="utf-8")
    table = Path(sys.argv[2]).read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", note, flags=re.S)
    lines = text.splitlines()
    table_lines = [ln for ln in lines if ln.startswith("|")]
    prose = [ln for ln in lines if not ln.startswith("|")]
    words = [w for ln in prose for w in re.sub(r"[#*`]", " ", ln).split() if w.strip("-—–")]
    abstract, inside = [], False
    for ln in prose:
        if ln.startswith("## "):
            inside = ln.strip() == "## Abstract"
            continue
        if inside:
            abstract += [w for w in re.sub(r"[#*`]", " ", ln).split() if w.strip("-—–")]
    out = {
        "words_counted": len(words),
        "limit": 1500,
        "abstract_words": len(abstract),
        "abstract_reserved": 150,
        "table_rows_equal_table1_md": "\n".join(table_lines) + "\n" == table,
    }
    print(json.dumps(out))
    return 0 if out["words_counted"] <= 1500 and out["table_rows_equal_table1_md"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
