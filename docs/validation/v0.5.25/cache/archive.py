"""Copy the private outputs of v0.5.25 to the project's Drive archive.

The SHA-256 of each source and of each copy, read back, goes to the manifest. It deletes nothing and
overwrites nothing. Usage: archive.py <destination folder> <manifest>
"""

import hashlib
import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

SOURCE = Path(".cache/v0525")
top, out = Path(sys.argv[1]), Path(sys.argv[2])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if top.exists() or out.exists():
    sys.exit("refused: the destination or the manifest is there")
files = sorted(p for p in SOURCE.rglob("*") if p.is_file())
rows = []
for p in files:
    rel = p.relative_to(SOURCE).as_posix()
    to = top / rel
    to.parent.mkdir(parents=True, exist_ok=True)
    before = sha(p)
    shutil.copyfile(p, to)
    rows.append(
        {"path": rel, "bytes": p.stat().st_size, "sha256_source": before, "sha256_copy": sha(to)}
    )
    if not rows[-1]["sha256_source"] == rows[-1]["sha256_copy"] == sha(p):
        sys.exit(f"not equal: {rel}")
there = {p.relative_to(top).as_posix() for p in top.rglob("*") if p.is_file()}
if there != {r["path"] for r in rows}:
    sys.exit("the archive does not hold exactly the source's files")
record = {
    "source": SOURCE.as_posix(),
    "archive_subfolder": top.name,
    "at": datetime.now(UTC).isoformat(timespec="seconds"),
    "files": len(rows),
    "bytes": sum(r["bytes"] for r in rows),
    "deleted": [],
    "entries": rows,
}
out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
print(record["files"], record["bytes"], sha(out))
