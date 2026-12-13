"""The locked bundle, read once (v0.5.25 conditions, C-11, C-22 and C-36). Standard library and
``git``.

``load(top, commit, lock_sha256)`` gives the files of ``calibration/v0.5.25/`` at the lock commit,
read from that commit's own objects with every SHA-1 recomputed (``inputs.Objects``), and refuses
unless:

- ``claim.lock.json`` at the commit has the SHA-256 that the check before the run gave;
- the lock was made from a clean checkout of the commit's only parent;
- the lock's attachments are exactly the folder's other files, each with the SHA-256 of its **raw**
  bytes. The lock hashes text after turning CRLF into LF, so a file with a CRLF can never pass here;
- the folder on disk holds exactly the same files with the same bytes, and no link.

What is evaluated and recorded comes from this one snapshot, never from a second reading of the
disk.
"""

from __future__ import annotations

import hashlib
import os
import stat
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE, HERE.parent):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import c1  # noqa: E402
import inputs  # noqa: E402

FOLDER = "calibration/v0.5.25"
TOP = HERE.parents[2]
LOCK = "claim.lock.json"
LOCK_FILES = {LOCK, "LOCK_HISTORY.md"}  # written by the lock itself, never attachments


class BundleError(Exception):
    """The bundle is not the locked one. ``args[0]`` is a token that names the reason."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strict_json(data: bytes):
    """JSON with no repeated key and no non-finite number; ``ValueError`` otherwise."""
    try:
        return c1.parse_json(data.decode("utf-8"))
    except (c1.EvalError, RecursionError) as exc:
        raise ValueError(str(exc)) from None


@dataclass(frozen=True)
class Snapshot:
    commit: str
    parent: str  # the frozen commit V, from which the lock was made
    lock_sha256: str
    lock: dict = field(repr=False)
    files: dict[str, bytes] = field(repr=False)  # the lock's own two files included

    def digests(self) -> dict[str, str]:
        """The SHA-256 of every attachment."""
        return {n: sha256(d) for n, d in sorted(self.files.items()) if n not in LOCK_FILES}


def committed(top: Path, commit: str) -> tuple[dict[str, bytes], list[str]]:
    """The folder's files at ``commit`` and the commit's parents, from verified objects."""
    objs = inputs.Objects(inputs.git_dir_of(top))
    try:
        header = objs.get(commit, "commit").split(b"\n\n", 1)[0].decode("utf-8", "replace")
        lines = [line.split(" ") for line in header.split("\n")]
        parents = [x[1] for x in lines if x[0] == "parent"]
        tree = lines[0][1]
        for name in FOLDER.split("/"):
            found = {n: (m, o) for m, n, o in inputs.tree_entries(objs.get(tree, "tree"))}
            mode, tree = found.get(name, ("", ""))
            if mode != "40000":
                raise BundleError("folder_absent")
        files: dict[str, bytes] = {}
        stack = [(tree, "")]
        while stack:
            oid, prefix = stack.pop()
            for mode, name, child in inputs.tree_entries(objs.get(oid, "tree")):
                if mode == "40000":
                    stack.append((child, f"{prefix}{name}/"))
                elif mode == "100644":
                    files[prefix + name] = objs.get(child, "blob")
                else:
                    raise BundleError("not_a_plain_file")
        return files, parents
    finally:
        objs.close()


def on_disk(folder: Path) -> dict[str, bytes]:
    """Every file under ``folder``, read once. A link, and anything that cannot be listed or read,
    is an error and never an absence."""
    out: dict[str, bytes] = {}
    stack = [(folder, "")]
    while stack:
        place, prefix = stack.pop()
        with os.scandir(place) as listed:
            for entry in listed:
                mode = entry.stat(follow_symlinks=False).st_mode
                if entry.is_symlink() or entry.is_junction():
                    raise BundleError(f"link:{prefix}{entry.name}")
                if stat.S_ISDIR(mode):
                    stack.append((Path(entry.path), f"{prefix}{entry.name}/"))
                elif stat.S_ISREG(mode):
                    out[prefix + entry.name] = Path(entry.path).read_bytes()
                else:
                    raise BundleError(f"not_a_plain_file:{prefix}{entry.name}")
    return out


def difference(files: dict[str, bytes], disk: dict[str, bytes]) -> str | None:
    """The first file, by name, that is missing, added or changed on disk."""
    for name in sorted(set(files) | set(disk)):
        if files.get(name) != disk.get(name):
            return name
    return None


def attachments(lock) -> dict[str, str]:
    """``{path: sha256}`` of a lock record; refused if malformed or with a path twice."""
    records = lock.get("attachments") if isinstance(lock, dict) else None
    out: dict[str, str] = {}
    for item in records if isinstance(records, list) else [None]:
        path = item.get("path") if isinstance(item, dict) else None
        if not isinstance(path, str) or not isinstance(item.get("sha256"), str) or path in out:
            raise BundleError("lock_malformed")
        out[path] = item["sha256"]
    return out


def load(top: Path, commit: str, lock_sha256: str) -> Snapshot:
    try:
        files, parents = committed(top, commit)
        if LOCK not in files:
            raise BundleError("lock_absent")
        if sha256(files[LOCK]) != lock_sha256:
            raise BundleError("lock_sha256")
        lock = strict_json(files[LOCK])
        listed = attachments(lock)
        if len(parents) != 1 or lock.get("git_commit") != parents[0]:
            raise BundleError("lock_parent")
        if lock.get("git_dirty") is not False:
            raise BundleError("lock_dirty")
        snapshot = Snapshot(commit, parents[0], lock_sha256, lock, files)
        if snapshot.digests() != listed:
            raise BundleError("attachments")
        changed = difference(files, on_disk(top / FOLDER))
        if changed:
            raise BundleError(f"disk:{changed}")
        return snapshot
    except BundleError:
        raise
    except (inputs.InputError, OSError, ValueError, IndexError) as exc:
        raise BundleError(f"unreadable:{type(exc).__name__}") from None


def changed_since(snapshot: Snapshot, top: Path) -> bool:
    """Whether the folder on disk is no longer the snapshot's (C-36)."""
    try:
        return difference(snapshot.files, on_disk(top / FOLDER)) is not None
    except (BundleError, OSError):
        return True
