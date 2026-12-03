"""v0.5.19 (#218, #224): the runner of the lock's items L3 and L4, around the frozen
``harness19.py`` (which it imports and never changes).

Labels: ``exploratory``, ``method_status: not_validated`` until the lock. Written and tested on
synthetic data only; nothing here has read a light curve, a target list or a product index. The
lock pins this file by its SHA-256 (it is outside the ``src/`` code hash).

Revision 4 (block DG, LOCKPREP-V0519, #218 comment 7388615839) replaces revision 3 and is simpler:
a position is consumed only on positive evidence that the product itself is bad (item 1); sector
eligibility rests on a count-only query committed before the lock and a dated public listing after
it (item 2); the measurement has one attempt, witnessed by a pushed start record, in one batch
(item 3); no cap raise, closure only for enumerated reasons, approvals verified through the GitHub
API, exposure gaps with an evidenced bound or a conservative superset (item 4).

- **L3, the read.** The locked parameters below; ``zero_count_ok`` and ``sector_eligibility`` (the
  pool rule, section 2); ``list_versions`` and ``list_tics`` (section 3); ``exposure_exclusions``
  (section 4.1); ``lc_lookup`` and ``validate_lookup`` (section 5's product lookup).
- **L4, the runner.** ``WalkReader.read_class`` consumes a position (class ``None``) only for: no
  entry for the TIC in the validated lookup of its sector; a complete HTTP 200 response (declared
  Content-Length equal to the bytes received) that starts as a FITS file and fails the product
  validation (``product_failure``); an unusable curve or an undefined or nonfinite A. Every other
  outcome is a ``WalkStop`` that consumes nothing. ``replay_walk`` re-derives the finished walk
  from its journal; ``score_panel`` scores the frozen panel once; ``measurement_state`` and
  ``final_decision`` give the decision.
- **The drivers** (``step_*``, ``main``): lock record, eligibility, frame, order, walk, panel,
  measure, results. Each step writes its record under RUN_DOC_REL, bound by SHA-256 to its
  predecessor, then commits and pushes it (``Run.publish``) before the next step can run.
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
SCHEMA = "refute-v0519-runner-4"

# --- L3: the locked parameters ------------------------------------------------------------------
PATH = 2  # ADOPT-V0519: Path 2 (L2)
SECTOR_PRIORITY = (110, 111)  # ascending numeric; the sectors with a pre-lock zero count
RELEASE_CUTOFF_UTC = "2027-02-07T00:00:00Z"
WALK_CUTOFF_UTC = "2027-02-14T00:00:00Z"
PHASE_DEADLINE_UTC = "2027-02-21T00:00:00Z"  # LOCKPREP-V0519, item 6
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
DRN_INDEX_URL = "https://archive.stsci.edu/tess/tess_drn.html"
TARGET_LISTS_INDEX_URL = "https://tess.mit.edu/observations/target-lists"
LC_SCRIPT_URL = (
    "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
)
CAOM_URL = "https://mast.stsci.edu/api/v0/invoke"
UA = {"User-Agent": "refute-capture"}
CAPTURE_WINDOW_S = 24 * 3600  # a capture starts and completes within 24 h after its moment
CAPTURE_ATTEMPTS = 6
CAPTURE_WAIT_S = 3600
CAPTURE_BYTES_BOUND = 64_000_000
FETCH_ATTEMPTS = 3  # per product and read; then a stop
FETCH_WAITS_S = (60, 300)
STOPS_PER_TIC = (
    3  # the retry limit: after 3 stops at one position the walk stops for the maintainer
)
FAILURE_STREAK_STOP = 5  # a diagnostic: a 5th consecutive consumed product failure is a stop
LOOKUP_MISSING_MAX = 0.10  # the control lookup: a sector's lookup names at least 90 % of its TICs
CAPS = {"cpu_s": 36000.0, "download_bytes": 6_000_000_000, "disk_bytes": 8_000_000_000}
CAP_STOP_FRACTION = 0.8  # the charter's section 7: the work stops above 80 % (no raise in code)
WALK_CPU_RESERVE_S = 30.0  # per new position
SIZE_CPU_RESERVE_S = 30.0  # per panel star (sizing)
MEASURE_CPU_RESERVE_S = 120.0  # per measured star (NR-R5: about 20 CPU-s per 40 rows)
BATCH_SECONDS = 1800  # a walk batch pauses (never consumes) after 30 minutes
TRANSFER_S = 300.0  # a transfer's total wall-clock budget
SOCKET_S = 30.0  # one blocking socket operation; the total deadline is checked before each chunk
CHUNK = 65536
RUN_DIR_REL = ".cache/v0519/run"  # products, raw captures and writer locks
RUN_DOC_REL = "docs/validation/v0.5.19/run"  # the committed steps and journals
LOCK_DIR_REL = "docs/validation/v0.5.19/lock"
LC_COLUMNS = ("TIME", "PDCSAP_FLUX", "PDCSAP_FLUX_ERR", "QUALITY")
FITS_MAGIC = b"SIMPLE  ="
PRODUCT_NAME = re.compile(r"tess\d{13}-s\d{4}-\d{16}-\d{4}-s_lc\.fits")
LIST_LINK = re.compile(r"""href=["']([^"']*all_targets_S0*(\d+)_v(\d+)\.csv)["']""", re.I)
DRN_ROW = re.compile(r"DRN (\d+) Sector (\d+)\b")
DRN_COMPLETE_THROUGH = 107  # the 2026-12-03 capture lists Sectors 1 to 107 (lock/sources)
REPOSITORY = "klucilla/refute"
APPROVER = "klucilla"
ISSUE = 218
WORKFLOW = ".github/workflows/ci.yml"
COMMENT_URL = re.compile(r"^https://github\.com/klucilla/refute/issues/218#issuecomment-(\d+)$")
EXPOSED_SCHEMA = "refute-v0519-exposed-tics-3"
PINNED = {"runner19.py": "docs/validation/v0.5.19/tools/runner19.py",
          "harness19.py": "docs/validation/v0.5.19/tools/harness19.py"}  # fmt: skip
LOCKED_FILES = {  # in the lock commit's tree; their SHA-256 go into the lock record
    "drn": f"{LOCK_DIR_REL}/captures/tess_drn.html",
    "target_lists_index": f"{LOCK_DIR_REL}/captures/target-lists-index.html",
    "zero_count": f"{LOCK_DIR_REL}/sources/caom-zero-count-2026-12-03.json",
    "exposed": f"{LOCK_DIR_REL}/exclusions/exposed.json",
    "toi": f"{LOCK_DIR_REL}/exclusions/toi.json",
    "ebs": f"{LOCK_DIR_REL}/exclusions/ebs.json",
}
CLOSE_REASONS = ("done", "harness refusal", "scorer failure", "cap reached", "product not in cache")


def launch_line(panel_sha256: str) -> str:
    """The exact first line of the maintainer's launch approval of the measurement."""
    return f"LAUNCH-V0519 {panel_sha256}"


def abandon_line(lock_commit: str) -> str:
    """The exact first line of the maintainer's decision to end a run that cannot finish."""
    return f"ABANDON-V0519 {lock_commit}"


def quality_bitmask(root: Path = ROOT) -> int:
    """Manifest R's quality bitmask (``read.quality_bitmask_value``), read from the file."""
    man = json.loads((root / MANIFEST_R).read_text(encoding="utf-8"))
    return int(man["read"]["quality_bitmask_value"])


