"""v0.5.21 block DZ, step 4: the cleanup of .cache/v0521dx and .cache/v0521dy (the working folders
of blocks DX and DY: edit scripts, temporary Git indexes, patches, Codex prompts, answers and event
logs, JUnit files, test renders), with the guard ``scripts/cache_guard.py``. Adapted from
``docs/maintenance/cache-archive-2026-12-06-dw/archive_and_clean.py`` (block DW).

- ``inventory``: every file under the two folders, one row per file, with its bytes, SHA-256 and
  kind: ``in_repo`` (its bytes equal a file tracked at this repository's HEAD, named in the row),
  ``regenerable`` (a temporary Git index, matplotlib's cache, a test render or a PID file), or
  ``archived`` (everything else). Written to inventory-dz.json in this folder.
- ``archive``: every ``archived`` file is copied to the Drive
  (K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dz/<path below .cache>), with the
  SHA-256 of source and destination checked; the manifest goes to the Drive and to this folder
  (manifest-dz.json), and this script is copied next to it on the Drive.
- ``clean``: refuses unless the manifest matches, its Drive copy is identical, and the current
  files are exactly the inventory's. Then every file is deleted one by one, the guard
  (``check(path, inside=<its folder>)``) called right before each ``unlink``: an archived file is
  hashed again against the manifest and its Drive copy, an ``in_repo`` file against the tracked
  file it equals, a regenerable file against the inventory. Folders are removed bottom-up, each
  with the guard right before its ``rmdir`` (the base with ``allow_base=True``). Each deleted path
  is appended to deleted-dz.jsonl as it is deleted; deleted-dz.json summarizes at the end.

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
HERE = ROOT / "docs" / "maintenance" / "cache-archive-2026-12-06-dz"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dz")
BASES = (".cache/v0521dx", ".cache/v0521dy")
REGENERABLE_TOP = ("index-", "probe-index-", "mpl", "fake", "preview")
KINDS = ("in_repo", "archived", "regenerable")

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
    return next(b for b in BASES if rel.startswith(b + "/"))


def walk() -> tuple[list[str], list[str]]:
    """Files and folders under the bases, relative to the root; refuses any link or junction."""
    files, dirs = [], []
    for b in BASES:
        base = cache_guard.check(b, inside=b, allow_base=True)
        for dirpath, dirnames, filenames in os.walk(base):
            for name in dirnames + filenames:
                p = Path(dirpath) / name
                if cache_guard.is_link(p):
                    raise SystemExit(f"refused: a link or junction at {p}")
            for name in dirnames:
                dirs.append((Path(dirpath) / name).relative_to(ROOT).as_posix())
            for name in filenames:
                files.append((Path(dirpath) / name).relative_to(ROOT).as_posix())
    return sorted(files), sorted(dirs)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def tracked_by_size(sizes: set[int]) -> dict[str, str]:
    """SHA-256 -> tracked path, for the files tracked at HEAD whose size is one of ``sizes``
    (no tracked file may be changed, so their bytes are HEAD's)."""
    if git("status", "--porcelain", "--untracked-files=no").stdout:
        raise SystemExit("refused: a tracked file is changed")
    out = {}
    for rel in git("ls-files", "-z").stdout.split("\0"):
        p = ROOT / rel
        if rel and p.is_file() and not p.is_symlink() and p.stat().st_size in sizes:
            out.setdefault(sha(p), rel)
    return out


def regenerable(rel: str) -> bool:
    top = rel.removeprefix(base_of(rel) + "/").split("/")[0]
    if top.endswith(".py"):  # a script (such as fake_render.py) is kept
        return False
    return top.startswith(REGENERABLE_TOP) or top.endswith(".pid")


def inventory() -> None:
    files, dirs = walk()
    sizes = {(ROOT / rel).stat().st_size for rel in files}
    repo = tracked_by_size(sizes)
    rows = []
    for rel in files:
        p = ROOT / rel
        d = sha(p)
        row = {"path": rel, "bytes": p.stat().st_size, "sha256": d}
        if d in repo:
            row.update(kind="in_repo", tracked=repo[d])
        else:
            row["kind"] = "regenerable" if regenerable(rel) else "archived"
        rows.append(row)
    doc = {
        "utc": utc(),
        "head": git("rev-parse", "HEAD").stdout.strip(),
        "bases": list(BASES),
        "files": len(rows),
        "folders": len(dirs),
        "bytes": sum(r["bytes"] for r in rows),
        "kinds": {k: sum(r["kind"] == k for r in rows) for k in KINDS},
        "rows": rows,
        "folder_rows": dirs,
    }
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "inventory-dz.json").write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    print(json.dumps({k: doc[k] for k in ("head", "files", "folders", "bytes", "kinds")}))


