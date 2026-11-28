"""Step 3 (#224), unit ``s3-drive-evidence``: the per-product exposure evidence held in the five
Drive archives named by the maintainer's decision AN1 (#218), read only (AN2).

    s3_drive_evidence.py inventory   # member names, sizes and nested archives; no content parsed
    s3_drive_evidence.py extract     # the per-product evidence

For each of the five literal paths below, and no other path:
- the file's bytes are read once; their SHA-256 is computed and compared with every repository
  record of that file (each record is parsed at run time from a committed file; no hash is
  written in this tool). A file with no record, with records that disagree, or whose hash differs
  authorizes no product;
- a verified archive is opened from that same buffer, in memory. Nothing is extracted to disk,
  and nested archives are opened in memory too (depth at most 2);
- ``extract`` takes evidence from ``data/manifest.json`` members (the dossier format of
  ``refute.packs.tess.pipeline.data_manifest``): a ``files`` entry that is not a target pixel
  file, whose name is a SPOC 2-minute light curve (``tess<13 digits>-s<4>-<16>-<4>-s_lc.fits``),
  whose ``sector`` equals the file name's sector, and whose ``sha256`` is 64 hex digits. The TIC
  of the file name, of the dossier folder (``TIC-<n>``) and of the manifest's ``target_key`` must
  agree; otherwise the entry is refused with its reason;
- after the inventory showed that ``v0.4-stage1-verdicts.zip`` holds only ``verdict.json``
  members, and before any content was parsed, ``extract`` also scans every other JSON member
  for objects that name such a file with a ``sector`` and a ``sha256``, under the same rules
  (the dossier folder's TIC must agree). Each product records its source kind.

Nothing is downloaded and nothing is written on the Drive. Output: ``drive-inventory.json`` or
``drive-evidence.json`` in the run folder. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DRIVE = "K:/Meu Drive/Pessoal/Projetos/refute/"
V04 = DRIVE + "v0.4-cache-closing-2026-11-08/"
V05 = DRIVE + "arquivo-v0.5-calibration/"
REPRO = "calibration/v0.4/runs/reproduce_archives.json"
V04_CACHE = "docs/validation/v0.5.2/archive/manifest-v04-cache-2026-11-08.json"
CACHE_B = "docs/maintenance/cache-archive-2026-11-24/b/manifest-b.json"

# Each archive: its literal path, and the repository records of its SHA-256, as
# (record file, how to find the value). The values are read at run time.
ARCHIVES = [
    {
        "name": "v0.4-stage1-verdicts.zip",
        "path": V04 + "p7d/download/v0.4-stage1-verdicts.zip",
        "records": [
            (REPRO, ("key", ["stage1", "sha256"])),
            (V04_CACHE, ("entry", "path", "p7d/download/v0.4-stage1-verdicts.zip", "sha256")),
        ],
    },
    {
        "name": "v0.4-stage2-originals.zip",
        "path": V04 + "p7d/download/v0.4-stage2-originals.zip",
        "records": [
            (REPRO, ("key", ["originals", "sha256"])),
            (V04_CACHE, ("entry", "path", "p7d/download/v0.4-stage2-originals.zip", "sha256")),
        ],
    },
    {
        "name": "v0.4-stage2-dossiers.zip",
        "path": V04 + "p7f/download/v0.4-stage2-dossiers.zip",
        "records": [
            (V04_CACHE, ("entry", "path", "p7f/download/v0.4-stage2-dossiers.zip", "sha256")),
        ],
    },
    {
        "name": "c3-dossiers.zip",
        "path": V05 + "c3-dossiers/c3-dossiers.zip",
        "records": [
            (
                CACHE_B,
                (
                    "entry",
                    "source",
                    ".cache/v05/archive/c3-dossiers/c3-dossiers.zip",
                    "source_sha256",
                ),
            ),
        ],
    },
    {
        "name": "v05-closing-archive.zip",
        "path": V05 + "closing-2026-11-05/v05-closing-archive.zip",
        "records": [
            (
                CACHE_B,
                (
                    "entry",
                    "source",
                    ".cache/v05/archive/closing-2026-11-05/v05-closing-archive.zip",
                    "source_sha256",
                ),
            ),
        ],
    },
]

LC = re.compile(r"^tess(\d{13})-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DOSSIER_TIC = re.compile(r"(?:^|/)TIC-(\d{1,16})(?:/|$)")
KEY_TIC = re.compile(r"(\d{1,16})")
MAX_DEPTH = 2


def record_value(rel: str, how: tuple) -> str | None:
    doc = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    if how[0] == "key":
        node = doc
        for k in how[1]:
            if not isinstance(node, dict) or k not in node:
                return None
            node = node[k]
        return node if isinstance(node, str) else None
    _, field, value, out = how
    entries = doc
    if isinstance(doc, dict):
        lists = [doc[k] for k in ("entries", "rows") if isinstance(doc.get(k), list)]
        if len(lists) != 1:
            return None
        entries = lists[0]
    hits = [e for e in entries if isinstance(e, dict) and e.get(field) == value]
    if len(hits) != 1:
        return None
    v = hits[0].get(out)
    return v if isinstance(v, str) else None


def check(archive: dict) -> tuple[bytes | None, dict]:
    expected = []
    for rel, how in archive["records"]:
        expected.append({"record": rel, "locator": list(how[1:]), "sha256": record_value(rel, how)})
    row = {"name": archive["name"], "path": archive["path"], "records": expected}
    try:
        data = Path(archive["path"]).read_bytes()
    except OSError as exc:
        row.update(verified=False, reason=f"unreadable: {type(exc).__name__}")
        return None, row
    digest = hashlib.sha256(data).hexdigest()
    values = {e["sha256"] for e in expected}
    row.update(bytes=len(data), sha256=digest)
    if not expected or None in values:
        row.update(verified=False, reason="no repository record to compare with")
    elif len(values) != 1:
        row.update(verified=False, reason="the repository records disagree")
    elif digest not in values:
        row.update(verified=False, reason="SHA-256 differs from the repository record")
    else:
        row.update(verified=True, reason="SHA-256 equals every repository record")
    return (data if row["verified"] else None), row


def walk(data: bytes, prefix: str, depth: int):
    """Yield (member path, bytes) of every member, nested archives opened in memory."""
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            raw = zf.read(info)
            path = prefix + info.filename
            yield path, raw
            if info.filename.lower().endswith(".zip") and depth < MAX_DEPTH:
                yield from walk(raw, path + "!/", depth + 1)


def inventory(data: bytes) -> list[dict]:
    return [{"member": p, "bytes": len(b)} for p, b in walk(data, "", 1)]


def file_objects(node, depth=0):
    """Every dict, at any depth, that names a file and carries a sector and a sha256."""
    if depth > 12:
        return
    if isinstance(node, dict):
        if ("name" in node or "file" in node) and "sector" in node and "sha256" in node:
            yield node
        for v in node.values():
            yield from file_objects(v, depth + 1)
    elif isinstance(node, list):
        for v in node:
            yield from file_objects(v, depth + 1)


def other_json(name: str, path: str, raw: bytes, products: list, refused: list) -> None:
    """Evidence from a JSON member other than data/manifest.json (for example verdict.json):
    the same file-name, sector and hash rules, and the dossier folder's TIC must agree."""
    try:
        doc = json.loads(raw.decode("utf-8"))
    except ValueError:
        return
    folder = DOSSIER_TIC.findall(path)
    for f in file_objects(doc):
        fname = str(f.get("name") or f.get("file") or "")
        base = fname.rsplit("/", 1)[-1]
        m = LC.match(base)
        if not m:
            continue
        why = None
        if f.get("kind") == "target pixel file":
            why = "target pixel file"
        elif f.get("sector") != int(m.group(2)):
            why = "sector differs from the file name"
        elif not HEX64.match(str(f.get("sha256") or "")):
            why = "no 64-hex SHA-256"
        elif not folder or int(folder[-1]) != int(m.group(3)):
            why = "the dossier folder's TIC differs"
        if why:
            refused.append({"member": path, "file": fname, "reason": why})
            continue
        products.append(
            {
                "tic": int(m.group(3)),
                "sector": int(m.group(2)),
                "file": base,
                "sha256": f["sha256"],
                "n_cadences_used": f.get("n_cadences_used"),
                "product": None,
                "archive": name,
                "member": path,
                "source": "json object",
            }
        )


