"""v0.5.19 (#218, #224, block DF): the runner of the lock's items L3 and L4, around the frozen
``harness19.py`` (which it imports and never changes).

Labels: ``exploratory``, ``method_status: not_validated`` until the lock. Written and tested on
synthetic data only; nothing here has read a light curve, a target list or a product index. The
lock pins this file by its SHA-256 (it is outside the ``src/`` code hash).

What it fixes (the pool rule revision 3, sections 2 to 5; the freeze review's L3 and L4):

- **L3, the read.** The locked parameters below (sector priority, both cutoffs, the quality
  bitmask read from Manifest R, captures with their acquisition window and retries, product lookup
  and version priority, fetch retries), the sector eligibility rule (``sector_eligibility``), the
  frame's inputs (``list_versions``, ``list_tics``) and the product lookup (``lc_lookup``).
- **L4, the runner.** ``WalkReader`` gives the harness's ``walk`` a ``read_class`` that returns a
  class of ``None`` only for the failures the pool rule names (no product in the frozen lookup; a
  product that stays unobtainable after the locked retries while the control product is
  obtainable; bytes the reader cannot parse; an unusable curve; an undefined or nonfinite A) and
  raises ``WalkStop`` for everything else; every new position is journaled durably before it is
  returned, and a resumed walk replays the journal without reading again. ``run_measurement``
  scores each admitted star at most once (a durable start marker before every scorer call; a star
  with a start and no rows is never scored again). ``measurement_state`` is the deterministic
  definition of "interrupted"; ``results_for_decide`` passes every admitted TIC to ``decide``,
  with empty rows where it has none.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness19 as h  # noqa: E402  (refuses at import unless its pinned files match)

sc, sp = h.sc, h.sp
ROOT = h.ROOT
LABELS = ["exploratory", "method_status: not_validated"]
SCHEMA = "refute-v0519-runner-1"

# --- L3: the locked parameters ------------------------------------------------------------------
PATH = 2  # ADOPT-V0519: Path 2 (L2)
SECTOR_PRIORITY = (109, 110, 111)  # ascending numeric; sector priority sets the product only
RELEASE_CUTOFF_UTC = "2027-01-12T00:00:00Z"
WALK_CUTOFF_UTC = "2027-01-19T00:00:00Z"
EXTENSION_PROPOSED_UTC = "2027-01-26T00:00:00Z"  # the charter's section 9: walk cutoff + 7 days
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
DRN_INDEX_URL = "https://archive.stsci.edu/tess/tess_drn.html"
TARGET_LISTS_INDEX_URL = "https://tess.mit.edu/observations/target-lists"
LC_SCRIPT_URL = (
    "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
)
CAOM_URL = "https://mast.stsci.edu/api/v0/invoke"
UA = {"User-Agent": "refute-capture"}
CAPTURE_WINDOW_S = 24 * 3600  # a capture is valid only if retrieved within 24 h of its moment
CAPTURE_ATTEMPTS = 6
CAPTURE_WAIT_S = 3600
FETCH_ATTEMPTS = 3  # per product, then the control product decides outage or unreadable
FETCH_WAITS_S = (60, 300)
UNREADABLE_STREAK_STOP = 5  # the 5th consecutive unreadable product stops the walk unjournaled
CAPS = {"cpu_s": 36000.0, "download_bytes": 6_000_000_000, "disk_bytes": 8_000_000_000}
CAP_STOP_FRACTION = 0.8  # the charter's section 7: stop above 80 % for a one-line raise
BATCH_SECONDS = 1800  # a batch pauses (never consumes) after 30 minutes
LC_DIR_REL = ".cache/v0519/lc"
PRODUCT_NAME = re.compile(r"tess\d{13}-s\d{4}-\d{16}-\d{4}-s_lc\.fits")
LIST_LINK = re.compile(r"""href=["']([^"']*all_targets_S0*(\d+)_v(\d+)\.csv)["']""", re.I)
DRN_ROW = re.compile(r"DRN (\d+) Sector (\d+)\b")
# bytes the reader cannot parse (the pool rule's "unreadable product"); any other exception of the
# read is a runner defect and stops the walk
DATA_ERRORS = (OSError, ValueError, KeyError, IndexError, TypeError, EOFError)


def quality_bitmask(root: Path = ROOT) -> int:
    """Manifest R's quality bitmask (``read.quality_bitmask_value``), read from the file."""
    man = json.loads((root / MANIFEST_R).read_text(encoding="utf-8"))
    return int(man["read"]["quality_bitmask_value"])


