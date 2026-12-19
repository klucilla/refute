"""Cleanup of 2026-12-19, step 2: delete, by literal path through scripts/cache_guard.py, the trees
the maintainer approved. Before each deletion the tree is walked: a link, a junction or a reparse
point anywhere in it, or a key-like name, holds that tree (it is not deleted; its links and their
targets are listed). An archived folder is deleted only if every file in it is in manifest-b.json
with a matching SHA-256 (re-hashed now); .cache/hq/before only if its patch, regenerated now,
equals the archived one. Resumable: a path already gone is reported as such. Appends to
deleted-2.jsonl and writes summary-2.json."""

import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path("C:/Projetos/refute")
CACHE = ROOT / ".cache"
WORK = CACHE / "cleanup-1219"
LOG = WORK / "deleted-2.jsonl"
KEYLIKE = re.compile(
    r"gnupg|\.ssh$|keyring|id_rsa|id_ed25519|\.pem$|\.key$|\.gpg$|secring|pubring", re.I
)
B_FOLDERS = [
    "consult-1219",
    "consult1215",
    "hl",
    "bsod-1213",
    "consult-2026-12-11",
    "ga",
    "gd",
    "ha",
    "hk",
    "hm",
    "ho",
    "hs",
    "ht",
    "ib",
    "ic",
    "id",
    "ie",
    "if",
    "ij",
]
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
man = json.loads((WORK / "manifest-b.json").read_text(encoding="utf-8"))
assert man["copy_error"] is None and all(m["match"] for m in man["files"])
archived = {m["source"]: m for m in man["files"]}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def link(p):
    st = os.lstat(p)
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400), st


def scan(t):
    """Entries, bytes, links (path relative to .cache and target), key-like names; never follows."""
    n = size = 0
    links, keys = [], []
    for dp, dn, fn in os.walk(t):
        keep = []
        for x in dn + fn:
            p = Path(dp) / x
            is_l, st = link(p)
            n += 1
            if is_l:
                try:
                    target = os.readlink(p)
                except OSError as e:
                    target = f"unreadable: {e}"
                links.append({"link": p.relative_to(CACHE).as_posix(), "target": target})
                continue
            if KEYLIKE.search(x):
                keys.append(p.relative_to(CACHE).as_posix())
            if stat.S_ISREG(st.st_mode):
                size += st.st_size
            elif x in dn:
                keep.append(x)
        dn[:] = [d for d in dn if d in keep]
    return n, size, links, keys


def onerr(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def write(rec):
    with open(LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec)[:300])


def delete_tree(rel, base, precheck=None):
    t = g.check(rel, inside=base)
    if not os.path.lexists(t):
        write({"path": rel, "result": "already absent"})
        return
    is_l, st = link(t)
    if is_l or not stat.S_ISDIR(st.st_mode):
        write({"path": rel, "result": "held: not a plain folder"})
        return
    n, size, links, keys = scan(t)
    if links or keys:
        write(
            {
                "path": rel,
                "result": "held",
                "entries": n,
                "bytes": size,
                "links": links,
                "key_like": keys,
            }
        )
        return
    if precheck:
        why = precheck(t)
        if why:
            write({"path": rel, "result": f"held: {why}", "entries": n, "bytes": size})
            return
    t = g.check(rel, inside=base)
    shutil.rmtree(t, onexc=onerr)
    write(
        {
            "path": rel,
            "result": "deleted",
            "entries": n,
            "bytes": size,
            "exists_after": os.path.lexists(t),
        }
    )


def all_archived(t):
    for dp, _dn, fn in os.walk(t):
        for x in fn:
            p = Path(dp) / x
            key = ".cache/" + p.relative_to(CACHE).as_posix()
            m = archived.get(key)
            if m is None:
                return f"{key} is not in the manifest"
            if sha(p) != m["sha256_source"]:
                return f"{key} changed since it was archived"
    return None


def patch_same(t):
    head = subprocess.run(
        ["git", "-C", str(t), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    patch = subprocess.run(
        ["git", "-C", str(t), "diff", "HEAD", "--binary"], capture_output=True
    ).stdout
    m = archived.get(".cache/cleanup-1219/hq-before-diff-HEAD.patch")
    if head != man["hq_before_head"] or m is None:
        return "HEAD differs or the patch is not in the manifest"
    if hashlib.sha256(patch).hexdigest() != m["sha256_source"]:
        return "the patch differs from the archived one"
    return None


# 1. the archived class (b) folders
for name in B_FOLDERS:
    delete_tree(f".cache/{name}", ".cache", precheck=all_archived)
# 2. hp
for name in ("full1", "full3", "full4", "light4", "packclone"):
    delete_tree(f".cache/hp/{name}", ".cache/hp")
some1 = CACHE / "hp/some1"
if some1.exists():
    for x in sorted(os.listdir(some1)):
        if x.startswith("t-"):
            delete_tree(f".cache/hp/some1/{x}", ".cache/hp/some1")
    for x in sorted(os.listdir(some1)):
        rel = f".cache/hp/some1/{x}"
        p = g.check(rel, inside=".cache/hp/some1")
        m = archived.get(rel)
        is_l, st = link(p)
        if m and not is_l and stat.S_ISREG(st.st_mode) and sha(p) == m["sha256_source"]:
            p = g.check(rel, inside=".cache/hp/some1")
            os.remove(p)
            write(
                {
                    "path": rel,
                    "result": "deleted",
                    "entries": 1,
                    "bytes": m["bytes"],
                    "exists_after": os.path.lexists(p),
                }
            )
    if not os.listdir(some1):
        p = g.check(".cache/hp/some1", inside=".cache/hp")
        os.rmdir(p)
        write(
            {
                "path": ".cache/hp/some1",
                "result": "deleted (empty folder)",
                "entries": 0,
                "bytes": 0,
                "exists_after": os.path.lexists(p),
            }
        )
# 3. hq
hq = CACHE / "hq"
for x in sorted(os.listdir(hq)):
    if x.startswith("tmp") and (hq / x).is_dir():
        delete_tree(f".cache/hq/{x}", ".cache/hq")
delete_tree(".cache/hq/before", ".cache/hq", precheck=patch_same)
# 4. the test temporary folder of the consultation commit
delete_tree(".cache/v0528/bt-c1219", ".cache/v0528")

recs = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines()]
summary = {
    "deleted": sum(1 for r in recs if r["result"].startswith("deleted")),
    "deleted_bytes": sum(r.get("bytes", 0) for r in recs if r["result"].startswith("deleted")),
    "held": [r["path"] for r in recs if r["result"].startswith("held")],
    "held_bytes": sum(r.get("bytes", 0) for r in recs if r["result"].startswith("held")),
}
(WORK / "summary-2.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=1))
sys.exit(0)
