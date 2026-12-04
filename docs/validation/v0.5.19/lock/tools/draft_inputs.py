"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (a) and (b)): the draft of the lock's
exposure inputs, before the lock and without it.

Labels: ``exploratory``, ``method_status: not_validated``. A draft only: the lock build
(``build_lock.py``) regenerates the inventory on the lock commit's parent and every disposition
from its own scan. This tool takes the merged content scans of the Drive archive and ``.cache``
(``scan_shards``), the per-root supersets of their unread files (``gap_superset files``) and the
Zenodo superset (``zenodo_superset``), already run; runs ``exposed_tics.main`` on ``HEAD`` with them
(``scan_shards.inventory``); and gives every gap of that inventory its disposition with
``build_lock.dispose``, the lock build's own rule. A gap with no rule is listed (``undisposed``).

It writes the inventory and the disposition records under ``.cache`` (TIC lists; regenerated at
the lock), and one small summary for the repository (``--summary``): per root its coverage, time
and CPU; per gap its kind, rule, TIC count and bounds; counts only, never a TIC list.

    python draft_inputs.py --state <scan state> --superset <json> [--state ... --superset ...]
                           --zenodo <json> --excluded <folder> --work <dir> --summary <json>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_lock as bl  # noqa: E402
import scan_shards as ss  # noqa: E402

SCHEMA = "refute-v0519-scan-draft-1"
KINDS = (
    ("JSON does not parse", "JSON does not parse"),
    ("JSONL lines do not parse", "JSONL lines do not parse"),
    ("content not read", "content not read (paths read)"),
    ("excluded from the scan", "excluded folder"),
    ("a binary blob", "binary history blob naming a TIC"),
    ("above the bound", "history blob above the size bound"),
    ("unreadable", "unreadable file"),
    ("not traversed", "folder not traversed"),
    ("no file listed", "no file listed"),
)


