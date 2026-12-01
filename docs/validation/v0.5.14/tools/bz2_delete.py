"""BZ2 (#218, block BZ, item 2 (a)): delete the source of the two-lanes blind review from ``.cache``
after it was stored, by literal path with a prefix guard.

    bz2_delete.py check | delete

The file ``.cache/v0514/two-lanes-blind-review/answer.md`` is deleted only if it is byte-equal to
the copy committed at ``HEAD`` as ``docs/plans/two-lanes-blind-review/answer.md``; its folder is
then removed if empty. Guards: ``scripts/cache_guard.py`` (strictly inside ``.cache``; no link,
junction or reparse point on any component from the root down; the resolved ``.cache`` inside
the root; #59, finding 1), not tracked by git. ``check`` deletes nothing. Prints one JSON object.
Offline.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TARGET = ".cache/v0514/two-lanes-blind-review/answer.md"
STORED = "docs/plans/two-lanes-blind-review/answer.md"


def _load_cache_guard():
    spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_guard = _load_cache_guard()


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _problem() -> str | None:
    p = ROOT / TARGET
    why = cache_guard.problem(TARGET, inside=".cache")
    if why is not None:
        return why
    if _git("ls-files", "--", TARGET).stdout.strip():
        return "tracked by git"
    if not p.is_file():
        return "not a file"
    blob = _git("show", f"HEAD:{STORED}")
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if blob.returncode != 0 or hashlib.sha256(blob.stdout).hexdigest() != sha:
        return "not byte-equal to the stored copy at HEAD"
    return None


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("check", "delete"):
        print(json.dumps({"ok": False, "error": "usage: bz2_delete.py check|delete"}))
        return 2
    why = _problem()
    out = {"mode": mode, "path": TARGET, "reason_kept": why, "deleted": False}
    if why is None:
        p = ROOT / TARGET
        out["bytes"] = p.stat().st_size
        out["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
        if mode == "delete":
            p.unlink()
            out["deleted"] = True
            folder = p.parent
            if not any(folder.iterdir()) and cache_guard.problem(folder, inside=".cache") is None:
                folder.rmdir()
                out["folder_removed"] = folder.relative_to(ROOT).as_posix()
    out["head"] = _git("rev-parse", "HEAD").stdout.decode().strip()
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
