"""The runner's gate on the frozen bundle (lock-spec, section 7, step 2; stdlib only).

    python3 -I bundle_check.py BUNDLE_DIR LOCK_SHA256

``BUNDLE_DIR`` is ``calibration/v0.5.22`` at the dispatched Refute commit. The lock file
``claim.lock.json`` must have the SHA-256 given by the dispatch (the value approved at the
lock), and every attachment it lists must hash, with the lock's own normalization (CRLF to LF
for a UTF-8 file without NUL, ``refute.core.hashing.sha256_text_normalized``), to the recorded
value. Every file of the bundle's frozen folders must be an attachment, so no unlocked file can
ride along. ``refute verify`` stays the maintainer's local check at the lock (b1); this script
needs nothing outside the standard library, so it runs before anything is installed.
Exit 0 when everything matches; 3 otherwise, with one fixed word on standard error.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path, PurePosixPath

LOCK_NAME = "claim.lock.json"
FROZEN_DIRS = ("compare", "package", "synthetic", "workflow")
FROZEN_TOP = (
    "author-requirements.txt",
    "c1_manifest.csv",
    "c2_commands.json",
    "c2_inventory.csv",
    "c2_volatile.csv",
    "c4_baselines.json",
    "c4_seeds.json",
    "c5_spec.json",
    "lock-spec.md",
    "pins.json",
    "sealing-public.asc",
)


def sha256_text_normalized(data: bytes) -> str:
    if b"\x00" not in data:
        try:
            data.decode("utf-8")
            data = data.replace(b"\r\n", b"\n")
        except UnicodeDecodeError:
            pass
    return hashlib.sha256(data).hexdigest()


def frozen_files(bundle: Path) -> set[str]:
    out = {name for name in FROZEN_TOP if (bundle / name).is_file()}
    for d in FROZEN_DIRS:
        root = bundle / d
        if root.is_dir():
            for p in root.rglob("*"):
                # no exception for __pycache__: the workflow runs every script with -B
                if p.is_file() or p.is_symlink():
                    out.add(p.relative_to(bundle).as_posix())
    return out


def check(bundle: Path, lock_sha256: str) -> str | None:
    """None when the bundle matches; otherwise a fixed reason word."""
    lock_path = bundle / LOCK_NAME
    try:
        raw = lock_path.read_bytes()
    except OSError:
        return "lock_absent"
    if hashlib.sha256(raw).hexdigest() != lock_sha256.lower():
        return "lock_hash"
    try:
        lock = json.loads(raw.decode("utf-8"))
        records = lock["attachments"]
        listed = set()
        for rec in records:
            rel = rec["path"]
            parts = PurePosixPath(rel).parts
            if PurePosixPath(rel).is_absolute() or ".." in parts:
                return "bad_path"
            path = bundle.joinpath(*parts)
            if path.is_symlink() or not path.is_file():
                return "attachment_absent"
            if sha256_text_normalized(path.read_bytes()) != rec["sha256"].lower():
                return "attachment_hash"
            listed.add(PurePosixPath(*parts).as_posix())
    except (KeyError, TypeError, AttributeError, UnicodeDecodeError, json.JSONDecodeError):
        return "lock_format"
    if not set(FROZEN_TOP) <= listed:
        return "missing_frozen"
    if frozen_files(bundle) - listed:
        return "unlocked_file"
    return None


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("bundle_check: usage\n")
        return 2
    reason = check(Path(argv[0]), argv[1])
    if reason is not None:
        sys.stderr.write(f"bundle_check: {reason}\n")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
