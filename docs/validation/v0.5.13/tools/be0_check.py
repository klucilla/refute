"""BE0 (#218): check that the maintainer's rerun approval for version 2 of the #227 procedure is
on #218, unedited, and that the commit and the three SHA-256 values it names are the files'
blobs at that commit (``c59e3937...``, the prefix BE0 names), at HEAD and in the working tree.
Read only.

    be0_check.py <comments.json>

``comments.json`` is the output of ``gh api repos/klucilla/refute/issues/218/comments?...``. The
check keeps the owner's comments of issue 218 whose first line starts with the approval token.
In such a comment it reads every 40-hex commit id and, for each expected file, the 64-hex values
on the lines that name its path. It requires exactly one such comment, unedited, and among the
commits it names exactly one whose blobs match; that commit must start with ``c59e3937`` and be
the last commit that touched each file; each file's named SHA-256 must equal its blob at that
commit, at HEAD and its working-tree bytes, and the file must be clean. It prints the comment's
body too. Prints one JSON line. Offline except for git.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOKEN = "APPROVE-BE-RERUN-M227-SC3-V2"
PREFIX = "c59e3937"
HEX64 = re.compile(r"\b([0-9a-f]{64})\b")
COMMIT = re.compile(r"\b([0-9a-f]{40})\b")
EXPECTED = (
    "docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py",
    "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py",
    "docs/validation/v0.5.13/units/m227-sc3-probe-v2.json",
)


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=check,
    )


def _blob(rev: str, rel: str) -> str | None:
    out = _git("show", f"{rev}:{rel}", check=False)
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None


def _fits(k: str, named: dict) -> bool:
    return all(len(named[r]) == 1 and _blob(k, r) == named[r][0] for r in EXPECTED)


def main() -> int:
    comments = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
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
        commits = sorted(set(COMMIT.findall(body)))
        named = {}
        for rel in EXPECTED:
            vals = {v for ln in lines if rel in ln for v in HEX64.findall(ln)}
            named[rel] = sorted(vals)

        matching = [k for k in commits if _fits(k, named)]
        row = {"id": c["id"], "url": c["html_url"], "created_at": c["created_at"],
               "updated_at": c["updated_at"], "unedited": c["created_at"] == c["updated_at"],
               "body": body, "commits_named": commits, "named_sha256": named,
               "matching_commits": matching}  # fmt: skip
        files = []
        if len(matching) == 1:
            k = matching[0]
            for rel in EXPECTED:
                last = _git("log", "-1", "--format=%H", "--", rel).stdout.decode().strip()
                status = _git("status", "--porcelain", "--", rel).stdout.decode().strip()
                tree = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
                files.append({"path": rel, "named_sha256": named[rel][0],
                              "sha256_at_commit": _blob(k, rel),
                              "sha256_at_head": _blob("HEAD", rel),
                              "sha256_in_tree": tree, "last_commit": last, "clean": status == "",
                              "ok": named[rel][0] == _blob(k, rel) == _blob("HEAD", rel) == tree
                              and last == k and status == ""})  # fmt: skip
        row["files"] = files
        row["ok"] = (
            row["unedited"]
            and len(matching) == 1
            and matching[0].startswith(PREFIX)
            and len(files) == 3
            and all(f["ok"] for f in files)
        )
        found.append(row)
    head = _git("rev-parse", "HEAD").stdout.decode().strip()
    ok = len(found) == 1 and found[0]["ok"]
    print(json.dumps({"token": TOKEN, "head": head, "matches": found, "ok": ok}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
