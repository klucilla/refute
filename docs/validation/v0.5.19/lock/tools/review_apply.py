"""APPLY-V0519 (#218, comment 7410725904), items 2 and 4: the blind review's changes to pool rule
amendment 1, its reviewer copy and charter amendment 1, derived from the stored records only.

    .venv/Scripts/python.exe docs/validation/v0.5.19/lock/tools/review_apply.py apply
    .venv/Scripts/python.exe docs/validation/v0.5.19/lock/tools/review_apply.py check [--head]

Every old and new text is read from the stored answer
(``docs/plans/v0.5.19-amendment-review/answer.md``, SHA-256 checked), never typed: the fenced
blocks (B1, N2, N4), the ``- Old:``/``- New:`` lines (N1, N5) and the ``Old: ... New: ...`` lines
of the charter amendment's section (N7, N8, N9; `` / `` joins the lines of a multi-line text).
The N6 sentence is APPLY-V0519 item 4's text from the stored approval record
(``lock/sources/apply-v0519.json``), its first letter capitalized, inserted in the change block
after the supporting condition's last sentence. Each old text must occur exactly once in the
file it changes. Charter amendment 1's two SHA-256 citations are then set to the new files'
values.

``apply`` writes the three files from their bytes at the base commit (9a5979c5, the reviewed
package). ``check`` recomputes them from the base commit and compares them with the working tree
(or, with ``--head``, with HEAD's blobs): equal means the diff since the base is exactly these
replacements, the N6 sentence and the two SHA-256 citations. Labels: ``exploratory``,
``method_status: not_validated``.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
BASE = "9a5979c5d0cb9409231e19c3f60a2abf322c3f5f"
ANSWER = "docs/plans/v0.5.19-amendment-review/answer.md"
ANSWER_SHA = "2e3264607971202834faba0752c78cf54db1e936e79bedaccd6eff53bad054bc"  # APPLY item 1
APPLY = "docs/validation/v0.5.19/lock/sources/apply-v0519.json"
AUTH = "docs/plans/v0.5.19-pool-rule-amendment-1.md"
BLIND = "docs/plans/v0.5.19-amendment-review/amendment-blind.md"
CHARTER_AM = "docs/plans/v0.5.19-charter-amendment-1.md"
ANCHOR = "> does not meet these conditions, leaves the sector unresolved.\n"


def git_blob(rev: str, rel: str) -> str:
    out = subprocess.run(["git", "show", f"{rev}:{rel}"], cwd=ROOT, capture_output=True, check=True)
    return out.stdout.decode("utf-8")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def changes() -> tuple[dict[str, list[tuple[str, str, str]]], str]:
    """The replacements per file, as (id, old, new), and the N6 sentence."""
    raw = (ROOT / ANSWER).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ANSWER_SHA:
        raise SystemExit("refused: the stored answer's SHA-256 differs from APPLY-V0519 item 1")
    ans = raw.decode("utf-8")
    fenced = re.findall(r"^```\n(.*?)\n```$", ans, re.S | re.M)
    if len(fenced) != 6:
        raise SystemExit(f"refused: {len(fenced)} fenced blocks, not 6 (B1, N2, N4)")
    lines = ans.split("\n")
    olds = [ln[len("- Old: `") : -1] for ln in lines if ln.startswith("- Old: `")]
    news = [ln[len("- New: `") : -1] for ln in lines if ln.startswith("- New: `")]
    if len(olds) != 2 or len(news) != 2:
        raise SystemExit("refused: not exactly two '- Old:'/'- New:' pairs (N1, N5)")
    pair = re.compile(r"^  - (CA lines? [0-9-]+|AB line 6 \(header[^)]*\))\. Old: (.*) New: (.*)$")
    ca, ab6 = [], []
    for ln in lines:
        m = pair.match(ln)
        if m:
            old = "\n".join(re.findall(r"`([^`]*)`", m.group(2)))
            new = "\n".join(re.findall(r"`([^`]*)`", m.group(3)))
            (ab6 if m.group(1).startswith("AB") else ca).append((m.group(1), old, new))
    if len(ca) != 5 or len(ab6) != 1:
        raise SystemExit(f"refused: {len(ca)} charter pairs (want 5: N7 x3, N8, N9), {len(ab6)} AB")
    shared = [
        ("B1", fenced[0], fenced[1]),
        ("N1", olds[0], news[0]),
        ("N2", fenced[2], fenced[3]),
        ("N4", fenced[4], fenced[5]),
        ("N5", olds[1], news[1]),
        ("N7 (" + ab6[0][0] + ")", ab6[0][1], ab6[0][2]),
    ]
    ids = ["N7 (CA line 14)", "N7 (CA lines 20-21)", "N8 (CA lines 19-20)", "N9 (CA line 22)",
           "N7 (CA line 41)"]  # fmt: skip
    where = [c[0] for c in ca]
    if where != ["CA line 14", "CA lines 20-21", "CA line 41", "CA lines 19-20", "CA line 22"]:
        raise SystemExit(f"refused: unexpected charter pairs {where}")
    order = [0, 1, 3, 4, 2]
    ca_changes = [(ids[i], ca[j][1], ca[j][2]) for i, j in enumerate(order)]
    body = json.loads((ROOT / APPLY).read_text(encoding="utf-8"))["body"]
    m = re.search(r"\n4\. N6: (.*?) This sentence is added", body, re.S)
    if not m:
        raise SystemExit("refused: APPLY-V0519 item 4's sentence not found")
    n6 = m.group(1)[0].upper() + m.group(1)[1:]
    return {AUTH: shared, BLIND: shared, CHARTER_AM: ca_changes}, n6


def replace_once(text: str, cid: str, old: str, new: str, rel: str) -> str:
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"refused: {cid} old text occurs {n} times in {rel}")
    return text.replace(old, new)


def derive() -> dict[str, str]:
    """The three files, recomputed from their bytes at BASE."""
    per_file, n6 = changes()
    out = {}
    for rel in (AUTH, BLIND):
        text = git_blob(BASE, rel)
        for cid, old, new in per_file[rel]:
            text = replace_once(text, cid, old, new, rel)
        wrapped = "".join(f"> {ln}\n" for ln in textwrap.wrap(n6, width=98))
        text = replace_once(text, "N6 anchor", ANCHOR, ANCHOR + wrapped, rel)
        out[rel] = text
    text = git_blob(BASE, CHARTER_AM)
    for cid, old, new in per_file[CHARTER_AM]:
        text = replace_once(text, cid, old, new, CHARTER_AM)
    for rel in (AUTH, BLIND):
        pat = re.compile(r"(`" + re.escape(rel) + r"`, SHA-256\s+`)[0-9a-f]{64}(`)")
        text, n = pat.subn(lambda mm, rel=rel: mm.group(1) + sha(out[rel]) + mm.group(2), text)
        if n != 1:
            raise SystemExit(f"refused: {rel} is cited {n} times in {CHARTER_AM}")
    out[CHARTER_AM] = text
    return out


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    want = derive()
    if mode == "apply":
        for rel, text in want.items():
            (ROOT / rel).write_bytes(text.encode("utf-8"))
            print("wrote", rel, sha(text))
        return 0
    head = "--head" in sys.argv
    bad = 0
    for rel, text in want.items():
        got = git_blob("HEAD", rel) if head else (ROOT / rel).read_bytes().decode("utf-8")
        ok = got == text
        bad += not ok
        print("ok " if ok else "DIFF", rel, sha(got))
    per_file, n6 = changes()
    for rel, items in per_file.items():
        print(rel, "applied:", ", ".join(c[0] for c in items))
    print("N6 sentence (AUTH and BLIND change block):", n6)
    print("check:", "ok" if not bad else f"{bad} file(s) differ from base + the listed changes")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
