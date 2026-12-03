"""v0.5.19 (#218, #224, block DF): the runner of the lock's items L3 and L4, around the frozen
``harness19.py`` (which it imports and never changes).

Labels: ``exploratory``, ``method_status: not_validated`` until the lock. Written and tested on
synthetic data only; nothing here has read a light curve, a target list or a product index. The
lock pins this file by its SHA-256 (it is outside the ``src/`` code hash). Revision 2 applies the
Codex lock round 1 findings 1 to 5 and 7 (the reporting input) and its two non-blocking notes.
Revision 3 applies the code defects of Codex lock round 2 (the lookup checked whole before the
walk; one timestamp per position; transfers bounded by the time left; every attempt's resources
counted once, crashes included; a refusal terminal by itself; one closure, last; the launch pins;
the claim's structure and order; no result before a terminal state and nothing after it; the
exposure gaps enforced in the frame; the eligibility records bound to the window). What it leaves
to the maintainer is listed in the protocol's section 10.

- **L3, the read.** The locked parameters below, the sector eligibility rule
  (``sector_eligibility``, on bound CAOM evidence reconciled with the sector's population), the
  frame inputs (``list_versions``, ``list_tics``), the product lookup (``lc_lookup``) and its
  pre-walk validation (``validate_lookup``).
- **L4, the runner.** ``WalkReader.read_class`` consumes a position (class ``None``) only for a
  failure the pool rule names and the runner positively identifies: no entry in the validated
  lookup; HTTP 404 on every locked attempt while the control product is obtainable; bytes that are
  not FITS, or a FITS file without the light-curve table and its four columns; an unusable curve;
  an undefined or nonfinite A. Everything else is a ``WalkStop`` that consumes nothing. Deadlines
  and caps are checked before every transfer, wait and commit. Journals are hash-chained, have one
  exclusive writer and bind the run; the measurement writes a durable start marker per star
  attempt, never scores a started star again, and is closed explicitly; ``measurement_state``
  (scope: every admitted star) is the deterministic "interrupted"; ``final_decision`` passes every
  admitted TIC of the verified panel to ``decide``.
- **The drivers** (``step_*``, ``main``): the registered sequence (lock record and seed,
  eligibility, frame, order, walk, panel, measurement, closure, results). Each step is written
  once under RUN_DOC_REL, bound by SHA-256 to its predecessor, and runs only on predecessors that
  are committed and pushed; the lock's captures and exclusion lists are read from the lock commit
  and checked against the lock record.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness19 as h  # noqa: E402  (refuses at import unless its pinned files match)

sc, sp = h.sc, h.sp
ROOT = h.ROOT
LABELS = ["exploratory", "method_status: not_validated"]
SCHEMA = "refute-v0519-runner-3"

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
FETCH_ATTEMPTS = 3  # per product; then the control product
FETCH_WAITS_S = (60, 300)
UNREADABLE_STREAK_STOP = 5  # a diagnostic: the 5th consecutive consumed failure stops the walk
LOOKUP_MISSING_MAX = 0.10  # a sector whose lookup lacks more than 10 % of its TICs stops the walk
CAPS = {"cpu_s": 36000.0, "download_bytes": 6_000_000_000, "disk_bytes": 8_000_000_000}
CAP_STOP_FRACTION = 0.8  # the charter's section 7: stop above 80 % for a one-line raise
WALK_CPU_RESERVE_S = 30.0  # reserved per new position
MEASURE_CPU_RESERVE_S = 120.0  # reserved per star attempt (NR-R5: about 20 CPU-s per 40 rows)
BATCH_SECONDS = 1800  # a batch pauses (never consumes) after 30 minutes
RUN_DIR_REL = ".cache/v0519/run"  # the only run folder: walk.jsonl, measure.jsonl, lc/
LC_COLUMNS = ("TIME", "PDCSAP_FLUX", "PDCSAP_FLUX_ERR", "QUALITY")
PRODUCT_NAME = re.compile(r"tess\d{13}-s\d{4}-\d{16}-\d{4}-s_lc\.fits")
LIST_LINK = re.compile(r"""href=["']([^"']*all_targets_S0*(\d+)_v(\d+)\.csv)["']""", re.I)
DRN_ROW = re.compile(r"DRN (\d+) Sector (\d+)\b")
DRN_COMPLETE_THROUGH = 107  # the 2026-12-03 capture lists Sectors 1 to 107 (lock/sources)
FAR_MJD = 1.0e6
TRANSFER_TIMEOUT_S = 300.0  # a transfer's socket timeout, never past the cutoff or the batch
TRANSFER_MIN_S = 30.0  # less time than this left before the cutoff or the batch end: a pause
AUTHORIZATION = re.compile(r"^https://github\.com/klucilla/refute/issues/\d+#issuecomment-\d+$")
PINNED = {"runner19.py": "docs/validation/v0.5.19/tools/runner19.py",
          "harness19.py": "docs/validation/v0.5.19/tools/harness19.py"}  # fmt: skip


def quality_bitmask(root: Path = ROOT) -> int:
    """Manifest R's quality bitmask (``read.quality_bitmask_value``), read from the file."""
    man = json.loads((root / MANIFEST_R).read_text(encoding="utf-8"))
    return int(man["read"]["quality_bitmask_value"])


def control_product(root: Path = ROOT) -> dict:
    """The network control: Manifest R's first star's product (exposed in v0.5.13; read only to
    tell an outage from a product-specific absence, never scored)."""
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


def drn_sectors(drn_html: bytes) -> set[int] | None:
    """The sectors listed in a captured release-note index; None unless the capture is complete
    (its closing ``</html>`` tag, and a row for every sector 1 to DRN_COMPLETE_THROUGH, as the
    2026-12-03 capture lists them): a partial or empty parse is never read as absence."""
    raw = drn_html.decode("utf-8", "replace")
    if "</html>" not in raw.lower():
        return None
    text = re.sub(r"<[^>]+>", " ", raw)
    got = {int(s) for _drn, s in DRN_ROW.findall(re.sub(r"\s+", " ", html.unescape(text)))}
    return got if set(range(1, DRN_COMPLETE_THROUGH + 1)) <= got else None


