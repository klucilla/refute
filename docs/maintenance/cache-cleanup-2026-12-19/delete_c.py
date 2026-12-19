"""Cleanup of 2026-12-19, class (c): delete the regenerable trees approved by the maintainer
(clean clones of closed consultations, a test temporary folder, an empty folder), by literal path
through scripts/cache_guard.py. Each tree is walked first: a link, a junction or a reparse point,
or a name that looks like key material, refuses everything; a clone must be clean
(git status --porcelain empty) before it is deleted. Writes deleted-c.json and prints it."""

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
OUT = ROOT / ".cache/cleanup-1219/deleted-c.json"
TARGETS = [
    (".cache/consult-1219/wd", ".cache/consult-1219", True),
    (".cache/consult1215/clone-codex", ".cache/consult1215", True),
    (".cache/consult1215/clone-fable", ".cache/consult1215", True),
    (".cache/hl/clone", ".cache/hl", True),
    (".cache/v0528/bt-o28g", ".cache/v0528", False),
    (".cache/gb", ".cache", False),
]
KEYLIKE = re.compile(
    r"gnupg|\.ssh$|keyring|id_rsa|id_ed25519|\.pem$|\.key$|\.gpg$|secring|pubring", re.I
)

spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)


def walk(t):
    n, size = 0, 0
    for dp, dn, fn in os.walk(t):
        for x in dn + fn:
            p = os.path.join(dp, x)
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
                sys.exit(f"refused: reparse point {p}")
            if KEYLIKE.search(x):
                sys.exit(f"refused: key-like name under {t}: {x}")
            n += 1
            if stat.S_ISREG(st.st_mode):
                size += st.st_size
    return n, size


plan = []
for rel, base, clone in TARGETS:
    t = g.check(rel, inside=base)
    if not t.is_dir():
        sys.exit(f"refused: {rel} is not a folder")
    if clone:
        r = subprocess.run(
            ["git", "-C", str(t), "status", "--porcelain"], capture_output=True, text=True
        )
        if r.returncode != 0 or r.stdout.strip():
            sys.exit(f"refused: {rel} is not a clean clone ({r.returncode}) {r.stdout[:200]}")
        head = subprocess.run(
            ["git", "-C", str(t), "rev-parse", "HEAD"], capture_output=True, text=True
        ).stdout.strip()
    else:
        head = None
    n, size = walk(t)
    plan.append((rel, base, head, n, size))


def onerr(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


deleted = []
for rel, base, head, n, size in plan:
    t = g.check(rel, inside=base)
    shutil.rmtree(t, onexc=onerr)
    deleted.append(
        {
            "path": rel,
            "class": "c",
            "clean_clone_at": head,
            "entries": n,
            "bytes": size,
            "exists_after": os.path.exists(t),
        }
    )
OUT.write_text(json.dumps({"deleted": deleted}, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"deleted": deleted, "bytes_total": sum(d["bytes"] for d in deleted)}, indent=1))
