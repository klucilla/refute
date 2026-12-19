"""v0.5.28 cleanup: copy the valuable files of .cache/v0528 to the Drive, check every copy by
SHA-256, and write the manifest; then delete the regenerable trees (the tests' temporary folders,
the extracted copies of V's files and the gate's clean clone) through scripts/cache_guard.py. The
valuable files stay in .cache/v0528 until the phase closes (still in use). Prints a JSON summary."""

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
from pathlib import Path

ROOT = Path("C:/Projetos/refute")
SRC = ROOT / ".cache/v0528"
DST = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-18-v0528")
REC = ROOT / "docs/maintenance/cache-archive-2026-12-18-v0528"
KEEP_OUT = ("bt-", "src/", "gate-wd/", "x1cwd/", "archive_v0528.py")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
files = []
for dirpath, _dirnames, filenames in os.walk(SRC):
    for n in filenames:
        rel = (Path(dirpath) / n).relative_to(SRC).as_posix()
        if not any(rel.startswith(k) for k in KEEP_OUT):
            files.append(rel)
files.sort()
if DST.exists():
    sys.exit("refused: the Drive folder exists")
manifest = []
for rel in files:
    s, d = SRC / rel, DST / rel
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(s, d)
    a, b = sha(s), sha(d)
    manifest.append(
        {
            "path": ".cache/v0528/" + rel,
            "bytes": s.stat().st_size,
            "sha256_source": a,
            "sha256_drive": b,
            "match": a == b,
        }
    )
bad = [m for m in manifest if not m["match"]]
REC.mkdir(parents=True, exist_ok=True)
(REC / "manifest-v0528.json").write_text(
    json.dumps(
        {
            "destination": "K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-18-v0528/",
            "files": manifest,
        },
        indent=1,
    )
    + "\n",
    encoding="utf-8",
    newline="\n",
)
if bad:
    sys.exit(f"stopped: {len(bad)} copies differ; nothing deleted")
deleted = []


def onerr(func, path, exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


for name in sorted(os.listdir(SRC)):
    if name.startswith("bt-") or name in ("src", "gate-wd", "x1cwd"):
        rel = ".cache/v0528/" + name
        t = g.check(rel, inside=".cache/v0528")
        n = 0
        for dp, dn, fn in os.walk(t):
            for x in dn + fn:
                st = os.lstat(os.path.join(dp, x))
                if stat.S_ISLNK(st.st_mode) or getattr(st, "st_reparse_tag", 0):
                    sys.exit(f"refused: reparse point under {rel}")
                n += 1
        t = g.check(rel, inside=".cache/v0528")
        shutil.rmtree(t, onexc=onerr)
        deleted.append({"path": rel, "entries": n, "exists_after": os.path.exists(t)})
(REC / "deleted-v0528.json").write_text(
    json.dumps({"deleted": deleted}, indent=1) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps({"archived": len(manifest), "all_match": not bad, "deleted": deleted}))