def kind_of(g: dict) -> str:
    if g["source"] == "the Zenodo records":
        return "the Zenodo records"
    for key, name in KINDS:
        if key in g.get("scope", ""):
            return name
    return "other: " + g.get("scope", "")[:60]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", action="append", required=True)
    ap.add_argument("--superset", action="append", required=True)
    ap.add_argument("--zenodo", required=True)
    ap.add_argument("--excluded", action="append", default=[])
    ap.add_argument("--work", required=True)
    ap.add_argument("--summary", required=True)
    a = ap.parse_args(argv)
    if len(a.state) != len(a.superset):
        raise SystemExit("one --superset per --state")
    work = Path(a.work)
    (work / "dispositions").mkdir(parents=True, exist_ok=True)
    roots, supersets = {}, {}
    for st, sp in zip(a.state, a.superset, strict=True):
        m = json.loads((Path(st) / "merged.json").read_text(encoding="utf-8"))
        pl = json.loads((Path(st) / "plan.json").read_text(encoding="utf-8"))
        rd = Path(m["root"]).as_posix()
        sup = json.loads(Path(sp).read_text(encoding="utf-8"))
        bl.check_superset(sup, m)  # the superset of this very scan (root, listing, unread files)
        supersets[rd] = sup
        unread: dict[str, list[int]] = {}
        for _rel, k, size in m["unread"]:
            c = unread.setdefault(k, [0, 0])
            c[0] += 1
            c[1] += size
        res_by: dict[str, int] = {}
        residual = [x for f in sup["files"] for x in f["residual"]]
        residual += [x for v in sup["git_dirs"].values() for x in v.get("residual", [])]
        for x in residual:
            b = bl.gs.bound_of(x) or "UNBOUND"
            res_by[b] = res_by.get(b, 0) + 1
        roots[rd] = {"excluded": pl.get("excluded", []), "totals": m["totals"],
                     "digest": bl.scan_digest(m), "files_with_tics": len(m["sources"]),
                     "tics": len(m["union"]), "gaps": len(m["gaps"]),
                     "unread": {k: {"files": c[0], "bytes": c[1]}
                                for k, c in sorted(unread.items())},
                     "superset": {"files": len(sup["files"]), "git_dirs": len(sup["git_dirs"]),
                                  "tics": len(sup["tics"]),
                                  "residual_by_bound": dict(sorted(res_by.items()))}}  # fmt: skip
    inv_path = work / "inventory-draft.json"
    if ss.inventory(str(inv_path), [Path(s) for s in a.state]) != 0:
        print("note: exposed_tics.main returned non-zero (a required record not read)")
    inv_bytes = inv_path.read_bytes()
    inv = json.loads(inv_bytes)
    zen = json.loads(Path(a.zenodo).read_text(encoding="utf-8"))
    ctx = {"root": bl.ROOT, "supersets": supersets, "zenodo": zen,
           "excluded": {Path(x).as_posix() for x in a.excluded}}  # fmt: skip
    rows, undisposed, disp_tics = [], [], set()
    by_kind: dict[str, dict] = {}
    for i, g in enumerate(inv["gaps"]):
        k = kind_of(g)
        try:
            rec = bl.dispose(g, ctx)
        except (bl.Stop, OSError, subprocess.CalledProcessError) as exc:
            undisposed.append({"gap": g["source"], "scope": g.get("scope", ""), "why": str(exc)})
            continue
        data = bl.dump(rec)
        (work / "dispositions" / f"{i:04d}.json").write_bytes(data)
        disp_tics |= set(rec["tics"])
        bounds = {b["bound"]: b["files"] for b in rec.get("bounds", [])}
        rows.append({"i": i, "gap": g["source"], "blob": g.get("blob"), "kind_of_gap": k,
                     "disposition": rec["kind"], "rule": rec["rule"], "tics": len(rec["tics"]),
                     "bounds": bounds, "record_sha256": sha(data)})  # fmt: skip
        s = by_kind.setdefault(k, {"gaps": 0, "superset": 0, "bounded": 0, "tics": set()})
        s["gaps"] += 1
        s[rec["kind"]] += 1
        s["tics"] |= set(rec["tics"])
    union = set(inv["tics"])
    summary = {
        "schema": SCHEMA,
        "labels": bl.LABELS + ["draft: regenerated at the lock by build_lock.py"],
        "repository_head": inv["repository_head"],
        "roots": roots,
        "inventory": {
            "path": inv_path.as_posix(),
            "bytes": len(inv_bytes),
            "sha256": sha(inv_bytes),
            "blobs_read": inv["blobs_read"],
            "sources": len(inv["sources"]),
            "tics": len(union),
            "gaps": len(inv["gaps"]),
            "required": [
                {"path": x["path"], "keys": x["keys"], "tics": x["tics"], "ok": x["ok"]}
                for x in inv["required"]
            ],
        },  # fmt: skip
        "zenodo": {
            "records": len(zen["records"]),
            "files": sum(len(r["files"]) for r in zen["records"]),
            "tics": len(zen["tics"]),
            "unbound": len(zen["unbound"]),
            "mentioned": zen["mentioned"],
        },  # fmt: skip
        "dispositions": {
            "records": len(rows),
            "undisposed": undisposed,
            "by_kind_of_gap": {
                k: {
                    "gaps": v["gaps"],
                    "superset": v["superset"],
                    "bounded": v["bounded"],
                    "tics": len(v["tics"]),
                }
                for k, v in sorted(by_kind.items())
            },  # fmt: skip
            "tics": len(disp_tics),
            "tics_not_in_inventory": len(disp_tics - union),
            "gaps": rows,
        },
        "excluded_tics_draft": len(union | disp_tics),
        "bounds_declared": [
            {"id": b["id"], "bound": b["bound"], "evidence": b["evidence"]} for b in bl.gs.BOUNDS
        ],
    }
    out = json.dumps(summary, indent=1) + "\n"
    Path(a.summary).parent.mkdir(parents=True, exist_ok=True)
    Path(a.summary).write_text(out, encoding="utf-8", newline="\n")
    print(len(inv["gaps"]), "gaps,", len(rows), "disposed,", len(undisposed), "undisposed;",
          len(union), "inventory TICs,", len(union | disp_tics), "with dispositions;",
          f"inventory {len(inv_bytes)} bytes")  # fmt: skip
    return 0 if not undisposed else 4


if __name__ == "__main__":
    raise SystemExit(main())