def control_product(root: Path = ROOT) -> dict:
    """The network control: Manifest R's first star's product (exposed in v0.5.13; read only to
    tell an outage from an unreadable product, never scored)."""
    man = json.loads((root / MANIFEST_R).read_text(encoding="utf-8"))
    p = man["stars"][0]["product"]
    return {"file": p["file"], "sha256": p["sha256"]}


def parse_utc(text: str) -> dt.datetime:
    if not isinstance(text, str) or not text.endswith("Z"):
        raise ValueError(f"not a UTC timestamp: {text!r}")
    return dt.datetime.fromisoformat(text[:-1] + "+00:00").astimezone(dt.UTC)


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def utc_text(t: dt.datetime) -> str:
    return t.astimezone(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def mjd(t: dt.datetime) -> float:
    return (t - dt.datetime(1858, 11, 17, tzinfo=dt.UTC)).total_seconds() / 86400.0


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_json(obj) -> str:
    return sha_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8"))


# --- captures and sector eligibility (the pool rule, sections 2 and 3) --------------------------


def capture(url: str, moment: dt.datetime, now: Callable[[], dt.datetime], opener=None,
            sleep: Callable[[float], None] = time.sleep) -> tuple[bytes | None, dict]:  # fmt: skip
    """One capture inside its acquisition window: up to CAPTURE_ATTEMPTS GETs, CAPTURE_WAIT_S
    apart, none before ``moment`` nor after ``moment`` + CAPTURE_WINDOW_S. Returns the bytes (or
    None) and the record of every attempt (URL, UTC time, status, SHA-256)."""
    opener = opener or (lambda u: urllib.request.urlopen(  # noqa: S310
        urllib.request.Request(u, headers=UA), timeout=120))  # fmt: skip
    end = moment + dt.timedelta(seconds=CAPTURE_WINDOW_S)
    rec = {"url": url, "attempts": []}
    for i in range(CAPTURE_ATTEMPTS):
        t = now()
        if t < moment or t > end:
            rec["attempts"].append({"utc": utc_text(t), "outcome": "outside the window"})
            break
        try:
            with opener(url) as r:
                data, status = r.read(), int(getattr(r, "status", 200))
        except Exception as exc:  # noqa: BLE001 (any failure is a recorded attempt)
            rec["attempts"].append({"utc": utc_text(t), "outcome": f"failed: {type(exc).__name__}"})
        else:
            if status == 200:
                rec["attempts"].append({"utc": utc_text(t), "outcome": "ok", "status": status,
                                        "bytes": len(data), "sha256": sha_bytes(data)})  # fmt: skip
                return data, rec | {"retrieved_utc": utc_text(t), "sha256": sha_bytes(data)}
            rec["attempts"].append({"utc": utc_text(t), "outcome": f"status {status}"})
        if i + 1 < CAPTURE_ATTEMPTS:
            sleep(CAPTURE_WAIT_S)
    return None, rec


def drn_sectors(drn_html: bytes) -> set[int]:
    """The sectors listed in a captured release-note index."""
    text = re.sub(r"<[^>]+>", " ", drn_html.decode("utf-8", "replace"))
    return {int(s) for _drn, s in DRN_ROW.findall(re.sub(r"\s+", " ", html.unescape(text)))}


def caom_request(sector: int, lo_mjd: float, hi_mjd: float) -> dict:
    """The CAOM count of public SPOC 2-minute timeseries of a sector whose ``t_obs_release`` (MJD)
    is in [lo, hi]: one integer, no identifier."""
    return {"service": "Mast.Caom.Filtered", "format": "json", "params": {
        "columns": "COUNT_BIG(*)", "filters": [
            {"paramName": "obs_collection", "values": ["TESS"]},
            {"paramName": "dataproduct_type", "values": ["timeseries"]},
            {"paramName": "provenance_name", "values": ["SPOC"]},
            {"paramName": "sequence_number", "values": [int(sector)]},
            {"paramName": "t_exptime", "values": [{"min": 119, "max": 121}]},
            {"paramName": "t_obs_release", "values": [{"min": lo_mjd, "max": hi_mjd}]},
        ]}}  # fmt: skip


def caom_count(sector: int, lo_mjd: float, hi_mjd: float, post=None) -> tuple[int | None, dict]:
    req = caom_request(sector, lo_mjd, hi_mjd)
    body = urllib.parse.urlencode({"request": json.dumps(req, sort_keys=True)}).encode()
    if post is None:

        def post(b: bytes) -> bytes:
            form = {"Content-Type": "application/x-www-form-urlencoded"}
            r = urllib.request.Request(CAOM_URL, data=b, headers=UA | form)
            with urllib.request.urlopen(r, timeout=120) as resp:  # noqa: S310
                return resp.read()

    raw = post(body)
    d = json.loads(raw.decode("utf-8"))
    rows = d.get("data") or []
    n = next(iter(rows[0].values())) if d.get("status") == "COMPLETE" and rows else None
    ok = isinstance(n, int) and not isinstance(n, bool) and n >= 0
    return (n if ok else None), {
        "request": req,
        "sha256": sha_bytes(raw),
        "count": n if ok else None,
    }


def sector_eligibility(sector: int, lock_utc: str, cutoff_utc: str, locked_drn: set[int],
                       ev: dict) -> dict:  # fmt: skip
    """The pool rule, section 2, at the release cutoff. ``ev``: ``caom_through_lock`` (count with
    t_obs_release in [0, lock]), ``caom_in_window`` (count in [lock, cutoff]), ``lc_script``
    ({"status", "last_modified"} of the sector's bulk script, by HEAD at the cutoff). Eligible only
    if the sector is absent from the locked index, no product was public at or before the lock, at
    least one was released by the cutoff, and the script's Last-Modified is after the lock;
    missing or conflicting evidence leaves it unresolved (not eligible)."""
    lock, cut = parse_utc(lock_utc), parse_utc(cutoff_utc)
    out = {"sector": int(sector), "eligible": False}
    if sector in locked_drn:
        return out | {"state": "not eligible", "why": "listed in the locked release-note index"}
    a, b = ev.get("caom_through_lock"), ev.get("caom_in_window")
    if not all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in (a, b)):
        return out | {"state": "unresolved", "why": "a CAOM count is missing"}
    if a > 0:
        return out | {"state": "not eligible", "why": "products public at or before the lock"}
    if b == 0:
        return out | {"state": "not eligible", "why": "no product released by the cutoff"}
    lc = ev.get("lc_script") or {}
    try:
        lm = dt.datetime.strptime(lc.get("last_modified") or "", "%a, %d %b %Y %H:%M:%S GMT")
    except ValueError:
        return out | {"state": "unresolved", "why": "the bulk script has no Last-Modified"}
    lm = lm.replace(tzinfo=dt.UTC)
    if lc.get("status") != 200 or not lock < lm:
        return out | {"state": "unresolved", "why": "the bulk script's date conflicts with CAOM"}
    del cut  # the cutoff side is dated by the CAOM window count
    return out | {
        "eligible": True,
        "state": "eligible",
        "why": "released after the lock, by the cutoff",
    }


