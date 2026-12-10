"""The bundle check of v0.5.24 between (b1) and (b2) (lock-spec, section 8), v0.5.23's with its
folder changed. Reads only; writes nothing.

    python -I -B check_bundle.py --root REPO --commit P

``P`` is the commit the lock recorded. ``PASS`` only if all hold, for the folder
``calibration/v0.5.24/`` of the working tree under ``REPO``:

1. the files on disk, apart from the two the lock writes (``claim.lock.json``, ``LOCK_HISTORY.md``),
   are exactly the attachments of ``claim.yaml``, which are exactly the files of that folder in
   ``P`` (no file added, removed or left out, no ``__pycache__``);
2. every attachment's bytes on disk have the SHA-256 of its blob in ``P`` (raw bytes: a line-ending
   change fails here even where the lock's text hashing would not see it).
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

import yaml

BUNDLE = "calibration/v0.5.24"
LOCK_FILES = {"claim.lock.json", "LOCK_HISTORY.md"}
GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0"}


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        env={**os.environ, **GIT_ENV},
    ).stdout


def problems(root: Path, commit: str) -> list[str]:
    folder = root / BUNDLE
    on_disk = set()
    for dirpath, dirs, names in os.walk(folder):
        for d in dirs:
            if d == "__pycache__":
                on_disk.add(Path(dirpath, d).relative_to(folder).as_posix() + "/")
        for name in names:
            on_disk.add(Path(dirpath, name).relative_to(folder).as_posix())
    on_disk -= LOCK_FILES
    claim = yaml.safe_load((folder / "claim.yaml").read_text(encoding="utf-8"))
    attached = {a["path"] for a in claim.get("attachments", [])}
    listed = git(root, "ls-tree", "-r", "--name-only", commit, "--", BUNDLE + "/").decode()
    in_commit = {line[len(BUNDLE) + 1 :] for line in listed.splitlines() if line}
    out = []
    if on_disk != attached:
        out.append("disk_vs_attachments")
    if attached != in_commit:
        out.append("attachments_vs_commit")
    for rel in sorted(attached & on_disk):
        blob = git(root, "cat-file", "blob", f"{commit}:{BUNDLE}/{rel}")
        disk = (folder / rel).read_bytes()
        if hashlib.sha256(disk).digest() != hashlib.sha256(blob).digest():
            out.append("bytes:" + rel)
    return out


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(args[::2], args[1::2], strict=True))
    try:
        found = problems(Path(opts["--root"]), opts["--commit"])
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, yaml.YAMLError):
        found = ["error"]
    print("bundle: " + ("PASS" if not found else "FAIL " + ", ".join(found)))
    return 0 if not found else 1


if __name__ == "__main__":
    sys.exit(main())
