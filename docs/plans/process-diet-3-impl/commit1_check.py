"""Block CD, step 2 / adoption item 3 (a): check commit 1 against the adopted text.

    commit1_check.py <old-rev> <new-rev|WORKTREE> <report-out.json>

For CLAUDE.md and ROADMAP.md, with the adopted texts as ``pd3_resolved.edits()`` gives them (the
final text's blocks at 905a8393 with the adoption comment's resolutions P1 to P15):

1. **At its place, nothing else:** the new file's whitespace-normalized text equals the old one's
   with each text inserted directly after or before its anchor, or replacing it, and nothing
   else.
2. **No other line changed:** in a line diff of old against new, every changed, deleted or
   inserted line lies at an anchor's own lines or directly after or before them.
3. **Whole-line blocks:** the "## Two lanes" section's lines are in CLAUDE.md verbatim and
   contiguous, directly before "## Two modes, one engine" (one blank line between); the P6 line
   is the first non-blank line below ROADMAP.md's closed-phases table.
4. **Round 2's normalization:** each adopted text, normalized as round 2's ``fidelity_check.py``
   normalizes, is in the new file so normalized (this extends that check to the rule files).

Exit code 0 only if every check passes. Prints a summary; writes the full report.
"""

from __future__ import annotations

import difflib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from commit1_apply import anchor_lines  # noqa: E402
from pd3_resolved import ROOT, edits, expected_flat, flat  # noqa: E402

FIDELITY = ROOT / "docs/plans/process-diet-3-codex/round-2/fidelity_check.py"


def load_fidelity_norm():
    spec = importlib.util.spec_from_file_location("fidelity_check", FIDELITY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.norm


def read(rev: str, name: str) -> str:
    if rev == "WORKTREE":
        return (ROOT / name).read_text(encoding="utf-8")
    return subprocess.run(  # noqa: S603,S607
        ["git", "show", f"{rev}:{name}"], cwd=ROOT, capture_output=True, check=True
    ).stdout.decode("utf-8")


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    old_rev, new_rev, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    fid_norm = load_fidelity_norm()
    report: dict[str, object] = {"old": old_rev, "new": new_rev, "files": {}}
    ok = True
    for name, file_edits in edits().items():
        old, new = read(old_rev, name), read(new_rev, name)
        old_lines, new_lines = old.split("\n"), new.split("\n")
        r: dict[str, object] = {}

        # 1. at its place, nothing else
        r["normalized_equal"] = flat(new) == expected_flat(old, file_edits)

        # 2. no other line changed
        allowed_change: set[int] = set()
        allowed_insert: set[int] = set()
        for e in file_edits:
            first, last = anchor_lines(old_lines, e.anchor)
            if e.op == "replace" or e.key.startswith("P5"):
                allowed_change.update(range(first, last + 1))
            if e.op == "insert_after":
                allowed_insert.add(last + 1)
            if e.op == "insert_before":
                allowed_insert.add(first)
                if first > 0 and old_lines[first - 1] == "":
                    # the block brings its own blank line: a diff may align it either side
                    allowed_insert.add(first - 1)
        stray = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
            a=old_lines, b=new_lines, autojunk=False
        ).get_opcodes():
            if tag == "equal":
                continue
            olds = set(range(i1, i2))
            if tag == "insert":
                good = i1 in allowed_insert or (i1 - 1) in allowed_change
            else:
                good = olds <= allowed_change
            if not good:
                stray.append({"op": tag, "old_lines": [i1 + 1, i2], "new_lines": [j1 + 1, j2]})
        r["other_lines_unchanged"] = not stray
        r["stray_hunks"] = stray

        # 3. whole-line blocks
        if name == "CLAUDE.md":
            tl = next(e for e in file_edits if e.key.startswith("two-lanes")).text.split("\n")
            k = new_lines.index("## Two modes, one engine")
            start = k - 1 - len(tl)
            block_ok = new_lines[start : k - 1] == tl
            r["two_lanes_verbatim_before_two_modes"] = (
                block_ok and new_lines[k - 1] == "" and new_lines[start - 1] == ""
            )
        else:
            p6 = next(e for e in file_edits if e.key.startswith("P6")).text
            i = new_lines.index(p6)
            j = i - 1
            while j >= 0 and not new_lines[j].strip():
                j -= 1
            r["p6_first_line_below_table"] = new_lines[j].startswith("| v0.5.14 ")

        # 4. round 2's normalization
        fn = fid_norm(new)
        r["each_text_present_fidelity_norm"] = {e.key: fid_norm(e.text) in fn for e in file_edits}

        file_ok = (
            r["normalized_equal"]
            and r["other_lines_unchanged"]
            and all(r["each_text_present_fidelity_norm"].values())
            and r.get("two_lanes_verbatim_before_two_modes", True)
            and r.get("p6_first_line_below_table", True)
        )
        r["ok"] = file_ok
        ok = ok and file_ok
        report["files"][name] = r
    report["ok"] = ok
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({n: f["ok"] for n, f in report["files"].items()} | {"ok": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
