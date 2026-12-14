"""The locked bundle, read once (conditions, C-11, C-22 and C-36). Standard library and ``git``.

``load(top, commit, lock_sha256)`` gives the files of ``calibration/v0.5.26/`` at the lock commit,
read from that commit's own objects with every SHA-1 recomputed (``inputs.Objects``), and refuses
unless:

- ``claim.lock.json`` at the commit has the SHA-256 that the check before the run gave;
- the lock was made from a clean checkout of the commit's only parent;
- the lock's attachments are exactly the folder's other files, each with the SHA-256 of its **raw**
  bytes. The lock hashes text after turning CRLF into LF, so a file with a CRLF can never pass here;
- the folder on disk holds exactly the same files with the same bytes, and no link;
- ``pyproject.toml`` and ``uv.lock`` at the commit are those of the lock's code inventory. The
  dossier copies these bytes, never the checkout's.

What is evaluated and recorded comes from this one snapshot, never from a second reading of the
disk.

What every program after the lock shares is here too: ``main_of``, the working checkout that holds
the one official log; ``log_entries``, the one strict reader of it; ``identity`` and ``e4_problem``,
what an entry must say of the lock and what must come before the run, for the recorder, the
admission and the verdict alike; and ``local_repository``, which refuses a repository that could
lead elsewhere.
"""

from __future__ import annotations

import hashlib
import os
import re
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
import record  # noqa: E402

FOLDER = "calibration/v0.5.26"
TOP = HERE.parents[2]
LOCK = "claim.lock.json"
LOCK_FILES = {LOCK, "LOCK_HISTORY.md"}  # written by the lock itself, never attachments
ROOT_FILES = ("pyproject.toml", "uv.lock")
PAIR = ("commit", "lock_sha256", "attempt", "approval")  # the same in an execution's two entries
KINDS = {"note", "refused", "before", "after"}
# what makes git look in another place than the folder it was given
REDIRECTS = {"commondir", "gitdir", "config.worktree"}
REDIRECTS |= {"objects/info/alternates", "objects/info/http-alternates"}
ELSEWHERE = re.compile(
    r"\[\s*include|(?:^|\])\s*(?:worktree|promisor|partialclone\w*)\s*(?:=|$)", re.I | re.M
)


class BundleError(Exception):
    """The bundle is not the locked one. ``args[0]`` is a token that names the reason."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main_of(top: Path) -> Path:
    """The working checkout whose one clone of the lock commit is ``top``. The log, the run's
    after-record, its output and the dossier are at fixed places of these two, so no program takes
    them from an option or from a clone's copy (charter, section 5.2)."""
    main = Path(*top.parts[: -len(record.CLONE.split("/"))])
    if not main.is_absolute() or top != main / record.CLONE:
        raise BundleError(f"not_at:{record.CLONE}")
    return main


def strict_json(data: bytes):
    """JSON with no repeated key and no non-finite number; ``ValueError`` otherwise."""
    try:
        return c1.parse_json(data.decode("utf-8"))
    except (c1.EvalError, RecursionError) as exc:
        raise ValueError(str(exc)) from None


def log_entries(data: bytes) -> list[dict]:
    """The run log's entries, for the admission, the checks and the verdict alike. ``ValueError``:
    a last line with no end, a blank or malformed line, a repeated key, an entry of no known kind,
    or an execution whose entries are not one ``before`` and then at most one ``after``. A start
    that was ``refused`` is an entry of its own, before or after them."""
    if data and not data.endswith(b"\n"):
        raise ValueError("torn")
    entries = [strict_json(line) for line in data.split(b"\n")[:-1]]
    kinds: dict[str, list[str]] = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            raise ValueError("entry")
        if not isinstance(entry.get("kind"), str) or entry["kind"] not in KINDS:
            raise ValueError("kind")
        if entry["kind"] in ("before", "after"):
            kinds.setdefault(entry["id"], []).append(entry["kind"])
    if any(found not in (["before"], ["before", "after"]) for found in kinds.values()):
        raise ValueError("pair")
    return entries


def remote_drive(anchor: str) -> bool:
    """Whether a Windows drive letter is a network drive; its type is asked, not its contents."""
    if os.name != "nt":
        return False
    import ctypes

    return ctypes.WinDLL("kernel32").GetDriveTypeW(anchor) == 4  # DRIVE_REMOTE


def plain(path: Path) -> os.stat_result:
    """``path`` as it is, never what it points to; refused if it is a link or a junction."""
    status = os.lstat(path)
    surrogate = getattr(status, "st_reparse_tag", 0) & 0x20000000  # it stands for another place
    if stat.S_ISLNK(status.st_mode) or surrogate:
        raise inputs.InputError("redirected")
    return status


def local_path(path: Path) -> Path:
    """The absolute ``path``, if its text, its drive and every folder above it are of this machine
    and plain. They are examined from the top down, so nothing is reached through a link."""
    inputs.local(str(path))
    place = Path(os.path.abspath(path))
    if remote_drive(place.anchor):
        raise inputs.InputError("not_local")
    for step in (*reversed(place.parents), place):
        plain(step)
    return place