def evidence(name: str, data: bytes) -> tuple[list[dict], list[dict]]:
    products, refused = [], []
    for path, raw in walk(data, "", 1):
        if not path.endswith("data/manifest.json"):
            if path.endswith(".json"):
                other_json(name, path, raw, products, refused)
            continue
        folder = DOSSIER_TIC.findall(path)
        try:
            man = json.loads(raw.decode("utf-8"))
        except ValueError:
            refused.append({"member": path, "reason": "not JSON"})
            continue
        key = str(man.get("target_key") or "")
        key_tic = KEY_TIC.findall(key)
        for f in man.get("files") or []:
            fname = str(f.get("name") or "")
            base = fname.rsplit("/", 1)[-1]
            m = LC.match(base)
            why = None
            if f.get("kind") == "target pixel file":
                why = "target pixel file"
            elif not m:
                why = "not a SPOC 2-minute light-curve file name"
            elif f.get("sector") != int(m.group(2)):
                why = "sector differs from the file name"
            elif not HEX64.match(str(f.get("sha256") or "")):
                why = "no 64-hex SHA-256"
            else:
                tic = int(m.group(3))
                if not folder or int(folder[-1]) != tic:
                    why = "the dossier folder's TIC differs"
                elif len(key_tic) != 1 or int(key_tic[0]) != tic:
                    why = "the manifest's target_key differs"
            if why:
                refused.append({"member": path, "file": fname, "reason": why})
                continue
            products.append(
                {
                    "tic": int(m.group(3)),
                    "sector": int(m.group(2)),
                    "file": base,
                    "sha256": f["sha256"],
                    "n_cadences_used": f.get("n_cadences_used"),
                    "product": man.get("product"),
                    "archive": name,
                    "member": path,
                    "source": "data manifest",
                }
            )
    return products, refused


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("inventory", "extract"):
        sys.stderr.write("usage: s3_drive_evidence.py inventory|extract\n")
        return 2
    out = {
        "schema": "refute-v0513-s3-drive-evidence-1",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decision": "AN1/AN2 (#218)",
        "archives": [],
    }
    for archive in ARCHIVES:
        data, row = check(archive)
        if data is not None:
            if mode == "inventory":
                row["members"] = inventory(data)
            else:
                products, refused = evidence(archive["name"], data)
                row["products"] = products
                row["refused"] = refused
                row["products_count"] = len(products)
                row["tics_count"] = len({p["tic"] for p in products})
        out["archives"].append(row)
    name = "drive-inventory.json" if mode == "inventory" else "drive-evidence.json"
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    (Path(os.environ["REFUTE_RUN_OUT"]) / name).write_text(text, encoding="utf-8", newline="\n")
    keys = ("name", "verified", "reason", "sha256", "products_count", "tics_count")
    summary = [{k: r.get(k) for k in keys} for r in out["archives"]]
    sys.stdout.write(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
