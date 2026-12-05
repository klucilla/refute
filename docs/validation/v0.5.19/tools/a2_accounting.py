"""v0.5.19 block DR (CLOSE-V0519, items 3 and 5; gate finding A2): the Drive-read and CPU
accounting of block DN, read from records only.

It reads (no scientific data, no content of the scanned folders):

- the two committed lock-input drafts, ``lock/draft/scan-draft.json`` at ``08b356c7`` and at
  ``9387ab5f`` (through ``git show``): each root's scan totals and the Drive's unread set;
- block DN's superset outputs, archived on the Drive by block DQ: each file's SHA-256 is checked
  against the cleanup manifest, whose own SHA-256 is checked against the committed summary
  ``docs/maintenance/cache-archive-2026-12-04/summary-v0519-blocks.json``; only their scalar fields
  (root, wall and CPU seconds) and their TIC and file counts are kept.

    python a2_accounting.py <output json>

Labels: ``exploratory``, ``method_status: not_validated``; post hoc, no verdict.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DRIVE = "K:/Meu Drive/Pessoal/Projetos/refute"
ARCHIVE = Path(f"{DRIVE}/cache-archive-2026-12-04")
SUMMARY = ROOT / "docs/maintenance/cache-archive-2026-12-04/summary-v0519-blocks.json"
DRAFT = "docs/validation/v0.5.19/lock/draft/scan-draft.json"
SCANS = (("first", "08b356c7"), ("second", "9387ab5f"))
SUPERSETS = (
    "v0519dn/superset-drive.json",
    "v0519dn/superset-drive3.json",
    "v0519dn/superset-drive4.json",
    "v0519dn/r2/superset-drive.json",
    "v0519dn/superset-cache3.json",
    "v0519dn/superset-cache4.json",
    "v0519dn/r2/superset-cache.json",
)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git_show(rev: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True, check=True
    ).stdout


def main() -> int:
    out_path = Path(sys.argv[1])
    summary = json.loads(SUMMARY.read_text("utf-8"))
    full = summary["full_files"]["manifest-v0519-blocks.json"]
    man_bytes = Path(full["drive"]).read_bytes()
    if sha(man_bytes) != full["sha256"]:
        raise SystemExit("refused: the Drive manifest differs from the committed summary")
    rows = {r["destination"]: r for r in json.loads(man_bytes)["rows"]}

    scans = []
    for label, rev in SCANS:
        raw = git_show(rev, DRAFT)
        d = json.loads(raw)
        roots = {}
        for root, r in d["roots"].items():
            unread = {k: v for k, v in r["unread"].items() if isinstance(v, dict)}
            roots[root] = {
                "totals": r["totals"],
                "unread_files": sum(v["files"] for v in unread.values()),
                "unread_bytes": sum(v["bytes"] for v in unread.values()),
                "unread_rpc": unread.get("binary files (.rpc)"),
                "superset_files": r["superset"]["files"],
                "superset_tics": r["superset"]["tics"],
            }
        scans.append({"scan": label, "commit": rev, "draft_sha256": sha(raw), "roots": roots})

    passes = []
    for rel in SUPERSETS:
        p = ARCHIVE / rel
        b = p.read_bytes()
        row = rows.get(p.as_posix())
        if row is None or row["destination_sha256"] != sha(b):
            raise SystemExit(f"refused: {rel} is not the archived file of the manifest")
        d = json.loads(b)
        passes.append(
            {
                "file": f".cache/{rel}",
                "sha256": sha(b),
                "root": d["root"],
                "files": len(d["files"]) if isinstance(d["files"], list) else d["files"],
                "tics": len(d["tics"]) if isinstance(d["tics"], list) else d["tics"],
                "unbound": len(d["unbound"]) if isinstance(d["unbound"], list) else d["unbound"],
                "wall_s": d["wall_s"],
                "cpu_s": d["cpu_s"],
            }
        )

    drive_scan_bytes = sum(s["roots"][DRIVE]["totals"]["read_bytes"] for s in scans)
    scan_cpu = sum(r["totals"]["shard_cpu_s"] for s in scans for r in s["roots"].values())
    pass_cpu = sum(x["cpu_s"] for x in passes)
    doc = {
        "schema": "refute-v0519-a2-accounting-1",
        "labels": ["exploratory", "method_status: not_validated", "post hoc"],
        "decision": "CLOSE-V0519, #218 comment 7429470983, items 3 and 5; gate finding A2",
        "manifest_sha256": full["sha256"],
        "scans": scans,
        "superset_passes": passes,
        "totals": {
            "drive_bytes_read_by_the_two_scans": drive_scan_bytes,
            "scan_cpu_s": round(scan_cpu, 1),
            "superset_pass_cpu_s": round(pass_cpu, 1),
            "recorded_cpu_s": round(scan_cpu + pass_cpu, 1),
            "superset_pass_bytes": "not recorded",
        },
    }
    out_path.write_text(json.dumps(doc, indent=1) + "\n", "utf-8", newline="\n")
    print(json.dumps(doc["totals"]))
    print(out_path.name, sha(out_path.read_bytes()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