def list_versions(index_html: bytes, base_url: str = TARGET_LISTS_INDEX_URL) -> dict[int, dict]:
    """For each sector, the highest ``v<n>`` of ``all_targets_S<sector>_v<n>.csv`` linked."""
    best: dict[int, dict] = {}
    for href, s, v in LIST_LINK.findall(index_html.decode("utf-8", "replace")):
        s, v = int(s), int(v)
        if s not in best or v > best[s]["version"]:
            best[s] = {"url": urllib.parse.urljoin(base_url, html.unescape(href)), "version": v}
    return best


def list_tics(csv_bytes: bytes) -> list[int]:
    """The TIC column of a target list (comment lines start with ``#``); only that column is
    read. Refuses (``ValueError``) without a TIC header or with an unparseable TIC."""
    col = None
    out = []
    for line in csv_bytes.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cells = [c.strip() for c in line.split(",")]
        if col is None:
            names = [c.lower().replace(" ", "") for c in cells]
            if "ticid" not in names:
                raise ValueError("no TICID column before the first data row")
            col = names.index("ticid")
            continue
        out.append(h.canonical_tic(cells[col]))
    if col is None:
        raise ValueError("no TICID column")
    return out


def lc_lookup(script: bytes, sector: int) -> dict[int, str]:
    """Product lookup and version priority: among the 2-minute SPOC light-curve files the captured
    bulk script names for the sector, each TIC's greatest file name in ASCII order (the latest
    processing timestamp, then the greatest pipeline field)."""
    out: dict[int, str] = {}
    for name in PRODUCT_NAME.findall(script.decode("utf-8", "replace")):
        ts = sc.product_tic_sector(name)
        if ts is None or ts[1] != int(sector):
            continue
        tic = ts[0]
        if tic not in out or name > out[tic]:
            out[tic] = name
    return out


