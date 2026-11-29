"""BG0 (#218, block BG): the record and the deletion of two obsolete, untracked screening
manifests, approved by the maintainer in that block. Nothing else.

    bg0_cleanup.py record   # writes bg0-obsolete-manifests.json (size, SHA-256, reason)
    bg0_cleanup.py delete   # deletes the two, only if the committed record matches them

The rule of ``delete_au6.py``. Checks, before anything is written or deleted (nothing is deleted
if one fails):
- each path is a literal below, resolves inside the project folder (prefix guard), and is a
  regular file;
- ``git ls-files --error-unmatch`` fails for it (it is not tracked), and ``git status
  --porcelain`` lists it as untracked (``??``);
- for ``delete``: the record is committed at HEAD, equal to the working tree, and names each
  file with the SHA-256 and size it has now.
Then ``delete`` deletes the two and checks after that they no longer exist. Prints one JSON line.
Offline. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RECORD = "docs/validation/v0.5.13/step3/screen/bg0-obsolete-manifests.json"
PATHS = {
    "docs/validation/v0.5.13/manifests/s3-screening-manifest.json": (
        "AT4's schema-4 screening manifest (block AT, #218): never committed, approved or pushed; "
        "superseded by schema 5 (BF2), which binds the screening to the corrected F1 and S2"
    ),
    "docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json": (
        "BF2's first schema-5 freeze (unit s3-screen-manifest-r5, attempt aa4af0054ccb...), "
        "written before Codex's BF3 round 1 fixes: its tool SHA-256 is stale; never committed, "
        "approved or pushed. Its metered copy stays in that run's folder under .cache/"
    ),
}


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def problems(rel: str) -> list[str]:
    root = ROOT.resolve()
    p = (ROOT / rel).resolve()
    bad = []
    if not p.is_relative_to(root) or p == root:
        bad.append("outside the project")
    elif not p.is_file():
        bad.append("not a regular file")
    if _git("ls-files", "--error-unmatch", rel).returncode == 0:
        bad.append("tracked")
    status = _git("status", "--porcelain", "--untracked-files=all", "--", rel).stdout.decode()
    if status.strip() != f"?? {rel}":
        bad.append("not listed as untracked")
    return bad


def describe(rel: str) -> dict:
    data = (ROOT / rel).read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def record() -> int:
    bad = {rel: problems(rel) for rel in PATHS}
    if any(bad.values()):
        print(json.dumps({"refused": bad}))
        return 1
    doc = {
        "schema": "refute-v0513-bg0-obsolete-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "BG0 (#218, block BG): the maintainer approved deleting these two untracked "
        "files by literal path, after their SHA-256 and the reason they are obsolete are "
        "recorded in a commit",
        "files": {rel: {**describe(rel), "reason": why} for rel, why in PATHS.items()},
    }
    out = Path(os.environ["REFUTE_RUN_OUT"]) / "bg0-obsolete-manifests.json"
    out.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"recorded": {r: v["sha256"] for r, v in doc["files"].items()}}))
    return 0


def delete() -> int:
    bad = {rel: problems(rel) for rel in PATHS}
    blob = _git("show", f"HEAD:{RECORD}")
    tree = (ROOT / RECORD).read_bytes() if (ROOT / RECORD).is_file() else None
    if blob.returncode != 0 or tree is None or blob.stdout != tree:
        bad["record"] = ["the record is not committed or differs from HEAD"]
    else:
        rec = json.loads(tree.decode("utf-8"))
        for rel in PATHS:
            if not bad[rel] and rec["files"].get(rel, {}).get("sha256") != describe(rel)["sha256"]:
                bad[rel].append("its SHA-256 differs from the committed record")
    if any(bad.values()):
        print(json.dumps({"refused": bad, "deleted": []}))
        return 1
    deleted = []
    for rel in PATHS:
        before = describe(rel)
        (ROOT / rel).resolve().unlink()
        deleted.append({"path": rel, **before, "exists_after": (ROOT / rel).exists()})
    print(json.dumps({"deleted": deleted}))
    return 0 if not any(d["exists_after"] for d in deleted) else 1


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "record":
        return record()
    if mode == "delete":
        return delete()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
