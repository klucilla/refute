"""Step 3 (#224), unit ``s3-pools``: the DEV-H and DEV-T pools and the screening order, under the
approved plan (sections 3 and 8, item 3) and the maintainer's decisions AO1 to AO5 (#218), revised
after Codex's round 1 on the screening manifest (``step3/codex/screening-r1-answer.md``). No light
curve is read; only committed files, the AO2 local stage-1 folders and the two AO1 census files.

The inputs, each hashed into the output:
- **AO1:** ``census-d1-targets.json`` and ``census-kepler-targets.json``, at the Drive path recorded
  in ``docs/validation/v0.5.10/cleanup/manifest.json``. **Both** must equal their recorded SHA-256,
  or every candidate fails closed. AO4 vetoes a TIC in any row of either file. Their rows without a
  TIC (counted from ``docs/validation/v0.5.10/census-d1.json`` and ``census-kepler.json``) are
  resolved by position only through the host snapshots below.
- **AO2:** ``.cache/v04/pilot/stage1/funnel-s1/TIC-<n>/``. A folder counts only if its
  ``verdict.json`` has the SHA-256 recorded for ``funnel-s1/TIC-<n>/verdict.json`` in
  ``stage1.members`` of ``calibration/v0.4/runs/reproduce_archives.json``; only then is its
  ``data/manifest.json`` product evidence, and that manifest's SHA-256 is recorded here. Declared
  limit: "the stage-1 data manifests have no recorded hash of their own; they are anchored only
  through their folder's verdict.json".
- **AN2:** ``step3/drive-evidence.json`` and ``step3/drive-inventory.json``. A Drive product counts
  only from a ``data/manifest.json`` member (source "data manifest") of an archive verified in both
  files, the member listed in the inventory.
- ``docs/validation/v0.5.6/part-b-records.json``.
- The committed TOI, CTOI and host snapshots; **AO3:** ``calibration/v0.4/selection/selection.json``
  (``funnel.accepted``: the v0.4 walk accepted only stars kept after the TOI, CTOI, PSCompPars,
  TESS-EB and Gaia DR3 EB exclusions). A DEV-H star without this record is out.

The rules:
- **TIC identity:** a catalogue's TIC field must read ``<digits>``, ``TIC <digits>`` or
  ``TIC-<digits>`` (optionally ``.0``); an empty or malformed field makes the row unresolved. An
  unresolved row with a position (degrees, or sexagesimal RA and Dec) excludes every candidate
  within 60 arcsec of it; an unresolved row with no position, or a candidate with no position
  while such rows exist, fails closed.
- **Pools:** a TIC in any TOI snapshot is DEV-T; a TIC in no TOI, CTOI or host snapshot and in
  ``funnel.accepted`` is DEV-H; the v0.4 controls are out by their record.
- **AO4, per (TIC, sector), fail closed** (revised after Codex's round 2): a product is eligible
  only with recorded evidence that it was read AND that it was released (or that no protection
  applied to it):
  - stage 1, read: ``n_cadences_used > 0`` in the anchored manifest, the anchored ``verdict.json``
    with ``status`` "OK", a final ``verdict`` and every ``holdout_rounds`` entry with a status;
    released: the file's recorded ``year`` was never a ``hidden_year`` of the run, or every round
    of that hidden year recorded an access (``access_log`` not empty);
  - v0.5.6 part B, read: the sector in ``light_curve_sectors``, ``status`` "OK", the ``outcome``
    recorded; no protection applied: the record enumerates its tests, none a holdout or
    hidden-window test, there is no hidden or holdout field, and
    ``src/refute/packs/tess/battery.py`` states that none of its functions is ever given to the
    blind holdout;
  - a Drive dossier: its ``verdict.json`` content is not in the evidence, so its products are
    unresolved and fail closed. A Drive product counts only from a canonical
    ``.../TIC-<n>/data/manifest.json`` member, listed in the inventory, whose archive SHA-256 is
    the same in the inventory and the evidence.
- **The census rows without a TIC** (``census_links``): the route (d1) ones are linked by count to
  the transiting, not TOI-named planets without a TIC in the 2026-11-04 PSCompPars snapshot (a
  mismatch fails every candidate closed) and vetoed by position; the Kepler ones exclude every
  candidate inside the Kepler-field region (the box of the snapshot's ``Kepler-<n>`` hosts,
  widened by 1 degree).
  Also excluded: the TIC in either census file (all rows); a sector above 107, the last sector
  recorded as available (``calibration/v0.5/inputs.json``, ``s_max``).
- **Masks:** DEV-T, every TOI row of the TIC in ``calibration/v0.5/inputs/toi.csv`` (ExoFOP; the
  URL, retrieval time and SHA-256 from ``calibration/v0.5/inputs.json``), epoch, period and
  duration; AO5, DEV-H, the ``candidate`` of the star's anchored stage-1 ``verdict.json``. Each
  predicted transit is masked within one recorded duration either side of its centre. A star with
  an incomplete ephemeris is skipped. A star with a mask whose full width (two durations) reaches
  its period has every phase masked; it is flagged ``mask_covers_every_phase``.
- **The product:** among the star's eligible products, the lowest sector; then the smallest file
  name; then the smallest SHA-256. Every eligible product is frozen with its provenance.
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
CENSUS_SUMMARY = {
    "d1": "docs/validation/v0.5.10/census-d1.json",
    "kepler": "docs/validation/v0.5.10/census-kepler.json",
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
RA_COLUMNS = ("RA", "ra")
DEC_COLUMNS = ("Dec", "dec", "DEC")
TIC_FIELD = re.compile(r"^\s*(?:TIC[\s-]?)?(\d{1,10})(?:\.0+)?\s*$")
LC = re.compile(r"^tess(\d{13})-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DIGITS = re.compile(r"(\d+)")
FOLDER = re.compile(r"^TIC-(\d{1,16})$")
ORDER_PREFIX = "v0513-f1-real-20261126/"
CAP = 40
BJD_OFFSET = 2457000.0
MATCH_ARCSEC = 60.0
HOLDOUT_KEYS = re.compile(r'"(hidden|holdout)[a-z_]*"\s*:')
HOLDOUT_NAME = re.compile(r"hidden|holdout|blind", re.IGNORECASE)
BATTERY = "src/refute/packs/tess/battery.py"
BATTERY_STATEMENT = "None of these functions is ever\ngiven to the blind holdout."
KEPLER_HOST = re.compile(r"^Kepler-\d+")
CANON_MEMBER = re.compile(r"^(?:[^/!]+/)*TIC-(\d+)/data/manifest\.json$")
KEPLER_MARGIN_DEG = 1.0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel_sha(rel: str) -> str:
    return sha256_bytes((ROOT / rel).read_bytes())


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


def angle(text, hours: bool) -> float | None:
    """Degrees from a decimal or a sexagesimal string; None if unreadable."""
    s = str(text or "").strip()
    if not s:
        return None
    if ":" in s:
        parts = s.split(":")
        try:
            vals = [abs(float(p)) for p in parts]
        except ValueError:
            return None
        sign = -1.0 if s.startswith("-") else 1.0
        deg = (
            vals[0]
            + (vals[1] if len(vals) > 1 else 0) / 60
            + (vals[2] if len(vals) > 2 else 0) / 3600
        )
        return sign * deg * (15.0 if hours else 1.0)
    return finite(s)


def separation_arcsec(ra1, dec1, ra2, dec2) -> float:
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    h = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(h)))) * 3600.0


def read_catalogue(rel: str) -> tuple[set[int], list[dict]]:
    """Strict TIC parsing: (resolved TICs, unresolved rows with their position or None)."""
    with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
        rows = csv.reader(line for line in fh if not line.startswith("#"))
        header = [h.strip() for h in next(rows)]
        cols = [i for i, h in enumerate(header) if h in TIC_COLUMNS]
        if len(cols) != 1:
            raise SystemExit(f"{rel}: no single TIC column")
        ra_c = [i for i, h in enumerate(header) if h in RA_COLUMNS]
        de_c = [i for i, h in enumerate(header) if h in DEC_COLUMNS]
        sexa = "TOI" in header or "CTOI" in header
        out, unresolved = set(), []
        for n, row in enumerate(rows, 2):
            field = row[cols[0]] if len(row) > cols[0] else ""
            m = TIC_FIELD.match(field)
            if m:
                out.add(int(m.group(1)))
                continue
            ra = angle(row[ra_c[0]], hours=sexa) if ra_c and len(row) > ra_c[0] else None
            dec = angle(row[de_c[0]], hours=False) if de_c and len(row) > de_c[0] else None
            pos = [ra, dec] if ra is not None and dec is not None else None
            unresolved.append({"catalogue": rel, "line": n, "field": field, "position": pos})
        return out, unresolved


def load_census() -> tuple[dict, set[int] | None]:
    doc = json.loads((ROOT / CLEANUP).read_text(encoding="utf-8"))
    lists = [
        v
        for v in doc.values()
        if isinstance(v, list) and v and all(isinstance(x, dict) and "source" in x for x in v)
    ]
    rows = lists[0] if len(lists) == 1 else []
    report, union, ok = {}, set(), True
    for key, source in CENSUS.items():
        hits = [r for r in rows if r.get("source") == source]
        row = hits[0] if len(hits) == 1 else None
        entry = {"source": source, "record": CLEANUP}
        summary = json.loads((ROOT / CENSUS_SUMMARY[key]).read_text(encoding="utf-8"))
        entry["rows_without_tic"] = {
            arm: int(v.get("rows", 0)) - int(v.get("with_tic", 0))
            for arm, v in summary.get("arms", {}).items()
        }
        report[key] = entry
        if row is None:
            entry.update(used=False, reason="no single row in the record")
            ok = False
            continue
        recorded = {row.get("source_sha256"), row.get("destination_sha256")}
        entry.update(path=row.get("destination"), recorded_sha256=sorted(recorded))
        try:
            data = Path(row["destination"]).read_bytes()
        except (OSError, KeyError) as exc:
            entry.update(used=False, reason=f"unreadable: {type(exc).__name__}")
            ok = False
            continue
        digest = sha256_bytes(data)
        entry.update(sha256=digest, bytes=len(data))
        if len(recorded) != 1 or digest not in recorded:
            entry.update(used=False, reason="SHA-256 differs from the record")
            ok = False
            continue
        rows_doc = json.loads(data.decode("utf-8"))
        if not isinstance(rows_doc, list) or not all(isinstance(r, dict) for r in rows_doc):
            entry.update(used=False, reason="not a list of rows")
            ok = False
            continue
        bad = [r for r in rows_doc if not isinstance(r.get("tic"), int) or r["tic"] <= 0]
        tics = {r["tic"] for r in rows_doc if isinstance(r.get("tic"), int) and r["tic"] > 0}
        entry.update(used=not bad, rows=len(rows_doc), distinct_tics=len(tics), bad_rows=len(bad))
        ok = ok and not bad
        union |= tics
    return report, (union if ok else None)


def stage1(members: dict) -> tuple[dict, dict]:
    base = ROOT / STAGE1
    out = {}
    counts = {"folders": 0, "anchored": 0, "not_anchored": [], "no_manifest": []}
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
        man_raw = manifest.read_bytes()
        man = json.loads(man_raw.decode("utf-8"))
        verdict = json.loads(raw.decode("utf-8"))
        rounds = verdict.get("holdout_rounds") or []
        complete = (
            verdict.get("status") == "OK"
            and verdict.get("verdict") is not None
            and all(r.get("status") for r in rounds)
        )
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
            n_used = f.get("n_cadences_used")
            read = bool(complete and isinstance(n_used, int) and n_used > 0)
            year = f.get("year")
            hidden = [r for r in rounds if r.get("hidden_year") == year]
            if not isinstance(year, int):
                released, why = False, "no recorded year: release unresolved"
            elif not hidden:
                released, why = True, f"year {year} was never a hidden year of this run"
            elif all(r.get("access_log") for r in hidden):
                released, why = True, f"hidden year {year} was accessed (access_log recorded)"
            else:
                released, why = False, f"hidden year {year} has no recorded access: not released"
            files.append(
                {
                    "file": name,
                    "sector": int(lm.group(2)),
                    "sha256": f["sha256"],
                    "source": f"{STAGE1}/{folder.name}/data/manifest.json",
                    "revealed": read and released,
                    "reveal_evidence": f"read: n_cadences_used={n_used}, verdict status "
                    f"{verdict.get('status')}, verdict {verdict.get('verdict')}, every holdout "
                    f"round with a status: {complete}; release: {why}",
                }
            )
        star = man.get("star") or {}
        out[tic] = {
            "files": files,
            "candidate": verdict.get("candidate") or {},
            "position": [finite(star.get("ra_deg")), finite(star.get("dec_deg"))],
            "manifest_sha256": sha256_bytes(man_raw),
            "verdict_sha256": members[key],
        }
    return out, counts


def toi_rows() -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {}
    with (ROOT / TOI_MASK).open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(line for line in fh if not line.startswith("#")):
            m = TIC_FIELD.match(row.get("TIC ID") or "")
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


def covers_every_phase(masks: list[dict] | None) -> bool:
    return bool(masks) and any(2.0 * m["half_width_days"] >= m["period_days"] for m in masks)


def census_links() -> tuple[dict, dict]:
    """The census rows without a TIC, resolved from the committed PSCompPars snapshot
    (``calibration/v0.5/inputs/pscomppars.csv``, retrieved 2026-11-04):
    - Kepler census (certified FPs and planets of the Kepler field): a region, the bounding box of
      the snapshot's ``Kepler-<n>`` hosts widened by 1 degree; a candidate inside is excluded;
    - route (d1) census (``pscomppars where tran_flag=1``, discoveries other than TESS): its rows
      without a TIC are linked by count to the snapshot's transiting planets without a TIC whose
      name is not a TOI designation; those are vetoed by position (60 arcsec). A count mismatch
      fails every candidate closed."""
    rel = "calibration/v0.5/inputs/pscomppars.csv"
    with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    kep = [
        (angle(r.get("ra"), hours=False), angle(r.get("dec"), hours=False))
        for r in rows
        if KEPLER_HOST.match(r.get("hostname") or "")
    ]
    kep = [(a, b) for a, b in kep if a is not None and b is not None]
    box = {
        "source": rel,
        "hosts": len(kep),
        "ra": [
            min(a for a, _ in kep) - KEPLER_MARGIN_DEG,
            max(a for a, _ in kep) + KEPLER_MARGIN_DEG,
        ],
        "dec": [
            min(b for _, b in kep) - KEPLER_MARGIN_DEG,
            max(b for _, b in kep) + KEPLER_MARGIN_DEG,
        ],
    }
    no_tic = [
        r
        for r in rows
        if not TIC_FIELD.match(r.get("tic_id") or "")
        and str(r.get("tran_flag")).strip() == "1"
        and not str(r.get("pl_name") or "").startswith("TOI-")
    ]
    link = {
        "source": rel,
        "snapshot_transiting_no_tic_not_toi": [
            {
                "pl_name": r.get("pl_name"),
                "ra": angle(r.get("ra"), False),
                "dec": angle(r.get("dec"), False),
            }
            for r in no_tic
        ],  # fmt: skip
    }
    return box, link


def in_box(pos, box) -> bool:
    return box["ra"][0] <= pos[0] <= box["ra"][1] and box["dec"][0] <= pos[1] <= box["dec"][1]


def order_key(tic: int) -> tuple[str, int]:
    return sha256_bytes(f"{ORDER_PREFIX}{tic}".encode("ascii")), tic


def main() -> int:
    inputs_v05 = json.loads((ROOT / INPUTS_V05).read_text(encoding="utf-8"))
    s_max = int(inputs_v05["s_max"])
    toi_source = next(f for f in inputs_v05["files"] if f["name"] == "toi.csv")
    toi, unresolved = set(), []
    for rel in TOI:
        got, bad = read_catalogue(rel)
        toi |= got
        unresolved += bad
    ctoi, hosts = set(), set()
    for rel in CTOI:
        got, bad = read_catalogue(rel)
        ctoi |= got
        unresolved += bad
    for rel in HOSTS:
        got, bad = read_catalogue(rel)
        hosts |= got
        unresolved += bad
    no_position = [u for u in unresolved if u["position"] is None]
    kepler_box, d1_link = census_links()
    accepted = set(json.loads((ROOT / SELECTION).read_text(encoding="utf-8"))["funnel"]["accepted"])
    members = json.loads((ROOT / REPRO).read_text(encoding="utf-8"))["stage1"]["members"]
    census_report, census = load_census()
    d1_missing = sum(census_report["d1"]["rows_without_tic"].values())
    kepler_missing = sum(census_report["kepler"]["rows_without_tic"].values())
    s1, s1_counts = stage1(members)
    masks_toi = toi_rows()

    stars: dict[int, dict] = {}

    def star(tic):
        return stars.setdefault(tic, {"files": {}, "controls": False, "position": None})

    def add(tic, f):
        s = star(tic)
        rec = s["files"].setdefault(
            f["file"], {"sector": f["sector"], "sha256": set(), "evidence": [], "revealed": False}
        )
        rec["sha256"].add(f["sha256"])
        rec["evidence"].append(
            {k: f[k] for k in ("source", "revealed", "reveal_evidence", "sha256") if k in f}
        )
        rec["revealed"] = rec["revealed"] or bool(f.get("revealed"))

    for tic, rec in s1.items():
        star(tic)["position"] = rec["position"]
        for f in rec["files"]:
            add(tic, f)

    inventory = json.loads((ROOT / INVENTORY).read_text(encoding="utf-8"))
    inv_members = {
        a["name"]: {m["member"] for m in a.get("members", [])}
        for a in inventory["archives"]
        if a.get("verified")
    }
    inv_sha = {a["name"]: a.get("sha256") for a in inventory["archives"] if a.get("verified")}
    ev = json.loads((ROOT / EVIDENCE).read_text(encoding="utf-8"))
    for a in ev["archives"]:
        if not a["verified"] or a["name"] not in inv_members:
            continue
        if inv_sha.get(a["name"]) != a.get("sha256"):
            continue
        for p in a.get("products", []):
            canon = CANON_MEMBER.match(p["member"])
            if (
                p.get("source") != "data manifest"
                or p["member"] not in inv_members[a["name"]]
                or not canon
                or int(canon.group(1)) != p["tic"]
            ):
                continue
            add(
                p["tic"],
                {
                    "file": p["file"],
                    "sector": p["sector"],
                    "sha256": p["sha256"],
                    "source": f"{a['name']}:{p['member']}",
                    "revealed": False,
                    "reveal_evidence": "Drive dossier: verdict.json content not in the evidence "
                    "(unresolved, fail closed)",
                },
            )
            if p["member"].startswith("controls-s2/"):
                stars[p["tic"]]["controls"] = True

    battery_text = (ROOT / BATTERY).read_text(encoding="utf-8")
    battery_no_holdout = BATTERY_STATEMENT in battery_text
    part_b = json.loads((ROOT / PART_B).read_text(encoding="utf-8"))
    for rec in part_b["records"]:
        c = rec["content"]
        tic = int(c["tic_id"])
        text = json.dumps(c)
        tests = sorted((c.get("tests") or {}).keys())
        no_protection = (
            battery_no_holdout
            and bool(tests)
            and not any(HOLDOUT_NAME.search(t) for t in tests)
            and not HOLDOUT_KEYS.search(text)
        )
        complete = c.get("status") == "OK" and bool(c.get("outcome")) and no_protection
        sectors = set(c.get("light_curve_sectors") or [])
        for f in c.get("light_curve_manifest") or []:
            base = str(f.get("name") or "").rsplit("/", 1)[-1]
            m = LC.match(base)
            if not m or int(m.group(3)) != tic or f.get("sector") != int(m.group(2)):
                continue
            if not HEX64.match(str(f.get("sha256") or "")):
                continue
            sector = int(m.group(2))
            add(
                tic,
                {
                    "file": base,
                    "sector": sector,
                    "sha256": f["sha256"],
                    "source": f"{PART_B}:{rec['file']}",
                    "revealed": complete and sector in sectors,
                    "reveal_evidence": f"read: part B status {c.get('status')}, outcome "
                    f"{c.get('outcome')}, sector in light_curve_sectors: {sector in sectors}; "
                    f"release (no protection applies): the record enumerates its tests {tests}, "
                    f"none a holdout or hidden-window test, and {BATTERY} states its functions "
                    f"are never given to the blind holdout: {no_protection}",
                },
            )
        if star(tic)["position"] is None:
            rows = masks_toi.get(tic) or []
            if rows:
                star(tic)["position"] = [
                    angle(rows[0].get("RA"), hours=True),
                    angle(rows[0].get("Dec"), hours=False),
                ]

    for tic, s in stars.items():
        if s["position"] is None and masks_toi.get(tic):
            r0 = masks_toi[tic][0]
            s["position"] = [angle(r0.get("RA"), hours=True), angle(r0.get("Dec"), hours=False)]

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
        if census is None:
            reasons.append("the AO1 census files are not both usable: fail closed")
        elif tic in census:
            reasons.append("protected: in an AO1 census file (AO4)")
        pos = s["position"]
        if d1_missing != len(d1_link["snapshot_transiting_no_tic_not_toi"]):
            reasons.append("the route (d1) rows without a TIC are not linked by count: fail closed")
        if kepler_missing:
            if not pos or None in pos:
                reasons.append("no position to test the Kepler-field region: fail closed")
            elif in_box(pos, kepler_box):
                reasons.append("inside the Kepler-field region (Kepler census rows without a TIC)")
        if unresolved:
            if no_position:
                reasons.append("unresolved catalogue rows without a position: fail closed")
            elif not pos or None in pos:
                reasons.append("no position to resolve unresolved catalogue rows: fail closed")
            else:
                near = [
                    u
                    for u in unresolved
                    if separation_arcsec(pos[0], pos[1], *u["position"]) <= MATCH_ARCSEC
                ]
                if near:
                    reasons.append("within 60 arcsec of an unresolved catalogue row")
        if any(len(v["sha256"]) > 1 for v in s["files"].values()):
            reasons.append("the same file with two SHA-256 values")
        eligible = sorted(
            (v["sector"], f, next(iter(v["sha256"])), v["evidence"])
            for f, v in s["files"].items()
            if v["sector"] <= s_max and len(v["sha256"]) == 1 and v["revealed"]
        )
        if not eligible:
            reasons.append(
                f"protected: no product read by a completed run at sector <= {s_max} (AO4)"
            )
        mask, skip = None, ""
        if pool == "DEV-T":
            mask, skip = dev_t_mask(masks_toi.get(tic, []))
        elif pool == "DEV-H":
            mask, skip = dev_h_mask((s1.get(tic) or {}).get("candidate") or {})
        products = [
            {"sector": sec, "file": f, "sha256": sha, "evidence": evd}
            for sec, f, sha, evd in eligible
        ]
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
                "order_sha256": key,
                "product": products[0] if products else None,
                "eligible_products": products,
                "mask": mask,
                "mask_covers_every_phase": covers_every_phase(mask),
                "position_deg": pos,
                "stage1": (
                    {k: s1[tic][k] for k in ("manifest_sha256", "verdict_sha256")}
                    if tic in s1
                    else None
                ),
            }
        )

    def ordered(pool):
        el = [r for r in rows if r["pool"] == pool and r["status"] == "eligible"]
        el.sort(key=lambda r: (r["order_sha256"], r["tic"]))
        return [r["tic"] for r in el]

    order_h, order_t = ordered("DEV-H"), ordered("DEV-T")
    by_tic = {r["tic"]: r for r in rows}
    dev_h = [r for r in rows if r["pool"] == "DEV-H"]
    out = {
        "schema": "refute-v0513-s3-pools-2",
        "mode": "exploratory",
        "method_status": "not_validated",
        "decisions": "AO1 to AO5 (#218); Codex's screening round 1 applied",
        "declared_limits": [
            "the stage-1 data manifests have no recorded hash of their own; they are anchored "
            "only through their folder's verdict.json",
            "the census rows without a TIC are not in the census files: the route (d1) ones are "
            "linked by count to the transiting planets without a TIC (not TOI-named) of the "
            "2026-11-04 PSCompPars snapshot and vetoed by position; the Kepler ones by the "
            "Kepler-field region; planets added to the archive between 2026-11-04 and the "
            "census (2026-11-24) are covered only by that count check",
            "a stage-1 product in a hidden year counts as released only if that year's holdout "
            "round recorded an access",
        ],
        "s_max": s_max,
        "census": census_report,
        "census_links": {
            "d1_rows_without_tic": d1_missing,
            "d1_link": d1_link,
            "kepler_rows_without_tic": kepler_missing,
            "kepler_region": kepler_box,
        },
        "unresolved_catalogue_rows": {
            "count": len(unresolved),
            "without_position": len(no_position),
            "rows": unresolved,
            "match_arcsec": MATCH_ARCSEC,
        },
        "dev_t_mask_source": {"path": TOI_MASK, **toi_source},
        "tie_breaker": "lowest sector, then smallest file name, then smallest SHA-256",
        "stage1": {
            "folders": s1_counts["folders"],
            "anchored_by_verdict": s1_counts["anchored"],
            "not_anchored": s1_counts["not_anchored"],
            "no_data_manifest": s1_counts["no_manifest"],
        },
        "inputs_sha256": {
            r: rel_sha(r)
            for r in [
                BATTERY,
                CLEANUP,
                *CENSUS_SUMMARY.values(),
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
        "dev_h_from_stage1_eligible": sum(
            1 for r in dev_h if r["status"] == "eligible" and r["tic"] in s1
        ),
        "dev_h_masked_ao5": sum(1 for r in dev_h if r["status"] == "eligible"),
        "dev_h_skipped_incomplete_ephemeris": sum(1 for r in dev_h if r["status"] == "skipped"),
        "screened_mask_covers_every_phase": {
            "DEV-H": sum(by_tic[t]["mask_covers_every_phase"] for t in order_h[:CAP]),
            "DEV-T": sum(by_tic[t]["mask_covers_every_phase"] for t in order_t[:CAP]),
        },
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
            "counts",
            "dev_h_from_stage1_eligible",
            "dev_h_masked_ao5",
            "dev_h_skipped_incomplete_ephemeris",
            "screened_mask_covers_every_phase",
        )
    }
    brief["census_used"] = {k: v.get("used") for k, v in census_report.items()}
    brief["census_links"] = [
        d1_missing,
        [x["pl_name"] for x in d1_link["snapshot_transiting_no_tic_not_toi"]],
        kepler_missing,
        kepler_box,
    ]
    brief["unresolved_rows"] = [len(unresolved), len(no_position)]
    brief["stage1"] = [s1_counts["folders"], s1_counts["anchored"]]
    brief["screened_counts"] = {k: len(v) for k, v in out["screened"].items()}
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