# --- durable journals ---------------------------------------------------------------------------


class JournalError(Exception):
    pass


def append_jsonl(path: Path, rec: dict) -> None:
    line = (json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o644)
    try:
        os.write(fd, line)
        os.fsync(fd)
    finally:
        os.close(fd)


def read_jsonl(path: Path) -> list[dict]:
    """Every record; a torn or malformed line refuses (``JournalError``)."""
    if not path.is_file():
        return []
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise JournalError(f"{path.name}: the last line is torn")
    out = []
    for i, line in enumerate(raw.splitlines(), 1):
        try:
            out.append(json.loads(line))
        except ValueError as exc:
            raise JournalError(f"{path.name}: line {i} is not JSON") from exc
    return out


def check_caps(used: dict, next_cost: dict, caps: dict = CAPS) -> str | None:
    """A cap stop (a pause, never a consumed position) when the next step could take any resource
    above CAP_STOP_FRACTION of its cap."""
    for k, cap in caps.items():
        if used.get(k, 0) + next_cost.get(k, 0) > CAP_STOP_FRACTION * cap:
            return f"cap stop: {k} would pass {CAP_STOP_FRACTION:.0%} of {cap:g}"
    return None


# --- L4: the walk's reader ----------------------------------------------------------------------


class WalkReader:
    """``read_class`` and ``cutoff_reached`` for ``harness19.walk``, with a durable journal."""

    def __init__(self, *, order: list[int], assigned: dict[int, int], lookup: dict[int, dict],
                 seed: str, journal: Path, lc_dir: Path, bitmask: int, walk_cutoff_utc: str,
                 now: Callable[[], dt.datetime], fetcher=None, sleep=time.sleep,
                 control: dict | None = None, used_before: dict | None = None,
                 batch_seconds: float = BATCH_SECONDS, clock=time.monotonic,
                 cpu=time.process_time) -> None:  # fmt: skip
        self.order, self.assigned, self.lookup = list(order), dict(assigned), lookup
        self.journal, self.lc_dir, self.bitmask = journal, lc_dir, int(bitmask)
        self.cutoff = parse_utc(walk_cutoff_utc)
        self.now, self.fetcher, self.sleep = now, fetcher or sc.fetch, sleep
        self.control = control or control_product()
        self.clock, self.cpu = clock, cpu
        self.deadline = clock() + batch_seconds
        header = {"kind": "header", "schema": SCHEMA, "measurement": h.MEASUREMENT_ID,
                  "path": PATH, "seed": seed, "order_sha256": sha_json(self.order),
                  "assigned_sha256": sha_json(sorted(self.assigned.items())),
                  "lookup_sha256": sha_json({str(k): sorted(v.items()) for k, v in
                                             sorted(lookup.items())}),
                  "bitmask": self.bitmask, "walk_cutoff_utc": walk_cutoff_utc}  # fmt: skip
        recs = read_jsonl(journal)
        if not recs:
            append_jsonl(journal, header)
            recs = [header]
        if recs[0] != header:
            raise JournalError("the walk journal's header is not this walk's")
        self.positions = [r for r in recs if r.get("kind") == "position"]
        for i, r in enumerate(self.positions, 1):
            if r.get("position") != i or i > len(self.order) or r.get("tic") != self.order[i - 1]:
                raise JournalError(f"journal position {i} disagrees with the order")
        self.used = dict(used_before or {})
        for r in recs:
            self.used["download_bytes"] = self.used.get("download_bytes", 0) + int(
                r.get("inbound", 0)
            )
            self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + float(r.get("cpu_s", 0.0))
        on_disk = sum(p.stat().st_size for p in lc_dir.glob("*.fits")) if lc_dir.is_dir() else 0
        self.used["disk_bytes"] = self.used.get("disk_bytes", 0) + on_disk
        self.calls = 0  # read_class calls so far in this run (replayed ones included)

    # the walk asks cutoff_reached() before each read_class(tic)
    def cutoff_reached(self) -> bool:
        if self.calls < len(self.positions):
            return False  # a journaled position is replayed, whatever the time
        return self.now() >= self.cutoff

    def read_class(self, tic: int) -> dict:
        pos = self.calls + 1
        if pos <= len(self.positions):
            r = self.positions[pos - 1]
            if r["tic"] != tic:
                raise h.WalkStop(f"journal position {pos} is TIC {r['tic']}, the walk asks {tic}")
            self.calls += 1
            return {"class": r["class"], "A": r["A"], "reason": r["reason"]}
        if self.clock() >= self.deadline:
            raise h.WalkStop("batch time reached (a pause; nothing consumed)")
        why = check_caps(self.used, {"download_bytes": 2 * sc.PRODUCT_BYTES_BOUND,
                                     "disk_bytes": sc.PRODUCT_BYTES_BOUND})  # fmt: skip
        if why:
            raise h.WalkStop(why)
        c0 = self.cpu()
        try:
            entry = self._read_new(tic)
        except h.WalkStop:
            raise
        except Exception as exc:  # noqa: BLE001 (L4: anything not named stops the walk)
            raise h.WalkStop(f"runner defect: {type(exc).__name__}: {exc}") from exc
        if str(entry["reason"] or "").startswith("unreadable product"):
            tail = self.positions[-(UNREADABLE_STREAK_STOP - 1) :]
            bad = [str(r["reason"] or "").startswith("unreadable product") for r in tail]
            if len(tail) == UNREADABLE_STREAK_STOP - 1 and all(bad):
                self._stop_record("unreadable streak", entry["inbound"])
                raise h.WalkStop(f"{UNREADABLE_STREAK_STOP} consecutive unreadable products")
        entry |= {"kind": "position", "position": pos, "tic": tic,
                  "cpu_s": round(self.cpu() - c0, 6), "utc": utc_text(self.now())}  # fmt: skip
        append_jsonl(self.journal, entry)
        self.positions.append(entry)
        self.used["download_bytes"] = self.used.get("download_bytes", 0) + entry["inbound"]
        self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + entry["cpu_s"]
        self.calls += 1
        return {"class": entry["class"], "A": entry["A"], "reason": entry["reason"]}

    def _stop_record(self, reason: str, inbound: int) -> None:
        append_jsonl(self.journal, {"kind": "stop", "reason": reason, "inbound": int(inbound),
                                    "utc": utc_text(self.now())})  # fmt: skip

    def _fetch(self, file: str) -> tuple[bytes | None, str | None, int, int]:
        got = 0
        why = None
        for i in range(FETCH_ATTEMPTS):
            data, why, n = self.fetcher(sc.MAST + file, chain=[])
            got += int(n)
            if data is not None:
                return data, None, got, i + 1
            if "above the declared bound" in str(why):
                break
            if i + 1 < FETCH_ATTEMPTS:
                self.sleep(FETCH_WAITS_S[i])
        return None, why, got, FETCH_ATTEMPTS

    def _read_new(self, tic: int) -> dict:
        sector = self.assigned[tic]
        base = {"sector": sector, "file": None, "sha256": None, "inbound": 0, "attempts": 0,
                "class": None, "A": None}  # fmt: skip
        file = (self.lookup.get(sector) or {}).get(tic)
        if file is None:
            return base | {"reason": "missing product: no entry in the frozen lookup"}
        if sc.product_tic_sector(file) != (tic, sector):
            raise h.WalkStop(f"lookup defect: {file} is not TIC {tic} sector {sector}")
        data, why, got, k = self._fetch(file)
        base |= {"file": file, "inbound": got, "attempts": k}
        if data is None:
            if "above the declared bound" in str(why):
                self._stop_record("product above the byte bound", got)
                raise h.WalkStop(f"product above the byte bound: {file}")
            cdata, _cwhy, cgot, _ck = self._fetch(self.control["file"])
            if cdata is None or sha_bytes(cdata) != self.control["sha256"]:
                self._stop_record("outage: the control product is not obtainable", got + cgot)
                raise h.WalkStop("outage: the control product is not obtainable either")
            return base | {"inbound": got + cgot, "reason": f"unreadable product: {why}"}
        sha = sha_bytes(data)
        self.lc_dir.mkdir(parents=True, exist_ok=True)
        dest = self.lc_dir / f"{sha}.fits"
        if not dest.is_file():
            dest.write_bytes(data)
            self.used["disk_bytes"] = self.used.get("disk_bytes", 0) + len(data)
        if sha_bytes(dest.read_bytes()) != sha:
            raise h.WalkStop(f"cache integrity: {dest.name}")
        base["sha256"] = sha
        try:
            t, f, s = h.curve_from_product(data, self.bitmask)
        except DATA_ERRORS as exc:
            return base | {"reason": f"unreadable product: {type(exc).__name__}"}
        got_cls = h.classify_curve(t, f, s)
        return base | {"class": got_cls["class"], "A": got_cls["A"], "reason": got_cls["reason"]}