def local_repository(repo: Path) -> None:
    """Refuse, before any ``git`` runs on it, a repository whose folder, ``.git`` or any file below
    it is a link, or whose files send git elsewhere (``inputs.InputError`` or ``OSError``)."""
    place = local_path(repo)
    admin = place / ".git"
    try:
        status = plain(admin)
    except FileNotFoundError:  # a bare repository
        admin, status = place, plain(place)
    if not stat.S_ISDIR(status.st_mode):
        raise inputs.InputError("redirected")  # a ``.git`` file names another folder
    stack = [(admin, "")]
    while stack:
        folder, prefix = stack.pop()
        with os.scandir(folder) as listed:
            names = sorted(entry.name for entry in listed)
        for name in names:
            mode = plain(folder / name).st_mode
            if (prefix + name).lower() in REDIRECTS:
                raise inputs.InputError("redirected")
            if stat.S_ISDIR(mode):
                stack.append((folder / name, f"{prefix}{name}/"))
            elif not stat.S_ISREG(mode):
                raise inputs.InputError("redirected")
    if ELSEWHERE.search((admin / "config").read_bytes().decode("utf-8", "replace")):
        raise inputs.InputError("redirected")


@dataclass(frozen=True)
class Snapshot:
    commit: str
    parent: str  # the frozen commit V, from which the lock was made
    lock_sha256: str
    lock: dict = field(repr=False)
    files: dict[str, bytes] = field(repr=False)  # the lock's own two files included
    environment: dict[str, bytes] = field(repr=False, default_factory=dict)  # ``ROOT_FILES``

    def digests(self) -> dict[str, str]:
        """The SHA-256 of every attachment."""
        return {n: sha256(d) for n, d in sorted(self.files.items()) if n not in LOCK_FILES}


def identity(which: str, snapshot: Snapshot) -> dict:
    """What the before-entry of ``which`` (E4 or C1) says of the lock. No input is read here: their
    SHA-256 are those of the locked list."""
    fixed = strict_json(snapshot.files["expected_inputs.json"])
    pins = strict_json(snapshot.files["pins.json"])
    wanted = {f"{record.REPO} {name}": x for name, x in fixed["c1_inputs"].items()}
    return {
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "bundle_sha256": snapshot.digests(),
        "inputs_expected_sha256": wanted
        | ({record.PDF: fixed["pdf_sha256"]} if which == "E4" else {}),
        "author_commit": pins["author_commit"],
        "script_blob": pins["check_script"]["blob"],
    }


def differs(which: str, before: dict, after: dict, snapshot: Snapshot) -> bool:
    """Whether the two records of an execution are not of this lock, or not of one execution."""
    other = any(before.get(k) != x for k, x in identity(which, snapshot).items())
    return other or any(before.get(k) != after.get(k) for k in PAIR)


def e4_problem(snapshot: Snapshot, past: list[dict]) -> str | None:
    """Why ``past``, the log's entries from before the run, do not hold one E4 that gave the locked
    inputs under this lock; ``None`` if they do."""
    mine = [e for e in past if e["id"] == "E4" and e["kind"] != "note"]
    if mine and mine[0]["kind"] == "before":  # the calls refused since then started nothing
        mine = [e for e in mine if e["kind"] != "refused"]
    if [e["kind"] for e in mine] != ["before", "after"]:
        return "E4 has not completed with exit code 0"
    before, after = mine
    if after.get("exit_code") != 0 or after.get("interrupted") is not None:
        return "E4 has not completed with exit code 0"
    gave = {"inputs.json": sha256(snapshot.files["expected_inputs.json"])}
    if after.get("equals_locked") is not True or after.get("outputs_sha256") != gave:
        return "E4 did not give the locked inputs"
    if differs("E4", before, after, snapshot):
        return "E4 ran under another lock, or its entries do not agree with this one"
    return None if record.state_of(mine) == "known" else "what E4 used is not known"


def committed(top: Path, commit: str, folder: str = FOLDER):
    """The files of ``folder`` at ``commit``, the commit's parents and its ``ROOT_FILES``, from
    verified objects."""
    objs = inputs.Objects(inputs.git_dir_of(top))
    try:
        header = objs.get(commit, "commit").split(b"\n\n", 1)[0].decode("utf-8", "replace")
        lines = [line.split(" ") for line in header.split("\n")]
        parents = [x[1] for x in lines if x[0] == "parent"]
        tree = lines[0][1]
        roots = {n: o for m, n, o in inputs.tree_entries(objs.get(tree, "tree")) if m == "100644"}
        environment = {n: objs.get(roots[n], "blob") for n in ROOT_FILES if n in roots}
        for name in folder.split("/"):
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
        return files, parents, environment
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
        files, parents, environment = committed(top, commit)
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
        code = {x["path"]: x["sha256"] for x in lock["code"]["files"]}  # with LF line ends
        found = {n: sha256(x.replace(b"\r\n", b"\n")) for n, x in environment.items()}
        if found != {n: code.get(n) for n in ROOT_FILES}:
            raise BundleError("environment")
        snapshot = Snapshot(commit, parents[0], lock_sha256, lock, files, environment)
        if snapshot.digests() != listed:
            raise BundleError("attachments")
        changed = difference(files, on_disk(top / FOLDER))
        if changed:
            raise BundleError(f"disk:{changed}")
        return snapshot
    except BundleError:
        raise
    except (inputs.InputError, OSError, ValueError, IndexError, KeyError, TypeError) as exc:
        raise BundleError(f"unreadable:{type(exc).__name__}") from None


def changed_since(snapshot: Snapshot, top: Path) -> bool:
    """Whether the folder on disk is no longer the snapshot's (C-36)."""
    try:
        return difference(snapshot.files, on_disk(top / FOLDER)) is not None
    except (BundleError, OSError):
        return True
