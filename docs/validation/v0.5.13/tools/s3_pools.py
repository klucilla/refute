"""Step 3 (#224), unit ``s3-pools``: the DEV-H and DEV-T pools and the screening order, under the
approved plan (sections 3 and 8, item 3) and the maintainer's decisions AO1 to AO5 (#218). No
light curve is read; only committed files, the AO2 local stage-1 folders and the two AO1 census
files on the Drive.

The inputs, each hashed into the output:
- AO1: ``census-d1-targets.json`` and ``census-kepler-targets.json`` at the Drive path recorded in
  ``docs/validation/v0.5.10/cleanup/manifest.json``; each is used only if its SHA-256 equals the
  recorded one (both fields of the row). Otherwise every candidate fails closed.
- AO2: ``.cache/v04/pilot/stage1/funnel-s1/TIC-<n>/``. A folder counts only if its
  ``verdict.json`` has the SHA-256 recorded for ``funnel-s1/TIC-<n>/verdict.json`` in
  ``stage1.members`` of ``calibration/v0.4/runs/reproduce_archives.json``; only then is its
  ``data/manifest.json`` product evidence. Declared limit: "the stage-1 data manifests have no
  recorded hash of their own; they are anchored only through their folder's verdict.json".
- AN2: ``docs/validation/v0.5.13/step3/drive-evidence.json`` (the verified Drive archives).
- ``docs/validation/v0.5.6/part-b-records.json`` (each record's ``light_curve_manifest`` and its
  ``outcome``); ``docs/validation/v0.5.13/step3/drive-inventory.json`` (which dossier folders of
  the verified archives hold a ``verdict.json``).
- The committed TOI, CTOI and host snapshots (as in ``s3_dev_counts.py``).
- AO3: ``calibration/v0.4/selection/selection.json``: a DEV-H star must be in ``funnel.accepted``
  (the v0.4 walk accepted only stars kept after the TOI, CTOI, PSCompPars, TESS-EB and Gaia DR3 EB
  exclusions). A star without this record is out.

The rules:
- **Product evidence:** a SPOC 2-minute light curve (``...-s_lc.fits``) with its sector and a
  64-hex SHA-256, whose TIC agrees with the folder and the target key. The same file with two
  hashes fails the star closed.
- **Pools:** a TIC in any TOI snapshot is DEV-T; a TIC in no TOI, CTOI or host snapshot and in
  ``funnel.accepted`` is DEV-H; the v0.4 controls are out by their record.
- **AO4, protected identifiers (fail closed):** the TIC in any row of the route (d1) census (both
  arms, all rows); a (TIC, sector) in a hidden window or holdout not yet revealed, taken as: the
  star's evidence source has no recorded final verdict or outcome; a sector above 107, the last
  sector recorded as available (``calibration/v0.5/inputs.json``, ``s_max``).
- **Masks:** DEV-T, every TOI row of the TIC in ``calibration/v0.5/inputs/toi.csv`` (ExoFOP,
  retrieved 2026-11-04T13:07:51Z), epoch, period and duration; AO5, DEV-H, the ``candidate`` of
  the star's anchored stage-1 ``verdict.json`` (period and t0 in days and BTJD, duration in days).
  Each recorded transit is masked within one recorded duration either side of its centre. A star
  with an incomplete ephemeris (a period, epoch or duration missing or not positive) is skipped.
- **The product:** the lowest-numbered eligible sector; within it, the smallest file name, then
  the smallest SHA-256.
- **The order:** SHA-256 of ``v0513-f1-real-20261126/<TIC>`` (hex, ascending), then the numeric
  TIC. At most 40 DEV-H and 40 DEV-T stars are screened, in that order.

Output: ``pools.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CLEANUP = "docs/validation/v0.5.10/cleanup/manifest.json"
CENSUS = {
    "d1": ".cache/v0510/census/census-d1-targets.json",
    "kepler": ".cache/v0510/census/census-kepler-targets.json",
}
REPRO = "calibration/v0.4/runs/reproduce_archives.json"
STAGE1 = ".cache/v04/pilot/stage1/funnel-s1"
SELECTION = "calibration/v0.4/selection/selection.json"
EVIDENCE = "docs/validation/v0.5.13/step3/drive-evidence.json"
INVENTORY = "docs/validation/v0.5.13/step3/drive-inventory.json"
PART_B = "docs/validation/v0.5.6/part-b-records.json"
INPUTS_V05 = "calibration/v0.5/inputs.json"
TOI_MASK = "calibration/v0.5/inputs/toi.csv"
TOI = [
    "calibration/v0.4/inputs/toi.csv",
    "calibration/v0.5/inputs/toi.csv",
    "calibration/pool_snapshot/exofop_toi.csv",
]
CTOI = ["calibration/v0.4/inputs/ctoi.csv"]
HOSTS = [
    "calibration/v0.4/inputs/pscomppars.csv",
    "calibration/v0.5/inputs/pscomppars.csv",
    "calibration/pool_snapshot/pscomppars_host_tic_ids.csv",
]
TIC_COLUMNS = ("TIC ID", "tic_id", "TIC")
LC = re.compile(r"^tess(\d{13})-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DIGITS = re.compile(r"(\d+)")
FOLDER = re.compile(r"^TIC-(\d{1,16})$")
ORDER_PREFIX = "v0513-f1-real-20261126/"
CAP = 40
BJD_OFFSET = 2457000.0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel_sha(rel: str) -> str:
    return sha256_bytes((ROOT / rel).read_bytes())


def tic_set(rel: str) -> set[int]:
    with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
        rows = csv.reader(line for line in fh if not line.startswith("#"))
        header = next(rows)
        cols = [i for i, h in enumerate(header) if h.strip() in TIC_COLUMNS]
        if len(cols) != 1:
            raise SystemExit(f"{rel}: no single TIC column")
        out = set()
        for row in rows:
            if len(row) > cols[0]:
                m = DIGITS.search(row[cols[0]])
                if m:
                    out.add(int(m.group(1)))
        return out


def positive(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) and v > 0 else None


def finite(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def load_census() -> tuple[dict, set[int] | None, set[int] | None]:
    doc = json.loads((ROOT / CLEANUP).read_text(encoding="utf-8"))
    lists = [
        v
        for v in doc.values()
        if isinstance(v, list) and v and all(isinstance(x, dict) and "source" in x for x in v)
    ]
    rows = lists[0] if len(lists) == 1 else []
    report, sets = {}, {}
    for key, source in CENSUS.items():
        hits = [r for r in rows if r.get("source") == source]
        row = hits[0] if len(hits) == 1 else None
        entry = {"source": source, "record": CLEANUP}
        if row is None:
            entry.update(used=False, reason="no single row in the record")
            report[key], sets[key] = entry, None
            continue
        recorded = {row.get("source_sha256"), row.get("destination_sha256")}
        entry.update(path=row.get("destination"), recorded_sha256=sorted(recorded))
        try:
            data = Path(row["destination"]).read_bytes()
        except (OSError, KeyError) as exc:
            entry.update(used=False, reason=f"unreadable: {type(exc).__name__}")
            report[key], sets[key] = entry, None
            continue
        digest = sha256_bytes(data)
        entry.update(sha256=digest, bytes=len(data))
        if len(recorded) != 1 or digest not in recorded:
            entry.update(used=False, reason="SHA-256 differs from the record")
            report[key], sets[key] = entry, None
            continue
        doc = json.loads(data.decode("utf-8"))
        if not isinstance(doc, list) or not all(isinstance(r, dict) for r in doc):
            entry.update(used=False, reason="not a list of rows")
            report[key], sets[key] = entry, None
            continue
        tics = {int(r["tic"]) for r in doc if r.get("tic") is not None}
        entry.update(used=True, rows=len(doc), distinct_tics=len(tics))
        report[key], sets[key] = entry, tics
    return report, sets.get("d1"), sets.get("kepler")


def stage1(members: dict) -> tuple[dict, dict]:
    """The anchored stage-1 folders: {tic: {"files": [...], "candidate": {...}}}, and counts."""
    base = ROOT / STAGE1
    out, counts = {}, {"folders": 0, "anchored": 0, "not_anchored": [], "no_manifest": []}
    for folder in sorted(base.iterdir()) if base.is_dir() else []:
        m = FOLDER.match(folder.name)
        if not m or not folder.is_dir():
            continue
        counts["folders"] += 1
        tic = int(m.group(1))
        key = f"funnel-s1/{folder.name}/verdict.json"
        verdict_path = folder / "verdict.json"
        if key not in members or not verdict_path.is_file():
            counts["not_anchored"].append(tic)
            continue
        raw = verdict_path.read_bytes()
        if sha256_bytes(raw) != members[key]:
            counts["not_anchored"].append(tic)
            continue
        counts["anchored"] += 1
        manifest = folder / "data" / "manifest.json"
        if not manifest.is_file():
            counts["no_manifest"].append(tic)
            continue
        man = json.loads(manifest.read_text(encoding="utf-8"))
        key_tic = DIGITS.findall(str(man.get("target_key") or ""))
        files = []
        for f in man.get("files") or []:
            name = str(f.get("name") or "").rsplit("/", 1)[-1]
            lm = LC.match(name)
            if (
                f.get("kind") == "target pixel file"
                or not lm
                or int(lm.group(3)) != tic
                or f.get("sector") != int(lm.group(2))
                or not HEX64.match(str(f.get("sha256") or ""))
                or len(key_tic) != 1
                or int(key_tic[0]) != tic
            ):
                continue
            files.append(
                {
                    "file": name,
                    "sector": int(lm.group(2)),
                    "sha256": f["sha256"],
                    "source": f"{STAGE1}/{folder.name}/data/manifest.json",
                }
            )
        verdict = json.loads(raw.decode("utf-8"))
        out[tic] = {
            "files": files,
            "candidate": verdict.get("candidate") or {},
            "verdict": verdict.get("verdict"),
        }
    return out, counts


def toi_rows() -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {}
    with (ROOT / TOI_MASK).open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(line for line in fh if not line.startswith("#")):
            m = DIGITS.search(row.get("TIC ID") or "")
            if m:
                out.setdefault(int(m.group(1)), []).append(row)
    return out


def dev_t_mask(rows: list[dict]) -> tuple[list[dict] | None, str]:
    if not rows:
        return None, "no TOI row in the mask snapshot"
    masks = []
    for r in rows:
        period = positive(r.get("Period (days)"))
        epoch = finite(r.get("Epoch (BJD)"))
        dur_h = positive(r.get("Duration (hours)"))
        if period is None or epoch is None or dur_h is None:
            return None, f"TOI {r.get('TOI')}: incomplete ephemeris"
        masks.append(
            {
                "toi": r.get("TOI"),
                "period_days": period,
                "epoch_btjd": epoch - BJD_OFFSET,
                "duration_days": dur_h / 24.0,
                "half_width_days": dur_h / 24.0,
            }
        )
    return masks, ""


def dev_h_mask(candidate: dict) -> tuple[list[dict] | None, str]:
    period = positive(candidate.get("period"))
    t0 = finite(candidate.get("t0"))
    dur = positive(candidate.get("duration"))
    if period is None or t0 is None or dur is None:
        return None, "incomplete ephemeris in the stage-1 verdict.json candidate"
    return [
        {
            "source": "stage-1 verdict.json candidate (AO5)",
            "period_days": period,
            "epoch_btjd": t0,
            "duration_days": dur,
            "half_width_days": dur,
        }
    ], ""


def order_key(tic: int) -> tuple[str, int]:
    return sha256_bytes(f"{ORDER_PREFIX}{tic}".encode("ascii")), tic


def main() -> int:
    s_max = int(json.loads((ROOT / INPUTS_V05).read_text(encoding="utf-8"))["s_max"])
    toi = set().union(*(tic_set(r) for r in TOI))
    ctoi = set().union(*(tic_set(r) for r in CTOI))
    hosts = set().union(*(tic_set(r) for r in HOSTS))
    accepted = set(json.loads((ROOT / SELECTION).read_text(encoding="utf-8"))["funnel"]["accepted"])
    members = json.loads((ROOT / REPRO).read_text(encoding="utf-8"))["stage1"]["members"]
    census_report, d1, kepler = load_census()
    s1, s1_counts = stage1(members)
    masks_toi = toi_rows()

    stars: dict[int, dict] = {}

    def star(tic):
        return stars.setdefault(
            tic, {"files": {}, "sources": set(), "controls": False, "revealed": False}
        )

    def add(tic, sector, file, sha, source):
        s = star(tic)
        s["sources"].add(source)
        s["files"].setdefault(file, {"sector": sector, "sha256": set(), "evidence": set()})
        s["files"][file]["sha256"].add(sha)
        s["files"][file]["evidence"].add(source)

    for tic, rec in s1.items():
        star(tic)["revealed"] = rec["verdict"] is not None
        for f in rec["files"]:
            add(tic, f["sector"], f["file"], f["sha256"], f["source"])

    inventory = json.loads((ROOT / INVENTORY).read_text(encoding="utf-8"))
    verdicts = {
        a["name"]: {
            m["member"].rsplit("/verdict.json", 1)[0]
            for m in a.get("members", [])
            if m["member"].endswith("/verdict.json")
        }
        for a in inventory["archives"]
        if a.get("verified")
    }
    ev = json.loads((ROOT / EVIDENCE).read_text(encoding="utf-8"))
    for a in ev["archives"]:
        if not a["verified"]:
            continue
        for p in a.get("products", []):
            folder = p["member"].rsplit("/data/manifest.json", 1)[0]
            add(p["tic"], p["sector"], p["file"], p["sha256"], f"{a['name']}:{p['member']}")
            if p["member"].startswith("controls-s2/"):
                stars[p["tic"]]["controls"] = True
            if folder in verdicts.get(a["name"], set()):
                stars[p["tic"]]["revealed_drive"] = folder
    part_b = json.loads((ROOT / PART_B).read_text(encoding="utf-8"))
    for rec in part_b["records"]:
        c = rec["content"]
        tic = int(c["tic_id"])
        for f in c.get("light_curve_manifest") or []:
            base = str(f.get("name") or "").rsplit("/", 1)[-1]
            m = LC.match(base)
            if not m or int(m.group(3)) != tic or f.get("sector") != int(m.group(2)):
                continue
            if not HEX64.match(str(f.get("sha256") or "")):
                continue
            add(tic, int(m.group(2)), base, f["sha256"], f"{PART_B}:{rec['file']}")
        if c.get("outcome"):
            star(tic)["revealed"] = True

    rows = []
    for tic in sorted(stars):
        s = stars[tic]
        reasons = []
        if s["controls"]:
            pool = None
            reasons.append("v0.4 control (a known planet or false positive)")
        elif tic in toi:
            pool = "DEV-T"
        elif tic in ctoi or tic in hosts:
            pool = None
            reasons.append("CTOI or known planet host, not a TOI")
        elif tic in accepted:
            pool = "DEV-H"
        else:
            pool = None
            reasons.append("no v0.4 selection record (AO3)")
        if d1 is None:
            reasons.append("route (d1) census not usable: fail closed")
        elif tic in d1:
            reasons.append("protected: in the route (d1) census (AO4)")
        revealed = s["revealed"] or ("revealed_drive" in s)
        if not revealed:
            reasons.append("protected: no recorded final verdict or outcome (AO4)")
        conflicts = sorted(f for f, v in s["files"].items() if len(v["sha256"]) > 1)
        if conflicts:
            reasons.append("the same file with two SHA-256 values")
        eligible_files = sorted(
            (v["sector"], f, next(iter(v["sha256"])), sorted(v["evidence"]))
            for f, v in s["files"].items()
            if v["sector"] <= s_max and len(v["sha256"]) == 1
        )
        if not eligible_files:
            reasons.append(f"protected: no SPOC 2-minute product at sector <= {s_max} (AO4)")
        mask, skip = None, ""
        if pool == "DEV-T":
            mask, skip = dev_t_mask(masks_toi.get(tic, []))
        elif pool == "DEV-H":
            mask, skip = dev_h_mask((s1.get(tic) or {}).get("candidate") or {})
        product = None
        if eligible_files:
            sector, file, sha, evidence = eligible_files[0]
            product = {"sector": sector, "file": file, "sha256": sha, "evidence": evidence}
        if pool is None or reasons:
            status = "excluded"
        elif mask is None:
            status = "skipped"
        else:
            status = "eligible"
        key, _ = order_key(tic)
        rows.append(
            {
                "tic": tic,
                "pool": pool,
                "status": status,
                "reasons": reasons + ([skip] if status == "skipped" else []),
                "in_kepler_census": None if kepler is None else tic in kepler,
                "order_sha256": key,
                "product": product,
                "mask": mask,
                "spoc_2min_files": len(s["files"]),
                "sources": sorted(s["sources"]),
            }
        )

    def ordered(pool):
        el = [r for r in rows if r["pool"] == pool and r["status"] == "eligible"]
        el.sort(key=lambda r: (r["order_sha256"], r["tic"]))
        return [r["tic"] for r in el]

    order_h, order_t = ordered("DEV-H"), ordered("DEV-T")
    dev_h = [r for r in rows if r["pool"] == "DEV-H"]
    s1_into_h = [r for r in dev_h if r["status"] == "eligible" and r["tic"] in s1]
    out = {
        "schema": "refute-v0513-s3-pools-1",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decisions": "AO1 to AO5 (#218)",
        "declared_limits": [
            "the stage-1 data manifests have no recorded hash of their own; they are anchored "
            "only through their folder's verdict.json",
        ],
        "s_max": s_max,
        "census": census_report,
        "stage1": {
            "folders": s1_counts["folders"],
            "anchored_by_verdict": s1_counts["anchored"],
            "not_anchored": s1_counts["not_anchored"],
            "no_data_manifest": s1_counts["no_manifest"],
        },
        "inputs_sha256": {
            r: rel_sha(r)
            for r in [
                CLEANUP,
                REPRO,
                SELECTION,
                EVIDENCE,
                INVENTORY,
                PART_B,
                INPUTS_V05,
                *TOI,
                *CTOI,
                *HOSTS,
            ]
        },
        "counts": {
            pool: {
                status: sum(1 for r in rows if r["pool"] == pool and r["status"] == status)
                for status in ("eligible", "skipped", "excluded")
            }
            for pool in ("DEV-H", "DEV-T")
        },
        "dev_h_from_stage1_eligible": len(s1_into_h),
        "dev_h_masked_ao5": sum(1 for r in dev_h if r["status"] == "eligible"),
        "dev_h_skipped_incomplete_ephemeris": sum(1 for r in dev_h if r["status"] == "skipped"),
        "order": {"DEV-H": order_h, "DEV-T": order_t},
        "screened": {"DEV-H": order_h[:CAP], "DEV-T": order_t[:CAP]},
        "stars": rows,
    }
    text = json.dumps(out, indent=1) + "\n"
    (Path(os.environ["REFUTE_RUN_OUT"]) / "pools.json").write_text(
        text, encoding="utf-8", newline="\n"
    )
    brief = {
        k: out[k]
        for k in (
            "census",
            "stage1",
            "counts",
            "dev_h_from_stage1_eligible",
            "dev_h_masked_ao5",
            "dev_h_skipped_incomplete_ephemeris",
        )
    }
    brief["stage1"] = {k: v if isinstance(v, int) else len(v) for k, v in brief["stage1"].items()}
    brief["screened_counts"] = {k: len(v) for k, v in out["screened"].items()}
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
