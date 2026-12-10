"""The C1 fetch of v0.5.23 (lock-spec, section 4). Standard library and the ``git`` program only.

    python -I -B fetch.py fetch  --pins PINS --work DIR [--repo GITDIR] [--pdf FILE]
    python -I -B fetch.py verify --pins PINS --work DIR
    python -I -B fetch.py check  --pins PINS --repo GITDIR --pdf FILE

``fetch`` writes, under the fresh folder ``DIR``:
  - ``reference/``: the pinned commit's tree, written from git objects whose SHA-1 is recomputed
    here (commit, every tree, every blob), never from a working copy; then made read-only;
  - ``pdf/``: the preprint, its size, MD5 and SHA-256 checked against the pins;
  - ``fetch.json``: the provenance, rewritten atomically after each step, so that a later failure
    never erases what an earlier step verified (v0.5.22 finding N1).
``--repo`` names an existing clone (``.cache/v0522/inputs/repo``) whose objects are used if they
verify; otherwise the pinned commit is fetched once from the author's repository. ``--pdf`` names a
cached copy, used if it verifies; otherwise the preprint is downloaded. A file already verified is
never deleted or rewritten. ``verify`` re-hashes ``DIR`` against ``fetch.json`` and the pins,
with no network. ``check`` is the check before the run (lock-spec, section 8): the pinned commit
and its trees in ``GITDIR`` (names and modes; every name writable as itself, no case collision),
its ``SHA256SUMS`` blob, and the cached preprint against its pins; it reads no other file's
content and writes nothing. Nothing printed holds a value of the
author's files.

Measurement (charter, section 4): ``fetch.json`` records the Python process's CPU seconds, each git
process's wall seconds (git runs with one thread, so its wall time bounds its CPU time), every byte
received and the work folder's bytes on disk.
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
import time
import urllib.request
from pathlib import Path

CHUNK = 1 << 16
SHA40 = re.compile(r"[0-9a-f]{40}\Z")
SAFE_NAME = re.compile(r"[A-Za-z0-9._+\-][A-Za-z0-9._+\- ]{0,199}\Z")  # download names
# a tree entry name that cannot be written as itself on Windows or that escapes the folder
BAD_CHARS = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?\Z", re.I)
GIT_ONE_THREAD = ["-c", "pack.threads=1", "-c", "index.threads=1", "-c", "core.preloadIndex=false"]
GIT_ENV = {
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_ASKPASS": "",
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
        self.started = time.monotonic()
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

    def close(self) -> float:
        with _Ignored():
            self.proc.stdin.close()
        self.proc.wait(timeout=60)
        return time.monotonic() - self.started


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
        GIT_WALL.append(objs.close())


GIT_WALL: list[float] = []
FETCHED: list[int] = []  # bytes a git fetch left on disk, failed fetches included


def make_read_only(root: Path) -> None:
    for dirpath, _dirs, names in os.walk(root):
        for name in names:
            os.chmod(Path(dirpath) / name, stat.S_IREAD)


def fetch_commit(url: str, commit: str, git_dir: Path) -> int:
    """A one-commit fetch into a new bare repository; returns the pack bytes on disk."""
    env = {**os.environ, **GIT_ENV}
    run = dict(
        check=True, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800
    )
    started = time.monotonic()
    try:
        subprocess.run(["git", "init", "-q", "--bare", str(git_dir)], **run)
        subprocess.run(
            [
                "git",
                *GIT_ONE_THREAD,
                "--git-dir",
                str(git_dir),
                "fetch",
                "-q",
                "--depth",
                "1",
                "--no-tags",
                url,
                commit,
            ],
            **run,
        )
    finally:
        GIT_WALL.append(time.monotonic() - started)
        FETCHED.append(tree_bytes(git_dir / "objects"))
    return FETCHED[-1]


def git_dir_of(repo: Path) -> Path:
    return repo / ".git" if (repo / ".git").is_dir() else repo


# ------------------------------------------------------------------ steps


def fetch(
    pins: dict, work: Path, repo: Path | None, pdf: Path | None, urlopen=urllib.request.urlopen
) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    rec_path = work / "fetch.json"
    record = load_record(rec_path)
    commit = pins["author_commit"]
    record.update({"author_commit": commit, "tree_ok": False})
    save_record(rec_path, record)
    reference = work / "reference"
    source = None
    # each attempt exports into its own folder, renamed to reference/ only once complete; a
    # failed attempt's folder is left as it is (nothing is deleted)
    if repo is not None:
        try:
            tree = export_tree(git_dir_of(repo), commit, work / "reference.cached")
            os.replace(work / "reference.cached", reference)
            source = "cached_repo"
        except (FetchError, OSError, ValueError, subprocess.SubprocessError) as exc:
            record["cached_repo_error"] = (
                exc.args[0] if isinstance(exc, FetchError) else type(exc).__name__
            )
    if source is None:
        try:
            try:
                fetch_commit(pins["author_repository"] + ".git", commit, work / "src.git")
            finally:
                record["bytes_received"] = record.get("bytes_received", 0) + sum(FETCHED)
            tree = export_tree(work / "src.git", commit, work / "reference.fetched")
            os.replace(work / "reference.fetched", reference)
            source = "fetched"
        except (FetchError, OSError, ValueError, subprocess.SubprocessError) as exc:
            record["tree_error"] = (
                exc.args[0] if isinstance(exc, FetchError) else type(exc).__name__
            )
            measure(record, work)
            save_record(rec_path, record)
            return record
    make_read_only(reference)
    record.update(
        {
            "tree_ok": True,
            "tree_source": source,
            "reference_files": tree["files"],
            "reference_skipped": tree["skipped"],
            "reference_count": len(tree["files"]),
        }
    )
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


def tree_bytes(root: Path) -> int:
    return (
        sum((Path(d) / n).stat().st_size for d, _dirs, names in os.walk(root) for n in names)
        if root.exists()
        else 0
    )


def measure(record: dict, work: Path) -> None:
    t = os.times()
    record["python_cpu_seconds"] = round(t.user + t.system, 3)
    record["git_wall_seconds"] = round(sum(GIT_WALL), 3)
    record["work_bytes"] = tree_bytes(work)


def check(pins: dict, repo: Path, pdf: Path) -> bool:
    """Before the run, reading no file's content but SHA256SUMS: the pinned commit and its trees
    are present with their recomputed SHA-1, every name can be written as itself (no case
    collision), the SHA256SUMS blob is present and verifies, and the cached preprint matches its
    pins."""
    objs = Objects(git_dir_of(repo))
    try:
        entries, problems = scan_tree(objs, pins["author_commit"])
        sums = [oid for mode, rel, oid in entries if rel == "SHA256SUMS" and mode == "100644"]
        if problems or len(sums) != 1:
            return False
        objs.get(sums[0], "blob")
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
    if (work / "reference").exists():
        print("fetch: the work folder already holds a reference tree; use a fresh folder")
        return 1
    repo = Path(opts["--repo"]) if "--repo" in opts else None
    pdf = Path(opts["--pdf"]) if "--pdf" in opts else None
    record = fetch(pins, work, repo, pdf)
    ok = bool(record.get("tree_ok")) and bool(record.get("downloads_ok"))
    print("fetch: " + ("done" if ok else "incomplete, see fetch.json"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
