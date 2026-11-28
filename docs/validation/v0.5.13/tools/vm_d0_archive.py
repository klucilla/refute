"""AA3, first part (#218, recorded at comment 7240923686): archive D0's CSV on the Drive.

It runs only after AA2 recorded problems 0 for the D0 CSV as it is now. It never deletes or moves
anything, and it edits no existing file; every file it writes is created exclusively, and a rerun
after a partial failure reuses a destination only if its bytes are the expected ones.
1. The gate: AA2's record (``vm-archive/d0-compare.json``) has its schema, 7 D0 rows, 7 compared
   rows, problems 0, and the SHA-256 of D0's CSV as it is now.
2. It checks A4's CSV, archived on the Drive at step A5 (vm-admin-copy-source-hashes.csv), before
   writing anything: its SHA-256 must equal the one in the committed ``summary-admin-copy.json``
   and the committed copy in the record folder.
3. It copies D0's CSV (.cache/v0513/vm-pre-d1-hashes.csv) to the archive's Drive folder
   (vm-decommission-2026-11-27) and to the record folder, and writes ``manifest-d0.tsv`` (both
   CSVs, by name, size, source SHA-256 and Drive SHA-256) to both.
4. It reads every written file back. Only if all of them match does it write ``summary-d0.json``
   (to both), with problems 0; otherwise it writes nothing more and exits 1.

**Why a new manifest file.** The SHA-256 of ``manifest.tsv`` and of ``manifest-admin-copy.tsv`` is
cited in the committed summaries and in #135. Appending a row would change those bytes, so the
hash of D0's CSV goes in a third manifest beside them.

Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]
D0_CSV = PROJECT / ".cache" / "v0513" / "vm-pre-d1-hashes.csv"
RECORD = PROJECT / "docs" / "validation" / "v0.5.13" / "vm-archive"
DEST = Path("K:/Meu Drive/Pessoal/Projetos/refute/vm-decommission-2026-11-27")
A4_NAME = "vm-admin-copy-source-hashes.csv"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def create(path: Path, data: bytes) -> None:
    with path.open("xb") as fh:
        fh.write(data)


def refuse(msg: str) -> int:
    print(f"refused: {msg}", file=sys.stderr)
    return 1


def main() -> int:
    d0 = D0_CSV.read_bytes()
    h_d0 = sha256_bytes(d0)
    aa2_path = RECORD / "d0-compare.json"
    if not aa2_path.is_file():
        return refuse("AA2's record is missing")
    aa2_bytes = aa2_path.read_bytes()
    aa2 = json.loads(aa2_bytes)
    if not (
        aa2.get("schema") == "refute-v0513-vm-d0-compare-1"
        and aa2.get("d0_rows") == 7
        and len(aa2.get("rows", [])) == 7
        and aa2.get("problems") == []
        and aa2.get("d0_csv_sha256") == h_d0
    ):
        return refuse("AA2's record does not show problems 0 for this D0 CSV")
    a4_drive_bytes = (DEST / A4_NAME).read_bytes()
    a4_drive = sha256_bytes(a4_drive_bytes)
    a4_record = sha256_bytes((RECORD / A4_NAME).read_bytes())
    a4_summary = json.loads((RECORD / "summary-admin-copy.json").read_text(encoding="utf-8"))[
        "a4_csv_sha256"
    ]
    if not (a4_drive == a4_record == a4_summary):
        return refuse("A4's CSV on the Drive differs from its record")
    rows = [
        (D0_CSV.name, len(d0), h_d0, h_d0, "D0, archived by AA3"),
        (A4_NAME, len(a4_drive_bytes), a4_record, a4_drive, "A4, archived at A5"),
    ]
    head = "path\tbytes\tsha256_source\tsha256_drive\tnote\n"
    tsv = (head + "".join("\t".join(str(x) for x in r) + "\n" for r in rows)).encode()
    plan = [(folder / name, data) for folder in (DEST, RECORD)
            for name, data in ((D0_CSV.name, d0), ("manifest-d0.tsv", tsv))]  # fmt: skip
    readback = {str(p): sha256_bytes(data) for p, data in plan}
    summary = {
        "schema": "refute-v0513-vm-d0-archive-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "#218, item AA3 (recorded at comment 7240923686); checklist #135, part E",
        "destination": "Drive: Projetos/refute/vm-decommission-2026-11-27",
        "aa2_record_sha256": sha256_bytes(aa2_bytes),
        "d0_csv_sha256": h_d0,
        "a4_csv_sha256": {"drive": a4_drive, "record": a4_record, "summary": a4_summary},
        "manifest_sha256": sha256_bytes(tsv),
        "readback": readback,
        "problems": [],
    }
    out_json = (json.dumps(summary, indent=1) + "\n").encode()
    plan += [(DEST / "summary-d0.json", out_json), (RECORD / "summary-d0.json", out_json)]
    # A rerun after a partial failure reuses a destination only if its bytes are the expected ones.
    for path, data in plan:
        if path.exists() and sha256_bytes(path.read_bytes()) != sha256_bytes(data):
            return refuse(f"{path} exists with other bytes")
    for path, data in plan[:4]:
        if not path.exists():
            create(path, data)
    for path, data in plan[:4]:
        if sha256_bytes(path.read_bytes()) != sha256_bytes(data):
            print(json.dumps({"path": str(path), "problem": "read back differs"}))
            return 1
    for path, data in plan[4:]:
        if not path.exists():
            create(path, data)
        if sha256_bytes(path.read_bytes()) != sha256_bytes(data):
            print(json.dumps({"path": str(path), "problem": "read back differs"}))
            return 1
    print(json.dumps({"manifest_sha256": summary["manifest_sha256"], "d0_csv_sha256": h_d0,
                      "a4_csv_sha256": a4_drive, "problems": 0}))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