def caom_request(sector: int, lo_mjd: float | None, hi_mjd: float | None) -> dict:
    """The CAOM count of public SPOC 2-minute timeseries of a sector (``dataRights`` public),
    with ``t_obs_release`` (MJD, "Dataset release date") in [lo, hi], or with no release filter
    when both are None (the sector's population): one integer, no identifier."""
    filters = [
        {"paramName": "obs_collection", "values": ["TESS"]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
        {"paramName": "provenance_name", "values": ["SPOC"]},
        {"paramName": "dataRights", "values": ["PUBLIC"]},
        {"paramName": "sequence_number", "values": [int(sector)]},
        {"paramName": "t_exptime", "values": [{"min": 119, "max": 121}]},
    ]
    if lo_mjd is not None or hi_mjd is not None:
        filters.append({"paramName": "t_obs_release", "values": [{"min": lo_mjd, "max": hi_mjd}]})
    return {"service": "Mast.Caom.Filtered", "format": "json",
            "params": {"columns": "COUNT_BIG(*)", "filters": filters}}  # fmt: skip


def caom_count(sector: int, lo_mjd: float | None, hi_mjd: float | None, post=None,
               now: Callable[[], dt.datetime] = utc_now) -> dict:  # fmt: skip
    """One bound count record: the request, the URL, the UTC time, the response's SHA-256 and the
    count (None unless the status is COMPLETE with one nonnegative integer)."""
    req = caom_request(sector, lo_mjd, hi_mjd)
    body = urllib.parse.urlencode({"request": json.dumps(req, sort_keys=True)}).encode()
    if post is None:

        def post(b: bytes) -> bytes:
            form = {"Content-Type": "application/x-www-form-urlencoded"}
            r = urllib.request.Request(CAOM_URL, data=b, headers=UA | form)
            with urllib.request.urlopen(r, timeout=120) as resp:  # noqa: S310
                return resp.read()

    raw = post(body)
    t = now()  # the completion time: the window holds the response, not only the request
    try:
        d = json.loads(raw.decode("utf-8"))
        rows = d.get("data") or []
        n = (
            next(iter(rows[0].values()))
            if d.get("status") == "COMPLETE" and len(rows) == 1
            else None
        )
    except (ValueError, AttributeError, StopIteration):
        n = None
    ok = isinstance(n, int) and not isinstance(n, bool) and n >= 0
    return {"url": CAOM_URL, "request": req, "retrieved_utc": utc_text(t),
            "response_sha256": sha_bytes(raw), "count": n if ok else None}  # fmt: skip


def eligibility_queries(sector: int, lock_utc: str, cutoff_utc: str) -> dict[str, tuple]:
    """The four counts of one sector: through the lock, the window, after the cutoff, all."""
    lo, hi = mjd(parse_utc(lock_utc)), mjd(parse_utc(cutoff_utc))
    return {"through_lock": (0.0, lo), "in_window": (lo, hi),
            "after_cutoff": (hi + 1e-7, FAR_MJD), "population": (None, None)}  # fmt: skip


def sector_eligibility(sector: int, lock: dict, cutoff_utc: str, locked_drn: set[int] | None,
                       ev: dict) -> dict:  # fmt: skip
    """The pool rule, section 2, at the release cutoff. ``lock``: {"timestamp_utc", "run_id",
    "head_sha", "lock_commit"} (the lock commit's ``ci.yml`` push run). ``ev``: the four bound
    count records of ``eligibility_queries`` and ``lc_script`` ({"status", "last_modified"}).
    Eligible only if: the lock record binds the lock commit and precedes the cutoff; the locked
    index parsed and does not list the sector; every count is bound to this sector and its window
    and present; nothing was public at or before the lock; something was released by the cutoff;
    the dated counts add up to the population (no undated row can hide an earlier release); and
    the bulk script's Last-Modified is after the lock. Anything missing, ambiguous or conflicting
    is ``unresolved`` (not eligible)."""
    out = {"sector": int(sector), "eligible": False}

    def unresolved(why: str) -> dict:
        return out | {"state": "unresolved", "why": why}

    try:
        lock_t, cut_t = parse_utc(lock.get("timestamp_utc")), parse_utc(cutoff_utc)
    except (ValueError, TypeError, AttributeError):
        return unresolved("the lock timestamp or the cutoff does not parse")
    if (
        not lock.get("run_id")
        or lock.get("head_sha") != lock.get("lock_commit")
        or not lock_t < cut_t
    ):
        return unresolved("the lock record does not bind the lock commit before the cutoff")
    if locked_drn is None:
        return unresolved("the locked release-note index has no parsed row")
    if sector in locked_drn:
        return out | {"state": "not eligible", "why": "listed in the locked release-note index"}

    def received(rec: dict, url: str) -> bool:
        """Bound to its URL, retrieved inside the release cutoff's capture window."""
        try:
            t = parse_utc(rec.get("retrieved_utc"))
        except (ValueError, TypeError):
            return False
        end = cut_t + dt.timedelta(seconds=CAPTURE_WINDOW_S)
        return rec.get("url") == url and cut_t <= t <= end

    counts = {}
    for name, (lo, hi) in eligibility_queries(sector, lock["timestamp_utc"], cutoff_utc).items():
        rec = ev.get(name) or {}
        if rec.get("request") != caom_request(sector, lo, hi):
            return unresolved(f"the {name} count is not bound to this sector and window")
        sha = rec.get("response_sha256")
        if not received(rec, CAOM_URL) or not (isinstance(sha, str) and len(sha) == 64):
            return unresolved(f"the {name} count lacks its URL, time in the window or hash")
        n = rec.get("count")
        if not (isinstance(n, int) and not isinstance(n, bool) and n >= 0):
            return unresolved(f"the {name} count is missing")
        counts[name] = n
    if counts["through_lock"] > 0:
        return out | {"state": "not eligible", "why": "products public at or before the lock"}
    if counts["in_window"] == 0:
        return out | {"state": "not eligible", "why": "no product released by the cutoff"}
    if counts["in_window"] + counts["after_cutoff"] != counts["population"]:
        return unresolved("the dated counts do not add up to the sector's population")
    lc = ev.get("lc_script") or {}
    if not received(lc, LC_SCRIPT_URL.format(sector=sector)):
        return unresolved("the bulk script's HEAD lacks its URL or time in the window")
    try:
        lm = dt.datetime.strptime(lc.get("last_modified") or "", "%a, %d %b %Y %H:%M:%S GMT")
    except ValueError:
        return unresolved("the bulk script has no Last-Modified")
    if lc.get("status") != 200 or not lock_t < lm.replace(tzinfo=dt.UTC):
        return unresolved("the bulk script's date conflicts with CAOM")
    return out | {"eligible": True, "state": "eligible", "counts": counts,
                  "why": "released after the lock, by the cutoff"}  # fmt: skip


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


def validate_lookup(assigned: dict[int, int], lookup: dict[int, dict]) -> dict:
    """Before the walk: every sector with assigned TICs has a parsed lookup that names at least
    (1 - LOOKUP_MISSING_MAX) of them; otherwise ``WalkStop`` (a missing or broken index never
    becomes a series of missing products)."""
    per: dict[int, dict] = {}
    for s, m in lookup.items():
        for tic, name in (m or {}).items():
            if assigned.get(tic) != s or sc.product_tic_sector(name) != (tic, s):
                raise h.WalkStop(f"lookup defect: {name} is not TIC {tic} sector {s}")
    for tic, s in assigned.items():
        d = per.setdefault(s, {"assigned": 0, "missing": 0})
        d["assigned"] += 1
        d["missing"] += tic not in (lookup.get(s) or {})
    for s, d in per.items():
        if not lookup.get(s) or d["missing"] > LOOKUP_MISSING_MAX * d["assigned"]:
            raise h.WalkStop(f"sector {s}: the lookup lacks {d['missing']} of {d['assigned']} TICs")
    return {str(s): d for s, d in sorted(per.items())}


# --- journals: hash-chained, one exclusive writer -----------------------------------------------


class JournalError(Exception):
    pass


class Journal:
    """An append-only JSON-lines journal. Each record carries ``prev``, the SHA-256 of the
    previous line (the header's is ``None``); a torn, malformed or unchained line refuses. One
    writer at a time: ``<name>.lock`` is created exclusively and removed by ``close``."""

    def __init__(self, path: Path, header: dict) -> None:
        self.path = path
        self.lock = path.with_name(path.name + ".lock")
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(self.lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
        except FileExistsError as exc:
            raise JournalError(
                f"{self.lock.name} exists: another writer, or a crash to inspect"
            ) from exc
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        try:
            self.recs, self.last = read_chain(path)
            if not self.recs:
                self.append(header)
            elif {k: v for k, v in self.recs[0].items() if k != "prev"} != header:
                raise JournalError(f"{path.name}: the header is not this run's")
        except Exception:
            self.close()
            raise

    def append(self, rec: dict) -> dict:
        rec = dict(rec) | {"prev": self.last}
        line = (json.dumps(rec, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")
        size = self.path.stat().st_size if self.path.exists() else 0
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0))
        try:
            if os.write(fd, line) != len(line):
                raise JournalError("a short write")
            os.fsync(fd)
        finally:
            os.close(fd)
        if self.path.stat().st_size != size + len(line):
            raise JournalError("the journal did not grow by the record")
        self.last = sha_bytes(line[:-1])
        self.recs.append(rec)
        return rec

    def close(self) -> None:
        if self.lock.is_file():
            self.lock.unlink()


def read_chain(path: Path) -> tuple[list[dict], str | None]:
    """Every record of a journal and the SHA-256 of its last line; refuses (``JournalError``) a
    torn last line, a line that is not JSON or a broken chain."""
    if not path.is_file():
        return [], None
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise JournalError(f"{path.name}: the last line is torn")
    out, last = [], None
    for i, line in enumerate(raw.splitlines(), 1):
        try:
            rec = json.loads(line)
        except ValueError as exc:
            raise JournalError(f"{path.name}: line {i} is not JSON") from exc
        if rec.get("prev") != last:
            raise JournalError(f"{path.name}: line {i} breaks the chain")
        out.append(rec)
        last = sha_bytes(line)
    return out, last


def check_caps(used: dict, next_cost: dict, caps: dict = CAPS) -> str | None:
    """A cap stop (a pause, never a consumed position) when the next step could take any resource
    above CAP_STOP_FRACTION of its cap."""
    for k, cap in caps.items():
        if used.get(k, 0) + next_cost.get(k, 0) > CAP_STOP_FRACTION * cap:
            return f"cap stop: {k} would pass {CAP_STOP_FRACTION:.0%} of {cap:g}"
    return None


# --- L4: the walk's reader ----------------------------------------------------------------------


def fits_identity(data: bytes) -> tuple[str | None, tuple | None]:
    """(a positively identified format or schema failure, or None; the primary header's (TICID,
    SECTOR)). Not FITS, or no light-curve table with TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR and
    QUALITY, is a named failure; anything else that goes wrong here raises (a stop)."""
    if not data.startswith(b"SIMPLE  ="):
        return "not a FITS file", None
    from astropy.io import fits  # noqa: PLC0415

    with fits.open(io.BytesIO(data), memmap=False) as hdul:
        ident = (hdul[0].header.get("TICID"), hdul[0].header.get("SECTOR"))
        if len(hdul) < 2 or not isinstance(hdul[1], fits.BinTableHDU) or hdul[1].data is None:
            return "no light-curve table", ident
        missing = [c for c in LC_COLUMNS if c not in hdul[1].columns.names]
        if missing:
            return f"light-curve table without {', '.join(missing)}", ident
    return None, ident


def bounded_fetch(url: str, chain: list, timeout: float):
    """``s3_screen.fetch`` with its socket timeout bounded by ``timeout`` (the time left before
    the walk cutoff and the batch end)."""
    op = sc._mast_opener(chain).open
    return sc.fetch(url, opener=lambda u, timeout=None, _t=timeout: op(u, timeout=_t), chain=chain)


OUTCOMES = {"position", "stop", "rows", "refused", "failed"}


def journal_usage(recs: list[dict]) -> dict:
    """The resources of one journal, each counted once: the actual use of every outcome record,
    and the reservation of an attempt (``begin``, ``start``) whose outcome was never written (a
    process that died inside it)."""
    used = {"cpu_s": 0.0, "download_bytes": 0}
    pending: dict | None = None

    def add(d: dict) -> None:
        used["cpu_s"] += float(d.get("cpu_s", 0.0))
        used["download_bytes"] += int(d.get("download_bytes", d.get("inbound", 0)))

    for r in recs:
        k = r.get("kind")
        if k in ("begin", "start"):
            if pending is not None:
                add(pending.get("reserved") or {})
            pending = r
        elif k in OUTCOMES:
            add(r)
            pending = None
    if pending is not None:
        add(pending.get("reserved") or {})
    return used


def check_walk_journal(recs: list[dict]) -> None:
    """The walk journal's transitions: a header, then ``begin`` → ``position`` | ``stop`` (a
    ``stop`` may also stand alone, written before any read), and at most one ``finished``, last."""
    if not recs or recs[0].get("kind") != "header":
        raise JournalError("the walk journal has no header")
    begun = None
    for i, r in enumerate(recs[1:], 2):
        k = r.get("kind")
        if k == "finished" and i != len(recs):
            raise JournalError("a record follows the finished walk")
        if k == "begin":
            begun = r.get("tic")
        elif k == "position":
            if begun != r.get("tic"):
                raise JournalError(f"position {r.get('position')} has no begin record")
            begun = None
        elif k == "stop":
            begun = None
        elif k != "finished":
            raise JournalError(f"an unknown walk record kind {k!r}")


class WalkReader:
    """``read_class`` and ``cutoff_reached`` for ``harness19.walk``, with a durable journal."""

    def __init__(self, *, order: list[int], assigned: dict[int, int], lookup: dict[int, dict],
                 seed: str, journal: Path, lc_dir: Path, bitmask: int, walk_cutoff_utc: str,
                 now: Callable[[], dt.datetime], fetcher=None, sleep=time.sleep,
                 control: dict | None = None, used_before: dict | None = None,
                 batch_seconds: float = BATCH_SECONDS, clock=time.monotonic,
                 cpu=time.process_time, identify=fits_identity,
                 caps: dict = CAPS) -> None:  # fmt: skip
        self.order, self.assigned, self.lookup = list(order), dict(assigned), lookup
        self.lc_dir, self.bitmask, self.caps = lc_dir, int(bitmask), dict(caps)
        self.cutoff = parse_utc(walk_cutoff_utc)
        self.now, self.fetcher, self.sleep = now, fetcher or bounded_fetch, sleep
        self.control = control or control_product()
        self.clock, self.cpu, self.identify = clock, cpu, identify
        self.deadline = clock() + batch_seconds
        if sorted(self.order) != sorted(self.assigned) or len(set(self.order)) != len(self.order):
            raise ValueError("the order is not the frame's TICs, each once")
        self.lookup_check = validate_lookup(self.assigned, lookup)
        header = {"kind": "header", "schema": SCHEMA, "measurement": h.MEASUREMENT_ID,
                  "path": PATH, "seed": seed, "order_sha256": sha_json(self.order),
                  "assigned_sha256": sha_json(sorted(self.assigned.items())),
                  "lookup_sha256": sha_json({str(k): sorted(v.items()) for k, v in
                                             sorted(lookup.items())}),
                  "bitmask": self.bitmask, "walk_cutoff_utc": walk_cutoff_utc}  # fmt: skip
        self.journal = Journal(journal, header)
        self.positions = [r for r in self.journal.recs if r.get("kind") == "position"]
        try:
            check_walk_journal(self.journal.recs)
            for i, r in enumerate(self.positions, 1):
                if (r.get("position") != i or i > len(self.order)
                        or r.get("tic") != self.order[i - 1]):  # fmt: skip
                    raise JournalError(f"journal position {i} disagrees with the order")
                if not parse_utc(r["utc"]) < self.cutoff:
                    raise JournalError(f"journal position {i} was committed at or after the cutoff")
        except (JournalError, ValueError, KeyError, TypeError):
            self.journal.close()
            raise
        self.used = dict(used_before or {})
        for k, v in journal_usage(self.journal.recs).items():
            self.used[k] = self.used.get(k, 0) + v
        on_disk = sum(p.stat().st_size for p in lc_dir.glob("*.fits")) if lc_dir.is_dir() else 0
        self.used["disk_bytes"] = self.used.get("disk_bytes", 0) + on_disk
        self.calls = 0  # read_class calls so far in this run (replayed ones included)
        self.inbound = 0  # bytes received in the position being read
        self.attempts: list[dict] = []
        self._exposed: str | None = None  # SHA-256 of product bytes received in this read

    def cutoff_reached(self) -> bool:
        if self.calls < len(self.positions):
            return False  # a journaled position is replayed, whatever the time
        return self.now() >= self.cutoff

    def _guard(self, wait_s: float = 0.0, transfer: bool = True) -> float:
        """Before a transfer or a wait: the walk cutoff, the batch time and the caps. Returns the
        transfer's timeout: at most TRANSFER_TIMEOUT_S and never past the cutoff or the batch end;
        less than TRANSFER_MIN_S left is a pause."""
        left = min((self.cutoff - self.now()).total_seconds(), self.deadline - self.clock())
        if left - wait_s < (TRANSFER_MIN_S if transfer else 0.0) or left - wait_s <= 0:
            raise h.WalkStop("the walk cutoff or the batch end is too near (a pause; nothing "
                             "consumed)")  # fmt: skip
        cost = {"download_bytes": 2 * FETCH_ATTEMPTS * sc.PRODUCT_BYTES_BOUND if transfer else 0,
                "disk_bytes": sc.PRODUCT_BYTES_BOUND, "cpu_s": WALK_CPU_RESERVE_S}  # fmt: skip
        why = check_caps(self.used | {"download_bytes": self.used.get("download_bytes", 0)
                                      + self.inbound}, cost, self.caps)  # fmt: skip
        if why:
            raise h.WalkStop(why)
        return min(TRANSFER_TIMEOUT_S, left - wait_s)

    def read_class(self, tic: int) -> dict:
        pos = self.calls + 1
        if pos <= len(self.positions):
            r = self.positions[pos - 1]
            if r["tic"] != tic:
                raise h.WalkStop(f"journal position {pos} is TIC {r['tic']}, the walk asks {tic}")
            self.calls += 1
            return {"class": r["class"], "A": r["A"], "reason": r["reason"]}
        self.inbound, self.attempts = 0, []
        c0 = self.cpu()
        self._guard()  # a pause here writes nothing
        reserved = {"cpu_s": WALK_CPU_RESERVE_S,
                    "download_bytes": 2 * FETCH_ATTEMPTS * sc.PRODUCT_BYTES_BOUND}  # fmt: skip
        self.journal.append({"kind": "begin", "tic": tic, "utc": utc_text(self.now()),
                             "reserved": reserved})  # fmt: skip
        try:
            entry = self._read_new(tic)
            t_end = self.now()  # one timestamp: the cutoff test and the position's time
            if t_end >= self.cutoff:
                raise h.WalkStop("the walk-completion cutoff passed during the read")
        except Exception as exc:  # noqa: BLE001 (L4: anything not named stops the walk)
            stop = exc if isinstance(exc, h.WalkStop) else h.WalkStop(
                f"runner defect: {type(exc).__name__}: {exc}")  # fmt: skip
            took = round(self.cpu() - c0, 6)
            self.journal.append({"kind": "stop", "tic": tic, "reason": str(stop),
                                 "inbound": self.inbound, "attempts": self.attempts,
                                 "exposed": getattr(self, "_exposed", None), "cpu_s": took,
                                 "utc": utc_text(self.now())})  # fmt: skip
            self.used["download_bytes"] = self.used.get("download_bytes", 0) + self.inbound
            self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + took
            raise stop from exc
        finally:
            self._exposed = None
        if entry["class"] is None and str(entry["reason"]).startswith(("unreadable", "missing")):
            tail = self.positions[-(UNREADABLE_STREAK_STOP - 1) :]
            bad = [r["class"] is None and str(r["reason"]).startswith(("unreadable", "missing"))
                   for r in tail]  # fmt: skip
            if len(tail) == UNREADABLE_STREAK_STOP - 1 and all(bad):
                took = round(self.cpu() - c0, 6)
                self.journal.append({"kind": "stop", "tic": tic, "reason": "failure streak",
                                     "inbound": self.inbound, "attempts": self.attempts,
                                     "exposed": entry.get("sha256"), "cpu_s": took,
                                     "utc": utc_text(t_end)})  # fmt: skip
                self.used["download_bytes"] = self.used.get("download_bytes", 0) + self.inbound
                self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + took
                raise h.WalkStop(f"{UNREADABLE_STREAK_STOP} consecutive consumed failures")
        entry |= {"kind": "position", "position": pos, "tic": tic, "inbound": self.inbound,
                  "attempts": self.attempts, "cpu_s": round(self.cpu() - c0, 6),
                  "utc": utc_text(t_end)}  # fmt: skip
        self.journal.append(entry)
        self.positions.append(entry)
        self.used["download_bytes"] = self.used.get("download_bytes", 0) + entry["inbound"]
        self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + entry["cpu_s"]
        self.calls += 1
        return {"class": entry["class"], "A": entry["A"], "reason": entry["reason"]}

    def _fetch(self, file: str) -> bytes | None:
        """The locked attempts; returns the bytes, or None only when every attempt ended with
        HTTP 404; any other failure is a stop."""
        for i in range(FETCH_ATTEMPTS):
            timeout = self._guard()
            chain: list = []
            data, why, n = self.fetcher(sc.MAST + file, chain=chain, timeout=timeout)
            self.inbound += int(n)
            status = next((c.get("status") for c in reversed(chain) if c.get("status")), None)
            self.attempts.append({"file": file, "status": status, "why": why, "bytes": int(n)})
            if data is not None:
                return data
            if status != 404:
                raise h.WalkStop(f"an ambiguous transfer failure ({why}; status {status})")
            if i + 1 < FETCH_ATTEMPTS:
                self._guard(FETCH_WAITS_S[i], transfer=False)
                self.sleep(FETCH_WAITS_S[i])
        return None

    def _read_new(self, tic: int) -> dict:
        sector = self.assigned[tic]
        base = {"sector": sector, "file": None, "sha256": None, "class": None, "A": None}
        file = (self.lookup.get(sector) or {}).get(tic)
        if file is None:
            return base | {"reason": "missing product: no entry in the frozen lookup"}
        if sc.product_tic_sector(file) != (tic, sector):
            raise h.WalkStop(f"lookup defect: {file} is not TIC {tic} sector {sector}")
        base["file"] = file
        data = self._fetch(file)
        if data is None:
            try:
                cdata = self._fetch(self.control["file"])
            except h.WalkStop as exc:
                raise h.WalkStop(f"outage: the control product failed ({exc})") from exc
            if cdata is None or sha_bytes(cdata) != self.control["sha256"]:
                raise h.WalkStop("outage: the control product is not obtainable as recorded")
            return base | {"reason": "unreadable product: HTTP 404 on every attempt"}
        sha = sha_bytes(data)
        self._exposed = sha
        self.lc_dir.mkdir(parents=True, exist_ok=True)
        dest = self.lc_dir / f"{sha}.fits"
        if not dest.is_file():
            dest.write_bytes(data)
            self.used["disk_bytes"] = self.used.get("disk_bytes", 0) + len(data)
        if sha_bytes(dest.read_bytes()) != sha:
            raise h.WalkStop(f"cache integrity: {dest.name}")
        base["sha256"] = sha
        failure, ident = self.identify(data)
        if ident is None:  # not FITS: a named failure only if the reader said so
            if failure is None:
                raise h.WalkStop("the reader gave no identity and no named failure")
            return base | {"reason": f"unreadable product: {failure}"}
        if None in ident or tuple(int(x) for x in ident) != (tic, sector):
            raise h.WalkStop(f"the product names TIC {ident[0]} sector {ident[1]}")
        if failure is not None:
            return base | {"reason": f"unreadable product: {failure}"}
        t, f, s = h.curve_from_product(data, self.bitmask)
        got = h.classify_curve(t, f, s)
        return base | {"class": got["class"], "A": got["A"], "reason": got["reason"]}


def run_walk(reader: WalkReader) -> dict:
    """The walk under Path 2 on the header-bound order, resumable. A ``WalkStop`` propagates (the
    walk is not finished). The finished walk is appended to the journal and must equal it."""
    try:
        res = h.walk(reader.order, reader.read_class, PATH, reader.cutoff_reached)
        if len(res["log"]) != len(reader.positions):
            raise JournalError("the finished walk and its journal differ in length")
        for e, r in zip(res["log"], reader.positions, strict=True):
            if (e["tic"], e["class"]) != (r["tic"], r["class"]):
                raise JournalError(f"the finished walk and its journal differ at {e['position']}")
        if not any(r.get("kind") == "finished" for r in reader.journal.recs):
            reader.journal.append({"kind": "finished", "stop": res["stop"],
                                   "admitted": res["admitted"]})  # fmt: skip
        res["journal_sha256"] = reader.journal.last
        return res
    finally:
        reader.journal.close()


# --- the panel and the measurement --------------------------------------------------------------


def product_bytes(lc_dir: Path, sha: str) -> bytes:
    data = (lc_dir / f"{sha}.fits").read_bytes()
    if sha_bytes(data) != sha:
        raise h.HarnessRefused(f"cached product {sha} does not check")
    return data


def freeze_panel(walk_res: dict, positions: list[dict], seed: str, lc_dir: Path,
                 bitmask: int) -> dict:  # fmt: skip
    """The panel of every admitted TIC (quiet, then active, each in walk order): its product (the
    bytes the walk classified, by SHA-256) and the harness's 20 slots; bound to the finished
    walk's admissions and journal."""
    by_tic = {r["tic"]: r for r in positions if r.get("kind", "position") == "position"}
    stars = []
    for cls in ("quiet", "active"):
        for tic in walk_res["admitted"][cls]:
            r = by_tic[tic]
            t, f, s = h.curve_from_product(product_bytes(lc_dir, r["sha256"]), bitmask)
            stars.append({"class": cls, "tic": tic, "sector": r["sector"], "file": r["file"],
                          "product_sha256": r["sha256"], "A": r["A"],
                          "manifest": h.size_star(t, f, s, seed, tic)})  # fmt: skip
    return {"schema": SCHEMA, "labels": LABELS, "path": PATH, "seed": seed,
            "bitmask": int(bitmask), "walk_stop": walk_res["stop"],
            "walk_admitted": walk_res["admitted"],
            "walk_journal_sha256": walk_res.get("journal_sha256"), "stars": stars}  # fmt: skip


def planned_cells(star: dict) -> list[tuple[int, str]]:
    """The (slot, arm) of every scorer call of one star, in ``score_star``'s order."""
    return [(sl["slot"], arm) for sl in star["manifest"]["slots"] if sl["evaluable"]
            for arm in h.ARMS]  # fmt: skip


def run_measurement(panel: dict, journal: Path, lc_dir: Path, scorer: Callable, *,
                    used_before: dict | None = None, batch_seconds: float = BATCH_SECONDS,
                    clock=time.monotonic, cpu=time.process_time,
                    now: Callable[[], dt.datetime] = utc_now,
                    caps: dict = CAPS) -> str:  # fmt: skip
    """Score each panel star at most once, quiet first. Under the writer lock the journal's
    transitions are verified first. Before every star attempt a durable start marker is written
    (with its CPU reservation); a started star is never scored again; a scorer failure is recorded
    with its CPU; a harness refusal is terminal by itself (a ``closed`` record follows it, and a
    journal that stops between the two is closed on the next call). ``metrics.v`` of each F1 call
    is kept with its slot and arm (L7). Returns ``done``, ``closed`` or the reason of a pause (a
    cap, the batch time, a cache problem). ``used_before``: the walk's and the panel's use only."""
    j = Journal(journal, {"kind": "header", "schema": SCHEMA, "panel_sha256": sha_json(panel)})
    try:
        verified_records(panel, j.recs)
        kinds = {r.get("kind") for r in j.recs}
        if "refused" in kinds and "closed" not in kinds:
            j.append({"kind": "closed", "reason": "a harness refusal (closure completed)"})
        if "closed" in {r.get("kind") for r in j.recs}:
            return "closed"
        started = {r["tic"] for r in j.recs if r.get("kind") == "start"}
        used = dict(used_before or {})
        used["cpu_s"] = used.get("cpu_s", 0.0) + journal_usage(j.recs)["cpu_s"]
        deadline = clock() + batch_seconds
        spent = [float(r.get("cpu_s", 0.0)) for r in j.recs if r.get("kind") == "rows"]
        reserve = max([MEASURE_CPU_RESERVE_S, *spent])
        for star in panel["stars"]:
            tic = star["tic"]
            if tic in started:
                continue
            if clock() >= deadline:
                return "batch time reached (a pause)"
            why = check_caps(used, {"cpu_s": reserve}, caps)
            if why:
                return why
            try:
                data = product_bytes(lc_dir, star["product_sha256"])
            except (OSError, h.HarnessRefused) as exc:
                return f"stop: the product of TIC {tic} is not in the cache as frozen ({exc})"
            t, f, s = h.curve_from_product(data, int(panel["bitmask"]))
            j.append({"kind": "start", "tic": tic, "utc": utc_text(now()),
                      "reserved": {"cpu_s": reserve}})  # fmt: skip
            started.add(tic)
            vs: list = []

            def keep_v(*a, _vs=vs, **k):
                rec = scorer(*a, **k)
                _vs.append((rec.get("metrics") or {}).get("v"))
                return rec

            c0 = cpu()
            try:
                rows = h.score_star(t, f, s, star["sector"], star["manifest"], keep_v)
            except h.HarnessRefused as exc:
                j.append({"kind": "refused", "tic": tic, "reason": str(exc),
                          "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
                j.append({"kind": "closed", "reason": f"harness refusal on TIC {tic}"})
                return f"harness refusal: {exc}"
            except Exception as exc:
                j.append({"kind": "failed", "tic": tic, "reason": f"{type(exc).__name__}: {exc}",
                          "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
                raise
            cells = planned_cells(star)
            if len(vs) != len(cells):
                raise JournalError(f"TIC {tic}: {len(vs)} scorer calls for {len(cells)} cells")
            v = [{"slot": sl, "arm": arm, "v": x} for (sl, arm), x in zip(cells, vs, strict=True)]
            took = round(cpu() - c0, 6)
            j.append({"kind": "rows", "tic": tic, "rows": rows, "v": v, "cpu_s": took})
            used["cpu_s"] += took
            reserve = max(reserve, took)
        return "done"
    finally:
        j.close()


def close_measurement(panel: dict, journal: Path, reason: str) -> None:
    """The explicit closure (after ``done``, at the time box for a stop never resumed, or of a
    measurement never started: its journal then holds the header and the closure only)."""
    j = Journal(journal, {"kind": "header", "schema": SCHEMA, "panel_sha256": sha_json(panel)})
    try:
        verified_records(panel, j.recs)
        if not any(r.get("kind") == "closed" for r in j.recs):
            j.append({"kind": "closed", "reason": reason})
    finally:
        j.close()


def verified_records(panel: dict, recs: list[dict]) -> dict[int, dict]:
    """Every star's verified outcome from a measurement journal: the header binds the panel;
    a start precedes its star's rows or refusal; each TIC is a panel member started at most once;
    a rows record holds the 40 distinct planned (slot, arm) rows. Refuses otherwise."""
    if (
        not recs
        or recs[0].get("kind") != "header"
        or recs[0].get("panel_sha256") != sha_json(panel)
    ):
        raise JournalError("the measurement journal is not this panel's")
    members = {s["tic"] for s in panel["stars"]}
    want = {(sl, arm) for sl in range(h.M) for arm in h.ARMS}
    out: dict[int, dict] = {}
    refused = False
    for i, r in enumerate(recs[1:], 2):
        k, tic = r.get("kind"), r.get("tic")
        if k == "closed":
            if i != len(recs):
                raise JournalError("a record follows the closure (exactly one, last)")
            continue
        if refused:
            raise JournalError("a record other than the closure follows a harness refusal")
        if tic not in members:
            raise JournalError(f"TIC {tic} is not in the panel")
        st = out.setdefault(tic, {"start": 0, "rows": None, "refused": False, "failed": False})
        if k == "start":
            if st["start"]:
                raise JournalError(f"TIC {tic} was started twice")
            st["start"] = 1
        elif k in ("rows", "refused", "failed"):
            if not st["start"] or st["rows"] is not None or st["refused"] or st["failed"]:
                raise JournalError(f"TIC {tic}: a {k} record without its start")
            if k in ("refused", "failed"):
                st[k] = True
                refused = refused or k == "refused"
                continue
            cells = [(x["slot"], x["arm"]) for x in r["rows"]]
            if len(cells) != len(want) or set(cells) != want:
                raise JournalError(f"TIC {tic}: the rows are not the 40 planned cells")
            st["rows"] = r["rows"]
        else:
            raise JournalError(f"an unknown record kind {k!r}")
    return out


def measurement_state(panel: dict, recs: list[dict]) -> str:
    """The deterministic measurement status (L4; scope: every admitted star, locked). ``not
    run``: no start marker. ``open``: started and not closed (no decision is taken). ``complete``:
    closed, and every star has its verified rows and none was refused. ``interrupted``: closed
    otherwise (a star started and never finished, a harness refusal, or a stop never resumed)."""
    if not recs:
        return "not run"
    got = verified_records(panel, recs)
    if not any(st["start"] for st in got.values()):
        return "not run"
    if not any(r.get("kind") in ("closed", "refused") for r in recs):  # a refusal is terminal
        return "open"
    ok = all(got.get(s["tic"], {}).get("rows") is not None and not got[s["tic"]]["refused"]
             for s in panel["stars"])  # fmt: skip
    return "complete" if ok else "interrupted"


def final_decision(panel: dict | None, walk_journal: Path | None, recs: list[dict],
                   upstream=()) -> dict:  # fmt: skip
    """``decide`` under Path 2. No finished walk (``panel`` None) gives ``results`` None. The
    panel must hold exactly the finished walk's admissions, as its journal records them; every
    admitted TIC is passed, with empty rows where it has no verified rows."""
    if panel is None:
        return h.decide(None, PATH, "not run", upstream)
    wrecs, last = read_chain(walk_journal)
    fin = [r for r in wrecs if r.get("kind") == "finished"]
    adm = {c: [s["tic"] for s in panel["stars"] if s["class"] == c] for c in ("quiet", "active")}
    if len(fin) != 1 or fin[0]["admitted"] != panel["walk_admitted"] or adm != {
            c: panel["walk_admitted"][c] for c in ("quiet", "active")}:  # fmt: skip
        raise JournalError("the panel is not the finished walk's admissions")
    if panel.get("walk_journal_sha256") != last:
        raise JournalError("the panel is not bound to this walk journal")
    if not recs or recs[-1].get("kind") != "closed":
        raise JournalError("the measurement is not closed (even one never started is closed)")
    state = measurement_state(panel, recs)
    got = verified_records(panel, recs)
    results = {"quiet": [], "active": []}
    for s in panel["stars"]:
        rows = (got.get(s["tic"]) or {}).get("rows")
        results[s["class"]].append({"tic": s["tic"], "rows": list(rows or [])})
    return h.decide(results, PATH, state, upstream) | {
        "self_check_rows": self_check_rows(recs),
        "v_over_sigma_ref": v_ratios(panel, recs),
    }


def self_check_rows(recs: list[dict]) -> int:
    """L8: rows whose reason starts with "self-check:" (reported apart)."""
    return sum(1 for r in recs if r.get("kind") == "rows" for row in r["rows"]
               if str(row.get("reason") or "").startswith("self-check:"))  # fmt: skip


def v_ratios(panel: dict, recs: list[dict]) -> list[dict]:
    """L7, descriptive, after the gates are counted: sqrt(V) / sigma_ref per scored cell, from
    the saved ``metrics.v`` of the same F1 call and the frozen sigma_ref (no rescoring)."""
    sref = {(s["tic"], sl["slot"]): sl.get("sigma_ref") for s in panel["stars"]
            for sl in s["manifest"]["slots"]}  # fmt: skip
    out = []
    for r in recs:
        if r.get("kind") != "rows":
            continue
        for x in r.get("v", []):
            sr = sref.get((r["tic"], x["slot"]))
            ok = isinstance(x["v"], int | float) and x["v"] > 0 and sr
            out.append({"tic": r["tic"], "slot": x["slot"], "arm": x["arm"],
                        "ratio": (x["v"] ** 0.5) / sr if ok else None})  # fmt: skip
    return out


# --- the step drivers: the registered sequence, each step reading only committed, pushed steps ---

REPOSITORY = "klucilla/refute"
WORKFLOW = ".github/workflows/ci.yml"
RUN_DOC_REL = "docs/validation/v0.5.19/run"
LOCK_DIR_REL = "docs/validation/v0.5.19/lock"
LOCKED_FILES = {  # committed in the lock commit itself; their SHA-256 go into the lock record
    "drn": f"{LOCK_DIR_REL}/captures/tess_drn.html",
    "target_lists_index": f"{LOCK_DIR_REL}/captures/target-lists-index.html",
    "exposed": f"{LOCK_DIR_REL}/exclusions/exposed.json",  # each {"tics": [...]}
    "toi": f"{LOCK_DIR_REL}/exclusions/toi.json",
    "ebs": f"{LOCK_DIR_REL}/exclusions/ebs.json",
}
CLAIM_REL = f"{RUN_DOC_REL}/claim.yaml"
PREVIOUS = {"eligibility": "lock-record", "frame": "eligibility", "order": "frame",
            "walk": "order", "panel": "walk"}  # fmt: skip


class StepRefused(Exception):  # noqa: N818 (a refusal, not a bug)
    """A step's precondition does not hold; nothing was written."""


def git_out(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)  # noqa: S603, S607
    if r.returncode != 0:
        raise StepRefused(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def git_evidence(root: Path, rel: str, at: str | None = None) -> dict:
    """A committed, pushed file: the working file equals its blob at ``at`` (default: the last
    commit that touched it, which must also be HEAD's blob), and that commit is an ancestor of
    ``origin/main``."""
    commit = at or git_out(root, "log", "-1", "--format=%H", "--", rel)
    if not commit:
        raise StepRefused(f"{rel} was never committed")
    blob = git_out(root, "rev-parse", f"{commit}:{rel}")
    if git_out(root, "hash-object", rel) != blob or (
            at is None and git_out(root, "rev-parse", f"HEAD:{rel}") != blob):  # fmt: skip
        raise StepRefused(f"{rel} differs from its committed blob")
    try:
        git_out(root, "merge-base", "--is-ancestor", commit, "origin/main")
    except StepRefused as exc:
        raise StepRefused(f"{rel}: commit {commit} is not pushed") from exc
    return {"path": rel, "commit": commit}


def lock_record(lock_commit: str, runs: list[dict], repository: str = REPOSITORY,
                workflow: str = WORKFLOW) -> dict:  # fmt: skip
    """The lock timestamp: the ``created_at`` of the one ``ci.yml`` push run of the exact lock
    commit in this repository (a re-run keeps its id and ``created_at``)."""
    mine = [r for r in runs if r.get("path") == workflow and r.get("event") == "push"]
    if len({r.get("id") for r in mine}) != 1:
        raise StepRefused(f"{len(mine)} push runs of {workflow} for {lock_commit}; one is needed")
    r = mine[0]
    names = ((r.get("repository") or {}).get("full_name"),
             (r.get("head_repository") or {}).get("full_name"))  # fmt: skip
    if r.get("head_sha") != lock_commit or names != (repository, repository):
        raise StepRefused("the push run is not the lock commit's in this repository")
    parse_utc(r.get("created_at"))
    return {"lock_commit": lock_commit, "run_id": int(r["id"]), "head_sha": r["head_sha"],
            "run_attempt": int(r["run_attempt"]), "timestamp_utc": r["created_at"]}  # fmt: skip


def http_head(url: str, now: Callable[[], dt.datetime] = utc_now) -> dict:
    """One HEAD request: the status and Last-Modified, with the URL and the UTC completion time."""
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310
            status, lm = int(r.status), r.headers.get("Last-Modified")
    except urllib.error.HTTPError as exc:
        status, lm = int(exc.code), None
    except OSError as exc:
        status, lm = None, f"failed: {type(exc).__name__}"
    return {"url": url, "retrieved_utc": utc_text(now()), "status": status, "last_modified": lm}


def github_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA | {"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310
        return json.loads(r.read().decode("utf-8"))


class Run:
    """The run's fixed places: committed steps under RUN_DOC_REL, the journals, products and raw
    captures under RUN_DIR_REL. ``evidence(rel, at=None)`` proves a file committed and pushed."""

    def __init__(self, root: Path = ROOT, evidence=None, now: Callable[[], dt.datetime] = utc_now,
                 code_hash=None, ancestor=None):  # fmt: skip
        self.root = Path(root)
        self.cache = self.root / RUN_DIR_REL
        self.evidence = evidence or (lambda rel, at=None: git_evidence(self.root, rel, at))
        self.now = now
        self.code_hash = code_hash or (lambda: _code_hash(self.root))
        self.ancestor = ancestor or (lambda a, b: _is_ancestor(self.root, a, b))

    def lock(self) -> dict:
        """The committed lock record, after checking at launch that the running runner, the
        harness and the ``src/`` code hash are the ones pinned at the lock."""
        lock = self.load("lock-record")
        for name, rel in PINNED.items():
            if sha_bytes((self.root / rel).read_bytes()) != lock["pins"][name]:
                raise StepRefused(f"{rel} is not the file pinned at the lock")
        if self.code_hash() != lock["pins"]["code_hash"]:
            raise StepRefused("the src/ code hash is not the lock's (TAMPERED)")
        return lock

    def not_final(self) -> None:
        """No scientific execution once the result is written."""
        if self.exists("results"):
            raise StepRefused("the results are written: nothing runs after them")

    def caps(self) -> dict:
        """The locked caps, or a committed raise (``cap-raise.json``: each cap at least the
        locked value, citing the maintainer's issue comment), which changes no locked code."""
        rel = f"{RUN_DOC_REL}/cap-raise.json"
        if not (self.root / rel).is_file():
            return dict(CAPS)
        self.evidence(rel)
        raise_ = json.loads((self.root / rel).read_bytes())
        new = raise_.get("caps") or {}
        if (not AUTHORIZATION.match(str(raise_.get("approval", "")))
                or set(new) - set(CAPS) or any(float(new[k]) < CAPS[k] for k in new)):  # fmt: skip
            raise StepRefused(f"{rel} is not a valid cap raise")
        return CAPS | {k: float(v) for k, v in new.items()}

    def rel(self, step: str) -> str:
        return f"{RUN_DOC_REL}/{step}.json"

    def exists(self, step: str) -> bool:
        return (self.root / self.rel(step)).is_file()

    def load(self, step: str) -> dict:
        """A committed, pushed step whose chain back to the lock record verifies."""
        rel = self.rel(step)
        if not self.exists(step):
            raise StepRefused(f"{rel} does not exist")
        raw = (self.root / rel).read_bytes()
        ev = self.evidence(rel)
        art = json.loads(raw)
        if art.get("step") != step or art.get("schema") != SCHEMA:
            raise StepRefused(f"{rel} is not this run's {step}")
        prev = art.get("prev")
        want = PREVIOUS.get(step)
        if want is not None or prev is not None:
            name = (prev or {}).get("step")
            if want is not None and name != want:
                raise StepRefused(f"{rel} does not follow {want}")
            if prev != {"step": name, "sha256": self.load(name)["_sha256"]}:
                raise StepRefused(f"{rel} is not bound to the committed {name}")
        return art | {"_sha256": sha_bytes(raw), "_commit": ev["commit"]}

    def write(self, step: str, body: dict, prev: str | None = None) -> dict:
        """Write a step once (never rewritten), bound to its committed predecessor."""
        rel = self.rel(step)
        if self.exists(step):
            raise StepRefused(f"{rel} exists; a step is never rewritten")
        prev = prev or PREVIOUS.get(step)
        art = {"step": step, "schema": SCHEMA, "labels": LABELS} | body
        if prev is not None:
            art["prev"] = {"step": prev, "sha256": self.load(prev)["_sha256"]}
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(art, sort_keys=True, indent=1) + "\n").encode("ascii"))
        return art

    def locked(self, lock: dict, name: str) -> bytes:
        """A file of the lock commit, checked against the lock record's SHA-256."""
        rel = LOCKED_FILES[name]
        self.evidence(rel, at=lock["lock_commit"])
        data = (self.root / rel).read_bytes()
        if sha_bytes(data) != lock["locked_files"][name]:
            raise StepRefused(f"{rel} is not the locked file")
        return data

    def keep(self, data: bytes) -> str:
        """A raw capture kept by its SHA-256 under the run's cache (archived with the run)."""
        sha = sha_bytes(data)
        d = self.cache / "captures"
        d.mkdir(parents=True, exist_ok=True)
        if not (d / sha).is_file():
            (d / sha).write_bytes(data)
        return sha

    def usage(self, journals: tuple[str, ...] = ("walk.jsonl",)) -> dict:
        """The run's use before the measurement, each counted once: the named journals
        (``journal_usage``) and the CPU recorded by the panel step (sizing and checks). The
        measurement adds its own journal itself."""
        used = {"cpu_s": 0.0, "download_bytes": 0}
        for name in journals:
            for k, v in journal_usage(read_chain(self.cache / name)[0]).items():
                used[k] += v
        if self.exists("panel"):
            used["cpu_s"] += float(json.loads((self.root / self.rel("panel")).read_bytes())
                                   .get("cpu_s", 0.0))  # fmt: skip
        return used


def _code_hash(root: Path) -> str:
    from refute.core.codehash import compute_code_hash  # noqa: PLC0415

    return compute_code_hash(root).sha256


def _is_ancestor(root: Path, a: str, b: str) -> bool:
    r = subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root,  # noqa: S603, S607
                       capture_output=True, check=False)  # fmt: skip
    return r.returncode == 0


def step_lock_record(run: Run, lock_commit: str, get_json=github_json) -> dict:
    """After the lock is pushed, before any TIC is ranked: the lock timestamp from the lock
    commit's push run, the locked files' SHA-256 and the seed (``harness19.pool_seed``)."""
    from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

    rec = lock_record(lock_commit, fetch_push_runs(REPOSITORY, lock_commit, get_json))
    files, pins = {}, {}
    for name, rel in LOCKED_FILES.items():
        run.evidence(rel, at=lock_commit)
        files[name] = sha_bytes((run.root / rel).read_bytes())
    for name, rel in PINNED.items():  # the runner and the harness as committed in the lock
        run.evidence(rel, at=lock_commit)
        pins[name] = sha_bytes((run.root / rel).read_bytes())
    pins["code_hash"] = run.code_hash()  # src/, pyproject.toml, uv.lock (refute-code-1)
    return run.write("lock-record", rec | {"locked_files": files, "pins": pins,
                                           "seed": h.pool_seed(lock_commit)})  # fmt: skip


def _in_window(run: Run) -> None:
    moment = parse_utc(RELEASE_CUTOFF_UTC)
    t = run.now()
    if not moment <= t <= moment + dt.timedelta(seconds=CAPTURE_WINDOW_S):
        raise StepRefused(f"{utc_text(t)} is outside the release cutoff's capture window")


def step_eligibility(run: Run, post=None, head=None, sleep=time.sleep) -> dict:
    """At the release cutoff: each priority sector's bound evidence and state (a response
    completed after the window leaves its sector unresolved)."""
    lock = run.lock()
    _in_window(run)
    drn = drn_sectors(run.locked(lock, "drn"))
    head = head or (lambda url: http_head(url, run.now))
    out = []
    for s in SECTOR_PRIORITY:
        ev = {}
        for name, (lo, hi) in eligibility_queries(
            s, lock["timestamp_utc"], RELEASE_CUTOFF_UTC
        ).items():
            for i in range(FETCH_ATTEMPTS):
                try:
                    _in_window(run)  # every attempt starts inside the window
                    ev[name] = caom_count(s, lo, hi, post=post, now=run.now)
                except StepRefused as exc:
                    ev[name] = {"count": None, "error": str(exc)}
                    break
                except OSError as exc:
                    ev[name] = {"count": None, "error": type(exc).__name__}
                if ev[name].get("count") is not None or i + 1 == FETCH_ATTEMPTS:
                    break
                sleep(FETCH_WAITS_S[min(i, len(FETCH_WAITS_S) - 1)])
        try:
            _in_window(run)
            ev["lc_script"] = head(LC_SCRIPT_URL.format(sector=s))
        except StepRefused as exc:
            ev["lc_script"] = {"status": None, "error": str(exc)}
        out.append(sector_eligibility(s, lock, RELEASE_CUTOFF_UTC, drn, ev) | {"evidence": ev})
    eligible = [r["sector"] for r in out if r["eligible"]]
    return run.write("eligibility", {"sectors": out, "eligible": eligible})


def step_frame(run: Run, opener=None, sleep=time.sleep) -> dict:
    """At the release cutoff, inside the capture window, after the eligibility is pushed: the
    target-list captures, the frame (``harness19.build_frame``), the bulk-script captures and the
    validated lookup of the frame's TICs. Anything that cannot be frozen leaves it unresolved."""
    lock, el = run.lock(), run.load("eligibility")
    _in_window(run)
    moment = parse_utc(RELEASE_CUTOFF_UTC)
    sectors = [s for s in SECTOR_PRIORITY if s in el["eligible"]]
    caps: dict = {}

    def unresolved(why: str) -> dict:
        return run.write("frame", {"state": "unresolved", "why": why, "captures": caps})

    if not sectors:
        return unresolved("no eligible sector")

    def grab(name: str, url: str) -> bytes | None:
        data, rec = capture(url, moment, run.now, opener, sleep)
        caps[name] = rec
        if data is not None:
            run.keep(data)
        return data

    index = grab("target_lists_index", TARGET_LISTS_INDEX_URL)
    if index is None:
        return unresolved("the target-lists index was not captured")
    versions = list_versions(index)
    lists, lookup = {}, {}
    for s in sectors:
        if s not in versions:
            return unresolved(f"no target list linked for sector {s}")
        csv = grab(f"list_{s}", versions[s]["url"])
        caps[f"list_{s}"]["version"] = versions[s]["version"]
        if csv is None:
            return unresolved(f"the sector {s} target list was not captured")
        try:
            lists[s] = list_tics(csv)
        except ValueError as exc:
            return unresolved(f"the sector {s} target list does not parse: {exc}")
    excluded: set[int] = set()
    for name in ("exposed", "toi", "ebs"):
        excluded |= {h.canonical_tic(t) for t in json.loads(run.locked(lock, name))["tics"]}
    try:
        excluded |= exposure_gap_exclusions(json.loads(run.locked(lock, "exposed")))
    except ValueError as exc:
        return unresolved(str(exc))
    fr = h.build_frame(lists, sectors, excluded)
    for s in sectors:
        script = grab(f"lc_script_{s}", LC_SCRIPT_URL.format(sector=s))
        if script is None:
            return unresolved(f"the sector {s} bulk script was not captured")
        lookup[s] = lc_lookup(script, s)
    assigned = fr["assigned"]
    mine = {s: {t: lookup[s][t] for t, a in assigned.items() if a == s and t in lookup[s]}
            for s in sectors}  # fmt: skip
    try:
        check = validate_lookup(assigned, mine)
    except h.WalkStop as exc:
        return unresolved(str(exc))
    return run.write("frame", {
        "state": "resolved", "sectors": sectors, "captures": caps, "counts": fr["counts"],
        "lookup_check": check, "assigned": sorted([t, s] for t, s in assigned.items()),
        "lookup": {str(s): {str(t): f for t, f in sorted(m.items())} for s, m in mine.items()},
    })  # fmt: skip


def exposure_gap_exclusions(exposed: dict) -> set[int]:
    """The pool rule, section 4.1, enforced: the locked exposed-TIC inventory lists its gaps
    (``gaps``, a list, required); each gap needs a recorded disposition (``disposition``:
    ``{"kind": "ruled out" | "bounded", "record": <a committed path or an issue comment URL>,
    "exclude_tics": [...]}``), and the TICs a bounded gap may affect are excluded. A gap without
    a disposition leaves the frame unresolved (``ValueError``)."""
    gaps = exposed.get("gaps")
    if not isinstance(gaps, list):
        raise ValueError("the exposed-TIC inventory does not list its gaps")
    out: set[int] = set()
    for g in gaps:
        d = g.get("disposition") if isinstance(g, dict) else None
        if not (isinstance(d, dict) and d.get("kind") in ("ruled out", "bounded")
                and d.get("record")):  # fmt: skip
            raise ValueError(f"an exposure gap without a recorded disposition: {g!r}"[:300])
        out |= {h.canonical_tic(t) for t in d.get("exclude_tics") or []}
    return out


def frame_inputs(fr: dict) -> tuple[dict[int, int], dict[int, dict]]:
    assigned = {int(t): int(s) for t, s in fr["assigned"]}
    lookup = {int(s): {int(t): f for t, f in m.items()} for s, m in fr["lookup"].items()}
    return assigned, lookup


def step_order(run: Run) -> dict:
    """After the frame and the seed are pushed: the walk order (``harness19.walk_order``)."""
    lock, fr = run.lock(), run.load("frame")
    if fr["state"] != "resolved":
        raise StepRefused(f"the frame is {fr['state']}: nothing to order")
    order = h.walk_order(lock["seed"], [t for t, _s in fr["assigned"]])
    return run.write("order", {"seed": lock["seed"], "order": order})


def make_reader(run: Run, **kw) -> WalkReader:
    lock, fr, o = run.lock(), run.load("frame"), run.load("order")
    assigned, lookup = frame_inputs(fr)
    return WalkReader(order=o["order"], assigned=assigned, lookup=lookup, seed=lock["seed"],
                      journal=run.cache / "walk.jsonl", lc_dir=run.cache / "lc",
                      bitmask=quality_bitmask(run.root), walk_cutoff_utc=WALK_CUTOFF_UTC,
                      now=run.now, used_before={"cpu_s": 0.0}, caps=run.caps(),
                      **kw)  # fmt: skip


def step_walk(run: Run, **kw) -> dict:
    """One resumable batch of the walk. A pause returns its reason and writes no step; the
    finished walk is written once."""
    run.not_final()
    try:
        reader = make_reader(run, **kw)
    except h.WalkStop as exc:
        return {"state": "stopped", "why": str(exc)}
    try:
        res = run_walk(reader)
    except h.WalkStop as exc:
        return {"state": "paused", "why": str(exc)}
    keep = ("admitted", "stop", "shortfall", "deciding_short", "walked", "log")
    return run.write("walk", {k: res[k] for k in keep} | {"journal_sha256": res["journal_sha256"]})


def step_panel(run: Run) -> dict:
    """After the walk is pushed: the frozen panel, bound to the walk journal (its sizing CPU is
    recorded and counted in the run's use)."""
    run.not_final()
    lock, w = run.lock(), run.load("walk")
    recs, last = read_chain(run.cache / "walk.jsonl")
    if last != w["journal_sha256"]:
        raise StepRefused("the walk journal is not the committed walk's")
    check_walk_journal(recs)
    positions = [r for r in recs if r.get("kind") == "position"]
    res = {"admitted": w["admitted"], "stop": w["stop"], "journal_sha256": last}
    c0 = time.process_time()
    panel = freeze_panel(res, positions, lock["seed"], run.cache / "lc", quality_bitmask(run.root))
    return run.write("panel", {"panel": panel, "cpu_s": round(time.process_time() - c0, 6)})


def _measured_panel(run: Run) -> tuple[dict, dict]:
    """The panel and the claim that authorizes its measurement: ``claim.yaml`` committed after
    the panel (its commit a descendant of the panel's), a mapping whose ``measurement_id``,
    ``lock_commit`` and ``panel_sha256`` are this run's, and whose ``authorization`` is the
    maintainer's issue comment URL."""
    import yaml  # noqa: PLC0415

    lock, p = run.lock(), run.load("panel")
    if not (run.root / CLAIM_REL).is_file():
        raise StepRefused("the claim is not written: the measurement needs it committed")
    ev = run.evidence(CLAIM_REL)
    raw = (run.root / CLAIM_REL).read_bytes()
    try:
        claim = yaml.safe_load(raw.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise StepRefused(f"the claim does not parse: {exc}") from exc
    want = {"measurement_id": h.MEASUREMENT_ID, "lock_commit": lock["lock_commit"],
            "panel_sha256": p["_sha256"]}  # fmt: skip
    if not isinstance(claim, dict) or any(claim.get(k) != v for k, v in want.items()):
        raise StepRefused("the claim does not name this measurement, lock and panel")
    if not AUTHORIZATION.match(str(claim.get("authorization", ""))):
        raise StepRefused("the claim does not cite the maintainer's authorization")
    if ev["commit"] == p["_commit"] or not run.ancestor(p["_commit"], ev["commit"]):
        raise StepRefused("the claim is not committed after the panel")
    return p["panel"], {"commit": ev["commit"], "sha256": sha_bytes(raw)}


def step_measure(run: Run, scorer=None, **kw) -> str:
    """After the measurement stop: one batch of F1 (``screen_d5.f1_c5``) on the frozen panel."""
    run.not_final()
    panel, _claim = _measured_panel(run)
    if scorer is None:
        from refute.packs.tess.screen_d5 import f1_c5 as scorer  # noqa: PLC0415
    return run_measurement(panel, run.cache / "measure.jsonl", run.cache / "lc", scorer,
                           used_before=run.usage(), caps=run.caps(), **kw)  # fmt: skip


def step_close(run: Run, reason: str) -> None:
    """The explicit closure of the measurement, also of one never started."""
    run.not_final()
    close_measurement(_measured_panel(run)[0], run.cache / "measure.jsonl", reason)


def step_results(run: Run) -> dict:
    """The decision (``harness19.decide`` under Path 2), written once, only from a terminal
    state: an unresolved frame or no eligible sector; or a closed measurement of the panel. A
    resolved frame without a finished walk is not terminal (the walk is run: past its cutoff it
    finishes at once). Bound to the claim and to both journals' last hashes."""
    upstream: list[str] = []
    run.lock()
    el = run.load("eligibility")
    if not el["eligible"]:
        upstream.append("no eligible sector by the release cutoff")
    fr = run.load("frame")
    if fr["state"] != "resolved":
        upstream.append(f"unresolved frame: {fr['why']}")
    if run.exists("panel"):
        panel, claim = _measured_panel(run)
        recs, mlast = read_chain(run.cache / "measure.jsonl")
        wrecs, wlast = read_chain(run.cache / "walk.jsonl")
        check_walk_journal(wrecs)
        dec = final_decision(panel, run.cache / "walk.jsonl", recs, upstream)
        return run.write("results", {"decision": dec, "claim": claim,
                                     "walk_journal_sha256": wlast,
                                     "measure_journal_sha256": mlast}, prev="panel")  # fmt: skip
    if run.exists("walk"):
        raise StepRefused("a finished walk without its frozen panel")
    if fr["state"] == "resolved":
        raise StepRefused("the frame is resolved and the walk has not finished: run the walk")
    dec = final_decision(None, None, [], upstream)
    return run.write("results", {"decision": dec}, prev="frame")


def main(argv: list[str] | None = None) -> int:
    import argparse  # noqa: PLC0415

    ap = argparse.ArgumentParser(description="v0.5.19 runner (L3/L4 drivers); experimental")
    ap.add_argument("step", choices=["lock-record", "eligibility", "frame", "order", "walk",
                                     "panel", "measure", "close", "results"])  # fmt: skip
    ap.add_argument("--lock-commit")
    ap.add_argument("--reason")
    a = ap.parse_args(argv)
    run = Run()
    if a.step == "lock-record":
        out = step_lock_record(run, a.lock_commit)
    elif a.step == "close":
        if not a.reason:
            ap.error("close needs --reason")
        step_close(run, a.reason)
        out = {"closed": a.reason}
    else:
        fn = {"eligibility": step_eligibility, "frame": step_frame, "order": step_order,
              "walk": step_walk, "panel": step_panel, "measure": step_measure,
              "results": step_results}[a.step]  # fmt: skip
        out = fn(run)
    print(json.dumps(out if isinstance(out, dict) else {"state": out}, sort_keys=True)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
