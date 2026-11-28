"""AB1 (#218, recorded at comment 7241202507): the facts for the dated correction of the two CSVs
of ``vm-archive/``, read only. It prints no content.

    csv_eol_check.py

For each of ``vm-archive/vm-admin-copy-source-hashes.csv`` and ``vm-archive/vm-pre-d1-hashes.csv``:
- the original bytes (the working-tree file, raw): size, SHA-256, number of CRLF pairs, number of
  lone LF and lone CR;
- the blob ``HEAD:<path>`` (``git cat-file blob``, no filter): size and SHA-256;
- whether the blob equals the original bytes with every CRLF replaced by LF;
- the copy in the Drive folder ``vm-decommission-2026-11-27`` (same name): size and SHA-256, and
  whether it equals the original bytes;
- the SHA-256 recorded for the file in the committed summaries (``summary-admin-copy.json``,
  ``a4_csv_sha256``; ``summary-d0.json``, ``d0_csv_sha256``), and whether the original equals it.

Exit 1 if any comparison fails. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
RECORD = "docs/validation/v0.5.13/vm-archive"
DEST = Path("K:/Meu Drive/Pessoal/Projetos/refute/vm-decommission-2026-11-27")
FILES = {
    "vm-admin-copy-source-hashes.csv": ("summary-admin-copy.json", "a4_csv_sha256"),
    "vm-pre-d1-hashes.csv": ("summary-d0.json", "d0_csv_sha256"),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    rows = []
    for name, (summary, field) in FILES.items():
        rel = f"{RECORD}/{name}"
        orig = (ROOT / rel).read_bytes()
        blob = subprocess.run(["git", "cat-file", "blob", f"HEAD:{rel}"], cwd=ROOT,
                              capture_output=True, check=True).stdout  # fmt: skip
        drive = (DEST / name).read_bytes()
        recorded = json.loads((ROOT / RECORD / summary).read_text(encoding="utf-8"))[field]
        crlf = orig.count(b"\r\n")
        rows.append({
            "file": name,
            "original": {"size": len(orig), "sha256": sha(orig), "crlf": crlf,
                         "lone_lf": orig.count(b"\n") - crlf, "lone_cr": orig.count(b"\r") - crlf},
            "blob_at_head": {"size": len(blob), "sha256": sha(blob)},
            "size_difference": len(orig) - len(blob),
            "blob_equals_original_with_crlf_as_lf": blob == orig.replace(b"\r\n", b"\n"),
            "drive_copy": {"size": len(drive), "sha256": sha(drive),
                           "equals_original": drive == orig},
            "recorded": {"in": f"{summary}, {field}", "sha256": recorded,
                         "equals_original": recorded == sha(orig)},
        })  # fmt: skip
    print(json.dumps(rows, indent=1))
    ok = all(
        r["blob_equals_original_with_crlf_as_lf"]
        and r["drive_copy"]["equals_original"]
        and r["recorded"]["equals_original"]
        for r in rows
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
