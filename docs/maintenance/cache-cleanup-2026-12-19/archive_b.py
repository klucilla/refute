"""Cleanup of 2026-12-19, step 1: copy to the Drive the class (b) folders of .cache, the eight JUnit
outputs at the top of .cache/hp/some1 and the patch of .cache/hq/before (git diff HEAD --binary
against its HEAD), check every copy by SHA-256 and write the manifest. Refuses before copying
anything on a link, a junction, a reparse point or a key-like name; stops on any copy error
(nothing is deleted here). Writes manifest-b.json and prints a summary."""

import hashlib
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
DST = Path("K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-19")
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
KEYLIKE = re.compile(
    r"gnupg|\.ssh$|keyring|id_rsa|id_ed25519|\.pem$|\.key$|\.gpg$|secring|pubring", re.I
)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def is_link(p):
    st = os.lstat(p)
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


# (relative path under .cache, absolute source)
items = []
for name in B_FOLDERS:
    base = CACHE / name
    if is_link(base):
        sys.exit(f"refused: {base} is a link")
    for dp, dn, fn in os.walk(base):
        for x in dn + fn:
            p = Path(dp) / x
            if is_link(p):
                sys.exit(f"refused: link {p}")
            if KEYLIKE.search(x):
                sys.exit(f"refused: key-like name {p}")
        for x in fn:
            p = Path(dp) / x
            items.append((p.relative_to(CACHE).as_posix(), p))
some1 = CACHE / "hp/some1"
for x in sorted(os.listdir(some1)):
    p = some1 / x
    if not is_link(p) and p.is_file() and (x.endswith(".out") or x.endswith(".xml")):
        items.append((p.relative_to(CACHE).as_posix(), p))
before = CACHE / "hq/before"
head = subprocess.run(
    ["git", "-C", str(before), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
).stdout.strip()
patch = subprocess.run(
    ["git", "-C", str(before), "diff", "HEAD", "--binary"], capture_output=True, check=True
).stdout
pfile = WORK / "hq-before-diff-HEAD.patch"
pfile.write_bytes(patch)
items.append(("hq/before/diff-HEAD.patch", pfile))
items.sort()
if DST.exists():
    sys.exit("refused: the Drive folder exists")
manifest = []
try:
    for rel, src in items:
        d = DST / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, d)
        a, b = sha(src), sha(d)
        manifest.append(
            {
                "path": ".cache/" + rel,
                "source": ".cache/" + src.relative_to(CACHE).as_posix(),
                "bytes": src.stat().st_size,
                "sha256_source": a,
                "sha256_drive": b,
                "match": a == b,
            }
        )
    error = None
except OSError as e:
    error = f"{type(e).__name__}: {e}"
bad = [m for m in manifest if not m["match"]]
(WORK / "manifest-b.json").write_text(
    json.dumps(
        {
            "destination": "K:/Meu Drive/Pessoal/Projetos/refute/cache-archive-2026-12-19/",
            "hq_before_head": head,
            "hq_before_patch": "git -C .cache/hq/before diff HEAD --binary",
            "copy_error": error,
            "files": manifest,
        },
        indent=1,
    )
    + "\n",
    encoding="utf-8",
    newline="\n",
)
print(
    json.dumps(
        {
            "files": len(manifest),
            "expected": len(items),
            "bytes": sum(m["bytes"] for m in manifest),
            "all_match": not bad and len(manifest) == len(items),
            "copy_error": error,
            "hq_before_head": head,
        }
    )
)
if error or bad or len(manifest) != len(items):
    sys.exit("stopped: the archive is not complete; nothing may be deleted")
