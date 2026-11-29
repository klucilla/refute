"""AW4 (#218): check that each exact replacement text of the blind review of correction 3,
revision 3 (``result/answer.md``, section 2, the quoted blocks) appears in a revision, line by line
and in order, up to leading indentation. Verification, not a rerun.

    brtexts_check.py <answer.md> <revision.md>

A quoted block is a run of lines whose first non-space characters are ``>``. Each line is taken
without its leading spaces, its ``>`` and one following space, then without leading spaces. The
block passes if its lines, so stripped, occur as consecutive lines of the revision, each stripped
of its leading spaces. Output: ``brtexts-check.json`` and one JSON line. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
QUOTE = re.compile(r"^\s*> ?(.*)$")
ITEM = re.compile(r"^\*\*(B\d)\.")


def blocks(text: str) -> list[dict]:
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("## 2."))
    end = next(i for i, ln in enumerate(lines) if ln.startswith("## 3."))
    out, cur, item = [], None, None
    for ln in lines[start:end]:
        m = ITEM.match(ln)
        if m:
            item = m.group(1)
        q = QUOTE.match(ln)
        if q:
            if cur is None:
                cur = {"item": item, "lines": []}
                out.append(cur)
            cur["lines"].append(q.group(1).lstrip())
        else:
            cur = None
    for b in out:
        while b["lines"] and b["lines"][-1] == "":
            b["lines"].pop()
    return out


def found(block: list[str], rev: list[str]) -> int | None:
    n = len(block)
    for i in range(len(rev) - n + 1):
        if rev[i : i + n] == block:
            return i + 1
    return None


def main() -> int:
    answer = (ROOT / sys.argv[1]).read_text(encoding="utf-8")
    rev = [ln.lstrip() for ln in (ROOT / sys.argv[2]).read_text(encoding="utf-8").splitlines()]
    rows = []
    for b in blocks(answer):
        at = found(b["lines"], rev)
        rows.append({"item": b["item"], "lines": len(b["lines"]), "first_line": b["lines"][0][:80],
                     "found_at_line": at})  # fmt: skip
    out = {"answer": sys.argv[1], "revision": sys.argv[2], "blocks": rows,
           "all_found": all(r["found_at_line"] for r in rows)}  # fmt: skip
    (Path(os.environ["REFUTE_RUN_OUT"]) / "brtexts-check.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"blocks": len(rows), "found": sum(bool(r["found_at_line"]) for r in rows),
                      "missing": [r for r in rows if not r["found_at_line"]]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
