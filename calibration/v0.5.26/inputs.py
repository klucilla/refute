"""E2 and E4, the input check: the cached inputs against their pins (v0.5.25 conditions, C-18).

    python -I -B inputs.py --pins pins.json --repo R --pdf F --manifest c1_manifest.csv

Standard library and the ``git`` program only; nothing is downloaded and no code path fetches. It
reads the cached repository ``R`` and the cached preprint ``F`` and writes only ``inputs.json`` in
its working folder: the pinned commit, every tree and every regular-file blob present with its
SHA-1 recomputed here (a blob is hashed, never written or parsed); every name writable as itself
with no case collision; a ``SHA256SUMS`` blob; the author's script at its pinned path and blob; the
preprint's size, MD5 and SHA-256; and the manifest's SHA-256. The pins, the manifest and the
preprint are read once each, and the SHA-256 of the bytes used is recorded. So is ``c1_inputs``, the
SHA-256 of ``SHA256SUMS`` and of every file the manifest's expressions name (``compare/c1.py``,
``files_named``, from their syntax alone; nothing is evaluated). Nothing printed or written holds a
value of the author's files.

``git cat-file`` runs with ``GIT_NO_LAZY_FETCH=1`` and ``protocol.allow=never``, so that a partial
clone cannot fetch a missing object, and without any inherited ``GIT_*`` variable. A path on
another machine, a URL and a repository with alternate object stores are refused before anything is
read.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SHA40 = re.compile(r"[0-9a-f]{40}\Z")
# a tree entry name that cannot be written as itself on Windows or that escapes the folder
BAD_CHARS = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
RESERVED = re.compile(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?\Z", re.I)
OUTPUT_CAP = 1 << 20  # inputs.json is at most this many bytes, or it is not written
GIT_ARGS = ["-c", "core.preloadIndex=false", "-c", "protocol.allow=never"]
GIT_ENV = {
    "GIT_TERMINAL_PROMPT": "0",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_ASKPASS": "",
    "GIT_NO_LAZY_FETCH": "1",
}


class InputError(Exception):
    """An input that cannot be verified. ``args[0]`` is a fixed class token."""


def local(path: str) -> Path:
    """``path`` if its text names a place on this machine; nothing is opened to find out."""
    if path.replace("\\", "/").startswith("//") or "://" in path:
        raise InputError("not_local")
    return Path(path)


def digests(data: bytes) -> dict:
    return {
        "bytes": len(data),
        "md5": hashlib.md5(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def matches(data: bytes, entry: dict) -> bool:
    d = digests(data)
    return all(entry.get(k) is None or d[k] == entry[k] for k in ("bytes", "md5", "sha256"))


class Objects:
    """``git cat-file --batch`` on one repository; every object's SHA-1 is recomputed here."""

    def __init__(self, git_dir: Path):
        local(str(git_dir))
        if any(
            (git_dir / "objects" / "info" / n).exists() for n in ("alternates", "http-alternates")
        ):
            raise InputError("alternate_objects")
        clean = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        self.proc = subprocess.Popen(
            ["git", *GIT_ARGS, "--git-dir", str(git_dir), "cat-file", "--batch"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={**clean, **GIT_ENV},
        )

    def get(self, oid: str, kind: str) -> bytes:
        if not SHA40.match(oid):
            raise InputError("bad_oid")
        self.proc.stdin.write(oid.encode() + b"\n")
        self.proc.stdin.flush()
        header = self.proc.stdout.readline().split()
        if len(header) != 3 or header[1].decode() != kind:
            raise InputError("missing_object")
        size = int(header[2])
        data = self.proc.stdout.read(size)
        self.proc.stdout.read(1)
        if len(data) != size:
            raise InputError("short_object")
        if hashlib.sha1(f"{kind} {size}\0".encode() + data).hexdigest() != oid:
            raise InputError("object_hash")
        return data

    def close(self) -> None:
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        self.proc.wait(timeout=60)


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
    """Names and modes only (no blob is read): every entry of the commit's tree as
    ``(mode, path, oid)``, and the problems: a name that cannot be written as itself, or two paths
    equal up to case."""
    body = objs.get(commit, "commit")
    first = body.split(b"\n", 1)[0].split()
    if len(first) != 2 or first[0] != b"tree":
        raise InputError("bad_commit")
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


def git_dir_of(repo: Path) -> Path:
    return repo / ".git" if (repo / ".git").is_dir() else repo


def check(pins: dict, repo: Path, pdf: Path, manifest: Path) -> dict:
    """Every condition of the module's docstring, each recorded as true or false, with the
    token of the first failure if any."""
    record = {"tree_ok": False, "pdf_ok": False, "manifest_ok": False, "error": None}
    try:
        local(str(pdf))
        objs = Objects(git_dir_of(repo))
    except (InputError, OSError) as exc:
        record["error"] = exc.args[0] if isinstance(exc, InputError) else type(exc).__name__
        return record | {"pass": False}
    rows = None
    try:
        rows = manifest.read_bytes() if manifest.is_file() else None  # named from, and hashed
        entries, problems = scan_tree(objs, pins["author_commit"])
        by_path = {rel: (mode, oid) for mode, rel, oid in entries}
        script = by_path.get(pins["check_script"]["path"])
        sums = by_path.get("SHA256SUMS")
        record.update(
            {
                "tree_entries": len(entries),
                "name_problems": len(problems),
                "sha256sums_blob": sums is not None and sums[0] == "100644",
                "check_script_blob": script is not None
                and script[0] in ("100644", "100755")
                and script[1] == pins["check_script"]["blob"],
            }
        )
        try:
            wanted = set(c1_files(rows)) | {"SHA256SUMS"}
        except Exception:  # an unreadable manifest or an expression outside the closed language
            wanted = set()
            record["error"] = "manifest_expressions"
        c1_inputs: dict[str, str] = {}
        blobs = 0
        for mode, rel, oid in entries:
            if mode in ("100644", "100755"):
                data = objs.get(oid, "blob")  # its SHA-1 recomputed; never written or parsed
                blobs += 1
                if rel in wanted:
                    c1_inputs[rel] = hashlib.sha256(data).hexdigest()
        record["blobs_verified"] = blobs
        record["c1_inputs"] = dict(sorted(c1_inputs.items()))
        record["c1_inputs_missing"] = sorted(wanted - set(c1_inputs))
        record["tree_ok"] = (
            not problems
            and record["sha256sums_blob"]
            and record["check_script_blob"]
            and bool(wanted)
            and not record["c1_inputs_missing"]
        )
    except (InputError, OSError, ValueError, IndexError) as exc:
        record["error"] = exc.args[0] if isinstance(exc, InputError) else type(exc).__name__
    finally:
        objs.close()
    preprint = pdf.read_bytes() if pdf.is_file() else None
    record["pdf_ok"] = preprint is not None and matches(preprint, pins["preprint"])
    for name, data in (("pdf_sha256", preprint), ("manifest_sha256", rows)):
        record[name] = None if data is None else hashlib.sha256(data).hexdigest()
    record["manifest_ok"] = record["manifest_sha256"] == pins["c1_manifest"]["sha256"]
    record["pass"] = record["tree_ok"] and record["pdf_ok"] and record["manifest_ok"]
    return record


def c1_files(manifest: bytes) -> list[str]:
    """The files C1's expressions read, from their syntax alone (``compare/c1.py``)."""
    compare = str(Path(__file__).resolve().parent / "compare")
    if compare not in sys.path:
        sys.path.insert(0, compare)
    import c1

    return c1.files_named(manifest)


def options(argv: list[str], names: tuple[str, ...]) -> dict | None:
    if len(argv) % 2:
        return None
    opts = dict(zip(argv[::2], argv[1::2], strict=True))
    if len(opts) * 2 != len(argv) or set(opts) != set(names):
        return None
    return opts


def main(argv=None) -> int:
    opts = options(
        list(sys.argv[1:] if argv is None else argv),
        ("--pins", "--repo", "--pdf", "--manifest"),
    )
    if opts is None:
        print("usage: inputs.py --pins PINS --repo GITDIR --pdf FILE --manifest CSV")
        return 2
    pins_bytes = Path(opts["--pins"]).read_bytes()
    pins = json.loads(pins_bytes)
    record = check(pins, Path(opts["--repo"]), Path(opts["--pdf"]), Path(opts["--manifest"]))
    record["pins_sha256"] = hashlib.sha256(pins_bytes).hexdigest()
    text = (json.dumps(record, sort_keys=True, indent=1) + "\n").encode("utf-8")
    if len(text) > OUTPUT_CAP:  # never written past its bound
        print("inputs check: the record passes its bound; FAIL")
        return 1
    Path("inputs.json").write_bytes(text)
    print("inputs check: " + ("PASS" if record["pass"] else "FAIL"))
    return 0 if record["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
