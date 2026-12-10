"""The C1 fetch of v0.5.23 (lock-spec, section 4). Standard library and the ``git`` program only.

    python -I -B fetch.py fetch  --pins PINS --work DIR --repo GITDIR [--pdf FILE]
    python -I -B fetch.py verify --pins PINS --work DIR
    python -I -B fetch.py check  --pins PINS --repo GITDIR --pdf FILE

``fetch`` writes, under the fresh folder ``DIR``:
  - ``reference/``: the pinned commit's tree, written from the objects of ``GITDIR`` (the cached
    clone ``.cache/v0522/inputs/repo``) whose SHA-1 is recomputed here (commit, every tree, every
    blob), never from a working copy; then made read-only. There is no network path for the tree:
    ``check`` must pass on ``GITDIR`` before the run (lock-spec, section 8);
  - ``pdf/``: the preprint, from ``--pdf`` if it verifies, else downloaded; its size, MD5 and
    SHA-256 checked against the pins;
  - ``fetch.json``: the provenance, rewritten atomically after each step, so that a later failure
    never erases what an earlier step verified (v0.5.22 finding N1).
A file already verified is never deleted or rewritten. ``verify`` re-hashes ``DIR`` against
``fetch.json`` and the pins, with no network. ``check`` reads ``GITDIR`` and ``FILE`` and
writes nothing: the pinned commit, every tree and every blob of its tree present with its
recomputed SHA-1 (blobs are hashed, never written or parsed), every name writable as itself with
no case collision, a ``SHA256SUMS`` blob, and the preprint's size, MD5 and SHA-256. Nothing printed
holds a value of the author's files.

Measurement: ``fetch.json`` records the Python process's CPU seconds, the CPU seconds of the one
``git cat-file`` process, every byte received (failed downloads included) and the bytes on disk.
The phase caps are enforced from outside by the launcher ``budget.py`` (lock-spec, section 7).

Git never reaches a network here: ``git cat-file`` runs with ``GIT_NO_LAZY_FETCH=1`` and
``protocol.allow=never``, so a cache that is a partial clone cannot fetch a missing object.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import budget  # noqa: E402

CHUNK = 1 << 16
SHA40 = re.compile(r"[0-9a-f]{40}\Z")
SAFE_NAME = re.compile(r"[A-Za-z0-9._+\-][A-Za-z0-9._+\- ]{0,199}\Z")  # download names
# a tree entry name that cannot be written as itself on Windows or that escapes the folder
BAD_CHARS = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?\Z", re.I)
GIT_ONE_THREAD = ["-c", "core.preloadIndex=false", "-c", "protocol.allow=never"]
GIT_ENV = {
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_ASKPASS": "",
    "GIT_NO_LAZY_FETCH": "1",
}


class FetchError(Exception):
    """A step that cannot complete. ``args[0]`` is a fixed class token."""


# ------------------------------------------------------------------ record


def save_record(path: Path, record: dict) -> None:
    """Atomic rewrite: the old record stays whole until the new one replaces it."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(record, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load_record(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def digests(data: bytes) -> dict:
    return {
        "bytes": len(data),
        "md5": hashlib.md5(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def matches(data: bytes, entry: dict) -> bool:
    d = digests(data)
    return all(entry.get(k) is None or d[k] == entry[k] for k in ("bytes", "md5", "sha256"))


# ------------------------------------------------------------------ downloads (N1)


def download_files(entries, dest: Path, record_path: Path, urlopen=urllib.request.urlopen) -> dict:
    """Each entry ``{name, url, bytes, md5[, sha256]}`` lands in ``dest/name`` only once its bytes
    match. The record is saved after every file. A file that already verifies is kept and not
    downloaded again; a failed download removes only its own partial file."""
    dest.mkdir(parents=True, exist_ok=True)
    record = load_record(record_path)
    record.setdefault("files", [])
    record.setdefault("bytes_received", 0)
    done = {f["name"]: f for f in record["files"]}
    ok = True
    for e in entries:
        name = e["name"]
        if not SAFE_NAME.match(name) or name in (".", ".."):
            raise FetchError("bad_name")
        target = dest / name
        if target.is_file() and not target.is_symlink() and matches(target.read_bytes(), e):
            done[name] = {"name": name, "status": "cached_verified", **digests(target.read_bytes())}
        else:
            part = dest / (name + ".part")
            received = 0
            try:
                with urlopen(e["url"], timeout=120) as resp, open(part, "wb") as out:
                    while True:
                        chunk = resp.read(CHUNK)
                        if not chunk:
                            break
                        received += len(chunk)
                        if received > int(e["bytes"]):
                            raise FetchError("too_large")
                        out.write(chunk)
                data = part.read_bytes()
                if not matches(data, e):
                    raise FetchError("mismatch")
                os.replace(part, target)
                done[name] = {"name": name, "status": "verified", **digests(data)}
            except (OSError, ValueError, http.client.HTTPException, FetchError) as exc:
                ok = False
                token = exc.args[0] if isinstance(exc, FetchError) else type(exc).__name__
                done[name] = {"name": name, "status": "failed", "error_class": str(token)}
                with _Ignored():
                    part.unlink()
            record["bytes_received"] += received
        record["files"] = [done[k] for k in sorted(done)]
        save_record(record_path, record)
        if not ok:
            break
    record["downloads_ok"] = ok
    save_record(record_path, record)
    return record


class _Ignored:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return exc[0] is not None and issubclass(exc[0], OSError)


# ------------------------------------------------------------------ git objects


class Objects:
    """``git cat-file --batch`` on one repository; every object's SHA-1 is recomputed here."""

    def __init__(self, git_dir: Path):
        self.proc = subprocess.Popen(
            ["git", *GIT_ONE_THREAD, "--git-dir", str(git_dir), "cat-file", "--batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={**os.environ, **GIT_ENV},
        )

    def get(self, oid: str, kind: str) -> bytes:
        if not SHA40.match(oid):
            raise FetchError("bad_oid")
        self.proc.stdin.write(oid.encode() + b"\n")
        self.proc.stdin.flush()
        header = self.proc.stdout.readline().split()
        if len(header) != 3 or header[1].decode() != kind:
            raise FetchError("missing_object")
        size = int(header[2])
        data = self.proc.stdout.read(size)
        self.proc.stdout.read(1)
        if len(data) != size:
            raise FetchError("short_object")
        if hashlib.sha1(f"{kind} {size}\0".encode() + data).hexdigest() != oid:
            raise FetchError("object_hash")
        return data

    def close(self) -> float | None:
        with _Ignored():
            self.proc.stdin.close()
        self.proc.wait(timeout=60)
        return process_cpu_seconds(self.proc)


def process_cpu_seconds(proc: subprocess.Popen) -> float | None:
    """CPU seconds of a child that has exited: Windows ``GetProcessTimes`` on its handle; None
    elsewhere (there ``os.times()`` counts waited children, see :func:`measure`)."""
    if os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes

    times = [wintypes.FILETIME() for _ in range(4)]
    ok = ctypes.windll.kernel32.GetProcessTimes(
        wintypes.HANDLE(int(proc._handle)), *(ctypes.byref(x) for x in times)
    )
    if not ok:
        return None
    ticks = sum((x.dwHighDateTime << 32) | x.dwLowDateTime for x in times[2:])
    return ticks / 1e7


def tree_entries(data: bytes):
    i = 0
    while i < len(data):
        sp = data.index(b" ", i)
        nul = data.index(b"\0", sp)
        mode, name = data[i:sp].decode(), data[sp + 1 : nul].decode("utf-8")
        oid = data[nul + 1 : nul + 21].hex()
        i = nul + 21
        yield mode, name, oid


def name_problem(name: str) -> str | None:
    if name in (".", "..") or name.lower() == ".git":
        return "reserved_name"
    if BAD_CHARS.search(name) or name.endswith((".", " ")) or RESERVED.match(name):
        return "not_writable_on_windows"
    return None


def scan_tree(objs: Objects, commit: str) -> tuple[list[tuple[str, str, str]], dict[str, str]]:
    """Pass 1, names and modes only (no blob is read): every entry of the commit's tree as
    ``(mode, path, oid)``, and the problems that stop an export: a name that cannot be written
    as itself, or two paths equal up to case (one would overwrite the other on Windows)."""
    body = objs.get(commit, "commit")
    first = body.split(b"\n", 1)[0].split()
    if len(first) != 2 or first[0] != b"tree":
        raise FetchError("bad_commit")
    entries: list[tuple[str, str, str]] = []
    problems: dict[str, str] = {}
    folded: dict[str, str] = {}
    stack = [(first[1].decode(), "")]
    while stack:
        oid, prefix = stack.pop()
        for mode, name, child in tree_entries(objs.get(oid, "tree")):
            rel = prefix + name
            issue = name_problem(name)
            if issue:
                problems[rel] = issue
            if rel.casefold() in folded:
                problems[rel] = "case_collision"
            folded[rel.casefold()] = rel
            entries.append((mode, rel, child))
            if mode == "40000":
                stack.append((child, rel + "/"))
    return entries, problems


def export_tree(git_dir: Path, commit: str, dest: Path) -> dict:
    """Writes the commit's regular files under ``dest`` (which must not exist), after a first
    pass over names only. Symbolic links and submodules are recorded and not written."""
    objs = Objects(git_dir)
    try:
        entries, problems = scan_tree(objs, commit)
        if problems:
            raise FetchError("unsafe_tree")
        files: dict[str, str] = {}
        skipped: dict[str, str] = {}
        dest.mkdir(parents=True)
        for mode, rel, oid in entries:
            if mode == "40000":
                (dest / rel).mkdir()
            elif mode in ("100644", "100755"):
                data = objs.get(oid, "blob")
                (dest / rel).write_bytes(data)
                files[rel] = hashlib.sha256(data).hexdigest()
            else:
                skipped[rel] = "symlink" if mode == "120000" else "other"
        return {"commit": commit, "files": files, "skipped": skipped}
    finally:
        GIT_CPU.append(objs.close())


GIT_CPU: list[float | None] = []


def make_read_only(root: Path) -> None:
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            os.chmod(Path(dirpath) / name, stat.S_IREAD)


def git_dir_of(repo: Path) -> Path:
    return repo / ".git" if (repo / ".git").is_dir() else repo


# ------------------------------------------------------------------ steps


def fetch(
    pins: dict, work: Path, repo: Path, pdf: Path | None, urlopen=urllib.request.urlopen
) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    rec_path = work / "fetch.json"
    record = load_record(rec_path)
    commit = pins["author_commit"]
    record.update({"author_commit": commit, "tree_ok": False})
    save_record(rec_path, record)
    reference = work / "reference"
    # the export goes to its own folder, renamed to reference/ only once complete; a failed
    # export's folder is left as it is (nothing is deleted)
    try:
        tree = export_tree(git_dir_of(repo), commit, work / "reference.export")
        os.replace(work / "reference.export", reference)
    except (FetchError, OSError, ValueError, subprocess.SubprocessError) as exc:
        record["tree_error"] = exc.args[0] if isinstance(exc, FetchError) else type(exc).__name__
        measure(record, work)
        save_record(rec_path, record)
        return record
    make_read_only(reference)
    record.update(
        {
            "tree_ok": True,
            "tree_source": "cached_repo",
            "reference_files": tree["files"],
            "reference_skipped": tree["skipped"],
            "reference_count": len(tree["files"]),
        }
    )
    measure(record, work)
    save_record(rec_path, record)
    p = pins["preprint"]
    entry = {
        **p,
        "name": p["file"],
        "url": pins["zenodo_url_template"].format(record=p["record"], file=p["file"]),
    }
    dest = work / "pdf"
    dest.mkdir(exist_ok=True)
    if pdf is not None and pdf.is_file() and matches(pdf.read_bytes(), entry):
        shutil.copyfile(pdf, dest / entry["name"])
    record = download_files([entry], dest, rec_path, urlopen=urlopen)
    measure(record, work)
    save_record(rec_path, record)
    return record


def measure(record: dict, work: Path) -> None:
    t = os.times()
    record["python_cpu_seconds"] = round(t.user + t.system, 3)
    if os.name == "nt":
        git = sum(x for x in GIT_CPU if x is not None)
        record["git_cpu_unmeasured"] = sum(1 for x in GIT_CPU if x is None)
    else:
        git = t.children_user + t.children_system
    record["git_cpu_seconds"] = round(git, 3)
    record["work_bytes"] = budget.tree_bytes(work)


def check(pins: dict, repo: Path, pdf: Path) -> bool:
    """Before the run (lock-spec, section 8), writing nothing: the pinned commit, its trees and
    every blob of its tree are present with their recomputed SHA-1, every name can be written as
    itself (no case collision), a SHA256SUMS blob exists, and the cached preprint matches its
    pins."""
    objs = Objects(git_dir_of(repo))
    try:
        entries, problems = scan_tree(objs, pins["author_commit"])
        sums = [oid for mode, rel, oid in entries if rel == "SHA256SUMS" and mode == "100644"]
        if problems or len(sums) != 1:
            return False
        for mode, _rel, oid in entries:
            if mode in ("100644", "100755"):
                objs.get(oid, "blob")  # present, its SHA-1 recomputed; never written or parsed
    except (FetchError, OSError, ValueError, IndexError):
        return False
    finally:
        objs.close()
    return pdf.is_file() and matches(pdf.read_bytes(), pins["preprint"])


def verify(pins: dict, work: Path) -> bool:
    """Offline: the reference tree and the preprint still hold the recorded and pinned bytes."""
    record = load_record(work / "fetch.json")
    if not record.get("tree_ok") or record.get("author_commit") != pins["author_commit"]:
        return False
    reference = work / "reference"
    seen = {}
    for dirpath, _dirs, names in os.walk(reference):
        for name in names:
            path = Path(dirpath) / name
            if path.is_symlink() or not path.is_file():
                return False
            seen[path.relative_to(reference).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    if seen != record.get("reference_files"):
        return False
    p = pins["preprint"]
    path = work / "pdf" / p["file"]
    return path.is_file() and matches(path.read_bytes(), p)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in ("fetch", "verify", "check"):
        print(
            "usage: fetch.py fetch|verify|check --pins PINS [--work DIR] [--repo DIR] [--pdf FILE]"
        )
        return 2
    if len(args) % 2 != 1:
        print("usage: options come in pairs")
        return 2
    opts = dict(zip(args[1::2], args[2::2], strict=True))
    pins = json.loads(Path(opts["--pins"]).read_text(encoding="utf-8"))
    if args[0] == "check":
        ok = check(pins, Path(opts["--repo"]), Path(opts["--pdf"]))
        print("check: " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    work = Path(opts["--work"])
    if args[0] == "verify":
        ok = verify(pins, work)
        print("verify: " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if work.exists():
        print("fetch: the work folder exists; use a fresh folder")
        return 1
    repo = Path(opts["--repo"])
    pdf = Path(opts["--pdf"]) if "--pdf" in opts else None
    record = fetch(pins, work, repo, pdf)
    ok = bool(record.get("tree_ok")) and bool(record.get("downloads_ok"))
    print("fetch: " + ("done" if ok else "incomplete, see fetch.json"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
