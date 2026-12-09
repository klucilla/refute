"""The runner's gate on the frozen bundle (lock-spec, section 7, step 2; stdlib only).

    python3 -I -B bundle_check.py BUNDLE_DIR LOCK_SHA256

``BUNDLE_DIR`` is ``calibration/v0.5.22`` at the dispatched Refute commit. The lock file
``claim.lock.json`` must have the SHA-256 given by the dispatch (the value approved at the
lock), and:

- every attachment it lists must hash, with the lock's own normalization (CRLF to LF for a UTF-8
  file without NUL, ``refute.core.hashing.sha256_text_normalized``), to the recorded value;
- the claim itself, ``claim.yaml``, is one of those attachments, so its bytes are checked too
  (the lock's ``claim_sha256`` is a canonical hash of the parsed YAML, which the standard library
  cannot recompute; the attachment hash of the same bytes stands in for it);
- every file of the bundle's frozen folders, and every frozen top-level file, must be an
  attachment, so no unlocked file can ride along;
- the Refute code of the checkout (``src/``, ``pyproject.toml``, ``uv.lock``) must have the lock's
  code hash, recomputed here exactly as ``refute.core.codehash.compute_code_hash`` does
  (algorithm ``refute-code-1``; a test pins the two to each other).

``refute verify`` stays the maintainer's local check at the lock (b1); this script needs nothing
outside the standard library, so it runs before anything is installed. Exit 0 when everything
matches; otherwise one fixed word on standard error and the exit code of ``REASONS``.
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
    "claim.yaml",
    "gen_claim.py",
    "lock-spec.md",
    "pins.json",
    "replicate-pack.diff",
    "sealing-public.asc",
)
# the gate prints "gate-refused <code>" (lock-spec, section 7, "Gate codes")
REASONS = {
    "lock_absent": 21,
    "lock_hash": 22,
    "lock_format": 23,
    "bad_path": 24,
    "attachment_absent": 25,
    "attachment_hash": 26,
    "missing_frozen": 27,
    "unlocked_file": 28,
    "code_hash": 29,
}
CODE_ALGORITHM = "refute-code-1"
_CODE_ROOT_FILES = ("pyproject.toml", "uv.lock")
_EXCLUDED_DIR_NAMES = {"__pycache__"}
_EXCLUDED_DIR_SUFFIXES = (".egg-info", ".dist-info")
_EXCLUDED_FILE_SUFFIXES = (".pyc", ".pyo")
_EXCLUDED_FILE_NAMES = {".DS_Store", "Thumbs.db"}


def sha256_text_normalized(data: bytes) -> str:
    if b"\x00" not in data:
        try:
            data.decode("utf-8")
            data = data.replace(b"\r\n", b"\n")
        except UnicodeDecodeError:
            pass
    return hashlib.sha256(data).hexdigest()


def code_hash(root: Path) -> str:
    """``refute-code-1`` of the checkout at ``root`` (``refute.core.codehash``)."""
    root = Path(root)
    entries = []
    for path in (root / "src").rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(
            part in _EXCLUDED_DIR_NAMES or part.endswith(_EXCLUDED_DIR_SUFFIXES)
            for part in rel.parts[:-1]
        ):
            continue
        if rel.name in _EXCLUDED_FILE_NAMES or rel.name.endswith(_EXCLUDED_FILE_SUFFIXES):
            continue
        entries.append((rel.as_posix(), sha256_text_normalized(path.read_bytes())))
    for name in _CODE_ROOT_FILES:
        if (root / name).is_file():
            entries.append((name, sha256_text_normalized((root / name).read_bytes())))
    entries.sort(key=lambda item: item[0])
    text = "".join(f"{digest}  {rel}\n" for rel, digest in entries)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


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


def check(bundle: Path, lock_sha256: str, code_root: Path | None = None) -> str | None:
    """None when the bundle matches; otherwise a fixed reason word. ``code_root`` is the
    checkout holding the bundle (by default the folder two levels above it)."""
    bundle = Path(bundle)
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
        code = lock["code"]
        if code["algorithm"] != CODE_ALGORITHM or not isinstance(code["sha256"], str):
            return "lock_format"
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
    root = Path(code_root) if code_root is not None else bundle.parent.parent
    try:
        if code_hash(root) != code["sha256"].lower():
            return "code_hash"
    except OSError:
        return "code_hash"
    return None


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("bundle_check: usage\n")
        return 2
    reason = check(Path(argv[0]), argv[1])
    if reason is not None:
        sys.stderr.write(f"bundle_check: {reason}\n")
        return REASONS[reason]
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
