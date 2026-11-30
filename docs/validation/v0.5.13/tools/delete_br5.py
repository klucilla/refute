"""Delete the finished M45 build trees and their builds, by literal path (v0.5.13; the
maintainer's block BR, item 5, recorded in #218 comment 7266310897).

    unit delete-br5:  {python} -I -B docs/validation/v0.5.13/tools/delete_br5.py

It takes no arguments: the only paths it may delete are the six literals below, all inside
``.cache/v0513prep/m45/``. They are regenerable and hold nothing of value:
- ``tree-1`` to ``tree-3`` are three exports of the repository at the ref named in the committed
  ``docs/plans/release-workflow-review/m45-builds.json``, made for the reproducible-build check;
- ``dist-1`` to ``dist-3`` are the builds whose bytes and SHA-256 that committed record holds.

**The checks, all before any deletion:**
- every path resolves to a directory directly inside ``.cache/v0513prep/m45/`` (prefix guard);
- nothing under them is tracked by git;
- the committed record is tracked at ``HEAD``, and each wheel and sdist in ``dist-<n>`` has the
  size and SHA-256 the record gives for build ``<n>``.

If any check fails, nothing is deleted. It prints each path's file count and bytes.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PREFIX = (ROOT / ".cache" / "v0513prep" / "m45").resolve()
RECORD = "docs/plans/release-workflow-review/m45-builds.json"
TARGETS = (
    ".cache/v0513prep/m45/tree-1",
    ".cache/v0513prep/m45/tree-2",
    ".cache/v0513prep/m45/tree-3",
    ".cache/v0513prep/m45/dist-1",
    ".cache/v0513prep/m45/dist-2",
    ".cache/v0513prep/m45/dist-3",
)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)  # noqa: S603, S607


def tally(path: Path) -> tuple[int, int]:
    files = [p for p in path.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def main() -> int:
    if len(sys.argv) != 1:
        raise SystemExit("refused: this unit takes no arguments")
    problems, report = [], {"targets": []}
    shown = git("show", f"HEAD:{RECORD}")
    if shown.returncode != 0:
        problems.append(f"{RECORD} is not tracked at HEAD")
        builds = {}
    else:
        builds = json.loads(shown.stdout.decode("utf-8"))["builds"]
    for rel in TARGETS:
        path = (ROOT / rel).resolve()
        entry = {"path": rel, "inside_prefix": path.parent == PREFIX, "is_dir": path.is_dir()}
        listed = git("ls-files", "--", rel).stdout.strip()
        entry["tracked_files"] = len(listed.splitlines()) if listed else 0
        if entry["is_dir"]:
            entry["files"], entry["bytes"] = tally(path)
        if not entry["inside_prefix"] or not entry["is_dir"] or entry["tracked_files"]:
            problems.append(f"{rel}: {entry}")
        name = Path(rel).name
        if name.startswith("dist-") and entry["is_dir"]:
            build = builds.get(name.split("-", 1)[1], {})
            for art in sorted(p for p in path.iterdir() if p.suffix in (".whl", ".gz")):
                want = build.get(art.name, {})
                data = art.read_bytes()
                ok = (
                    want.get("bytes") == len(data)
                    and want.get("sha256") == hashlib.sha256(data).hexdigest()
                )
                entry.setdefault("artifacts_match_record", {})[art.name] = ok
                if not ok:
                    problems.append(f"{rel}/{art.name} differs from {RECORD}")
        report["targets"].append(entry)
    if problems:
        report["refused"] = problems
        print(json.dumps(report, indent=1))
        return 2
    for entry in report["targets"]:
        path = (ROOT / entry["path"]).resolve()
        shutil.rmtree(path)
        entry["deleted"] = not path.exists()
    print(json.dumps(report, indent=1))
    return 0 if all(e["deleted"] for e in report["targets"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
