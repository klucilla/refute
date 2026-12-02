"""Re-check the v0.5.17 Drive archive against its manifest: bytes read and SHA-256 of each copy.

    .venv/Scripts/python.exe -I -B docs/validation/v0.5.17/tools/drive_recheck.py <out.json>

The gate's finding B2 (docs/gates/v0.5.17-review.md) noted that the manifest's `bytes` for
`pool.npz` (63,963,136) conflicts with the report (64,040,750). `cu_cleanup.py` took `bytes` from
`stat()` of the Drive copy right after writing it, while the SHA-256 was taken from the bytes read.
This script reads every archived file again and records, per entry, the manifest's `bytes`, the
length of the bytes read, the current `stat()` size and whether the SHA-256 still matches. It only
reads the archive (the synthetic pool, run captures and Codex event logs); it writes one new file.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MANIFEST = ROOT / "docs/validation/v0.5.17/drive-archive-manifest.json"


def main() -> int:
    out = (ROOT / sys.argv[1]).resolve()
    if ROOT not in out.parents:
        raise SystemExit(f"refused: {out} is outside the project")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = []
    for e in man["files"]:
        p = Path(e["destination"])
        data = p.read_bytes()
        rows.append(
            {
                "destination": e["destination"],
                "manifest_bytes": e["bytes"],
                "read_bytes": len(data),
                "stat_bytes": p.stat().st_size,
                "manifest_sha256": e["sha256"],
                "sha256_matches": hashlib.sha256(data).hexdigest() == e["sha256"],
            }
        )
    rec = {
        "checked_at_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "manifest": "docs/validation/v0.5.17/drive-archive-manifest.json",
        "manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
        "entries": len(rows),
        "all_sha256_match": all(r["sha256_matches"] for r in rows),
        "bytes_mismatches": [r for r in rows if r["manifest_bytes"] != r["read_bytes"]],
        "rows": rows,
    }
    with open(out, "x", encoding="utf-8", newline="\n") as fh:
        json.dump(rec, fh, indent=1)
        fh.write("\n")
    summary = {k: rec[k] for k in ("entries", "all_sha256_match")}
    print(json.dumps(summary | {"mismatches": len(rec["bytes_mismatches"])}))
    return 0 if rec["all_sha256_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
