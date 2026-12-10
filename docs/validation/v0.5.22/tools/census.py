"""v0.5.22 exploratory census (charter, section 3; lock-spec, section 11): metadata only.

Question: how many Gaia DR4 ``vari_planetary_transit`` sources have SPOC 2-minute TESS light-curve
products at MAST?

Steps, one request at a time, every answer cached under ``<work>/raw/`` by the SHA-256 of its
request (a second run resumes from the cache and sends nothing already answered):

1. ``count``: the rows and distinct sources of ``gaiadr4.vari_planetary_transit`` (Gaia TAP, sync).
2. ``pool``: the table's ``source_id`` values, in pages of ``PAGE`` ordered by ``source_id``.
3. ``pos``: ``ra``, ``dec`` from ``gaiadr4.gaia_source``, ``IN`` batches of ``IN_BATCH``.
4. ``tic``: ``Mast.Tic.Crossmatch``, radius 5 arcsec, batches of ``XM_BATCH`` positions. A source
   with exactly one TIC entry is matched; more than one is ambiguous (counted apart); none is
   unmatched.
5. ``obs``: ``Mast.Caom.Filtered``, ``obs_collection`` TESS, ``dataproduct_type`` timeseries,
   ``provenance_name`` SPOC, ``target_name`` in the TIC ids, batches of ``OBS_BATCH``.
6. ``prod``: ``Mast.Caom.Products`` for those observations, batches of ``PROD_BATCH``; a product
   counts when its file name ends in ``_lc.fits`` and not in ``_fast-lc.fits``.

It reads no light curve, flux, TOI or DV report, and downloads no product file. It stops before a
request when the bytes received reach ``BUDGET``. Output: ``<work>/summary.json`` (counts only,
labelled exploratory) and the per-source detail in ``<work>/detail.json`` (stays in ``.cache``).

Usage: python census.py <work dir>
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
MAST = "https://mast.stsci.edu/api/v0/invoke"
UA = {"User-Agent": "refute-census/0.5.22"}
PAGE = 20000
IN_BATCH = 500
XM_BATCH = 1000
OBS_BATCH = 500
PROD_BATCH = 200
RADIUS_DEG = 5.0 / 3600.0
BUDGET = 400_000_000  # bytes received; the phase's local download cap leaves about 428 MB
TRIES = 4

Q_COUNT = (
    "SELECT COUNT(*) AS n_rows, COUNT(DISTINCT source_id) AS n_sources "
    "FROM gaiadr4.vari_planetary_transit"
)
Q_POOL = (
    "SELECT TOP {page} source_id FROM gaiadr4.vari_planetary_transit "
    "WHERE source_id > {last} ORDER BY source_id"
)
Q_POS = "SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"


class BudgetError(RuntimeError):
    pass


class State:
    def __init__(self, work: Path) -> None:
        self.work = work
        self.raw = work / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.bytes = 0
        self.requests = 0
        self.cached = 0
        self.failures: list[dict] = []

    def cached_call(self, tag: str, key: str, fetch) -> bytes:
        h = hashlib.sha256(key.encode("utf-8")).hexdigest()
        path = self.raw / f"{tag}_{h[:20]}.bin"
        if path.is_file():
            self.cached += 1
            return path.read_bytes()
        if self.bytes >= BUDGET:
            raise BudgetError(f"download budget of {BUDGET} bytes reached")
        err = None
        for i in range(TRIES):
            try:
                body = fetch()
                break
            except Exception as exc:  # noqa: BLE001 - network or server error, retried then recorded
                err = exc
                time.sleep(5 * (i + 1))
        else:
            self.failures.append({"tag": tag, "key_sha256": h, "error": type(err).__name__})
            raise RuntimeError(f"{tag}: {type(err).__name__}: {err}")
        self.requests += 1
        self.bytes += len(body)
        tmp = path.with_suffix(".part")
        tmp.write_bytes(body)
        tmp.replace(path)
        return body


def tap(st: State, tag: str, query: str) -> list[dict]:
    def fetch() -> bytes:
        r = requests.post(
            TAP,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query},
            headers=UA,
            timeout=300,
        )
        r.raise_for_status()
        if r.content.lstrip().startswith(b"<"):
            raise ValueError("answer is not CSV")
        return r.content

    body = st.cached_call(tag, query, fetch)
    return list(csv.DictReader(io.StringIO(body.decode("utf-8"))))


def mast(st: State, tag: str, req: dict) -> dict:
    key = json.dumps(req, sort_keys=True)

    def fetch() -> bytes:
        for _ in range(30):
            r = requests.post(MAST, data={"request": key}, headers=UA, timeout=300)
            r.raise_for_status()
            doc = r.json()
            if doc.get("status") == "EXECUTING":
                time.sleep(5)
                continue
            if doc.get("status") not in ("COMPLETE", None):
                raise ValueError(f"MAST status {doc.get('status')}: {doc.get('msg')}")
            return r.content
        raise TimeoutError("MAST kept EXECUTING")

    return json.loads(st.cached_call(tag, key, fetch).decode("utf-8"))


def mast_paged(st: State, tag: str, req: dict) -> list[dict]:
    rows, page = [], 1
    while True:
        doc = mast(st, tag, {**req, "pagesize": 50000, "page": page})
        rows += doc.get("data", [])
        pages = (doc.get("paging") or {}).get("pagesFiltered", 1) or 1
        if page >= pages:
            return rows
        page += 1


def run(work: Path) -> dict:
    st = State(work)
    out: dict = {
        "label": "exploratory",
        "question": "Gaia DR4 vari_planetary_transit sources with SPOC 2-minute TESS light curves",
        "radius_arcsec": 5.0,
        "stop": "complete",
    }
    det: dict = {}
    try:
        c = tap(st, "count", Q_COUNT)[0]
        out["table_rows"], out["table_sources"] = int(c["n_rows"]), int(c["n_sources"])
        ids: list[int] = []
        last = -1
        while True:
            page = tap(st, "pool", Q_POOL.format(page=PAGE, last=last))
            ids += [int(r["source_id"]) for r in page]
            if len(page) < PAGE:
                break
            last = ids[-1]
        ids = sorted(set(ids))
        out["pool"] = len(ids)
        pos: dict[int, tuple[float, float]] = {}
        for k in range(0, len(ids), IN_BATCH):
            q = Q_POS.format(ids=",".join(str(i) for i in ids[k : k + IN_BATCH]))
            for r in tap(st, "pos", q):
                if r["ra"] and r["dec"]:
                    pos[int(r["source_id"])] = (float(r["ra"]), float(r["dec"]))
        out["with_position"] = len(pos)
        tics: dict[int, set[str]] = {s: set() for s in pos}
        srcs = sorted(pos)
        for k in range(0, len(srcs), XM_BATCH):
            data = {
                "fields": [
                    {"name": "source_id", "type": "string"},
                    {"name": "ra", "type": "float"},
                    {"name": "dec", "type": "float"},
                ],
                "data": [
                    {"source_id": str(s), "ra": pos[s][0], "dec": pos[s][1]}
                    for s in srcs[k : k + XM_BATCH]
                ],
            }
            req = {
                "service": "Mast.Tic.Crossmatch",
                "data": data,
                "params": {"raColumn": "ra", "decColumn": "dec", "radius": RADIUS_DEG},
                "format": "json",
                "removecache": False,
            }
            rows = mast_paged(st, "tic", req)
            if rows and "MatchID" not in rows[0]:
                raise KeyError("the crossmatch answer has no MatchID column")
            for r in rows:
                sid = int(r["source_id"])
                if sid in tics and r.get("MatchID") not in (None, ""):
                    tics[sid].add(str(int(r["MatchID"])))
            out["crossmatch_processed"] = min(k + XM_BATCH, len(srcs))
        matched = {s: next(iter(t)) for s, t in tics.items() if len(t) == 1}
        ambiguous = {s: t for s, t in tics.items() if len(t) > 1}
        out["matched"] = len(matched)
        out["ambiguous"] = len(ambiguous)
        out["unmatched"] = sum(1 for t in tics.values() if not t)
        all_tic = sorted(set(matched.values()) | {x for t in ambiguous.values() for x in t})
        obs: dict[str, list[str]] = {}
        for k in range(0, len(all_tic), OBS_BATCH):
            req = {
                "service": "Mast.Caom.Filtered",
                "format": "json",
                "params": {
                    "columns": "obsid,obs_id,target_name",
                    "filters": [
                        {"paramName": "obs_collection", "values": ["TESS"]},
                        {"paramName": "dataproduct_type", "values": ["timeseries"]},
                        {"paramName": "provenance_name", "values": ["SPOC"]},
                        {"paramName": "target_name", "values": all_tic[k : k + OBS_BATCH]},
                    ],
                },
            }
            for r in mast_paged(st, "obs", req):
                obs.setdefault(str(r["target_name"]), []).append(str(r["obsid"]))
        out["tic_with_spoc_observation"] = len(obs)
        obsids = sorted({o for v in obs.values() for o in v})
        lc: set[str] = set()
        for k in range(0, len(obsids), PROD_BATCH):
            req = {
                "service": "Mast.Caom.Products",
                "format": "json",
                "params": {"obsid": ",".join(obsids[k : k + PROD_BATCH])},
            }
            for r in mast_paged(st, "prod", req):
                name = str(r.get("productFilename", ""))
                if name.endswith("_lc.fits") and not name.endswith("_fast-lc.fits"):
                    lc.update(str(r[k2]) for k2 in ("obsID", "parent_obsid") if r.get(k2))
        tic_lc = {t for t, v in obs.items() if any(o in lc for o in v)}
        out["tic_with_2min_lc"] = len(tic_lc)
        out["matched_with_2min_lc"] = sum(1 for t in matched.values() if t in tic_lc)
        out["ambiguous_with_any_2min_lc"] = sum(1 for t in ambiguous.values() if t & tic_lc)
        det = {
            "matched": {str(s): t for s, t in matched.items()},
            "ambiguous": {str(s): sorted(t) for s, t in ambiguous.items()},
            "tic_with_2min_lc": sorted(tic_lc),
        }
    except BudgetError as exc:
        out["stop"] = f"budget: {exc}"
    except Exception as exc:  # noqa: BLE001 - every failure is recorded as the stop reason
        out["stop"] = f"failed: {type(exc).__name__}: {exc}"[:300]
    out["requests_sent"] = st.requests
    out["answers_from_cache"] = st.cached
    out["bytes_received"] = st.bytes
    out["failures"] = st.failures
    out["finished_utc"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    (work / "summary.json").write_text(json.dumps(out, indent=1, sort_keys=True), "utf-8")
    (work / "detail.json").write_text(json.dumps(det, sort_keys=True), "utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=1, sort_keys=True))