def run_walk(reader: WalkReader, order: list[int]) -> dict:
    """The walk under Path 2, resumable. A ``WalkStop`` propagates (the walk is not finished)."""
    res = h.walk(order, reader.read_class, PATH, reader.cutoff_reached)
    if len(res["log"]) != len(reader.positions):
        raise JournalError("the finished walk and its journal differ in length")
    for e, r in zip(res["log"], reader.positions, strict=True):
        if (e["tic"], e["class"]) != (r["tic"], r["class"]):
            raise JournalError(f"the finished walk and its journal differ at {e['position']}")
    return res


# --- the panel and the measurement --------------------------------------------------------------


def product_bytes(lc_dir: Path, sha: str) -> bytes:
    data = (lc_dir / f"{sha}.fits").read_bytes()
    if sha_bytes(data) != sha:
        raise h.HarnessRefused(f"cached product {sha} does not check")
    return data


def freeze_panel(walk_res: dict, positions: list[dict], seed: str, lc_dir: Path,
                 bitmask: int) -> dict:  # fmt: skip
    """The panel of every admitted TIC (quiet, then active, each in walk order): its product (the
    bytes the walk classified, by SHA-256) and the harness's 20 slots."""
    by_tic = {r["tic"]: r for r in positions}
    stars = []
    for cls in ("quiet", "active"):
        for tic in walk_res["admitted"][cls]:
            r = by_tic[tic]
            t, f, s = h.curve_from_product(product_bytes(lc_dir, r["sha256"]), bitmask)
            stars.append({"class": cls, "tic": tic, "sector": r["sector"], "file": r["file"],
                          "product_sha256": r["sha256"], "A": r["A"],
                          "manifest": h.size_star(t, f, s, seed, tic)})  # fmt: skip
    return {"schema": SCHEMA, "labels": LABELS, "path": PATH, "seed": seed,
            "bitmask": int(bitmask), "walk_stop": walk_res["stop"], "stars": stars}  # fmt: skip


