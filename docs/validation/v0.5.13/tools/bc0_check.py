"""BC0 (#218): check that the maintainer's rerun approval for the #227 assertions on the src/
commit is on #218, unedited, and that the commit and the three SHA-256 values it names are the
files' bytes in git and in the working tree. Read only.

    bc0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/218/comments?...`` (a
meter run's stdout). The check keeps the comments of issue 218 by the repository owner
(``klucilla``, association ``OWNER``) whose first line starts with the approval token. In such a
comment it reads the procedure commit from the line ``... as committed in <40 hex>:`` and every
line ``- <path>, SHA-256 <64 hex>``. For each named file it requires:

- the SHA-256 of its blob at the procedure commit, at HEAD and of its working-tree bytes all
  equal the named value;
- the last commit that touched it (``git log -1 -- <path>``) is the procedure commit;
- ``git status --porcelain -- <path>`` is empty.

It requires exactly one such comment, unedited, naming exactly the three expected files. Prints
one JSON line. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-BC-RERUN-M227-SC3"
PROCEDURE = re.compile(r"as committed in ([0-9a-f]{40})\b")
FILE_LINE = re.compile(r"^- (\S+), SHA-256 ([0-9a-f]{64})\s*$")
EXPECTED = (
    "docs/validation/v0.5.13/step3/s2/probe_m227_sc3.py",
    "docs/validation/v0.5.13/tools/m227_sc3_probe.py",
    "docs/validation/v0.5.13/units/m227-sc3-probe.json",
)


def _git(*args: str) -> bytes:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout


def _file_row(path: str, value: str, commit: str) -> dict:
    at_commit = hashlib.sha256(_git("show", f"{commit}:{path}")).hexdigest()
    at_head = hashlib.sha256(_git("show", f"HEAD:{path}")).hexdigest()
    in_tree = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
    last = _git("log", "-1", "--format=%H", "--", path).decode().strip()
    status = _git("status", "--porcelain", "--", path).decode().strip()
    return {
        "path": path,
        "named_sha256": value,
        "sha256_at_commit": at_commit,
        "sha256_at_head": at_head,
        "sha256_in_tree": in_tree,
        "last_commit": last,
        "clean": status == "",
        "ok": value == at_commit == at_head == in_tree and last == commit and status == "",
    }


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    head = _git("rev-parse", "HEAD").decode().strip()
    found = []
    for c in comments:
        if not c.get("issue_url", "").endswith("/issues/218"):
            continue
        if (c.get("user") or {}).get("login") != "klucilla":
            continue
        if c.get("author_association") != "OWNER":
            continue
        body = c.get("body") or ""
        lines = body.splitlines()
        if not lines or not lines[0].lstrip().startswith(TOKEN):
            continue
        procedure = PROCEDURE.findall(body)
        named = [m.groups() for ln in lines if (m := FILE_LINE.match(ln.strip()))]
        row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
               "updated_at": c["updated_at"], "first_line": lines[0][:200],
               "unedited": c["created_at"] == c["updated_at"],
               "procedure_commits": procedure, "named_files": [p for p, _ in named]}  # fmt: skip
        row["one_procedure_commit"] = len(procedure) == 1
        row["expected_files"] = sorted(p for p, _ in named) == sorted(EXPECTED)
        row["files"] = (
            [_file_row(p, v, procedure[0]) for p, v in named] if len(procedure) == 1 else []
        )
        row["ok"] = (
            row["unedited"]
            and row["one_procedure_commit"]
            and row["expected_files"]
            and all(f["ok"] for f in row["files"])
        )
        found.append(row)
    ok = len(found) == 1 and found[0]["ok"]
    print(json.dumps({"token": TOKEN, "head": head, "matches": found, "ok": ok}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
