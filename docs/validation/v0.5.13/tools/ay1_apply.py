"""AY1 (#218): apply the approved src/ diff of correction 3, revision 4 to main's
``screen_d5.py`` and check that the result is byte for byte the working tree's file of AX5.
It writes nothing outside ``.cache/v0513/ay1/`` and never touches the repository's index.

    ay1_apply.py <ay0 result JSON>

Steps:

1. Reads the approved patch's SHA-256 from AY0's result (``patch_sha256_in_git``; never typed)
   and checks it against ``git show HEAD:<patch>`` and against the working tree's patch file.
2. Applies that patch with ``git apply --cached`` to a temporary index read from ``HEAD``
   (``GIT_INDEX_FILE`` under ``.cache/v0513/ay1/``), so the patch lands on main's file and nowhere
   else, and reads the resulting blob.
3. Compares that blob, byte for byte, with the working tree's ``screen_d5.py`` (raw bytes, no
   filters), and reports both SHA-256 values, sizes and git blob ids.

Prints one JSON line. Offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PATCH = "docs/plans/v0.5.13-spec-correction-3-r4/src-diff-proposed.patch"
TARGET = "src/refute/packs/tess/screen_d5.py"
WORK = ROOT / ".cache" / "v0513" / "ay1"


def _git(*args: str, env: dict | None = None, data: bytes | None = None) -> bytes:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=True,
        env=env,
        input=data,
    ).stdout


def main() -> int:
    ay0 = json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8"))
    approved = ay0["patch_sha256_in_git"]
    WORK.mkdir(parents=True, exist_ok=True)
    patch_head = _git("show", f"HEAD:{PATCH}")
    patch_tree = (ROOT / PATCH).read_bytes()
    out = {
        "approved_patch_sha256_from_ay0": approved,
        "ay0_ok": ay0.get("ok"),
        "patch_sha256_at_head": hashlib.sha256(patch_head).hexdigest(),
        "patch_sha256_in_tree": hashlib.sha256(patch_tree).hexdigest(),
    }
    out["patch_ok"] = out["patch_sha256_at_head"] == approved == out["patch_sha256_in_tree"]
    patch_file = WORK / "approved.patch"
    patch_file.write_bytes(patch_head)
    index = WORK / "index.tmp"
    if index.exists():
        index.unlink()
    env = dict(os.environ)
    env["GIT_INDEX_FILE"] = str(index)
    _git("read-tree", "HEAD", env=env)
    head_blob = _git("ls-files", "-s", "--", TARGET, env=env).decode().split()[1]
    _git("apply", "--cached", "--whitespace=nowarn", str(patch_file), env=env)
    applied_blob = _git("ls-files", "-s", "--", TARGET, env=env).decode().split()[1]
    applied = _git("cat-file", "blob", applied_blob)
    (WORK / "screen_d5.applied.py").write_bytes(applied)
    tree = (ROOT / TARGET).read_bytes()
    tree_blob = _git("hash-object", "--no-filters", "--", TARGET).decode().strip()
    out |= {
        "main_head": _git("rev-parse", "HEAD").decode().strip(),
        "head_blob": head_blob,
        "applied_blob": applied_blob,
        "tree_blob_no_filters": tree_blob,
        "applied_sha256": hashlib.sha256(applied).hexdigest(),
        "tree_sha256": hashlib.sha256(tree).hexdigest(),
        "applied_bytes": len(applied),
        "tree_bytes": len(tree),
        "tree_has_crlf": b"\r\n" in tree,
    }
    out["byte_identical"] = applied == tree
    out["ok"] = bool(out["patch_ok"] and out["ay0_ok"] and out["byte_identical"])
    index.unlink()
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
