"""Block DW, step 2: the cleanup of .cache/v0520dv (block DV's working folder: the draft release,
the .zenodo.json check, one Codex round and Codex's review clone), with the guard
``scripts/cache_guard.py`` that Codex recommended in block DV (round 1, findings 1 and 2).

- ``inventory``: every file under .cache/v0520dv, one row per file (never aggregated), with its
  bytes and SHA-256, and whether it is archived or regenerable. Written to
  docs/maintenance/cache-archive-2026-12-06-dw/inventory-dw.json.
- ``archive``: every file outside the regenerable clone is copied to the Drive
  (K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dw/<path below .cache>), with the
  SHA-256 of source and destination checked; the manifest goes to the Drive and to this folder
  (manifest-dw.json), and this script is copied next to it on the Drive.
- ``clean``: refuses unless the manifest matches, its Drive copy is identical, and the current
  files are exactly the inventory's. The clone must be a Git repository whose own top level is
  the clone (not an enclosing repository), with its checked-out commit in this repository and an
  empty ``git status --porcelain --ignored``. Then every file is deleted one by one: the guard
  (``check(path, inside=".cache/v0520dv")``) is called right before each ``unlink``; an archived
  file is hashed again against the manifest and its Drive copy first; a regenerable file against
  the inventory. Folders are removed bottom-up, each with the guard right before its ``rmdir``
  (the base with ``allow_base=True``). Each deleted path is appended to deleted-dw.jsonl as it is
  deleted, so a refusal midway leaves a complete log of what was already deleted; deleted-dw.json
  summarizes at the end.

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
HERE = ROOT / "docs" / "maintenance" / "cache-archive-2026-12-06-dw"
DRIVE = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-06-dw")
BASE = ".cache/v0520dv"
CLONE = ".cache/v0520dv/codex-co"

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


def walk() -> tuple[list[str], list[str]]:
    """Files and folders under the base, relative to the root; refuses any link or junction."""
    base = cache_guard.check(BASE, inside=BASE, allow_base=True)
    files, dirs = [], []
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


def regenerable(rel: str) -> bool:
    return rel.startswith(CLONE + "/")


def inventory() -> None:
    files, dirs = walk()
    rows = []
    for rel in files:
        p = ROOT / rel
        rows.append(
            {
                "path": rel,
                "bytes": p.stat().st_size,
                "sha256": sha(p),
                "kind": "regenerable" if regenerable(rel) else "archived",
            }
        )
    doc = {
        "utc": utc(),
        "base": BASE,
        "files": len(rows),
        "folders": len(dirs),
        "bytes": sum(r["bytes"] for r in rows),
        "archived_files": sum(r["kind"] == "archived" for r in rows),
        "regenerable_files": sum(r["kind"] == "regenerable" for r in rows),
        "rows": rows,
        "folder_rows": dirs,
    }
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / "inventory-dw.json").write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    print(json.dumps({k: doc[k] for k in ("files", "folders", "bytes", "archived_files",
                                          "regenerable_files")}))  # fmt: skip


def archive() -> None:
    inv = json.loads((HERE / "inventory-dw.json").read_text("utf-8"))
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
        "decision": "block DW step 2 (the maintainer's block message, 2026-12-06)",
        "base": BASE,
        "regenerable_not_archived": CLONE + "/",
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "all_match": bool(rows) and all(r["match"] for r in rows),
        "rows": rows,
    }
    text = json.dumps(doc, indent=1) + "\n"
    (HERE / "manifest-dw.json").write_text(text, "utf-8", newline="\n")
    DRIVE.mkdir(parents=True, exist_ok=True)
    (DRIVE / "manifest-dw.json").write_text(text, "utf-8", newline="\n")
    shutil.copyfile(Path(__file__), DRIVE / "archive_and_clean.py")
    print(json.dumps({k: doc[k] for k in ("files", "bytes", "all_match")}))


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True)


def check_clone() -> str:
    clone = cache_guard.check(CLONE, inside=BASE)
    top = git("-C", str(clone), "rev-parse", "--show-toplevel")
    if top.returncode != 0 or Path(top.stdout.strip()).resolve() != clone.resolve():
        raise SystemExit(f"refused: {CLONE} is not the top level of its own repository")
    head = git("-C", str(clone), "rev-parse", "HEAD").stdout.strip()
    status = git("-C", str(clone), "status", "--porcelain", "--ignored")
    if status.returncode != 0 or status.stdout:
        raise SystemExit(f"refused: {CLONE} has changed, untracked or ignored files")
    if git("-C", str(ROOT), "cat-file", "-e", head + "^{commit}").returncode != 0:
        raise SystemExit(f"refused: {head} is not a commit of this repository")
    return head


def clean() -> None:
    m = json.loads((HERE / "manifest-dw.json").read_text("utf-8"))
    if not m["all_match"]:
        raise SystemExit("refused: the archive manifest does not match")
    if json.loads((DRIVE / "manifest-dw.json").read_text("utf-8")) != m:
        raise SystemExit("refused: the Drive manifest differs from the local one")
    inv = json.loads((HERE / "inventory-dw.json").read_text("utf-8"))
    files, dirs = walk()
    if files != [r["path"] for r in inv["rows"]] or dirs != inv["folder_rows"]:
        raise SystemExit("refused: the files or folders differ from the inventory")
    head = check_clone()
    archived = {r["source"]: r for r in m["rows"]}
    log_path = HERE / "deleted-dw.jsonl"
    if log_path.exists():
        raise SystemExit(f"refused: {log_path} exists (an earlier clean ran)")
    freed, count = 0, 0
    with open(log_path, "w", encoding="utf-8", newline="\n") as log:
        for r in inv["rows"]:
            rel = r["path"]
            p = cache_guard.check(rel, inside=BASE)
            digest = sha(p)
            if r["kind"] == "archived":
                a = archived[rel]
                if digest != a["source_sha256"] or sha(Path(a["destination"])) != digest:
                    raise SystemExit(f"refused: {rel} or its Drive copy changed since archiving")
            elif digest != r["sha256"]:
                raise SystemExit(f"refused: {rel} changed since the inventory")
            size = p.stat().st_size
            p = cache_guard.check(rel, inside=BASE)
            if not os.access(p, os.W_OK):
                os.chmod(p, stat.S_IWRITE)
            p.unlink()
            freed += size
            count += 1
            entry = {"path": rel, "bytes": size, "sha256": digest,
                     "status": f"deleted ({r['kind']})"}  # fmt: skip
            log.write(json.dumps(entry) + "\n")
        removed = []
        for rel in sorted(dirs, key=lambda d: -len(Path(d).parts)) + [BASE]:
            p = cache_guard.check(rel, inside=BASE, allow_base=True)
            p.rmdir()
            removed.append(rel + "/")
            log.write(json.dumps({"path": rel + "/", "status": "folder removed"}) + "\n")
    summary = {
        "utc": utc(),
        "base": BASE,
        "clone_head": head,
        "files_deleted": count,
        "bytes_deleted": freed,
        "folders_removed": len(removed),
        "log": "deleted-dw.jsonl (one line per deleted file and per removed folder)",
    }
    (HERE / "deleted-dw.json").write_text(json.dumps(summary, indent=1) + "\n", "utf-8",
                                          newline="\n")  # fmt: skip
    print(json.dumps(summary))


if __name__ == "__main__":
    {"inventory": inventory, "archive": archive, "clean": clean}[sys.argv[1]]()