def archive() -> None:
    inv = json.loads((HERE / "inventory-dz.json").read_text("utf-8"))
    rows = []
    for r in inv["rows"]:
        if r["kind"] != "archived":
            continue
        src = ROOT / r["path"]
        dst = DRIVE / r["path"].removeprefix(".cache/")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        a, b = sha(src), sha(dst)
        rows.append({"source": r["path"], "bytes": src.stat().st_size, "source_sha256": a,
                     "inventory_sha256": r["sha256"], "destination": dst.as_posix(),
                     "destination_sha256": b, "match": a == b == r["sha256"]})  # fmt: skip
    doc = {
        "utc": utc(),
        "decision": "v0.5.21 block DZ step 4 (the maintainer's block message, 2026-12-06)",
        "bases": list(BASES),
        "not_archived": "in_repo files (their bytes are tracked) and regenerable files",
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "all_match": bool(rows) and all(r["match"] for r in rows),
        "rows": rows,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (HERE / "manifest-dz.json").write_text(text, "utf-8", newline="\n")
    DRIVE.mkdir(parents=True, exist_ok=True)
    (DRIVE / "manifest-dz.json").write_text(text, "utf-8", newline="\n")
    shutil.copyfile(Path(__file__), DRIVE / "archive_and_clean.py")
    print(json.dumps({k: doc[k] for k in ("files", "bytes", "all_match")}))


def clean() -> None:
    m = json.loads((HERE / "manifest-dz.json").read_text("utf-8"))
    if not m["all_match"]:
        raise SystemExit("refused: the archive manifest does not match")
    if json.loads((DRIVE / "manifest-dz.json").read_text("utf-8")) != m:
        raise SystemExit("refused: the Drive manifest differs from the local one")
    inv = json.loads((HERE / "inventory-dz.json").read_text("utf-8"))
    files, dirs = walk()
    if files != [r["path"] for r in inv["rows"]] or dirs != inv["folder_rows"]:
        raise SystemExit("refused: the files or folders differ from the inventory")
    archived = {r["source"]: r for r in m["rows"]}
    log_path = HERE / "deleted-dz.jsonl"
    if log_path.exists():
        raise SystemExit(f"refused: {log_path} exists (an earlier clean ran)")
    freed, count = 0, 0
    with open(log_path, "w", encoding="utf-8", newline="\n") as log:
        for r in inv["rows"]:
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
            log.write(json.dumps({"path": rel, "bytes": size, "sha256": digest,
                                  "status": f"deleted ({r['kind']})"}) + "\n")  # fmt: skip
        removed = []
        for rel in sorted(dirs, key=lambda d: -len(Path(d).parts)) + list(BASES):
            p = cache_guard.check(rel, inside=base_of(rel + "/"), allow_base=True)
            p.rmdir()
            removed.append(rel + "/")
            log.write(json.dumps({"path": rel + "/", "status": "folder removed"}) + "\n")
    summary = {
        "utc": utc(),
        "bases": list(BASES),
        "files_deleted": count,
        "bytes_deleted": freed,
        "folders_removed": len(removed),
        "log": "deleted-dz.jsonl (one line per deleted file and per removed folder)",
    }
    (HERE / "deleted-dz.json").write_text(json.dumps(summary, indent=1) + "\n", "utf-8",
                                          newline="\n")  # fmt: skip
    print(json.dumps(summary))


if __name__ == "__main__":
    {"inventory": inventory, "archive": archive, "clean": clean}[sys.argv[1]]()