def run_measurement(panel: dict, journal: Path, lc_dir: Path, scorer: Callable, *,
                    used_before: dict | None = None, batch_seconds: float = BATCH_SECONDS,
                    clock=time.monotonic, cpu=time.process_time,
                    now: Callable[[], dt.datetime] = utc_now) -> str:  # fmt: skip
    """Score each panel star at most once, quiet first. Before every scorer call a start marker is
    written durably; a star with a start (and no rows) or a refusal is never scored again. Returns
    ``done`` or the reason of a pause or stop (a cap, the batch time, a harness refusal)."""
    header = {"kind": "header", "schema": SCHEMA, "panel_sha256": sha_json(panel)}
    recs = read_jsonl(journal)
    if not recs:
        append_jsonl(journal, header)
        recs = [header]
    if recs[0] != header:
        raise JournalError("the measurement journal's header is not this panel's")
    started = {r["tic"] for r in recs if r.get("kind") == "start"}
    used = dict(used_before or {})
    used["cpu_s"] = used.get("cpu_s", 0.0) + sum(float(r.get("cpu_s", 0.0)) for r in recs)
    deadline = clock() + batch_seconds
    per_star = max([float(r.get("cpu_s", 0.0)) for r in recs if r.get("kind") == "rows"] or [0.0])
    for star in panel["stars"]:
        tic = star["tic"]
        if tic in started:
            continue  # scored, or started and never finished: never scored again
        if clock() >= deadline:
            return "batch time reached (a pause)"
        why = check_caps(used, {"cpu_s": per_star})
        if why:
            return why
        try:
            data = product_bytes(lc_dir, star["product_sha256"])
        except (OSError, h.HarnessRefused) as exc:  # before the start marker: nothing consumed
            return f"stop: the product of TIC {tic} is not in the cache as frozen ({exc})"
        t, f, s = h.curve_from_product(data, int(panel["bitmask"]))
        append_jsonl(journal, {"kind": "start", "tic": tic, "utc": utc_text(now())})
        started.add(tic)
        c0 = cpu()
        try:
            rows = h.score_star(t, f, s, star["sector"], star["manifest"], scorer)
        except h.HarnessRefused as exc:
            append_jsonl(journal, {"kind": "refused", "tic": tic, "reason": str(exc),
                                   "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
            return f"harness refusal: {exc}"
        spent = round(cpu() - c0, 6)
        append_jsonl(journal, {"kind": "rows", "tic": tic, "rows": rows, "cpu_s": spent})
        used["cpu_s"] += spent
        per_star = max(per_star, spent)
    return "done"


def measurement_state(panel: dict, recs: Iterable[dict], scope: str = "panel") -> str:
    """The deterministic measurement status (L4). ``not run``: no start marker. ``complete``:
    every star in scope has exactly one rows record and none was refused. ``interrupted``:
    anything else once the measurement is closed: a star started and never finished (a crash), a
    harness refusal, or a stop (a cap, the time box) never resumed. A pause that later resumes
    unscored stars only is not an interruption by itself. ``scope`` is ``panel`` (every admitted
    star) or ``deciding`` (the quiet class only, Path 2)."""
    if scope not in ("panel", "deciding"):
        raise ValueError("scope must be panel or deciding")
    recs = list(recs)
    starts: dict[int, int] = {}
    rows: dict[int, int] = {}
    refused = set()
    for r in recs:
        k = r.get("kind")
        if k == "start":
            starts[r["tic"]] = starts.get(r["tic"], 0) + 1
        elif k == "rows":
            rows[r["tic"]] = rows.get(r["tic"], 0) + 1
        elif k == "refused":
            refused.add(r["tic"])
    if any(n > 1 for n in (*starts.values(), *rows.values())):
        raise JournalError("a star was started or scored twice")
    if not starts:
        return "not run"
    stars = [s for s in panel["stars"] if scope == "panel" or s["class"] == "quiet"]
    if all(rows.get(s["tic"]) == 1 and s["tic"] not in refused for s in stars):
        return "complete"
    return "interrupted"


def results_for_decide(panel: dict, recs: Iterable[dict]) -> dict[str, list[dict]]:
    """Every admitted TIC, in panel order, with its rows or empty rows where it has none."""
    got = {r["tic"]: r["rows"] for r in recs if r.get("kind") == "rows"}
    out: dict[str, list[dict]] = {"quiet": [], "active": []}
    for s in panel["stars"]:
        out[s["class"]].append({"tic": s["tic"], "rows": list(got.get(s["tic"], []))})
    return out


def final_decision(panel: dict | None, recs: list[dict], upstream: Iterable[str] = (),
                   scope: str = "panel") -> dict:  # fmt: skip
    """``decide`` under Path 2: no finished walk (``panel`` None) gives ``results`` None."""
    if panel is None:
        return h.decide(None, PATH, "not run", upstream)
    state = measurement_state(panel, recs, scope)
    return h.decide(results_for_decide(panel, recs), PATH, state, upstream) | {
        "measurement_scope": scope,
        "self_check_rows": self_check_rows(recs),
    }


def self_check_rows(recs: Iterable[dict]) -> int:
    """L8: rows whose reason starts with "self-check:" (reported apart)."""
    return sum(1 for r in recs if r.get("kind") == "rows" for row in r["rows"]
               if str(row.get("reason") or "").startswith("self-check:"))  # fmt: skip
