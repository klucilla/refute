"""Block FA, step 1 (the maintainer's block message of 2026-12-09): the cleanup of the v0.5.21
working folders under ``.cache`` (``v0521``, ``v0521dz``, ``v0521ea`` to ``v0521ee``), with the
guard ``scripts/cache_guard.py``. Adapted from
``docs/maintenance/cache-archive-2026-12-06-dz/archive_and_clean.py`` (block DZ), with a per-file
log of every deletion (gate finding G21-4, ``docs/backlog/v0.5.21-gate-findings.md``) and a clone
check (Codex's review of block DW, round 1, finding 3).

- ``inventory``: every file under the bases, one row per file (bytes, SHA-256, kind), as JSON
  Lines in inventory-fa.jsonl; a summary with the clone checks in inventory-fa.json. Kinds:
  ``archived`` (everything under ``.cache/v0521``, the maintainer's "``.cache/v0521`` whole", and
  every other file not listed below), ``regenerable`` (a file of a review clone whose Git state is
  recoverable from this repository, a JUnit file ``junit-*`` or a PID file), ``in_repo`` (its
  non-empty bytes equal a file tracked at HEAD, named in the row), else ``regenerable`` for a copy
  under ``.cache/v0521ee/gates/``.
  A clone file that Git reports as changed, untracked or ignored is ``archived``.
- ``archive``: every ``archived`` file is copied to the Drive
  (K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-09-fa/<path below .cache>), with the
  SHA-256 of source and destination checked; the manifest goes to the Drive and to this folder
  (manifest-fa.json), and this script is copied next to it on the Drive.
- ``clean``: refuses unless the manifest matches, its Drive copy is identical, and the current
  files and folders are exactly the inventory's. Then every file is deleted on its own, the guard
  (``check(path, inside=<its base>)``) called right before each ``unlink`` and the file hashed
  again first (against the manifest and its Drive copy if archived, against the tracked file if
  ``in_repo``, against the inventory if regenerable). Folders are removed bottom-up, each with the
  guard right before its ``rmdir`` (the base with ``allow_base=True``). Each deleted file and
  removed folder is one line of deleted-fa.jsonl, written as it happens; deleted-fa.json is the
  summary.

No scientific data is read; files are copied and hashed as bytes. Labels: ``exploratory``,
``method_status: not_validated``.

    archive_and_clean.py inventory | archive | clean
"""

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "docs" / "maintenance" / "cache-archive-2026-12-09-fa"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-09-fa")
BASES = (
    ".cache/v0521",
    ".cache/v0521dz",
    ".cache/v0521ea",
    ".cache/v0521eb",
    ".cache/v0521ec",
    ".cache/v0521ed",
    ".cache/v0521ee",
)
ARCHIVE_WHOLE = ".cache/v0521"
CLONES = (".cache/v0521ed/codex-ed8", ".cache/v0521ed/codex-ed-final", ".cache/v0521ee/gate-clone")
COPIES = (".cache/v0521ee/gates",)
KINDS = ("in_repo", "archived", "regenerable")
EMPTY = hashlib.sha256(b"").hexdigest()  # an empty file is never ``in_repo``

spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts" / "cache_guard.py")
cache_guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache_guard)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def base_of(rel: str) -> str:
    """The longest base that holds ``rel`` (``.cache/v0521dz`` before ``.cache/v0521``)."""
    return max((b for b in BASES if rel.startswith(b + "/")), key=len)


def under(rel: str, folders: tuple[str, ...]) -> str | None:
    return next((f for f in folders if rel.startswith(f + "/")), None)


def walk() -> tuple[list[str], list[str]]:
    """Files and folders under the bases, relative to the root; refuses any link or junction."""
    files, dirs = set(), set()
    for b in BASES:
        base = cache_guard.check(b, inside=b, allow_base=True)
        for dirpath, dirnames, filenames in os.walk(base):
            here = Path(dirpath).relative_to(ROOT).as_posix()
            if here != b and base_of(here + "/") != b:
                continue  # inside another, longer base: walked there
            for name in dirnames + filenames:
                p = Path(dirpath) / name
                if cache_guard.is_link(p):
                    raise SystemExit(f"refused: a link or junction at {p}")
            for name in dirnames:
                rel = (Path(dirpath) / name).relative_to(ROOT).as_posix()
                if rel not in BASES:
                    dirs.add(rel)
            for name in filenames:
                files.add((Path(dirpath) / name).relative_to(ROOT).as_posix())
    return sorted(files), sorted(dirs)


