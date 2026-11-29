"""AW1 (#218): the blind review of specification correction 3, revision 3; check the package files
that are copies of the commit its MANIFEST names against git, without copying them.

    brsc3r3_check.py <MANIFEST.md>

``br6_check.py``'s rule, with one change: a CLAUDE.md excerpt's source may be written with or
without backticks (this manifest writes "CLAUDE.md, lines a to b"). For each row whose source is a
repository path "whole file", the SHA-256 of ``git show <commit>:<path>`` is compared with the
row's value; for a CLAUDE.md excerpt "lines a to b", the SHA-256 of those lines of
``git show <commit>:CLAUDE.md`` (joined by LF, with and without a final LF). Rows written for the
package are listed and not checked. Output: ``brsc3r3-check.json``. Labels: exploratory,
method_status: not_validated. Verification, not a rerun.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ROW = re.compile(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \| (.+?) \|$")
COMMIT = re.compile(r"commit `([0-9a-f]{40})`")
WHOLE = re.compile(r"^`([^`]+)`, whole file$")
LINES = re.compile(r"^`?CLAUDE\.md`?, lines (\d+) to (\d+)$")


def show(commit: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True
    ).stdout


def main() -> int:
    text = (ROOT / sys.argv[1]).read_text(encoding="utf-8")
    commit = COMMIT.search(text).group(1)
    rows = []
    for line in text.splitlines():
        m = ROW.match(line)
        if not m:
            continue
        name, size, want, source = m.groups()
        w, ln = WHOLE.match(source), LINES.match(source)
        if w:
            blob = show(commit, w.group(1))
            got = [hashlib.sha256(blob).hexdigest()]
            sizes = [len(blob)]
        elif ln:
            a, b = int(ln.group(1)), int(ln.group(2))
            lines = show(commit, "CLAUDE.md").decode("utf-8").split("\n")[a - 1 : b]
            body = "\n".join(lines)
            got = [hashlib.sha256((body + end).encode()).hexdigest() for end in ("\n", "")]
            sizes = [len((body + end).encode()) for end in ("\n", "")]
        else:
            rows.append({"file": name, "checked": False, "source": source})
            continue
        rows.append({"file": name, "source": source, "manifest_sha256": want,
                     "manifest_bytes": int(size), "git_sha256": got, "git_bytes": sizes,
                     "equal": want in got and int(size) in sizes})  # fmt: skip
    out = {"commit": commit, "rows_in_manifest": len(rows), "rows": rows,
           "all_checked_equal": all(r.get("equal") for r in rows if "equal" in r)}  # fmt: skip
    (Path(os.environ["REFUTE_RUN_OUT"]) / "brsc3r3-check.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"commit": commit, "rows": len(rows),
                      "checked": sum("equal" in r for r in rows),
                      "equal": sum(bool(r.get("equal")) for r in rows),
                      "not_checked": [r["file"] for r in rows if "equal" not in r],
                      "all_checked_equal": out["all_checked_equal"]}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
