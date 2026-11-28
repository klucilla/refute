"""AA2 (#218, recorded at comment 7240923686): D0's CSV against the two manifests on the Drive.

A verification, not a rerun: it recomputes no recorded value. It only reads.

Before step D1 of the VM decommissioning checklist (#135), the maintainer listed the SHA-256 of
every file left under C:/ProgramData/RefuteVm and C:/ProgramData/RefuteVm-backup in a CSV
(.cache/v0513/vm-pre-d1-hashes.csv, D0). This script checks that each of those files is archived
on the Drive with the same bytes:
1. It reads the two manifests of the archive's Drive folder: ``manifest.tsv`` (W1(g)) and
   ``manifest-admin-copy.tsv`` (A5). It checks that each one's SHA-256 equals the one recorded in
   the committed summaries (``summary.json``, ``summary-admin-copy.json``).
2. It maps each CSV path to a manifest row:
   - C:/ProgramData/RefuteVm/RefuteVm.pssc -> manifest-admin-copy.tsv, pssc/RefuteVm.pssc;
   - C:/ProgramData/RefuteVm-backup/<x> -> manifest-admin-copy.tsv, RefuteVm-backup/<x>;
   - C:/ProgramData/RefuteVm/Transcripts/<x> -> manifest-admin-copy.tsv, Transcripts/<x>;
   - C:/ProgramData/RefuteVm/<x> -> manifest.tsv, label programdata, path <x>.
3. For each row, D0's hash must equal every hash column of its manifest row, and the archived copy
   on the Drive (programdata/<x> or admin-copy/<x>), hashed again now.
4. Every programdata row of manifest.tsv and every row of manifest-admin-copy.tsv must have a CSV
   row.

**Problems:** a CSV row that maps to no manifest row, a duplicate, a manifest row without a CSV
row, a hash that differs, a missing Drive copy, a manifest whose SHA-256 differs from the
committed summary, a read error. Exit 1 if there is any.

Writes ``$REFUTE_RUN_OUT/d0-compare.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import sys
from pathlib import Path, PureWindowsPath

PROJECT = Path(__file__).resolve().parents[4]
D0_CSV = PROJECT / ".cache" / "v0513" / "vm-pre-d1-hashes.csv"
RECORD = PROJECT / "docs" / "validation" / "v0.5.13" / "vm-archive"
DEST = Path("K:/Meu Drive/Pessoal/Projetos/refute/vm-decommission-2026-11-27")
PROGRAMDATA = PureWindowsPath(r"C:\ProgramData\RefuteVm")
BACKUP = PureWindowsPath(r"C:\ProgramData\RefuteVm-backup")
TRANSCRIPTS = PROGRAMDATA / "Transcripts"
PSSC = PROGRAMDATA / "RefuteVm.pssc"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while block := fh.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def under(p: PureWindowsPath, root: PureWindowsPath) -> str | None:
    try:
        return "/".join(p.relative_to(root).parts)
    except ValueError:
        return None


def target(src: str) -> tuple[str, str] | None:
    """(manifest, key) for a CSV path; key is the manifest's path column."""
    p = PureWindowsPath(src)
    if str(p).lower() == str(PSSC).lower():
        return "admin", "pssc/RefuteVm.pssc"
    for root, label in ((BACKUP, "RefuteVm-backup"), (TRANSCRIPTS, "Transcripts")):
        rest = under(p, root)
        if rest:
            return "admin", f"{label}/{rest}"
    rest = under(p, PROGRAMDATA)
    if rest:
        return "programdata", rest
    return None


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    problems: list[dict] = []
    manifests: dict[str, dict[str, dict]] = {"programdata": {}, "admin": {}}
    checks = (
        ("programdata", "manifest.tsv", "summary.json"),
        ("admin", "manifest-admin-copy.tsv", "summary-admin-copy.json"),
    )
    manifest_hashes = {}
    for name, fname, summary in checks:
        data = (DEST / fname).read_bytes()
        got = sha256_bytes(data)
        want = json.loads((RECORD / summary).read_text(encoding="utf-8"))["manifest_sha256"]
        manifest_hashes[fname] = {"drive_sha256": got, "summary_sha256": want, "equal": got == want}
        if got != want:
            problems.append({"path": fname, "problem": "the Drive manifest's SHA-256 differs"})
        for row in csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"):
            if name == "programdata":
                if row["label"] != "programdata":
                    continue
                hashes = [row["sha256_source"], row["sha256_copy"]]
            else:
                hashes = [row["sha256_a4_csv"], row["sha256_staging"], row["sha256_drive"]]
            key = row["path"].casefold()
            if key in manifests[name]:
                problems.append({"path": row["path"], "problem": f"a duplicate {fname} row"})
                continue
            manifests[name][key] = {"path": row["path"], "bytes": int(row["bytes"]),
                                    "hashes": hashes}  # fmt: skip
    seen: set[tuple[str, str]] = set()
    rows = []
    d0_bytes = D0_CSV.read_bytes()
    d0_sha256 = sha256_bytes(d0_bytes)
    d0_rows = list(csv.DictReader(io.StringIO(d0_bytes.decode("utf-8-sig"), newline="")))
    for r in d0_rows:
        h = r["Hash"].lower()
        t = target(r["Path"])
        t = None if t is None else (t[0], t[1].casefold())
        if t is None or t[1] not in manifests[t[0]]:
            problems.append({"path": r["Path"], "problem": "a CSV row maps to no manifest row"})
            continue
        if t in seen:
            problems.append({"path": r["Path"], "problem": "a duplicate CSV row"})
            continue
        seen.add(t)
        m = manifests[t[0]][t[1]]
        copy = DEST / ("programdata" if t[0] == "programdata" else "admin-copy") / m["path"]
        try:
            h_copy = sha256(copy)
        except OSError as exc:
            problems.append({"path": r["Path"], "problem": f"the Drive copy: {exc.strerror}"})
            h_copy = None
        same = all(x == h for x in m["hashes"]) and h_copy == h
        if not same:
            problems.append({"path": r["Path"], "problem": "the hashes differ"})
        manifest_name = "manifest.tsv" if t[0] == "programdata" else "manifest-admin-copy.tsv"
        rows.append({"d0_path": r["Path"], "manifest": manifest_name, "manifest_path": m["path"],
                     "bytes": m["bytes"], "d0_sha256": h, "manifest_sha256": m["hashes"],
                     "drive_copy_sha256_now": h_copy, "equal": same})  # fmt: skip
    for name, entries in manifests.items():
        for key in sorted(entries):
            if (name, key) not in seen:
                problems.append(
                    {"path": entries[key]["path"], "problem": f"a {name} row without a CSV row"}
                )
    result = {
        "schema": "refute-v0513-vm-d0-compare-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "#218, item AA2 (recorded at comment 7240923686); checklist #135, step D0",
        "kind": "verification, not a rerun",
        "d0_csv_sha256": d0_sha256,
        "d0_rows": len(d0_rows),
        "manifests": manifest_hashes,
        "rows_per_manifest": {
            "manifest.tsv (programdata)": sum(1 for x in rows if x["manifest"] == "manifest.tsv"),
            "manifest-admin-copy.tsv": sum(1 for x in rows if x["manifest"] != "manifest.tsv"),
        },
        "rows": rows,
        "problems": problems,
    }
    text = json.dumps(result, indent=1)
    (out / "d0-compare.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"d0_rows": len(d0_rows), "rows": len(rows), "problems": len(problems),
                      "rows_per_manifest": result["rows_per_manifest"]}))  # fmt: skip
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
