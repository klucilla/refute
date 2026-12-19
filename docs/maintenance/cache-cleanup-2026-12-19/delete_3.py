"""Cleanup of 2026-12-19, third step: delete the 42 trees of .cache/hp and .cache/hq held by the
second step, with the maintainer's two locks:

1. In each tree, before it is deleted, every link (junction or symbolic link) is removed as an
   entry, never followed, and its target, if it existed before, must still exist afterwards.
2. By name and size only (no key-like file is opened): a file outside site-packages named
   id_rsa, id_ed25519, id_ecdsa, id_dsa, *.key or *private*.pem, or any file inside a .ssh or
   gnupg folder, larger than 64 bytes, holds the tree (path and size listed).

By literal path through scripts/cache_guard.py. Resumable: a tree already gone is reported; no new
tree starts after 28 minutes. Appends to deleted-3.jsonl and prints a summary."""

import importlib.util
import json
import os
import re
import shutil
import stat
import sys
import time
from pathlib import Path

ROOT = Path("C:/Projetos/refute")
CACHE = ROOT / ".cache"
WORK = CACHE / "cleanup-1219"
LOG = WORK / "deleted-3.jsonl"
START = time.monotonic()
KEYNAME = re.compile(r"^(id_rsa|id_ed25519|id_ecdsa|id_dsa)$|\.key$|private.*\.pem$", re.I)
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
held = json.loads((WORK / "deleted-2.json").read_text(encoding="utf-8"))["held"]
TARGETS = [h["path"] for h in held]
assert len(TARGETS) == 42, len(TARGETS)


def is_link(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def plain(t):
    t = t.replace("\\", "/")
    return t[4:] if t.startswith("//?/") else t


def scan(t):
    """Entries, bytes, links and lock-2 hits; never follows a link."""
    n = size = 0
    links, hits = [], []
    for dp, dn, fn in os.walk(t):
        keep = []
        for x in dn + fn:
            p = Path(dp) / x
            st = os.lstat(p)
            n += 1
            if is_link(st):
                links.append(p)
                continue
            if x in dn:
                keep.append(x)
                continue
            size += st.st_size
            parts = [q.lower() for q in p.relative_to(t).parts]
            in_pkg = "site-packages" in parts
            in_secret = any(q in (".ssh", "gnupg") for q in parts[:-1])
            if not in_pkg and (KEYNAME.search(x) or in_secret) and st.st_size > 64:
                hits.append({"path": p.relative_to(ROOT).as_posix(), "bytes": st.st_size})
        dn[:] = keep
    return n, size, links, hits


def remove_link(p):
    raw = os.readlink(p)
    target = Path(plain(raw))
    if not target.is_absolute():
        target = (p.parent / target).resolve(strict=False)
    existed = os.path.lexists(target)
    try:
        os.unlink(p)
    except OSError:
        os.rmdir(p)  # a directory junction or directory symbolic link: the entry only
    if os.path.lexists(p):
        sys.exit(f"stopped: the link {p} is still there")
    if existed and not os.path.lexists(target):
        sys.exit(f"stopped: the target {target} of {p} vanished with the link")
    return existed


def onerr(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def write(rec):
    with open(LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec)[:300], flush=True)


for rel in TARGETS:
    if time.monotonic() - START > 28 * 60:
        write({"path": rel, "result": "not started: the 28-minute batch limit"})
        continue
    base = "/".join(rel.split("/")[:2])
    t = g.check(rel, inside=base)
    if not os.path.lexists(t):
        write({"path": rel, "result": "already absent"})
        continue
    if is_link(os.lstat(t)) or not t.is_dir():
        write({"path": rel, "result": "held: not a plain folder"})
        continue
    n, size, links, hits = scan(t)
    if hits:
        write({"path": rel, "result": "held by lock 2", "entries": n, "bytes": size, "hits": hits})
        continue
    dangling = 0
    for p in links:
        if not remove_link(p):
            dangling += 1
    n2, size2, links2, hits2 = scan(t)
    if links2 or hits2:
        write({"path": rel, "result": "held: links or hits after the removal"})
        continue
    t = g.check(rel, inside=base)
    shutil.rmtree(t, onexc=onerr)
    write(
        {
            "path": rel,
            "result": "deleted",
            "entries": n,
            "bytes": size,
            "links_removed_unfollowed": len(links),
            "links_dangling_before": dangling,
            "exists_after": os.path.lexists(t),
        }
    )
recs = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines()]
done = [r for r in recs if r["result"] == "deleted"]
print(
    json.dumps(
        {
            "deleted": len(done),
            "bytes": sum(r["bytes"] for r in done),
            "links_removed": sum(r["links_removed_unfollowed"] for r in done),
            "not_deleted": [r["path"] for r in recs if r["result"] != "deleted"],
        },
        indent=1,
    )
)