def parse_utc(text: str) -> dt.datetime:
    if not isinstance(text, str) or not text.endswith("Z"):
        raise ValueError(f"not a UTC timestamp: {text!r}")
    return dt.datetime.fromisoformat(text[:-1] + "+00:00").astimezone(dt.UTC)


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def utc_text(t: dt.datetime) -> str:
    """Full precision (microseconds), UTC, with a ``Z``."""
    return t.astimezone(dt.UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_json(obj) -> str:
    return sha_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def is_tic(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x > 0


# --- transfers: one GET, complete or not, under a total deadline ---------------------------------


def plain_open(req, timeout):
    return urllib.request.build_opener().open(req, timeout=timeout)


def mast_open(req, timeout):
    """A product transfer: ``s3_screen``'s redirect rule (https, its closed host list, at most 5
    redirects)."""
    return sc._mast_opener([]).open(req, timeout=timeout)


def get(url: str, deadline: float, *, bound: int, opener=plain_open,
        clock: Callable[[], float] = time.monotonic) -> dict:  # fmt: skip
    """One GET. ``data`` is set only for a complete HTTP 200: a declared Content-Length equal to
    the bytes received, at most ``bound``. Each blocking socket operation is bounded by SOCKET_S,
    and the total deadline (``clock`` time) is checked before the request and before every chunk.
    Never raises for a transfer problem: ``why`` names it."""
    out = {"url": url, "status": None, "declared": None, "last_modified": None, "inbound": 0,
           "data": None, "why": None}  # fmt: skip
    buf = bytearray()
    try:
        left = deadline - clock()
        if left <= 0:
            raise TimeoutError("the total deadline passed")
        req = urllib.request.Request(url, headers=UA)
        with opener(req, timeout=min(SOCKET_S, left)) as resp:
            out["status"] = int(getattr(resp, "status", 0) or resp.getcode())
            decl = (resp.headers.get("Content-Length") or "").strip()
            out["declared"] = int(decl) if decl.isdigit() else None
            out["last_modified"] = resp.headers.get("Last-Modified")
            read = getattr(resp, "read1", None) or resp.read
            while out["declared"] is None or out["declared"] <= bound:
                if clock() >= deadline:
                    raise TimeoutError("the total deadline passed")
                chunk = read(min(CHUNK, bound + 1 - len(buf)))
                if not chunk:
                    break
                buf += chunk
                if len(buf) > bound:
                    break
    except urllib.error.HTTPError as exc:
        out["status"], out["why"] = int(exc.code), f"HTTP {exc.code}"
    except Exception as exc:  # noqa: BLE001 (any transfer problem is recorded, never consumed)
        out["why"] = f"{type(exc).__name__}: {exc}"[:200]
    out["inbound"] = len(buf)
    if out["why"] is None:
        if out["status"] != 200:
            out["why"] = f"HTTP {out['status']}"
        elif out["declared"] is None:
            out["why"] = "no declared Content-Length: completeness not shown"
        elif out["declared"] > bound or len(buf) > bound:
            out["why"] = "above the byte bound"
        elif out["declared"] != len(buf):
            out["why"] = "incomplete: the bytes differ from Content-Length"
        else:
            out["data"] = bytes(buf)
    return out


def capture(url: str, moment: dt.datetime, now: Callable[[], dt.datetime], *, getter=None,
            sleep: Callable[[float], None] = time.sleep) -> tuple[bytes | None, dict]:  # fmt: skip
    """One capture inside its window [moment, moment + CAPTURE_WINDOW_S]: up to CAPTURE_ATTEMPTS
    GETs, CAPTURE_WAIT_S apart. An attempt counts only if it starts in the window, is a complete
    HTTP 200 and its body is read before the window ends (the completion time is taken after the
    body). Returns the bytes (or None) and every attempt (URL, start and completion times at full
    precision, status, Last-Modified, bytes and SHA-256 of what was received)."""
    getter = getter or (lambda u, d: get(u, d, bound=CAPTURE_BYTES_BOUND))
    end = moment + dt.timedelta(seconds=CAPTURE_WINDOW_S)
    rec = {"url": url, "attempts": []}
    for i in range(CAPTURE_ATTEMPTS):
        t0 = now()
        if not moment <= t0 < end:
            rec["attempts"].append({"start_utc": utc_text(t0), "why": "outside the window"})
            break
        left = min(TRANSFER_S, (end - t0).total_seconds())
        r = getter(url, time.monotonic() + left)
        t1 = now()
        data = r.get("data")
        att = {"start_utc": utc_text(t0), "end_utc": utc_text(t1), "status": r.get("status"),
               "last_modified": r.get("last_modified"), "bytes": r.get("inbound"),
               "sha256": sha_bytes(data) if data is not None else None,
               "why": r.get("why")}  # fmt: skip
        if data is not None and t1 > end:
            att["why"], data = "completed after the window", None
        rec["attempts"].append(att)
        if data is not None:
            return data, rec | {"retrieved_utc": att["end_utc"], "sha256": att["sha256"],
                                "last_modified": att["last_modified"]}  # fmt: skip
        if i + 1 < CAPTURE_ATTEMPTS:
            sleep(CAPTURE_WAIT_S)
    return None, rec


# --- eligibility (the pool rule, section 2; LOCKPREP-V0519, item 2) ----------------------------


def drn_sectors(drn_html: bytes) -> set[int] | None:
    """The sectors listed in a captured release-note index; None unless the capture is complete
    (its closing ``</html>`` tag, and a row for every sector 1 to DRN_COMPLETE_THROUGH)."""
    raw = drn_html.decode("utf-8", "replace")
    if "</html>" not in raw.lower():
        return None
    text = re.sub(r"<[^>]+>", " ", raw)
    got = {int(s) for _drn, s in DRN_ROW.findall(re.sub(r"\s+", " ", html.unescape(text)))}
    return got if set(range(1, DRN_COMPLETE_THROUGH + 1)) <= got else None


def caom_request(sector: int, rights: str | None) -> dict:
    """The CAOM count of SPOC 2-minute timeseries of a sector, with ``dataRights`` ``rights``
    (``None``: no rights filter); one integer, no identifier (``lock/tools/caom_zero_count.py``)."""
    filters = [
        {"paramName": "obs_collection", "values": ["TESS"]},
        {"paramName": "dataproduct_type", "values": ["timeseries"]},
        {"paramName": "provenance_name", "values": ["SPOC"]},
    ]
    if rights is not None:
        filters.append({"paramName": "dataRights", "values": [rights]})
    filters += [
        {"paramName": "sequence_number", "values": [int(sector)]},
        {"paramName": "t_exptime", "values": [{"min": 119, "max": 121}]},
    ]
    return {"service": "Mast.Caom.Filtered", "format": "json",
            "params": {"columns": "COUNT_BIG(*)", "filters": filters}}  # fmt: skip


def caom_count_of(raw: bytes) -> int | None:
    try:
        d = json.loads(raw.decode("utf-8"))
        rows = d.get("data") or []
        n = (
            next(iter(rows[0].values()))
            if d.get("status") == "COMPLETE" and len(rows) == 1
            else None
        )
    except (ValueError, AttributeError, StopIteration, IndexError):
        return None
    return n if isinstance(n, int) and not isinstance(n, bool) and n >= 0 else None


def zero_count_ok(rec: dict, sector: int, lock_utc: str) -> str | None:
    """None if the committed pre-lock record shows zero SPOC 2-minute timeseries for ``sector``,
    with and without the rights filter, each re-derived from its stored response bytes (their
    SHA-256 checked), the request equal to ``caom_request``, HTTP 200, completed before the lock;
    otherwise why not."""
    lock_t = parse_utc(lock_utc)
    for rights in ("PUBLIC", None):
        q = [x for x in rec.get("queries") or [] if x.get("sector") == sector
             and x.get("rights") == (rights or "any")]  # fmt: skip
        if len(q) != 1:
            return f"no single {rights or 'any'} count for sector {sector}"
        q = q[0]
        raw = str(q.get("response_text", "")).encode("utf-8")
        if q.get("request") != caom_request(sector, rights) or q.get("url") != CAOM_URL:
            return f"the {rights or 'any'} count is not the locked request"
        if q.get("status") != 200 or sha_bytes(raw) != q.get("response_sha256"):
            return f"the {rights or 'any'} count's response does not check"
        try:
            done = parse_utc(q.get("completed_utc"))
        except (ValueError, TypeError):
            return f"the {rights or 'any'} count has no completion time"
        if not done < lock_t:
            return f"the {rights or 'any'} count was not completed before the lock"
        n = caom_count_of(raw)
        if n != q.get("count") or n != 0:
            return f"the {rights or 'any'} count is {n}, not zero"
    return None


def sector_eligibility(sector: int, lock_utc: str, locked_drn: set[int] | None,
                       zero_why: str | None, script: dict,
                       cutoff_utc: str = RELEASE_CUTOFF_UTC) -> dict:  # fmt: skip
    """The pool rule, section 2, under LOCKPREP-V0519 item 2. Eligible only if the locked
    release-note index parsed whole and does not list the sector, the pre-lock count is zero
    (``zero_count_ok``), and the sector's bulk script, captured complete in the release cutoff's
    window, carries a Last-Modified strictly after the lock and at or before the release cutoff
    (MAST lists the products publicly after the lock, by the cutoff). A script not found (HTTP 404
    on every attempt): not eligible (nothing released by the cutoff). Anything else missing,
    ambiguous or conflicting: unresolved."""
    out = {"sector": int(sector), "eligible": False}
    if locked_drn is None:
        return out | {"state": "unresolved", "why": "the locked release-note index has no parse"}
    if sector in locked_drn:
        return out | {"state": "not eligible", "why": "listed in the locked release-note index"}
    if zero_why is not None:
        return out | {"state": "not eligible", "why": f"no pre-lock zero count: {zero_why}"}
    atts = script.get("attempts") or []
    if script.get("sha256") is None:
        if atts and all(a.get("status") == 404 for a in atts) and len(atts) == CAPTURE_ATTEMPTS:
            return out | {"state": "not eligible", "why": "no bulk script by the cutoff (404)"}
        return out | {"state": "unresolved", "why": "the bulk script was not captured"}
    try:
        lm = dt.datetime.strptime(script.get("last_modified") or "", "%a, %d %b %Y %H:%M:%S GMT")
        lm, done = lm.replace(tzinfo=dt.UTC), parse_utc(script["retrieved_utc"])
    except (ValueError, KeyError, TypeError):
        return out | {"state": "unresolved", "why": "the bulk script has no dated Last-Modified"}
    if not lm <= done:
        return out | {"state": "unresolved", "why": "the bulk script is dated after its capture"}
    if not parse_utc(lock_utc) < lm:
        return out | {
            "state": "not eligible",
            "why": "the bulk script is dated at or before the lock",
        }
    if not lm <= parse_utc(cutoff_utc):
        return out | {"state": "not eligible", "why": "the bulk script is dated after the cutoff"}
    why = "zero before the lock; listed publicly after it, by the cutoff"
    return out | {"eligible": True, "state": "eligible", "why": why}


# --- the frame and the lookup (the pool rule, sections 3 to 5) --------------------------------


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


def exposure_exclusions(exposed: dict, lock_parent: str, record_sha: Callable[[str], str | None]
                        ) -> set[int]:  # fmt: skip
    """The pool rule, section 4.1 (LOCKPREP-V0519, item 4): the locked inventory, checked whole.
    Its schema, its provenance (run on the lock commit's parent) and every required record (read,
    nonempty, in the union) must hold. Each gap needs a disposition ``{"kind": "bounded" |
    "superset", "record": <a path in the lock commit>, "record_sha256": <that file's SHA-256>,
    "exclude_tics": [<TIC>, ...]}``: the TICs the evidenced bound or the conservative superset
    names are excluded. A gap is never assumed harmless: anything else raises ``ValueError`` (the
    frame is unresolved)."""
    if exposed.get("schema") != EXPOSED_SCHEMA:
        raise ValueError("the exposed-TIC inventory is not of the locked schema")
    if exposed.get("repository_head") != lock_parent:
        raise ValueError("the exposed-TIC inventory was not run on the lock commit's parent")
    req = exposed.get("required")
    if not isinstance(req, list) or not req or not all(
            r.get("ok") is True and r.get("missing_from_union") == 0 for r in req):  # fmt: skip
        raise ValueError("a required exposure record was not read whole into the union")
    tics, gaps = exposed.get("tics"), exposed.get("gaps")
    if not isinstance(tics, list) or not all(is_tic(t) for t in tics) or not isinstance(gaps, list):
        raise ValueError("the exposed-TIC inventory has no TIC list or no gap list")
    out = set(tics)
    for g in gaps:
        d = g.get("disposition") if isinstance(g, dict) else None
        ok = (isinstance(d, dict) and d.get("kind") in ("bounded", "superset")
              and isinstance(d.get("record"), str) and isinstance(d.get("exclude_tics"), list)
              and all(is_tic(t) for t in d["exclude_tics"])
              and d.get("record_sha256") is not None
              and record_sha(d["record"]) == d.get("record_sha256"))  # fmt: skip
        if not ok:
            raise ValueError(f"an exposure gap without an evidenced disposition: {g!r}"[:300])
        out |= set(d["exclude_tics"])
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
    """The control lookup, before the walk: every entry names its own TIC and assigned sector,
    and every sector with assigned TICs has a lookup that names at least (1 - LOOKUP_MISSING_MAX)
    of them; otherwise ``WalkStop`` (a broken index never becomes a series of missing products)."""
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
    writer at a time: ``lock`` is created exclusively and removed by ``close``; a lock left by a
    crash is never recovered by code (the run stops for the maintainer)."""

    def __init__(self, path: Path, header: dict, lock: Path) -> None:
        self.path, self.lock = path, lock
        lock.parent.mkdir(parents=True, exist_ok=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
        except FileExistsError as exc:
            raise JournalError(f"{lock.name} exists: another writer, or a crash") from exc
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
    """A cap stop when the next step could take any resource above CAP_STOP_FRACTION of its cap."""
    for k, cap in caps.items():
        if used.get(k, 0) + next_cost.get(k, 0) > CAP_STOP_FRACTION * cap:
            return f"cap reached: {k} would pass {CAP_STOP_FRACTION:.0%} of {cap:g}"
    return None


OUTCOMES = {"position", "stop", "rows", "refused", "failed"}


def journal_usage(recs: list[dict]) -> dict:
    """The resources of one journal, each counted once: the actual use of every outcome record,
    and the reservation of an attempt (``begin``, ``start``) whose outcome was never written."""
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
    ``stop`` may also stand alone), and at most one ``finished``, last."""
    if not recs or recs[0].get("kind") != "header":
        raise JournalError("the walk journal has no header")
    begun = None
    for i, r in enumerate(recs[1:], 2):
        k = r.get("kind")
        if k == "finished" and i != len(recs):
            raise JournalError("a record follows the finished walk")
        if k == "begin":
            if begun is not None:
                raise JournalError(f"two begin records without an outcome (line {i})")
            begun = r.get("tic")
        elif k == "position":
            if begun != r.get("tic"):
                raise JournalError(f"position {r.get('position')} has no begin record")
            begun = None
        elif k == "stop":
            begun = None
        elif k != "finished":
            raise JournalError(f"an unknown walk record kind {k!r}")


# --- L4: the walk's reader ----------------------------------------------------------------------


def product_failure(data: bytes, tic: int, sector: int) -> str | None:
    """The locked product validation of complete FITS bytes: None if valid, else the positive
    failure (not a readable FITS file; a CHECKSUM or DATASUM that does not verify; no light-curve
    table with TIME, PDCSAP_FLUX, PDCSAP_FLUX_ERR and QUALITY; a primary header whose TICID and
    SECTOR are not the assigned TIC and sector)."""
    from astropy.io import fits  # noqa: PLC0415

    try:
        with fits.open(io.BytesIO(data), memmap=False) as hdul:
            for i, hdu in enumerate(hdul):
                if "CHECKSUM" in hdu.header and hdu.verify_checksum() == 0:
                    return f"checksum failure (HDU {i})"
                if "DATASUM" in hdu.header and hdu.verify_datasum() == 0:
                    return f"datasum failure (HDU {i})"
            ident = (hdul[0].header.get("TICID"), hdul[0].header.get("SECTOR"))
            if len(hdul) < 2 or not isinstance(hdul[1], fits.BinTableHDU) or hdul[1].data is None:
                return "no light-curve table"
            missing = [c for c in LC_COLUMNS if c not in hdul[1].columns.names]
            if missing:
                return f"light-curve table without {', '.join(missing)}"
    except Exception as exc:  # noqa: BLE001 (FITS bytes that do not open are a named failure)
        return f"not a readable FITS file ({type(exc).__name__})"
    try:
        if (int(ident[0]), int(ident[1])) != (int(tic), int(sector)):
            raise ValueError
    except (TypeError, ValueError):
        return f"the product names TIC {ident[0]} sector {ident[1]}"
    return None


class WalkReader:
    """``read_class`` and ``cutoff_reached`` for ``harness19.walk``, with a durable journal."""

    def __init__(self, *, order: list[int], assigned: dict[int, int], lookup: dict[int, dict],
                 seed: str, journal: Path, lock: Path, lc_dir: Path, bitmask: int,
                 walk_cutoff_utc: str, now: Callable[[], dt.datetime], getter=None,
                 sleep=time.sleep, used_before: dict | None = None,
                 batch_seconds: float = BATCH_SECONDS, clock=time.monotonic,
                 cpu=time.process_time, validate=product_failure) -> None:  # fmt: skip
        self.order, self.assigned, self.lookup = list(order), dict(assigned), lookup
        self.lc_dir, self.bitmask = lc_dir, int(bitmask)
        self.cutoff = parse_utc(walk_cutoff_utc)
        self.now, self.sleep, self.clock, self.cpu = now, sleep, clock, cpu
        self.getter = getter or (lambda u, d: get(u, d, bound=sc.PRODUCT_BYTES_BOUND,
                                                  opener=mast_open, clock=clock))  # fmt: skip
        self.validate = validate
        self.batch_end = clock() + batch_seconds
        if sorted(self.order) != sorted(self.assigned) or len(set(self.order)) != len(self.order):
            raise ValueError("the order is not the frame's TICs, each once")
        self.lookup_check = validate_lookup(self.assigned, lookup)
        header = {"kind": "header", "schema": SCHEMA, "measurement": h.MEASUREMENT_ID,
                  "path": PATH, "seed": seed, "order_sha256": sha_json(self.order),
                  "assigned_sha256": sha_json(sorted(self.assigned.items())),
                  "lookup_sha256": sha_json({str(k): sorted(v.items()) for k, v in
                                             sorted(lookup.items())}),
                  "bitmask": self.bitmask, "walk_cutoff_utc": walk_cutoff_utc}  # fmt: skip
        self.journal = Journal(journal, header, lock)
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
        self.inbound = 0
        self.attempts: list[dict] = []

    def cutoff_reached(self) -> bool:
        if self.calls < len(self.positions):
            return False  # a journaled position is replayed, whatever the time
        return self.now() >= self.cutoff

    def _left(self) -> float:
        """Seconds left before the walk cutoff and the batch end, whichever is first."""
        return min((self.cutoff - self.now()).total_seconds(), self.batch_end - self.clock())

    def _guard(self, wait_s: float = 0.0) -> float:
        """Before a transfer or a wait: the cutoff, the batch end and the caps. Returns the
        transfer's total deadline (``clock`` time)."""
        left = self._left() - wait_s
        if left <= SOCKET_S:
            raise h.WalkStop("the walk cutoff or the batch end is too near (a pause)")
        cost = {"download_bytes": self.inbound + sc.PRODUCT_BYTES_BOUND,
                "disk_bytes": sc.PRODUCT_BYTES_BOUND, "cpu_s": WALK_CPU_RESERVE_S}  # fmt: skip
        why = check_caps(self.used, cost)
        if why:
            raise h.WalkStop(why)
        return self.clock() + wait_s + min(TRANSFER_S, left - SOCKET_S)

    def _stop(self, tic: int, reason: str, c0: float) -> None:
        took = round(self.cpu() - c0, 6)
        self.journal.append({"kind": "stop", "tic": tic, "reason": reason,
                             "inbound": self.inbound, "attempts": self.attempts, "cpu_s": took,
                             "utc": utc_text(self.now())})  # fmt: skip
        self.used["download_bytes"] = self.used.get("download_bytes", 0) + self.inbound
        self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + took

    def read_class(self, tic: int) -> dict:
        pos = self.calls + 1
        if pos <= len(self.positions):
            r = self.positions[pos - 1]
            if r["tic"] != tic:
                raise h.WalkStop(f"journal position {pos} is TIC {r['tic']}, the walk asks {tic}")
            self.calls += 1
            return {"class": r["class"], "A": r["A"], "reason": r["reason"]}
        stops = sum(1 for r in self.journal.recs if r.get("kind") == "stop" and r.get("tic") == tic)
        if stops >= STOPS_PER_TIC:
            raise h.WalkStop(f"position {pos} (TIC {tic}) stopped {stops} times: the retry limit; "
                             "the walk stops for the maintainer")  # fmt: skip
        self.inbound, self.attempts = 0, []
        c0 = self.cpu()
        self._guard()  # a pause here writes nothing
        reserved = {"cpu_s": WALK_CPU_RESERVE_S,
                    "download_bytes": FETCH_ATTEMPTS * sc.PRODUCT_BYTES_BOUND}  # fmt: skip
        self.journal.append({"kind": "begin", "tic": tic, "utc": utc_text(self.now()),
                             "reserved": reserved})  # fmt: skip
        try:
            entry = self._read_new(tic)
            t_end = self.now()  # one reading: the cutoff test and the position's time
            if t_end >= self.cutoff:
                raise h.WalkStop("the walk-completion cutoff passed during the read")
            if self.clock() >= self.batch_end:
                raise h.WalkStop("the batch end passed during the read (a pause)")
            if entry["class"] is None and str(entry["reason"]).startswith("unreadable"):
                tail = self.positions[-(FAILURE_STREAK_STOP - 1) :]
                if len(tail) == FAILURE_STREAK_STOP - 1 and all(
                        str(r["reason"]).startswith("unreadable") for r in tail):  # fmt: skip
                    raise h.WalkStop(f"{FAILURE_STREAK_STOP} consecutive unreadable products")
        except Exception as exc:  # noqa: BLE001 (L4: anything not named stops the walk)
            stop = exc if isinstance(exc, h.WalkStop) else h.WalkStop(
                f"runner defect: {type(exc).__name__}: {exc}")  # fmt: skip
            self._stop(tic, str(stop), c0)
            raise stop from exc
        entry |= {"kind": "position", "position": pos, "tic": tic, "inbound": self.inbound,
                  "attempts": self.attempts, "cpu_s": round(self.cpu() - c0, 6),
                  "utc": utc_text(t_end)}  # fmt: skip
        self.journal.append(entry)
        self.positions.append(entry)
        self.used["download_bytes"] = self.used.get("download_bytes", 0) + entry["inbound"]
        self.used["cpu_s"] = self.used.get("cpu_s", 0.0) + entry["cpu_s"]
        self.calls += 1
        return {"class": entry["class"], "A": entry["A"], "reason": entry["reason"]}

    def _fetch(self, file: str) -> bytes:
        """The locked attempts; the bytes of the first complete HTTP 200 that starts as a FITS
        file. Anything else on every attempt (any status, a timeout, a partial body, an error or
        HTML page) is a stop: no position is consumed."""
        for i in range(FETCH_ATTEMPTS):
            deadline = self._guard()
            r = self.getter(sc.MAST + file, deadline)
            self.inbound += int(r.get("inbound") or 0)
            data = r.get("data")
            why = r.get("why") or (None if data and data.startswith(FITS_MAGIC)
                                   else "a complete 200 that is not FITS")  # fmt: skip
            self.attempts.append({"file": file, "status": r.get("status"),
                                  "declared": r.get("declared"), "bytes": r.get("inbound"),
                                  "sha256": sha_bytes(data) if data is not None else None,
                                  "why": why})  # fmt: skip
            if why is None:
                return data
            if i + 1 < FETCH_ATTEMPTS:
                self._guard(FETCH_WAITS_S[i])
                self.sleep(FETCH_WAITS_S[i])
        raise h.WalkStop(f"no complete FITS response for {file} in {FETCH_ATTEMPTS} attempts")

    def _read_new(self, tic: int) -> dict:
        sector = self.assigned[tic]
        base = {"sector": sector, "file": None, "sha256": None, "class": None, "A": None}
        file = (self.lookup.get(sector) or {}).get(tic)
        if file is None:
            return base | {"reason": "missing product: the validated lookup lists none"}
        base["file"] = file
        data = self._fetch(file)
        sha = sha_bytes(data)
        self.lc_dir.mkdir(parents=True, exist_ok=True)
        dest = self.lc_dir / f"{sha}.fits"
        if not dest.is_file():
            dest.write_bytes(data)
            self.used["disk_bytes"] = self.used.get("disk_bytes", 0) + len(data)
        if sha_bytes(dest.read_bytes()) != sha:
            raise h.WalkStop(f"cache integrity: {dest.name}")
        base["sha256"] = sha
        failure = self.validate(data, tic, sector)
        if failure is not None:
            return base | {"reason": f"unreadable product: {failure}"}
        t, f, s = h.curve_from_product(data, self.bitmask)
        got = h.classify_curve(t, f, s)
        return base | {"class": got["class"], "A": got["A"], "reason": got["reason"]}


def run_walk(reader: WalkReader) -> dict:
    """The walk under Path 2 on the header-bound order, resumable. A ``WalkStop`` propagates (the
    walk is not finished). The finished walk must equal its journal; its ``finished`` record is
    written once, and an existing one must equal the replayed stop and admissions."""
    try:
        res = h.walk(reader.order, reader.read_class, PATH, reader.cutoff_reached)
        if [(e["tic"], e["class"]) for e in res["log"]] != [
                (r["tic"], r["class"]) for r in reader.positions]:  # fmt: skip
            raise JournalError("the finished walk and its journal differ")
        fin = [r for r in reader.journal.recs if r.get("kind") == "finished"]
        want = {"stop": res["stop"], "admitted": res["admitted"]}
        if fin and {k: fin[0].get(k) for k in want} != want:
            raise JournalError("the journal's finished record is not the replayed walk")
        if not fin:
            reader.journal.append({"kind": "finished"} | want)
        res["journal_sha256"] = reader.journal.last
        return res
    finally:
        reader.journal.close()


def replay_walk(order: list[int], recs: list[dict]) -> dict:
    """The finished walk re-derived from its journal alone (no read): ``harness19.walk`` on the
    order with the journaled classes; the cutoff is reached after the last position only if the
    ``finished`` record says so. It must equal the ``finished`` record (``JournalError``)."""
    check_walk_journal(recs)
    fin = [r for r in recs if r.get("kind") == "finished"]
    if len(fin) != 1:
        raise JournalError("the walk journal has no finished record")
    positions = [r for r in recs if r.get("kind") == "position"]
    calls = [0]

    def read(tic: int) -> dict:
        i = calls[0]
        if i >= len(positions) or positions[i]["tic"] != tic or positions[i]["position"] != i + 1:
            raise h.WalkStop(f"the journal does not hold position {i + 1} (TIC {tic})")
        calls[0] += 1
        r = positions[i]
        return {"class": r["class"], "A": r["A"], "reason": r["reason"]}

    def cut() -> bool:
        return calls[0] >= len(positions) and fin[0].get("stop") == "walk-completion cutoff"

    try:
        res = h.walk(order, read, PATH, cut)
    except h.WalkStop as exc:
        raise JournalError(str(exc)) from exc
    if calls[0] != len(positions) or {"stop": res["stop"], "admitted": res["admitted"]} != {
            "stop": fin[0].get("stop"), "admitted": fin[0].get("admitted")}:  # fmt: skip
        raise JournalError("the replayed walk is not the journal's finished record")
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


def measure_header(panel: dict, lock_commit: str) -> dict:
    return {"kind": "header", "schema": SCHEMA, "panel_sha256": sha_json(panel),
            "lock_commit": lock_commit}  # fmt: skip


def score_panel(panel: dict, journal: Path, lock: Path, lc_dir: Path, scorer: Callable, *,
                lock_commit: str, used_before: dict, cpu=time.process_time,
                now: Callable[[], dt.datetime] = utc_now) -> str:  # fmt: skip
    """The one attempt (LOCKPREP-V0519, item 3), in one batch: the journal must hold its header
    only. Each star, quiet first, gets a start record, then its rows (with ``metrics.v`` of each
    F1 call, L7) or its refusal or failure. The journal ends with exactly one ``closed`` record
    whose reason is one of CLOSE_REASONS. Returns that reason; nothing is ever scored again."""
    j = Journal(journal, measure_header(panel, lock_commit), lock)
    try:
        if len(j.recs) != 1:
            raise JournalError(
                "the measurement journal holds more than its header: no second start"
            )
        used = dict(used_before)

        def close(reason: str, detail: str = "") -> str:
            j.append({"kind": "closed", "reason": reason, "detail": detail[:300],
                      "utc": utc_text(now())})  # fmt: skip
            return reason

        for star in panel["stars"]:
            tic = star["tic"]
            why = check_caps(used, {"cpu_s": MEASURE_CPU_RESERVE_S})
            if why:
                return close("cap reached", why)
            try:
                data = product_bytes(lc_dir, star["product_sha256"])
            except (OSError, h.HarnessRefused) as exc:
                return close("product not in cache", f"TIC {tic}: {exc}")
            j.append({"kind": "start", "tic": tic, "utc": utc_text(now()),
                      "reserved": {"cpu_s": MEASURE_CPU_RESERVE_S}})  # fmt: skip
            vs: list = []

            def keep_v(*a, _vs=vs, **k):
                rec = scorer(*a, **k)
                _vs.append((rec.get("metrics") or {}).get("v"))
                return rec

            c0 = cpu()
            try:
                t, f, s = h.curve_from_product(data, int(panel["bitmask"]))
                rows = h.score_star(t, f, s, star["sector"], star["manifest"], keep_v)
                cells = planned_cells(star)
                if len(vs) != len(cells):
                    raise JournalError(f"TIC {tic}: {len(vs)} scorer calls for {len(cells)} cells")
            except h.HarnessRefused as exc:
                j.append({"kind": "refused", "tic": tic, "reason": str(exc),
                          "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
                return close("harness refusal", f"TIC {tic}: {exc}")
            except Exception as exc:  # noqa: BLE001 (recorded, then the attempt is closed)
                j.append({"kind": "failed", "tic": tic, "reason": f"{type(exc).__name__}: {exc}",
                          "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
                return close("scorer failure", f"TIC {tic}: {type(exc).__name__}")
            v = [{"slot": sl, "arm": arm, "v": x} for (sl, arm), x in zip(cells, vs, strict=True)]
            took = round(cpu() - c0, 6)
            j.append({"kind": "rows", "tic": tic, "rows": rows, "v": v, "cpu_s": took})
            used["cpu_s"] = used.get("cpu_s", 0.0) + took
        return close("done")
    finally:
        j.close()


def verified_records(panel: dict, recs: list[dict]) -> dict[int, dict]:
    """Every star's verified outcome from a measurement journal: the header binds the panel; a
    start precedes its star's rows, refusal or failure; each TIC is a panel member started at
    most once; a rows record holds the 40 distinct planned (slot, arm) rows; at most one
    ``closed`` record, last, with an enumerated reason. Refuses otherwise."""
    if (not recs or recs[0].get("kind") != "header"
            or recs[0].get("panel_sha256") != sha_json(panel)):  # fmt: skip
        raise JournalError("the measurement journal is not this panel's")
    members = {s["tic"] for s in panel["stars"]}
    want = {(sl, arm) for sl in range(h.M) for arm in h.ARMS}
    out: dict[int, dict] = {}
    ended = False
    for i, r in enumerate(recs[1:], 2):
        k, tic = r.get("kind"), r.get("tic")
        if k == "closed":
            if i != len(recs) or r.get("reason") not in CLOSE_REASONS:
                raise JournalError("the closure is not one enumerated record, last")
            continue
        if ended:
            raise JournalError("a record follows a refusal or a failure other than the closure")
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
                st[k], ended = True, True
                continue
            cells = [(x["slot"], x["arm"]) for x in r["rows"]]
            if len(cells) != len(want) or set(cells) != want:
                raise JournalError(f"TIC {tic}: the rows are not the 40 planned cells")
            st["rows"] = r["rows"]
        else:
            raise JournalError(f"an unknown record kind {k!r}")
    return out


def measurement_state(panel: dict, recs: list[dict], started: bool) -> str:
    """The deterministic measurement status (L4; scope: every admitted star, locked). ``not
    run``: no pushed start record. ``complete``: the journal is verified and closed ``done``, and
    every panel star has its verified rows. ``interrupted``: started otherwise (no journal, no
    closure, any other closure, a missing star): the batch did not complete or local state was
    lost; nothing is ever rescored."""
    if not started:
        return "not run"
    if not recs:
        return "interrupted"
    got = verified_records(panel, recs)
    if recs[-1].get("kind") != "closed" or recs[-1].get("reason") != "done":
        return "interrupted"
    ok = all((got.get(s["tic"]) or {}).get("rows") is not None for s in panel["stars"])
    return "complete" if ok else "interrupted"


def final_decision(panel: dict | None, recs: list[dict], started: bool, upstream=()) -> dict:
    """``decide`` under Path 2. No finished walk (``panel`` None) gives ``results`` None. Every
    admitted TIC of the panel is passed, with empty rows where it has no verified rows."""
    if panel is None:
        return h.decide(None, PATH, "not run", upstream)
    state = measurement_state(panel, recs, started)
    got = verified_records(panel, recs) if recs else {}
    results = {"quiet": [], "active": []}
    for s in panel["stars"]:
        rows = (got.get(s["tic"]) or {}).get("rows")
        results[s["class"]].append({"tic": s["tic"], "rows": list(rows or [])})
    return h.decide(results, PATH, state, upstream) | {
        "measurement_state": state,
        "self_check_rows": self_check_rows(recs),
        "v_over_sigma_ref": v_ratios(panel, recs),
    }


def self_check_rows(recs: list[dict]) -> int:
    """L8: rows whose reason starts with "self-check:" (reported apart)."""
    return sum(1 for r in recs if r.get("kind") == "rows" for row in r["rows"]
               if str(row.get("reason") or "").startswith("self-check:"))  # fmt: skip


def v_ratios(panel: dict, recs: list[dict]) -> list[dict]:
    """L7, descriptive, after the gates are counted: sqrt(V) / sigma_ref per scored cell of the
    completed stars only (a ``rows`` record), from the saved ``metrics.v`` of the same F1 call and
    the frozen sigma_ref (no rescoring)."""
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

PREVIOUS = {"eligibility": "lock-record", "frame": "eligibility", "order": "frame",
            "walk": "order", "panel": "walk", "measure-start": "panel"}  # fmt: skip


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
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], cwd=root,  # noqa: S603, S607
                      capture_output=True, check=False).returncode != 0:  # fmt: skip
        raise StepRefused(f"{rel}: commit {commit} is not pushed")
    return {"path": rel, "commit": commit}


def ever_committed(root: Path, rel: str) -> bool:
    return bool(git_out(root, "log", "-1", "--format=%H", "--", rel))


def git_publish(root: Path, paths: list[str], message: str) -> str:
    """Commit ``paths`` through ``scripts/commit_checked.py`` (an order proof, no test job) and
    push to ``main``; the commit must then be an ancestor of ``origin/main``."""
    git_out(root, "add", "--", *paths)
    staged = subprocess.run(["git", "diff", "--cached", "--quiet", "--", *paths], cwd=root,  # noqa: S603, S607
                            check=False).returncode != 0  # fmt: skip
    if not staged:  # nothing new: it must already be pushed
        head = git_out(root, "log", "-1", "--format=%H", "--", *paths)
        git_out(root, "merge-base", "--is-ancestor", head, "origin/main")
        return head
    msg = root / RUN_DIR_REL / "commit-message.txt"
    msg.parent.mkdir(parents=True, exist_ok=True)
    msg.write_text(f"{message}\n\nCI: order-proof\n", encoding="utf-8", newline="\n")
    r = subprocess.run([sys.executable, "scripts/commit_checked.py", "-F", str(msg)], cwd=root,  # noqa: S603
                       capture_output=True, text=True, check=False)  # fmt: skip
    if r.returncode != 0:
        raise StepRefused(f"commit refused: {r.stdout.strip()} {r.stderr.strip()}"[:500])
    git_out(root, "push", "origin", "HEAD:main")
    head = git_out(root, "rev-parse", "HEAD")
    git_out(root, "fetch", "origin", "main")
    git_out(root, "merge-base", "--is-ancestor", head, "origin/main")
    return head


def push_record(commit: str, runs: list[dict], repository: str = REPOSITORY,
                workflow: str = WORKFLOW) -> dict:  # fmt: skip
    """The witness of a pushed commit: the ``created_at`` of the one ``ci.yml`` push run of that
    exact commit in this repository (a re-run keeps its id and ``created_at``)."""
    mine = [r for r in runs if r.get("path") == workflow and r.get("event") == "push"]
    if len({r.get("id") for r in mine}) != 1:
        raise StepRefused(f"{len(mine)} push runs of {workflow} for {commit}; one is needed")
    r = mine[0]
    names = ((r.get("repository") or {}).get("full_name"),
             (r.get("head_repository") or {}).get("full_name"))  # fmt: skip
    if r.get("head_sha") != commit or names != (repository, repository):
        raise StepRefused("the push run is not this commit's in this repository")
    parse_utc(r.get("created_at"))
    return {"commit": commit, "run_id": int(r["id"]), "head_sha": r["head_sha"],
            "run_attempt": int(r["run_attempt"]), "timestamp_utc": r["created_at"]}  # fmt: skip


def github_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA | {"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310
        return json.loads(r.read().decode("utf-8"))


def verify_approval(url: str, first_line: str, get_json=github_json) -> dict:
    """The maintainer's decision, through the GitHub API: an issue comment on #218 by
    ``klucilla``, never edited (``updated_at`` equals ``created_at``), whose first line is exactly
    ``first_line``. Returns its record (with the body's SHA-256)."""
    m = COMMENT_URL.match(str(url))
    if not m:
        raise StepRefused(f"not a comment URL of #{ISSUE}: {url!r}")
    c = get_json(f"https://api.github.com/repos/{REPOSITORY}/issues/comments/{m.group(1)}")
    body = c.get("body") or ""
    lines = body.splitlines()
    if ((c.get("user") or {}).get("login") != APPROVER
            or not str(c.get("issue_url", "")).endswith(f"/repos/{REPOSITORY}/issues/{ISSUE}")
            or c.get("created_at") is None or c.get("updated_at") != c.get("created_at")
            or not lines or lines[0] != first_line):  # fmt: skip
        raise StepRefused(f"{url} is not the maintainer's unedited '{first_line}'")
    return {"url": url, "id": int(m.group(1)), "created_at": c["created_at"],
            "body_sha256": sha_bytes(body.encode("utf-8"))}  # fmt: skip


def lock_tree_code_hash(root: Path, commit: str) -> str:
    """The ``refute-code-1`` code hash of ``src/``, ``pyproject.toml`` and ``uv.lock`` as they are
    in the commit's tree (not the working tree), with the same exclusions and text normalization
    as ``refute.core.codehash.compute_code_hash``."""
    from refute.core.codehash import _is_excluded  # noqa: PLC0415
    from refute.core.hashing import is_text, normalize_newlines  # noqa: PLC0415

    names = git_out(root, "ls-tree", "-r", "--name-only", commit, "--", "src",
                    "pyproject.toml", "uv.lock").splitlines()  # fmt: skip
    entries = []
    for rel in names:
        if not (rel.startswith("src/") or rel in ("pyproject.toml", "uv.lock")):
            continue
        if _is_excluded(Path(rel)):
            continue
        data = subprocess.run(["git", "cat-file", "blob", f"{commit}:{rel}"], cwd=root,  # noqa: S603, S607
                              capture_output=True, check=True).stdout  # fmt: skip
        if is_text(data):
            data = normalize_newlines(data)
        entries.append((rel, sha_bytes(data)))
    entries.sort()
    return sha_bytes("".join(f"{d}  {r}\n" for r, d in entries).encode("utf-8"))


def working_code_hash(root: Path) -> str:
    from refute.core.codehash import compute_code_hash  # noqa: PLC0415

    return compute_code_hash(root).sha256


class Run:
    """The run's fixed places: committed steps and journals under RUN_DOC_REL; products, raw
    captures and writer locks under RUN_DIR_REL. Injectable for tests: ``evidence`` (a file
    committed and pushed), ``publish`` (commit and push), ``get_json`` (the GitHub API),
    ``code_hash`` (the working tree's) and ``tree_hash`` (a commit's)."""

    def __init__(self, root: Path = ROOT, *, evidence=None, publish=None, get_json=github_json,
                 now: Callable[[], dt.datetime] = utc_now, code_hash=None, tree_hash=None,
                 committed=None, parent=None, ancestor=None):  # fmt: skip
        self.root = Path(root)
        self.cache = self.root / RUN_DIR_REL
        self.evidence = evidence or (lambda rel, at=None: git_evidence(self.root, rel, at))
        self.publish = publish or (lambda paths, msg: git_publish(self.root, paths, msg))
        self.get_json, self.now = get_json, now
        self.code_hash = code_hash or (lambda: working_code_hash(self.root))
        self.tree_hash = tree_hash or (lambda c: lock_tree_code_hash(self.root, c))
        self.committed = committed or (lambda rel: ever_committed(self.root, rel))
        self.parent = parent or (lambda c: git_out(self.root, "rev-parse", f"{c}^"))
        self.ancestor = ancestor or (lambda a, b: subprocess.run(  # noqa: S603, S607
            ["git", "merge-base", "--is-ancestor", a, b], cwd=self.root, capture_output=True,
            check=False).returncode == 0)  # fmt: skip

    def path(self, rel: str) -> Path:
        return self.root / rel

    def rel(self, step: str) -> str:
        return f"{RUN_DOC_REL}/{step}.json"

    def exists(self, step: str) -> bool:
        return (self.root / self.rel(step)).is_file()

    def lock(self) -> dict:
        """The committed lock record, after checking that the running runner, the harness and
        the working tree's code hash are the ones pinned at the lock (else TAMPERED)."""
        lock = self.load("lock-record")
        for name, rel in PINNED.items():
            if sha_bytes((self.root / rel).read_bytes()) != lock["pins"][name]:
                raise StepRefused(f"{rel} is not the file pinned at the lock (TAMPERED)")
        if self.code_hash() != lock["pins"]["code_hash"]:
            raise StepRefused("the working tree's code hash is not the lock tree's (TAMPERED)")
        return lock

    def final(self) -> None:
        if self.exists("results"):
            raise StepRefused("the results are written: nothing runs after them")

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
        want = PREVIOUS.get(step)
        prev = art.get("prev")
        if want is not None and (prev or {}).get("step") != want:
            raise StepRefused(f"{rel} does not follow {want}")
        if prev is not None and prev != {"step": prev.get("step"),
                                         "sha256": self.load(prev["step"])["_sha256"]}:  # fmt: skip
            raise StepRefused(f"{rel} is not bound to the committed {prev.get('step')}")
        return art | {"_sha256": sha_bytes(raw), "_commit": ev["commit"]}

    def write(self, step: str, body: dict, prev: str | None = None, also: tuple = ()) -> dict:
        """Write a step once (never rewritten), bound to its committed predecessor, then commit
        and push it (with ``also``, more paths)."""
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
        self.publish([rel, *also], f"v0.5.19 run: {step} (#218, #224)")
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

    def kept(self, sha: str) -> bytes:
        data = (self.cache / "captures" / sha).read_bytes()
        if sha_bytes(data) != sha:
            raise StepRefused(f"the kept capture {sha} does not check")
        return data

    def journal_state(self, name: str) -> None:
        """A run journal is either never committed and absent, or equal to its last committed,
        pushed blob: lost or rolled-back state is a stop for the maintainer."""
        rel = f"{RUN_DOC_REL}/{name}"
        if not self.committed(rel):
            if (self.root / rel).exists():
                raise h.WalkStop(f"{rel} exists but was never committed: stop for the maintainer")
            return
        try:
            self.evidence(rel)
        except StepRefused as exc:
            raise h.WalkStop(f"{rel} is lost or differs from its pushed record ({exc}): stop "
                             "for the maintainer") from exc  # fmt: skip


def step_lock_record(run: Run, lock_commit: str) -> dict:
    """After the lock is pushed, before any TIC is ranked: the lock timestamp (the lock commit's
    push run), the locked files' SHA-256, the pins (the runner and the harness as committed in the
    lock, and the lock tree's code hash) and the seed (``harness19.pool_seed``)."""
    from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

    rec = push_record(lock_commit, fetch_push_runs(REPOSITORY, lock_commit, run.get_json))
    files, pins = {}, {}
    for name, rel in LOCKED_FILES.items():
        run.evidence(rel, at=lock_commit)
        files[name] = sha_bytes((run.root / rel).read_bytes())
    for name, rel in PINNED.items():
        run.evidence(rel, at=lock_commit)
        pins[name] = sha_bytes((run.root / rel).read_bytes())
    pins["code_hash"] = run.tree_hash(lock_commit)
    rec = {"lock_commit": lock_commit, "lock_parent": run.parent(lock_commit),
           "run_id": rec["run_id"], "head_sha": rec["head_sha"], "run_attempt": rec["run_attempt"],
           "timestamp_utc": rec["timestamp_utc"]}  # fmt: skip
    return run.write("lock-record", rec | {"locked_files": files, "pins": pins,
                                           "seed": h.pool_seed(lock_commit)})  # fmt: skip


def _in_window(run: Run) -> dt.datetime:
    moment = parse_utc(RELEASE_CUTOFF_UTC)
    t = run.now()
    if not moment <= t < moment + dt.timedelta(seconds=CAPTURE_WINDOW_S):
        raise StepRefused(f"{utc_text(t)} is outside the release cutoff's capture window")
    return moment


def step_eligibility(run: Run, getter=None, sleep=time.sleep) -> dict:
    """At the release cutoff, before any TIC is extracted: each priority sector's state, from the
    locked index, the locked pre-lock count and the captured bulk script (kept by SHA-256, not
    parsed here)."""
    run.final()
    lock = run.lock()
    moment = _in_window(run)
    drn = drn_sectors(run.locked(lock, "drn"))
    zero = json.loads(run.locked(lock, "zero_count"))
    out = []
    for s in SECTOR_PRIORITY:
        data, rec = capture(LC_SCRIPT_URL.format(sector=s), moment, run.now, getter=getter,
                            sleep=sleep)  # fmt: skip
        if data is not None:
            run.keep(data)
        zwhy = zero_count_ok(zero, s, lock["timestamp_utc"])
        out.append(sector_eligibility(s, lock["timestamp_utc"], drn, zwhy, rec) | {"script": rec})
    return run.write(
        "eligibility", {"sectors": out, "eligible": [r["sector"] for r in out if r["eligible"]]}
    )


def step_frame(run: Run, getter=None, sleep=time.sleep) -> dict:
    """At the release cutoff, inside the capture window, after the eligibility is pushed: the
    target-list captures, the exclusions, the frame (``harness19.build_frame``) and the validated
    lookup from the bulk scripts the eligibility kept. Anything that cannot be frozen leaves the
    frame unresolved."""
    run.final()
    lock, el = run.lock(), run.load("eligibility")
    moment = _in_window(run)
    sectors = [s for s in SECTOR_PRIORITY if s in el["eligible"]]
    caps: dict = {}

    def unresolved(why: str) -> dict:
        return run.write("frame", {"state": "unresolved", "why": why, "captures": caps})

    if not sectors:
        return unresolved("no eligible sector")

    def grab(name: str, url: str) -> bytes | None:
        data, rec = capture(url, moment, run.now, getter=getter, sleep=sleep)
        caps[name] = rec
        if data is not None:
            run.keep(data)
        return data

    index = grab("target_lists_index", TARGET_LISTS_INDEX_URL)
    if index is None:
        return unresolved("the target-lists index was not captured")
    versions = list_versions(index)
    lists = {}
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
    try:
        for name in ("toi", "ebs"):
            excluded |= {h.canonical_tic(t) for t in json.loads(run.locked(lock, name))["tics"]}

        def record_sha(rel: str) -> str | None:
            run.evidence(rel, at=lock["lock_commit"])
            return sha_bytes((run.root / rel).read_bytes())

        excluded |= exposure_exclusions(json.loads(run.locked(lock, "exposed")),
                                        lock["lock_parent"], record_sha)  # fmt: skip
    except (ValueError, KeyError, TypeError, StepRefused) as exc:
        return unresolved(f"the exclusions do not check: {exc}")
    fr = h.build_frame(lists, sectors, excluded)
    assigned = fr["assigned"]
    by_sector = {r["sector"]: r for r in el["sectors"]}
    mine = {}
    for s in sectors:
        lookup = lc_lookup(run.kept(by_sector[s]["script"]["sha256"]), s)
        mine[s] = {t: lookup[t] for t, a in assigned.items() if a == s and t in lookup}
    try:
        check = validate_lookup(assigned, mine)
    except h.WalkStop as exc:
        return unresolved(str(exc))
    return run.write("frame", {
        "state": "resolved", "sectors": sectors, "captures": caps, "counts": fr["counts"],
        "lookup_check": check, "assigned": sorted([t, s] for t, s in assigned.items()),
        "lookup": {str(s): {str(t): f for t, f in sorted(m.items())} for s, m in mine.items()},
    })  # fmt: skip


def frame_inputs(fr: dict) -> tuple[dict[int, int], dict[int, dict]]:
    assigned = {int(t): int(s) for t, s in fr["assigned"]}
    lookup = {int(s): {int(t): f for t, f in m.items()} for s, m in fr["lookup"].items()}
    return assigned, lookup


def step_order(run: Run) -> dict:
    """After the frame and the seed are pushed: the walk order (``harness19.walk_order``)."""
    run.final()
    lock, fr = run.lock(), run.load("frame")
    if fr["state"] != "resolved":
        raise StepRefused(f"the frame is {fr['state']}: nothing to order")
    order = h.walk_order(lock["seed"], [t for t, _s in fr["assigned"]])
    return run.write("order", {"seed": lock["seed"], "order": order})


WALK_JOURNAL = "walk.jsonl"
MEASURE_JOURNAL = "measure.jsonl"


def step_walk(run: Run, **kw) -> dict:
    """One walk batch. Before it, the walk journal must be its pushed record (or absent and never
    committed). After it (a pause, a stop or the finished walk) the journal is committed and
    pushed; the finished walk is also written as the ``walk`` step."""
    run.final()
    if run.exists("walk"):
        raise StepRefused("the walk is finished")
    lock, fr, o = run.lock(), run.load("frame"), run.load("order")
    jrel = f"{RUN_DOC_REL}/{WALK_JOURNAL}"
    try:
        run.journal_state(WALK_JOURNAL)
        assigned, lookup = frame_inputs(fr)
        reader = WalkReader(order=o["order"], assigned=assigned, lookup=lookup, seed=lock["seed"],
                            journal=run.path(jrel), lock=run.cache / "walk.lock",
                            lc_dir=run.cache / "lc", bitmask=quality_bitmask(run.root),
                            walk_cutoff_utc=WALK_CUTOFF_UTC, now=run.now, **kw)  # fmt: skip
    except (h.WalkStop, JournalError, ValueError) as exc:
        return {"state": "stopped", "why": str(exc)}
    try:
        res = run_walk(reader)
    except (h.WalkStop, JournalError) as exc:
        run.publish([jrel], "v0.5.19 run: walk batch (#218, #224)")
        return {"state": "paused", "why": str(exc)}
    keep = ("admitted", "stop", "shortfall", "deciding_short", "walked")
    return run.write("walk", {k: res[k] for k in keep} | {"journal_sha256": res["journal_sha256"]},
                     also=(jrel,))  # fmt: skip


def finished_walk(run: Run) -> tuple[dict, dict, list[dict], str]:
    """The committed walk, re-derived from its pushed journal (``replay_walk``): the walk step,
    the replay, the journal's records and its last SHA-256."""
    w, o = run.load("walk"), run.load("order")
    jrel = f"{RUN_DOC_REL}/{WALK_JOURNAL}"
    run.evidence(jrel)
    recs, last = read_chain(run.path(jrel))
    if last != w["journal_sha256"]:
        raise StepRefused("the walk journal is not the committed walk's")
    res = replay_walk(o["order"], recs)
    if {"stop": w["stop"], "admitted": w["admitted"]} != {"stop": res["stop"],
                                                          "admitted": res["admitted"]}:  # fmt: skip
        raise StepRefused("the walk step is not the replayed walk")
    return w, res, recs, last


def step_panel(run: Run, cpu=time.process_time) -> dict:
    """After the walk is pushed: the frozen panel of the replayed walk's admissions (its sizing
    CPU budgeted before it runs and recorded)."""
    run.final()
    lock = run.lock()
    _w, res, recs, last = finished_walk(run)
    n = sum(len(v) for v in res["admitted"].values())
    used = journal_usage(recs)
    why = check_caps(used, {"cpu_s": n * SIZE_CPU_RESERVE_S})
    if why:
        raise StepRefused(f"the panel's sizing would pass a cap: {why}")
    positions = [r for r in recs if r.get("kind") == "position"]
    c0 = cpu()
    panel = freeze_panel(res | {"journal_sha256": last}, positions, lock["seed"],
                         run.cache / "lc", quality_bitmask(run.root))  # fmt: skip
    return run.write("panel", {"panel": panel, "cpu_s": round(cpu() - c0, 6)})


def claim_of(run: Run, lock: dict, p: dict) -> tuple[dict, dict]:
    """``claim.yaml``, committed after the panel: a mapping whose ``measurement_id``,
    ``lock_commit`` and ``panel_sha256`` are this run's and whose ``authorization`` is the
    maintainer's launch approval (``verify_approval`` with ``launch_line``)."""
    import yaml  # noqa: PLC0415

    rel = f"{RUN_DOC_REL}/claim.yaml"
    if not (run.root / rel).is_file():
        raise StepRefused("the claim is not written")
    ev = run.evidence(rel)
    raw = (run.root / rel).read_bytes()
    try:
        claim = yaml.safe_load(raw.decode("utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise StepRefused(f"the claim does not parse: {exc}") from exc
    want = {"measurement_id": h.MEASUREMENT_ID, "lock_commit": lock["lock_commit"],
            "panel_sha256": p["_sha256"]}  # fmt: skip
    if not isinstance(claim, dict) or any(claim.get(k) != v for k, v in want.items()):
        raise StepRefused("the claim does not name this measurement, lock and panel")
    if ev["commit"] == p["_commit"] or not run.ancestor(p["_commit"], ev["commit"]):
        raise StepRefused("the claim is not committed after the panel")
    approval = verify_approval(claim.get("authorization"), launch_line(p["_sha256"]),
                               run.get_json)  # fmt: skip
    return claim, {"commit": ev["commit"], "sha256": sha_bytes(raw), "approval": approval}


def step_measure(run: Run, scorer=None, cpu=time.process_time) -> dict:
    """The one attempt. Preflight (nothing written if it fails): no start record exists; the lock
    pins; the panel equals the replayed walk's admissions and its journal; the claim and the
    launch approval; every product in the cache by SHA-256; the CPU of every star within the cap.
    Then the start record and the header-only measurement journal are committed and pushed
    (``measure-start``), and only then is the panel scored, once, in one batch. The journal is
    then committed and pushed."""
    run.final()
    jrel = f"{RUN_DOC_REL}/{MEASURE_JOURNAL}"
    if run.exists("measure-start") or run.committed(run.rel("measure-start")) or run.path(
            jrel).exists():  # fmt: skip
        raise StepRefused("a measurement start exists: no second start (the run is interrupted)")
    lock, p = run.lock(), run.load("panel")
    _w, res, recs, last = finished_walk(run)
    panel = p["panel"]
    if (panel["walk_admitted"] != res["admitted"] or panel["walk_stop"] != res["stop"]
            or panel["walk_journal_sha256"] != last):  # fmt: skip
        raise StepRefused("the panel is not the replayed walk's admissions and journal")
    _claim, claim = claim_of(run, lock, p)
    for s in panel["stars"]:
        try:
            product_bytes(run.cache / "lc", s["product_sha256"])
        except (OSError, h.HarnessRefused) as exc:
            raise StepRefused(f"TIC {s['tic']}: product not in the cache ({exc})") from exc
    used = journal_usage(recs)
    used["cpu_s"] += float(p.get("cpu_s", 0.0))
    why = check_caps(used, {"cpu_s": len(panel["stars"]) * MEASURE_CPU_RESERVE_S})
    if why:
        raise StepRefused(f"the measurement would pass a cap: {why}")
    header = measure_header(panel, lock["lock_commit"])
    Journal(run.path(jrel), header, run.cache / "measure.lock").close()
    hsha = read_chain(run.path(jrel))[1]
    run.write("measure-start", {"lock_commit": lock["lock_commit"], "panel_sha256": p["_sha256"],
                                "claim": claim, "journal_header_sha256": hsha,
                                "utc": utc_text(run.now())}, also=(jrel,))  # fmt: skip
    if scorer is None:
        from refute.packs.tess.screen_d5 import f1_c5 as scorer  # noqa: PLC0415
    reason = score_panel(panel, run.path(jrel), run.cache / "measure.lock", run.cache / "lc",
                         scorer, lock_commit=lock["lock_commit"], used_before=used,
                         cpu=cpu, now=run.now)  # fmt: skip
    run.publish([jrel], f"v0.5.19 run: measurement closed ({reason}) (#218, #224)")
    return {"state": "closed", "reason": reason}


def step_results(run: Run, abandon: str | None = None) -> dict:
    """The decision (``harness19.decide`` under Path 2), written once, only from a terminal
    state: no eligible sector, an unresolved frame, or the release cutoff's captures not made in
    their window (after it ended); a measurement start (complete or interrupted); or, with no
    measurement start, the phase deadline passed or the maintainer's ``abandon_line`` decision
    (verified through the API). Bound to the claim, both journals and the start record's push
    run."""
    run.final()
    lock = run.lock()
    upstream: list[str] = []
    prev = "lock-record"
    if run.exists("eligibility"):
        el, prev = run.load("eligibility"), "eligibility"
        if not el["eligible"]:
            upstream.append("no eligible sector by the release cutoff")
        if run.exists("frame"):
            fr, prev = run.load("frame"), "frame"
            if fr["state"] != "resolved":
                upstream.append(f"unresolved frame: {fr['why']}")
    if prev != "frame":
        end = parse_utc(RELEASE_CUTOFF_UTC) + dt.timedelta(seconds=CAPTURE_WINDOW_S)
        if run.now() < end:
            raise StepRefused("the release cutoff's steps are not all written and their window "
                              "is open")  # fmt: skip
        upstream.append("the release cutoff's captures were not made in their window")
    body: dict = {}
    if run.exists("measure-start"):
        from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

        st, p = run.load("measure-start"), run.load("panel")
        body["start_push"] = push_record(st["_commit"], fetch_push_runs(
            REPOSITORY, st["_commit"], run.get_json))  # fmt: skip
        jrel = f"{RUN_DOC_REL}/{MEASURE_JOURNAL}"
        try:  # the pushed journal, unchanged locally, beginning with the started header
            run.evidence(jrel)
            raw = run.path(jrel).read_bytes()
            recs, mlast = read_chain(run.path(jrel))
            if sha_bytes(raw.split(b"\n", 1)[0]) != st["journal_header_sha256"]:
                raise JournalError("the journal does not begin with the started header")
        except (StepRefused, OSError, JournalError) as exc:
            recs, mlast = [], None  # lost or differing state: interrupted, never rescored
            body["journal_problem"] = str(exc)[:300]
        dec = final_decision(p["panel"], recs, True, upstream)
        body |= {"decision": dec, "claim": st["claim"], "measure_journal_sha256": mlast,
                 "walk_journal_sha256": p["panel"]["walk_journal_sha256"]}  # fmt: skip
        return run.write("results", body, prev="measure-start")
    if not upstream:
        past = run.now() >= parse_utc(PHASE_DEADLINE_UTC)
        if not past and abandon is None:
            raise StepRefused("no terminal state: no measurement start, before the deadline, "
                              "and no recorded decision to end the run")  # fmt: skip
        if abandon is not None:
            body["abandon"] = verify_approval(abandon, abandon_line(lock["lock_commit"]),
                                              run.get_json)  # fmt: skip
        upstream.append("the run ended before a measurement start" + (
            " (the phase deadline)" if past else " (the maintainer's decision)"))  # fmt: skip
    panel = run.load("panel")["panel"] if run.exists("panel") else None
    dec = final_decision(panel, [], False, upstream)
    return run.write("results", body | {"decision": dec}, prev=prev)


def main(argv: list[str] | None = None) -> int:
    import argparse  # noqa: PLC0415

    ap = argparse.ArgumentParser(description="v0.5.19 runner (L3/L4 drivers); experimental")
    ap.add_argument("step", choices=["lock-record", "eligibility", "frame", "order", "walk",
                                     "panel", "measure", "results"])  # fmt: skip
    ap.add_argument("--lock-commit")
    ap.add_argument("--abandon", help="the maintainer's ABANDON-V0519 comment URL")
    a = ap.parse_args(argv)
    run = Run()
    if a.step == "lock-record":
        out = step_lock_record(run, a.lock_commit)
    elif a.step == "results":
        out = step_results(run, a.abandon)
    else:
        fn = {"eligibility": step_eligibility, "frame": step_frame, "order": step_order,
              "walk": step_walk, "panel": step_panel, "measure": step_measure}[a.step]  # fmt: skip
        out = fn(run)
    print(json.dumps(out if isinstance(out, dict) else {"state": out}, sort_keys=True)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
