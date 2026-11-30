"""BV3 (#218, block BV, item 3): delete the regenerable leftovers of v0.5.13 in ``.cache`` that
have no value, by literal path with a prefix guard.

    bv3_delete.py check | delete

The targets are literals below. Each is deleted only if all of its checks pass; otherwise it is
kept and the reason is printed. ``check`` deletes nothing.
- The two 32 MiB random files that the meter's demo unit (``tools/demo.py``, ``retain-write``)
  wrote to test the disk bound; each must be exactly 32 MiB and the only file of its folder,
  which is then removed.
- Four working copies of committed files; each must be byte-equal to the named file's blob at
  ``HEAD``. An emptied folder is then removed.

Guards for every path: inside ``.cache`` (resolved), not ``.cache`` itself, not inside
``.cache/v0513/runs``, not a link or junction, and not tracked by git. Prints one JSON object.
Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = (ROOT / ".cache").resolve()
RUNS = (ROOT / ".cache/v0513/runs").resolve()
MIB32 = 32 << 20

RANDOM_FILES = (
    ".cache/v0513/demo/retained.bin",
    ".cache/v0513prep/selftest/work/demo/retained.bin",
)
COPIES = (
    (".cache/v0513/be2/s3-manifest-s2.copy.json",
     ("docs/validation/v0.5.13/manifests/s3-manifest-s2.json",)),
    (".cache/v0513/bh3-manifest-copy.json",
     ("docs/validation/v0.5.13/manifests/s3-screening-manifest-2.json",
      "docs/validation/v0.5.13/manifests/s3-screening-manifest-3.json",
      "docs/validation/v0.5.13/manifests/s3-manifest-r.json")),
    (".cache/v0513/amendment-8-blob.md",
     ("docs/plans/v0.5.13-charter-amendment-8-download-ceiling.md",)),
    (".cache/v0513/amendment-8-copy.md",
     ("docs/plans/v0.5.13-charter-amendment-8-download-ceiling.md",)),
)  # fmt: skip


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _is_link(p: Path) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    attrs = getattr(st, "st_file_attributes", 0)
    return stat.S_ISLNK(st.st_mode) or bool(attrs & 0x400)


def _guard(rel: str) -> str | None:
    p = ROOT / rel
    if _is_link(p) or _is_link(p.parent):
        return "a link or junction"
    r = p.resolve()
    if CACHE not in r.parents:
        return "outside .cache"
    if r == RUNS or RUNS in r.parents:
        return "inside the meter's runs folder"
    if _git("ls-files", "--", rel).stdout.strip():
        return "tracked by git"
    if not p.is_file():
        return "not a file"
    return None


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _plan() -> list[dict]:
    rows = []
    for rel in RANDOM_FILES:
        p = ROOT / rel
        row = {"path": rel, "kind": "demo random file"}
        why = _guard(rel)
        if why is None and p.stat().st_size != MIB32:
            why = f"size {p.stat().st_size}, not 32 MiB"
        if why is None and [c.name for c in p.parent.iterdir()] != [p.name]:
            why = "its folder holds other entries"
        if why is None:
            row["bytes"] = p.stat().st_size
            row["remove_folder"] = p.parent.relative_to(ROOT).as_posix()
        row["reason_kept"] = why
        rows.append(row)
    for rel, sources in COPIES:
        p = ROOT / rel
        row = {"path": rel, "kind": "copy of a committed file"}
        why = _guard(rel)
        if why is None:
            data = p.read_bytes()
            row["bytes"] = len(data)
            row["sha256"] = _sha(data)
            equal = []
            for src in sources:
                blob = _git("show", f"HEAD:{src}")
                if blob.returncode == 0 and _sha(blob.stdout) == row["sha256"]:
                    equal.append(src)
            row["equal_to_head_blob_of"] = equal
            if not equal:
                why = "equal to none of the named committed files"
        row["reason_kept"] = why
        rows.append(row)
    return rows


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("check", "delete"):
        print(json.dumps({"ok": False, "error": "usage: bv3_delete.py check|delete"}))
        return 2
    rows = _plan()
    deleted_bytes = 0
    if mode == "delete":
        for row in rows:
            if row["reason_kept"] is not None:
                row["deleted"] = False
                continue
            p = ROOT / row["path"]
            if _guard(row["path"]) is not None:
                row["deleted"] = False
                row["reason_kept"] = "guard failed at deletion"
                continue
            p.unlink()
            deleted_bytes += row["bytes"]
            row["deleted"] = True
            folder = p.parent
            if not any(folder.iterdir()) and CACHE in folder.resolve().parents:
                folder.rmdir()
                row["folder_removed"] = folder.relative_to(ROOT).as_posix()
    out = {"mode": mode, "targets": rows, "deleted_bytes": deleted_bytes,
           "head": _git("rev-parse", "HEAD").stdout.decode().strip(), "ok": True}  # fmt: skip
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
