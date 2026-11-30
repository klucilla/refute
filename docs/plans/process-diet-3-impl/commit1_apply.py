"""Block CD, step 2: apply the adopted Process diet 3 text to CLAUDE.md and ROADMAP.md.

    commit1_apply.py

Reads both files at ``HEAD`` (they must be unmodified in the working tree), applies
``pd3_resolved.edits()`` and writes them. Wrapped edits are wrapped at 100 columns with the
indentation of the paragraph they join; "lines" edits are inserted as the block's own lines.
Prints one JSON object. The check is ``commit1_check.py``.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pd3_resolved import ROOT, Edit, edits, flat  # noqa: E402

WIDTH = 100


def anchor_lines(lines: list[str], anchor: str) -> tuple[int, int]:
    """The first and last line index (0-based) that the anchor's flat text covers; unique."""
    words: list[tuple[int, str]] = [(i, w) for i, line in enumerate(lines) for w in line.split()]
    text = " ".join(w for _, w in words)
    a = flat(anchor)
    if text.count(a) != 1:
        raise SystemExit(f"anchor occurs {text.count(a)} times: {a[:60]!r}")
    start = text.index(a)
    end = start + len(a)
    pos = 0
    first = last = -1
    for i, w in words:
        w_start, w_end = pos, pos + len(w)
        if w_end > start and first < 0:
            first = i
        if w_start < end:
            last = i
        pos = w_end + 1
    return first, last


def continuation_indent(line: str) -> str:
    m = re.match(r"^(\s*)(\d+\.|-)\s+", line)
    return " " * len(m.group(0)) if m else re.match(r"^(\s*)", line).group(1)


def wrap(text: str, indent: str) -> list[str]:
    t = flat(text)
    bullet = "- " if t.startswith("- ") else ""
    body = t[len(bullet) :]
    return textwrap.wrap(
        body,
        width=WIDTH,
        initial_indent=indent + bullet,
        subsequent_indent=indent + " " * len(bullet),
        break_long_words=False,
        break_on_hyphens=False,
    )


def apply(lines: list[str], e: Edit) -> list[str]:
    first, last = anchor_lines(lines, e.anchor)
    if e.op == "insert_before" and e.layout == "lines":
        if lines[first].strip() != flat(e.anchor):
            raise SystemExit(f"{e.key}: anchor is not a whole line")
        return lines[:first] + e.text.split("\n") + [""] + lines[first:]
    if e.op == "insert_after" and e.key.startswith("P5"):
        line = lines[last]
        tail = flat(e.anchor).split(" ")[-1]
        if not line.rstrip().endswith(tail):
            raise SystemExit("P5: the anchor does not end its line")
        indent = continuation_indent(lines[first])
        head, _, rest = flat(e.text).partition(" ")  # ","  +  "for ... changes,"
        return lines[:last] + [line.rstrip() + head] + [indent + rest] + lines[last + 1 :]
    if e.op == "insert_after":
        if not flat(lines[last]).endswith(flat(e.anchor).split(" ")[-1]):
            raise SystemExit(f"{e.key}: the anchor does not end its line")
        j = first
        while j > 0 and not re.match(r"^\s*(\d+\.|-)\s+", lines[j]) and lines[j - 1].strip():
            j -= 1
        if flat(e.text).startswith("- "):
            # a new bullet, at the level of the bullet or item the anchor ends
            new = wrap(e.text, re.match(r"^(\s*)", lines[j]).group(1))
        else:
            # the text continues the paragraph or item the anchor ends
            new = wrap(e.text, continuation_indent(lines[j]))
        return lines[: last + 1] + new + lines[last + 1 :]
    # replace
    joined = "\n".join(lines[first : last + 1])
    prefix_line = lines[first]
    a_words = flat(e.anchor).split(" ")
    # text on the first line before the anchor, and on the last line after it
    before = prefix_line[: len(prefix_line) - len(prefix_line.lstrip())]
    first_flat = flat(prefix_line)
    lead = first_flat[: first_flat.find(a_words[0])] if a_words[0] in first_flat else ""
    last_flat = flat(lines[last])
    tail_word = a_words[-1]
    trail = last_flat[last_flat.rfind(tail_word) + len(tail_word) :].strip()
    if flat(joined).count(flat(e.anchor)) != 1:
        raise SystemExit(f"{e.key}: replace anchor not inside its lines")
    marker = re.match(r"^(\s*)(\d+\.|-)\s+", prefix_line)
    base = before if not (marker and lead == "") else marker.group(1)
    text = (lead + " " + flat(e.text) + (" " + trail if trail else "")).strip()
    return lines[:first] + wrap(text, base) + lines[last + 1 :]


def main() -> int:
    if sys.argv[1:]:
        print(__doc__)
        return 2
    out: dict[str, object] = {}
    status = subprocess.run(  # noqa: S603,S607
        ["git", "status", "--porcelain", "--", "CLAUDE.md", "ROADMAP.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    if status.strip():
        print(json.dumps({"ok": False, "error": "CLAUDE.md or ROADMAP.md is modified"}))
        return 1
    for name, file_edits in edits().items():
        path = ROOT / name
        lines = path.read_text(encoding="utf-8").split("\n")
        for e in file_edits:
            lines = apply(lines, e)
        path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        out[name] = len(file_edits)
    print(json.dumps({"ok": True, "edits": out}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