def git(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)


def clone_check(rel: str) -> dict:
    """The clone is its own Git top level, and every ref and reflog entry names an object this
    repository holds; the paths Git reports as changed, untracked or ignored are listed."""
    c = ROOT / rel
    top = Path(git("rev-parse", "--show-toplevel", cwd=c).stdout.strip())
    if top.resolve() != c.resolve():
        raise SystemExit(f"refused: {rel} is not the top level of its own repository")
    refs = git("for-each-ref", "--format=%(objectname) %(refname)", cwd=c).stdout.split("\n")
    refs = [r.split(" ", 1) for r in refs if r]
    reflog = sorted(set(git("reflog", "show", "--all", "--format=%H", cwd=c).stdout.split()))
    stash = git("stash", "list", cwd=c).stdout.strip()
    missing = [o for o in {o for o, _ in refs} | set(reflog) if git("cat-file", "-e", o).returncode]
    if missing or stash:
        raise SystemExit(f"refused: {rel} holds objects or stashes this repository lacks")
    status = git("status", "--porcelain", "--ignored", "-z", cwd=c).stdout.split("\0")
    dirty = sorted(s[3:] for s in status if s)
    return {
        "clone": rel,
        "head": git("rev-parse", "HEAD", cwd=c).stdout.strip(),
        "refs": len(refs),
        "reflog_entries": len(reflog),
        "all_objects_in_this_repository": True,
        "stashes": 0,
        "changed_untracked_or_ignored": dirty,
    }


def tracked_by_size(sizes: set[int]) -> dict[str, str]:
    """SHA-256 -> tracked path, for the files tracked at HEAD whose size is one of ``sizes``."""
    if git("status", "--porcelain", "--untracked-files=no").stdout:
        raise SystemExit("refused: a tracked file is changed")
    out = {}
    for rel in git("ls-files", "-z").stdout.split("\0"):
        p = ROOT / rel
        if rel and p.is_file() and not p.is_symlink() and p.stat().st_size in sizes:
            out.setdefault(sha(p), rel)
    return out


def kind_of(rel: str, digest: str, repo: dict[str, str], dirty: dict[str, set[str]]) -> dict:
    if base_of(rel) == ARCHIVE_WHOLE:
        return {"kind": "archived"}
    clone = under(rel, CLONES)
    if clone:
        inner = rel.removeprefix(clone + "/")
        marks = [d.rstrip("/") for d in dirty[clone]]
        bad = any(inner == d or inner.startswith(d + "/") for d in marks)
        return {"kind": "archived" if bad else "regenerable"}
    name = rel.rsplit("/", 1)[-1]
    if name.startswith("junit-") or name.endswith(".pid"):
        return {"kind": "regenerable"}
    if digest in repo and digest != EMPTY:
        return {"kind": "in_repo", "tracked": repo[digest]}
    if under(rel, COPIES):
        return {"kind": "regenerable"}
    return {"kind": "archived"}


def inventory() -> None:
    checks = [clone_check(c) for c in CLONES]
    dirty = {c["clone"]: set(c["changed_untracked_or_ignored"]) for c in checks}
    files, dirs = walk()
    sizes = {(ROOT / rel).stat().st_size for rel in files if not under(rel, CLONES)}
    repo = tracked_by_size(sizes)
    HERE.mkdir(parents=True, exist_ok=True)
    counts, total = dict.fromkeys(KINDS, 0), 0
    with open(HERE / "inventory-fa.jsonl", "w", encoding="utf-8", newline="\n") as out:
        for rel in files:
            p = ROOT / rel
            d = sha(p)
            row = {"path": rel, "bytes": p.stat().st_size, "sha256": d}
            row.update(kind_of(rel, d, repo, dirty))
            counts[row["kind"]] += 1
            total += row["bytes"]
            out.write(json.dumps(row, separators=(",", ":")) + "\n")
    doc = {
        "utc": utc(),
        "head": git("rev-parse", "HEAD").stdout.strip(),
        "bases": list(BASES),
        "files": len(files),
        "folders": len(dirs),
        "bytes": total,
        "kinds": counts,
        "clone_checks": checks,
        "rows": "inventory-fa.jsonl (one JSON line per file)",
        "folder_rows": dirs,
    }
    (HERE / "inventory-fa.json").write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    print(json.dumps({k: doc[k] for k in ("head", "files", "folders", "bytes", "kinds")}))


def rows() -> list[dict]:
    text = (HERE / "inventory-fa.jsonl").read_text("utf-8")
    return [json.loads(line) for line in text.splitlines() if line]


def archive() -> None:
    out = []
    for r in rows():
        if r["kind"] != "archived":
            continue
        src = ROOT / r["path"]
        dst = DRIVE / r["path"].removeprefix(".cache/")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        a, b = sha(src), sha(dst)
        out.append({"source": r["path"], "bytes": src.stat().st_size, "source_sha256": a,
                    "inventory_sha256": r["sha256"], "destination": dst.as_posix(),
                    "destination_sha256": b, "match": a == b == r["sha256"]})  # fmt: skip
    doc = {
        "utc": utc(),
        "decision": "block FA step 1 (the maintainer's block message, 2026-12-09)",
        "bases": list(BASES),
        "not_archived": "in_repo files (their bytes are tracked) and regenerable files",
        "files": len(out),
        "bytes": sum(r["bytes"] for r in out),
        "all_match": bool(out) and all(r["match"] for r in out),
        "rows": out,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (HERE / "manifest-fa.json").write_text(text, "utf-8", newline="\n")
    DRIVE.mkdir(parents=True, exist_ok=True)
    (DRIVE / "manifest-fa.json").write_text(text, "utf-8", newline="\n")
    shutil.copyfile(Path(__file__), DRIVE / "archive_and_clean.py")
    print(json.dumps({k: doc[k] for k in ("files", "bytes", "all_match")}))


def clean() -> None:
    m = json.loads((HERE / "manifest-fa.json").read_text("utf-8"))
    if not m["all_match"]:
        raise SystemExit("refused: the archive manifest does not match")
    if json.loads((DRIVE / "manifest-fa.json").read_text("utf-8")) != m:
        raise SystemExit("refused: the Drive manifest differs from the local one")
    inv = json.loads((HERE / "inventory-fa.json").read_text("utf-8"))
    inv_rows = rows()
    files, dirs = walk()
    if files != [r["path"] for r in inv_rows] or dirs != inv["folder_rows"]:
        raise SystemExit("refused: the files or folders differ from the inventory")
    archived = {r["source"]: r for r in m["rows"]}
    log_path = HERE / "deleted-fa.jsonl"
    if log_path.exists():
        raise SystemExit(f"refused: {log_path} exists (an earlier clean ran)")
    freed, count, removed = 0, 0, []
    with open(log_path, "w", encoding="utf-8", newline="\n") as log:
        for r in inv_rows:
            rel = r["path"]
            p = cache_guard.check(rel, inside=base_of(rel))
            digest = sha(p)
            if r["kind"] == "archived":
                a = archived[rel]
                if digest != a["source_sha256"] or sha(Path(a["destination"])) != digest:
                    raise SystemExit(f"refused: {rel} or its Drive copy changed since archiving")
            elif r["kind"] == "in_repo":
                if digest != r["sha256"] or sha(ROOT / r["tracked"]) != digest:
                    raise SystemExit(f"refused: {rel} no longer equals {r['tracked']}")
            elif digest != r["sha256"]:
                raise SystemExit(f"refused: {rel} changed since the inventory")
            size = p.stat().st_size
            p = cache_guard.check(rel, inside=base_of(rel))
            if not os.access(p, os.W_OK):
                os.chmod(p, stat.S_IWRITE)
            p.unlink()
            freed += size
            count += 1
            log.write(json.dumps({"path": rel, "bytes": size, "status": f"deleted ({r['kind']})"},
                                 separators=(",", ":")) + "\n")  # fmt: skip
        bases_deep = sorted(BASES, key=lambda b: -len(b))
        for rel in sorted(dirs, key=lambda d: -len(Path(d).parts)) + bases_deep:
            p = cache_guard.check(rel, inside=base_of(rel + "/"), allow_base=True)
            if not os.access(p, os.W_OK):
                os.chmod(p, stat.S_IWRITE)
            p.rmdir()
            removed.append(rel + "/")
            log.write(json.dumps({"path": rel + "/", "status": "folder removed"}) + "\n")
    summary = {
        "utc": utc(),
        "bases": list(BASES),
        "files_deleted": count,
        "bytes_deleted": freed,
        "folders_removed": len(removed),
        "log": "deleted-fa.jsonl (one line per deleted file and per removed folder)",
    }
    (HERE / "deleted-fa.json").write_text(json.dumps(summary, indent=1) + "\n", "utf-8",
                                          newline="\n")  # fmt: skip
    print(json.dumps(summary))


if __name__ == "__main__":
    {"inventory": inventory, "archive": archive, "clean": clean}[sys.argv[1]]()
