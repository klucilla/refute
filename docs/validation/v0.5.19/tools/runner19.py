"""v0.5.19 (#218, #224): the runner of the lock's items L3 and L4, around the frozen
``harness19.py`` (which it imports and never changes).

Labels: ``exploratory``, ``method_status: not_validated`` until the lock. Written and tested on
synthetic data only; nothing here has read a light curve, a target list or a product index. The
lock pins this file by its SHA-256 (it is outside the ``src/`` code hash).

Revision 4 (block DG, LOCKPREP-V0519, #218 comment 7388615839): a position is consumed only on
positive evidence that the product itself is bad (item 1); the measurement has one attempt,
witnessed by a pushed start record, in one batch (item 3); no cap raise, closure only for
enumerated reasons, approvals verified through the GitHub API, exposure gaps with an evidenced
bound or a conservative superset (item 4). Revision 5 (block DH, ELIG-V0519, #218 comment
7390566088): Refute witnesses a sector's first public availability itself, with count-only queries
to MAST's anonymous public API (the pre-lock zero count; a zero count right after the lock is
pushed; later counts, each committed and pushed, until the first non-zero one); the bulk script is
no longer eligibility evidence (it is only the product lookup); the CPU check before each star.
Revision 8 (block DI) read the release date from the sector's MAST data release note; Codex lock
round 8 found that path unproven and SOURCE-V0519 (#218 comment 7398690642) dropped it. Revision 9
(block DJ, SOURCE-V0519 item 1): the evidence that dates the release is MAST's per-product release
date ``t_obs_release`` (the IVOA ObsCore ``obs_release_date``) of the sector's SPOC 2-minute
light-curve rows, queried as aggregate metadata from MAST's CAOM TAP service at the release cutoff
(``tap_release_query``): its earliest value must be strictly after the lock push and at or before
the cutoff, and the counts must agree with it; missing evidence or a contradiction leaves the
sector unresolved. The counts' consistency uses the PUBLIC response's own completion time (Codex
lock round 8, finding 2), and a results step whose working journal is missing or differs from the
pushed one records the measurement ``interrupted`` (finding 4). The results read the measurement
journal from its pushed blob, after checking that its last commit is pushed, and before the
start's push witness is looked up. Revision 10 (block DK, AMENDPREP-V0519, #218 comment
7409573501, item 2; pool rule amendment 1, revision 2, §3): the witnessed bracket dates the
release, and ``t_obs_release`` is only a required supporting condition: the release query must be
whole, show rows not fewer than the first PUBLIC count, every row dated, and its earliest date
strictly after the lock push; it is no longer compared with the counts' times (Codex lock round 9,
finding 1, retired). Round 9's findings 2 (a supplied Content-Length must equal the bytes
received) and 3 (the parse takes ASCII digits only and converts the dates inside its failure
boundary) are applied. Codex lock round 11's blocking findings are applied: the bracket's zero is
the latest one pushed before the public request (1); a zero after the first public count leaves
the sector unresolved (2); a missing pre-lock zero is unresolved, not "not eligible" (3); every
byte received is kept, a failed answer's and a failed read's included (4: ``read_body``,
``tap_get``'s ``response_bytes``, ``capture``'s ``response_base64``); a digit string too long to
convert is no parse, and a declared length with leading zeros is accepted when equal (5).
Revision 11 (block DL, APPLY-V0519, #218 comment 7410725904, items 4 and 5; schema
``refute-v0519-runner-9``): a count query without a complete, verified answer is repeated within
the locked retry limit, and a verified answer is final (``count_query``, ``retries_ok``: the N6
sentence of pool rule amendment 1, §3); Codex lock round 12's two runner findings are fixed: a
body shorter than its declared length is a failed read (``read_body``, finding 1), and an HTTP
error's TAP body is read in bounded chunks that are kept when a later read fails (``tap_get``,
finding 2). Codex lock round 13's findings are applied: no count request is sent at or after the
release cutoff (one clock reading right before each POST, ``caom_query``'s ``cutoff``; 1); an
earlier verified positive attempt is always seen (2); a retry record checks the same request, the
cutoff and the wait (3); the eligibility step never repeats a supporting request (4).
Revision 12 (block DM, ADOPT2-V0519, #218 comment 7412189864, item 4; schema
``refute-v0519-runner-10``): every count and supporting attempt has an attempt record committed and
pushed to origin, the authoritative record (``open_ledger``): its start before the clock is read
and the request sent, its outcome after; a reservation past its window is closed ``not sent``; an
attempt with no recorded outcome is closed ``unfinished``, counted as used, and leaves its sector
unresolved with no further polling (Codex lock round 15, findings 1 to 3); a journal line that is
not a JSON object refuses (``chain_of``, non-blocking). Codex lock round 16: the writer's lock is
taken before an attempt record is read, checked or restored (finding 1); runner publications are
serialized against the fetched ``origin/main`` (``git_publish``), and a step that sends requests
first refuses a checkout with a commit not on origin (``fetched``; finding 2). Codex lock round
17: a held lock is released once, by its holder (finding 1); one checkout-wide publication lock
(``PUBLISH_LOCK``), a no-change publication checked against the fetched tip, and only the
requested paths committed (findings 2 and 3); a step file is created exclusively and a step ever
committed or pushed is never written again (finding 4).

- **L3, the read.** The locked parameters below; ``count_of_query``, ``zero_count_ok``,
  ``observation`` and ``sector_eligibility`` (the pool rule, section 2); ``list_versions`` and
  ``list_tics`` (section 3); ``exposure_exclusions`` (section 4.1); ``lc_lookup`` and
  ``validate_lookup`` (section 5's product lookup).
- **L4, the runner.** ``WalkReader.read_class`` consumes a position (class ``None``) only for: no
  entry for the TIC in the validated lookup of its sector; a complete HTTP 200 response (declared
  Content-Length equal to the bytes received) that starts as a FITS file and fails the product
  validation (``product_failure``); an unusable curve or an undefined or nonfinite A. Every other
  outcome is a ``WalkStop`` that consumes nothing. ``replay_walk`` re-derives the finished walk
  from its journal; ``score_panel`` scores the frozen panel once; ``measurement_state`` and
  ``final_decision`` give the decision.
- **The drivers** (``step_*``, ``main``): lock record and the first post-lock count, later
  counts, eligibility, frame, order, walk, panel, measure, results. Each step writes its record
  under RUN_DOC_REL, bound by SHA-256 to its
  predecessor, then commits and pushes it (``Run.publish``) before the next step can run.
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import html
import io
import json
import math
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
SCHEMA = "refute-v0519-runner-10"

# --- L3: the locked parameters ------------------------------------------------------------------
PATH = 2  # ADOPT-V0519: Path 2 (L2)
SECTOR_PRIORITY = (110, 111)  # ELIG-V0519 item 2: ascending numeric, earliest eligible first
RELEASE_CUTOFF_UTC = "2027-02-07T00:00:00Z"
WALK_CUTOFF_UTC = "2027-02-14T00:00:00Z"
PHASE_DEADLINE_UTC = "2027-02-21T00:00:00Z"  # LOCKPREP-V0519, item 6
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
DRN_INDEX_URL = "https://archive.stsci.edu/tess/tess_drn.html"
TARGET_LISTS_INDEX_URL = "https://tess.mit.edu/observations/target-lists"
LC_SCRIPT_URL = (
    "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
)
CAOM_URL = "https://mast.stsci.edu/api/v0/invoke"  # MAST's anonymous public API (no token)
PUBLICLY_AVAILABLE = (  # ELIG-V0519 item 1: the definition the lock declares
    "A sector's SPOC 2-minute light curves are publicly available at a time when MAST's anonymous "
    "public API (https://mast.stsci.edu/api/v0/invoke, no token), asked for the count of the "
    "sector's SPOC 2-minute timeseries with dataRights PUBLIC (runner19.caom_request), returns a "
    "count above zero; they are not publicly available when that count and the count with no "
    "rights filter are both zero."
)
UA = {"User-Agent": "refute-capture"}
CLOCK_TOLERANCE_S = 60  # this machine's UTC against GitHub's created_at (whole seconds)
WITNESS_ATTEMPTS = 10  # reads of a measurement start's push run, WITNESS_WAIT_S apart
WITNESS_WAIT_S = 60
CAPTURE_WINDOW_S = 24 * 3600  # a capture starts and completes within 24 h after its moment
CAPTURE_ATTEMPTS = 6
CAPTURE_WAIT_S = 3600
CAPTURE_BYTES_BOUND = 64_000_000
# APPLY-V0519 item 4 (N6): a count query without a complete, verified answer is repeated, at most
# COUNT_ATTEMPTS attempts in all, COUNT_WAIT_S apart, none started at or after the release cutoff;
# a complete, verified answer is final (``count_query``).
COUNT_ATTEMPTS = CAPTURE_ATTEMPTS
COUNT_WAIT_S = 60
NOT_SENT = "not sent"  # a reserved attempt closed without a request: its window had closed
UNFINISHED = "unfinished"  # a reserved attempt with no recorded outcome: counted as used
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
# ELIG-V0519 item 3: before each star is sized or scored, the usage so far plus the largest
# per-star cost measured in this run (the reserve above for the first star) must stay within the
# cap (``star_cpu_check``); otherwise the work stops.
BATCH_SECONDS = 1800  # a walk batch pauses (never consumes) after 30 minutes
TRANSFER_S = 300.0  # a transfer's total wall-clock budget
SOCKET_S = 30.0  # one blocking socket operation; the total deadline is checked before each chunk
CHUNK = 65536
RUN_DIR_REL = ".cache/v0519/run"  # products, raw captures and writer locks
RUN_DOC_REL = "docs/validation/v0.5.19/run"  # the committed steps and journals
PUBLISH_LOCK = f"{RUN_DIR_REL}/publish.lock"  # one runner publication at a time (round 17)
LOCK_DIR_REL = "docs/validation/v0.5.19/lock"
LC_COLUMNS = ("TIME", "PDCSAP_FLUX", "PDCSAP_FLUX_ERR", "QUALITY")
FITS_MAGIC = b"SIMPLE  ="
PRODUCT_NAME = re.compile(r"tess\d{13}-s\d{4}-\d{16}-\d{4}-s_lc\.fits")
LIST_LINK = re.compile(r"""href=["']([^"']*all_targets_S0*(\d+)_v(\d+)\.csv)["']""", re.I)
DRN_ROW = re.compile(r"DRN (\d+) Sector (\d+)\b")
TAP_URL = "https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync"  # MAST's CAOM TAP service (sync)
TAP_BYTES_BOUND = 100_000  # one aggregate row of CSV is about 100 bytes
TAP_HEADER = "n,n_dated,first_release,last_release"
MJD_ZERO = dt.datetime(1858, 11, 17, tzinfo=dt.UTC)
ASCII_DIGITS = re.compile(r"[0-9]+")
RELEASE_EVIDENCE = (  # AMENDPREP-V0519 item 2; pool rule amendment 1, section 3
    "Supporting condition (required; it does not date the release): at the release cutoff, inside "
    "its capture window, one aggregate metadata query to MAST's CAOM TAP service over the sector's "
    "SPOC 2-minute light-curve rows, with no rights filter (runner19.tap_release_query), kept with "
    "URL, raw answer, UTC times and SHA-256, must be a whole answer showing rows not fewer than "
    "the first PUBLIC count above zero, every row with a t_obs_release, and its earliest "
    "t_obs_release (MJD from 1858-11-17T00:00Z, read as UTC) strictly after the lock commit's "
    "push. It is not compared with the counts' times. Otherwise the sector is unresolved."
)
DRN_COMPLETE_THROUGH = 107  # the 2026-12-03 capture lists Sectors 1 to 107 (lock/sources)
REPOSITORY = "klucilla/refute"
APPROVER = "klucilla"
ISSUE = 218
WORKFLOW = ".github/workflows/ci.yml"
COMMENT_URL = re.compile(r"^https://github\.com/klucilla/refute/issues/218#issuecomment-(\d+)$")
EXPOSED_SCHEMA = "refute-v0519-exposed-tics-3"
EXPOSED_TOOL = "docs/validation/v0.5.19/lock/tools/exposed_tics.py"  # its REQUIRED, required_check
GAP_SCHEMA = "refute-v0519-gap-disposition-1"  # a gap's evidence record names its own TICs
PINNED = {
    "runner19.py": "docs/validation/v0.5.19/tools/runner19.py",
    "harness19.py": "docs/validation/v0.5.19/tools/harness19.py",
    "exposed_tics.py": EXPOSED_TOOL,
}  # fmt: skip  (the frame imports it: pinned at launch)
LOCKED_FILES = {  # in the lock commit's tree; their SHA-256 go into the lock record
    "drn": f"{LOCK_DIR_REL}/captures/tess_drn.html",
    "target_lists_index": f"{LOCK_DIR_REL}/captures/target-lists-index.html",
    "zero_count": f"{LOCK_DIR_REL}/sources/caom-zero-count-2026-12-03.json",
    "exposed": f"{LOCK_DIR_REL}/exclusions/exposed.json",
    "toi": f"{LOCK_DIR_REL}/exclusions/toi.json",
    "ebs": f"{LOCK_DIR_REL}/exclusions/ebs.json",
}
CLOSE_REASONS = ("done", "harness refusal", "scorer failure", "cap reached", "product not in cache",
                 "start witness unavailable", "start witness late")  # fmt: skip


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
            if clock() >= deadline:  # a body completed after the deadline is never kept
                raise TimeoutError("the total deadline passed")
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
            sleep: Callable[[float], None] = time.sleep,
            ledger: Journal | None = None) -> tuple[bytes | None, dict]:  # fmt: skip
    """One capture inside its window [moment, moment + CAPTURE_WINDOW_S]: up to CAPTURE_ATTEMPTS
    GETs, CAPTURE_WAIT_S apart. An attempt counts only if it starts in the window, is a complete
    HTTP 200 and its body is read before the window ends (the completion time is taken after the
    body). Returns the bytes (or None) and every attempt (URL, start and completion times at full
    precision, status, Last-Modified, bytes and SHA-256 of what was received; with a getter that
    returns ``response_bytes``, those bytes themselves as base64, a failed attempt's included).

    With ``ledger`` (the request's attempt record, ``open_ledger``: committed and pushed to
    origin after every record; ADOPT2-V0519 item 4; Codex lock round 14, finding 1; round 15,
    findings 1 and 2) each attempt is reserved (its numbered start pushed) before the clock is
    read; a reservation outside the window is closed as ``not sent`` (no GET); the transfer
    deadline is the time left after the reservation; the whole outcome (with the accepted bytes)
    is pushed before any wait or return. A restart resumes from the pushed record: an accepted
    answer is reused (no request); after recorded failures the next attempt keeps the original
    limit, window and wait from the last completion; a start without an outcome is closed as
    ``unfinished`` (explicit, counted as used) and nothing more is sent (no answer: the
    supporting condition fails)."""
    getter = getter or (lambda u, d: get(u, d, bound=CAPTURE_BYTES_BOUND))
    end = moment + dt.timedelta(seconds=CAPTURE_WINDOW_S)
    sent, state = resume_attempts(ledger, now)
    rec = {"url": url, "attempts": list(sent)}
    if state == UNFINISHED:
        why = ("started, with no recorded outcome (an interrupted run): counted as used, no "
               "further request")  # fmt: skip
        rec["attempts"].append({"start_utc": None, "attempt_state": UNFINISHED, "why": why})
        return None, rec
    if state == NOT_SENT:
        rec["attempts"].append({"start_utc": None, "attempt_state": NOT_SENT,
                                "why": "outside the window"})  # fmt: skip
        return None, rec
    outs = [o for o in ledger.recs[1:] if o.get("kind") == "outcome"] if sent else []
    if outs and outs[-1].get("data_base64") is not None:  # an accepted answer is final
        att = outs[-1]["attempt"]
        return base64.b64decode(outs[-1]["data_base64"]), rec | {
            "retrieved_utc": att["end_utc"], "sha256": att["sha256"],
            "last_modified": att["last_modified"]}  # fmt: skip
    if sent:
        left = parse_utc(rec["attempts"][-1]["end_utc"]) + dt.timedelta(
            seconds=CAPTURE_WAIT_S) - now()  # fmt: skip
        if left.total_seconds() > 0:
            sleep(left.total_seconds())
    for i in range(len(sent), CAPTURE_ATTEMPTS):
        if ledger is not None:
            ledger.append({"kind": "start", "n": i + 1, "reserved_utc": utc_text(now())})
        t0 = now()
        if not moment <= t0 < end:
            if ledger is not None:
                ledger.append({"kind": "outcome", "n": i + 1, "state": NOT_SENT,
                               "checked_utc": utc_text(t0)})  # fmt: skip
            rec["attempts"].append({"start_utc": utc_text(t0), "attempt_state": NOT_SENT,
                                    "why": "outside the window"})  # fmt: skip
            break
        left = min(TRANSFER_S, (end - t0).total_seconds())
        r = getter(url, time.monotonic() + left)
        t1 = now()
        data = r.get("data")
        raw = r.get("response_bytes", data)  # a getter that keeps every byte (tap_get)
        att = {"start_utc": utc_text(t0), "end_utc": utc_text(t1), "status": r.get("status"),
               "last_modified": r.get("last_modified"), "bytes": r.get("inbound"),
               "sha256": sha_bytes(raw) if raw is not None else None,
               "why": r.get("why")}  # fmt: skip
        if r.get("response_bytes") is not None:  # Codex lock round 11, finding 4
            att["response_base64"] = base64.b64encode(raw).decode("ascii")
        if data is not None and t1 > end:
            att["why"], data = "completed after the window", None
        rec["attempts"].append(att)
        if ledger is not None:
            ledger.append({"kind": "outcome", "n": i + 1, "attempt": att, "data_base64": (
                base64.b64encode(data).decode("ascii") if data is not None else None)})  # fmt: skip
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


def tap_release_query(sector: int) -> str:
    """SOURCE-V0519 item 1: the ADQL aggregate of a sector's SPOC 2-minute light-curve rows in
    MAST's CAOM (``dbo.obspointing``): the rows, the rows with a ``t_obs_release``, and its
    earliest and latest value (MJD). One row, no identifier, no product."""
    return ("SELECT COUNT(*) AS n, COUNT(t_obs_release) AS n_dated, MIN(t_obs_release) AS "
            "first_release, MAX(t_obs_release) AS last_release FROM dbo.obspointing WHERE "
            "obs_collection='TESS' AND provenance_name='SPOC' AND dataproduct_type='timeseries' "
            f"AND t_exptime BETWEEN 119 AND 121 AND sequence_number={int(sector)}")  # fmt: skip


def tap_release_url(sector: int) -> str:
    """The synchronous TAP GET of ``tap_release_query`` (CSV)."""
    return TAP_URL + "?" + urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": tap_release_query(sector)})  # fmt: skip


def mjd_utc(mjd: float) -> dt.datetime:
    return MJD_ZERO + dt.timedelta(days=mjd)


def tap_release_of(raw: bytes) -> dict | None:
    """The parsed answer of ``tap_release_query``: exactly the header line ``TAP_HEADER`` and one
    row, each ended by CRLF (the end shows the body is whole); ``n`` and ``n_dated`` integers
    written in ASCII digits, 0 <= n_dated <= n; the two dates finite numbers when n_dated > 0,
    each convertible to a UTC time (``mjd_utc``), empty otherwise. Returns ``{n, n_dated,
    first_mjd, last_mjd}`` or None for anything else (never raises; Codex lock round 9, finding
    3)."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    lines = text.split("\r\n")
    if len(lines) != 3 or lines[0] != TAP_HEADER or lines[2] != "":
        return None
    cells = lines[1].split(",")
    if len(cells) != 4 or not all(ASCII_DIGITS.fullmatch(c) for c in cells[:2]):
        return None
    try:  # a very long digit string exceeds int's limit (Codex lock round 11, finding 5)
        n, nd = int(cells[0]), int(cells[1])
    except ValueError:
        return None
    if nd > n:
        return None
    if nd == 0:
        return ({"n": n, "n_dated": 0, "first_mjd": None, "last_mjd": None}
                if cells[2] == cells[3] == "" else None)  # fmt: skip
    try:
        first, last = float(cells[2]), float(cells[3])
        if not (math.isfinite(first) and math.isfinite(last) and 0 < first <= last):
            return None
        mjd_utc(first), mjd_utc(last)
    except (ValueError, OverflowError):
        return None
    return {"n": n, "n_dated": nd, "first_mjd": first, "last_mjd": last}


def tap_get(url: str, deadline: float, *, bound: int = TAP_BYTES_BOUND, opener=None,
            clock: Callable[[], float] = time.monotonic) -> dict:  # fmt: skip
    """One anonymous GET of a TAP answer within ``deadline`` (``time.monotonic``). MAST's TAP
    sends no Content-Length (the stored evidence of block DJ), so the body is read to its end
    (a cut chunked transfer raises and is recorded) and its completeness is shown by the parse
    (``tap_release_of``); a Content-Length the server does supply must equal the bytes received
    (Codex lock round 9, finding 2; leading zeros allowed: round 11, finding 5). Returns
    ``get``'s fields; ``data`` only for a whole HTTP 200 body within ``bound``; every byte
    received, an HTTP error's body and a failed read's partial bytes included, is kept as
    ``response_bytes`` (at most ``bound`` + 1 bytes; Codex lock round 11, finding 4)."""
    opener = opener or plain_open
    out = {"status": None, "declared": None, "last_modified": None, "why": None, "data": None}
    buf = bytearray()

    def keep_partial(exc: BaseException) -> None:
        partial = getattr(exc, "partial", None)  # a truncated read's bytes (IncompleteRead)
        if isinstance(partial, (bytes, bytearray)):
            buf.extend(partial[: max(0, bound + 1 - len(buf))])

    def read_into(r) -> None:
        """``r``'s body into ``buf`` in bounded chunks, the deadline checked before each one, so
        a failure keeps every chunk already received (the answer's and an HTTP error's alike;
        Codex lock round 12, finding 2)."""
        read = getattr(r, "read1", None) or r.read
        while len(buf) <= bound:
            if clock() >= deadline:
                raise TimeoutError("the total deadline passed")
            chunk = read(min(CHUNK, bound + 1 - len(buf)))
            if not chunk:
                break
            buf.extend(chunk)
        if clock() >= deadline:
            raise TimeoutError("the total deadline passed")

    try:
        left = deadline - clock()
        if left <= 0:
            raise TimeoutError("the total deadline passed")
        req = urllib.request.Request(url, headers=UA)
        with opener(req, timeout=min(SOCKET_S, left)) as resp:
            out["status"] = int(getattr(resp, "status", 0) or resp.getcode())
            out["last_modified"] = resp.headers.get("Last-Modified")
            out["declared"] = resp.headers.get("Content-Length")
            read_into(resp)
    except urllib.error.HTTPError as exc:
        out["status"], out["why"] = int(exc.code), f"HTTP {exc.code}"
        try:
            read_into(exc)
        except Exception as exc2:  # noqa: BLE001 (keep a truncated read's bytes)
            keep_partial(exc2)
    except Exception as exc:  # noqa: BLE001 (any transfer problem is recorded, never consumed)
        out["why"] = f"{type(exc).__name__}: {exc}"[:200]
        keep_partial(exc)
    out.update(inbound=len(buf), response_bytes=bytes(buf))
    decl = out["declared"]
    if out["why"] is None:
        if out["status"] != 200:
            out["why"] = f"HTTP {out['status']}"
        elif len(buf) > bound:
            out["why"] = "above the byte bound"
        elif decl is not None and (not ASCII_DIGITS.fullmatch(decl)
                                   or (decl.lstrip("0") or "0") != str(len(buf))):  # fmt: skip
            out["why"] = "a declared Content-Length that differs from the bytes received"
        elif tap_release_of(bytes(buf)) is None:
            out["why"] = "not a whole answer of the release query"
        else:
            out["data"] = bytes(buf)
    return out


def release_capture(sector: int, moment: dt.datetime, now: Callable[[], dt.datetime], *,
                    getter=None, sleep: Callable[[float], None] = time.sleep,
                    ledger: Journal | None = None) -> dict:  # fmt: skip
    """SOURCE-V0519 item 1: the sector's release query (``tap_release_url``) captured in the
    cutoff's window (``capture``: its attempts, URL, UTC times, status and SHA-256; with its
    attempt ledger), with the answer's text and its parse (``tap_release_of``); ``release`` None
    and why when it fails."""
    url = tap_release_url(sector)
    data, rec = capture(url, moment, now, getter=getter or tap_get, sleep=sleep, ledger=ledger)
    if data is None:
        return {"capture": rec, "text": None, "release": None, "why": "the release query failed"}
    return {"capture": rec, "text": data.decode("utf-8"), "release": tap_release_of(data),
            "why": None}  # fmt: skip


def release_of_record(rec: dict | None, sector: int) -> dict | None:
    """A recorded release capture's parse, or None unless it checks: the locked URL, the stored
    text's SHA-256 equal to the capture's, its parse equal to the recorded one, and its attempts
    (Codex lock round 14, finding 2): at most CAPTURE_ATTEMPTS, the accepted one last (HTTP 200,
    no failure, its SHA-256 and completion the capture's), every earlier one failed (nothing is
    requested after an accepted answer), every start and completion inside the release cutoff's
    capture window (moment <= start <= completion <= window end, start before the window end),
    and each start at least CAPTURE_WAIT_S after the completion before it. The retrieval time is
    kept as ``retrieved``."""
    if not isinstance(rec, dict) or not isinstance(rec.get("text"), str):
        return None
    cap = rec.get("capture") or {}
    if cap.get("url") != tap_release_url(sector):
        return None
    raw = rec["text"].encode("utf-8")
    if sha_bytes(raw) != cap.get("sha256"):
        return None
    got = tap_release_of(raw)
    if got is None or got != rec.get("release"):
        return None
    atts = cap.get("attempts")
    if (not isinstance(atts, list) or not 1 <= len(atts) <= CAPTURE_ATTEMPTS
            or not all(isinstance(a, dict) for a in atts)):  # fmt: skip
        return None
    last = atts[-1]
    if (last.get("status") != 200 or last.get("why") is not None
            or last.get("sha256") != cap.get("sha256")
            or last.get("end_utc") != cap.get("retrieved_utc")):  # fmt: skip
        return None
    if any(a.get("why") is None for a in atts[:-1]):
        return None
    moment = parse_utc(RELEASE_CUTOFF_UTC)
    end = moment + dt.timedelta(seconds=CAPTURE_WINDOW_S)
    wait = dt.timedelta(seconds=CAPTURE_WAIT_S)
    try:
        spans = [(parse_utc(a["start_utc"]), parse_utc(a["end_utc"])) for a in atts]
    except (KeyError, ValueError, TypeError):
        return None
    if not all(moment <= s <= e <= end and s < end for s, e in spans):
        return None
    if not all(e + wait <= s2 for (_, e), (s2, _) in zip(spans, spans[1:], strict=False)):
        return None
    return got | {"retrieved": spans[-1][1]}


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
    """The count of a COMPLETE response whose ``data`` is exactly one row of exactly one
    non-negative integer; None for anything else (never raises)."""
    try:
        d = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None
    rows = d.get("data") if isinstance(d, dict) else None
    if not (isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict)
            and len(rows[0]) == 1 and d.get("status") == "COMPLETE"):  # fmt: skip
        return None
    n = next(iter(rows[0].values()))
    return n if isinstance(n, int) and not isinstance(n, bool) and n >= 0 else None


class BodyReadError(Exception):
    """A body read that failed after receiving ``partial`` (every byte read before the failure)."""

    def __init__(self, why: str, partial: bytes):
        super().__init__(why)
        self.partial = partial


def read_body(resp) -> bytes:
    """A response body read to its end in ``CHUNK``-sized reads. A failed read raises
    ``BodyReadError`` carrying every byte received, a truncated read's own partial bytes included
    (Codex lock round 11, finding 4). ``http.client.HTTPResponse.read1`` returns no bytes at a
    premature end of a body with a declared length instead of raising, so the bytes received must
    equal the length the response declared before the first read (``resp.length``), or the read
    fails the same way (Codex lock round 12, finding 1)."""
    buf = bytearray()
    expected = getattr(resp, "length", None)
    read = getattr(resp, "read1", None) or resp.read
    try:
        while chunk := read(CHUNK):
            buf += chunk
    except Exception as exc:  # noqa: BLE001 (re-raised with the bytes received)
        partial = getattr(exc, "partial", None)
        if isinstance(partial, (bytes, bytearray)):
            buf += partial
        raise BodyReadError(f"{type(exc).__name__}: {exc}", bytes(buf)) from exc
    if isinstance(expected, int) and not isinstance(expected, bool) and len(buf) != expected:
        raise BodyReadError(f"incomplete body: {len(buf)} bytes of a declared {expected}",
                            bytes(buf))  # fmt: skip
    return bytes(buf)


def caom_post(url: str, body: bytes, timeout: float) -> tuple[int, bytes]:
    """One anonymous POST to MAST's public API (no token); returns the status and the body
    (``read_body``)."""
    req = urllib.request.Request(url, data=body, headers=UA | {
        "Content-Type": "application/x-www-form-urlencoded"})  # fmt: skip
    with plain_open(req, timeout) as resp:
        return int(getattr(resp, "status", 0) or resp.getcode()), read_body(resp)


def caom_query(sector: int, rights: str | None, now: Callable[[], dt.datetime] = utc_now,
               poster=caom_post, *, cutoff: dt.datetime | None = None,
               reserve: Callable[[], None] | None = None,
               late: Callable[[dt.datetime], None] | None = None) -> dict | None:  # fmt: skip
    """One count-only query (``caom_request``), recorded whole: the request, the URL, the UTC
    times before the request and after the body (full precision), the status, every response
    byte received (as text, or base64 when it is not UTF-8, an HTTP error's body included) and its
    SHA-256, and the count re-derived from it (None when it does not parse). Never raises for a
    transfer problem: ``why`` names it. ``reserve`` (the attempt record's start, committed and
    pushed) runs first; then the one clock reading right before the POST, the recorded request
    time, must be before ``cutoff``, or no request is sent, ``late`` records the reservation as
    not sent, and None is returned (Codex lock round 13, finding 1; round 15, finding 2)."""
    req = caom_request(sector, rights)
    body = urllib.parse.urlencode({"request": json.dumps(req, sort_keys=True)}).encode()
    if reserve is not None:
        reserve()
    requested = now()
    if cutoff is not None and requested >= cutoff:
        if late is not None:
            late(requested)
        return None
    out = {"sector": int(sector), "rights": rights or "any", "request": req, "url": CAOM_URL,
           "requested_utc": utc_text(requested), "status": None, "response_text": None,
           "response_sha256": None, "count": None, "why": None}  # fmt: skip
    raw = None
    try:
        out["status"], raw = poster(CAOM_URL, body, SOCKET_S)
    except urllib.error.HTTPError as exc:
        out["status"], out["why"] = int(exc.code), f"HTTP {exc.code}"
        try:
            raw = read_body(exc)
        except BodyReadError as exc2:  # keep the bytes received before the failure
            raw = exc2.partial
    except Exception as exc:  # noqa: BLE001 (a failed query is recorded; it is not evidence)
        out["why"] = f"{type(exc).__name__}: {exc}"[:200]
        partial = getattr(exc, "partial", None)  # a truncated read's bytes (IncompleteRead)
        raw = partial if isinstance(partial, bytes) else None
    if raw is not None:
        out["response_sha256"] = sha_bytes(raw)
        try:
            out["response_text"] = raw.decode("utf-8")
        except UnicodeDecodeError:
            out["response_base64"] = base64.b64encode(raw).decode("ascii")
        if out["why"] is None:
            out["count"] = caom_count_of(raw)
    out["completed_utc"] = utc_text(now())
    return out


def count_query(sector: int, rights: str | None, now: Callable[[], dt.datetime] = utc_now,
                poster=caom_post, sleep: Callable[[float], None] = time.sleep, *,
                ledger: Journal | None = None) -> dict | None:  # fmt: skip
    """APPLY-V0519 item 4 (N6): ``caom_query`` repeated only while it returns no complete,
    verified answer (``count_of_query`` is None: a timeout, a connection error, a non-200 status,
    a truncated or unparsed body), at most COUNT_ATTEMPTS attempts in all, COUNT_WAIT_S apart, and
    none sent at or after the release cutoff (``caom_query``'s ``cutoff``, read once right before
    each POST: Codex lock round 13, finding 1). A verified answer is final and never repeated.
    Returns the last attempt, with every earlier attempt kept whole in ``earlier_attempts``; None
    when no attempt is sent (the query is left out of its round).

    With ``ledger`` (the query's attempt record, ``open_ledger``: committed and pushed to origin
    after every record; ADOPT2-V0519 item 4; Codex lock round 14, finding 4; round 15, findings 1
    to 3) each attempt is reserved (its numbered start pushed) before the clock is read and the
    POST sent, a reservation past the cutoff is closed as ``not sent`` (no POST), and the whole
    outcome is pushed before any wait or return. A restart resumes from the pushed record: a
    verified answer is reused (no request); after recorded failures the next attempt keeps the
    original limit and waits COUNT_WAIT_S from the last completion; a start without an outcome
    is closed as ``unfinished`` (explicit, counted as used), nothing more is sent, and the query
    is returned with ``attempt_state`` ``unfinished`` and no count."""
    cut = parse_utc(RELEASE_CUTOFF_UTC)
    done, state = resume_attempts(ledger, now)
    if state == UNFINISHED:
        return {"sector": int(sector), "rights": rights or "any",
                "request": caom_request(sector, rights), "url": CAOM_URL,
                "requested_utc": None, "completed_utc": None, "status": None,
                "response_text": None, "response_sha256": None, "count": None,
                "attempt_state": UNFINISHED,
                "why": "an attempt was started and has no recorded outcome (an interrupted run): "
                       "counted as used, no further request", "earlier_attempts": done}  # fmt: skip

    def reserve() -> None:
        ledger.append({"kind": "start", "n": len(done) + 1, "reserved_utc": utc_text(now())})

    def late(t: dt.datetime) -> None:
        ledger.append({"kind": "outcome", "n": len(done) + 1, "state": NOT_SENT,
                       "checked_utc": utc_text(t)})  # fmt: skip

    verified = bool(done) and count_of_query(done[-1], sector, rights) is not None
    final = state == NOT_SENT or verified or len(done) >= COUNT_ATTEMPTS
    if done and not final:
        left = parse_utc(done[-1]["completed_utc"]) + dt.timedelta(seconds=COUNT_WAIT_S) - now()
        if left.total_seconds() > 0:
            sleep(left.total_seconds())
    while not final:
        q = caom_query(sector, rights, now, poster, cutoff=cut,
                       reserve=None if ledger is None else reserve,
                       late=None if ledger is None else late)  # fmt: skip
        if q is None:
            break
        if ledger is not None:
            ledger.append({"kind": "outcome", "n": len(done) + 1, "attempt": q})
        done.append(q)
        if count_of_query(q, sector, rights) is not None or len(done) >= COUNT_ATTEMPTS:
            break
        sleep(COUNT_WAIT_S)
    return done[-1] | {"earlier_attempts": done[:-1]} if done else None


def outcome_ok(rec: dict) -> bool:
    """An attempt record's outcome: a sent attempt (``attempt``, a dict) or a closing state
    (``not sent`` or ``unfinished``), never both."""
    if "attempt" in rec:
        return isinstance(rec["attempt"], dict) and "state" not in rec
    return rec.get("state") in (NOT_SENT, UNFINISHED)


def ledger_attempts(recs: list[dict]) -> tuple[list[dict], dict | None]:
    """An attempt record's records after its header, read in order: the outcome records of the
    finished attempts, and the start record of an attempt without an outcome (None when every
    start has one). Each attempt is a ``start`` then an ``outcome`` record numbered 1, 2, ...;
    nothing follows a ``not sent`` or ``unfinished`` outcome; anything else refuses (a stop for
    the maintainer)."""
    done, open_ = [], None
    for rec in recs:
        n = len(done) + 1
        if not isinstance(rec, dict) or any(o.get("state") for o in done):
            raise StepRefused("an attempt record is out of order: stop for the maintainer")
        if open_ is None and rec.get("kind") == "start" and rec.get("n") == n:
            open_ = rec
        elif (open_ is not None and rec.get("kind") == "outcome" and rec.get("n") == n
              and outcome_ok(rec)):  # fmt: skip
            done.append(rec)
            open_ = None
        else:
            raise StepRefused("an attempt record is out of order: stop for the maintainer")
    return done, open_


def resume_attempts(ledger, now: Callable[[], dt.datetime]) -> tuple[list[dict], str | None]:
    """The sent attempts of an attempt record and its closing state (None, ``not sent`` or
    ``unfinished``). A start without an outcome (an interrupted run) is first closed, in the
    record, as ``unfinished``: explicit, counted as used, and nothing is sent after it (Codex lock
    round 15, finding 3; ADOPT2-V0519 item 4)."""
    if ledger is None:
        return [], None
    outs, open_ = ledger_attempts(ledger.recs[1:])
    if open_ is not None:
        ledger.append({"kind": "outcome", "n": open_["n"], "state": UNFINISHED,
                       "closed_utc": utc_text(now())})  # fmt: skip
        outs, open_ = ledger_attempts(ledger.recs[1:])
    state = outs[-1].get("state") if outs else None
    return [o["attempt"] for o in outs if "attempt" in o], state


def retries_ok(q: dict, sector: int, rights: str | None) -> bool:
    """A recorded query's earlier attempts (``count_query``) check: a list of fewer than
    COUNT_ATTEMPTS attempts of the same locked request and URL, none with a verified count (a
    verified answer is final); every attempt, the last one included, requested before the release
    cutoff and not after its completion, and each next one requested at least COUNT_WAIT_S after
    the completion of the one before (Codex lock round 13, finding 3)."""
    earlier = q.get("earlier_attempts", [])
    if not isinstance(earlier, list) or len(earlier) >= COUNT_ATTEMPTS:
        return False
    chain = [*earlier, q]
    if not all(isinstance(a, dict) for a in earlier):
        return False
    if any(a.get("request") != caom_request(sector, rights) or a.get("url") != CAOM_URL
           for a in earlier):  # fmt: skip
        return False
    if any(count_of_query(a, sector, rights) is not None for a in earlier):
        return False
    try:
        times = [(parse_utc(a["requested_utc"]), parse_utc(a["completed_utc"])) for a in chain]
    except (KeyError, ValueError, TypeError):
        return False
    cut = parse_utc(RELEASE_CUTOFF_UTC)
    wait = dt.timedelta(seconds=COUNT_WAIT_S)
    return all(start <= end and start < cut for start, end in times) and all(
        end + wait <= start
        for (_, end), (start, _) in zip(times, times[1:], strict=False))  # fmt: skip


def count_of_query(q: dict, sector: int, rights: str | None) -> int | None:
    """A recorded count query's count, or None unless it checks: the locked request and URL, HTTP
    200, the stored response text's SHA-256, and the count re-derived from that text equal to the
    recorded one."""
    if q.get("request") != caom_request(sector, rights) or q.get("url") != CAOM_URL:
        return None
    raw = q.get("response_text")
    if q.get("status") != 200 or not isinstance(raw, str):
        return None
    if sha_bytes(raw.encode("utf-8")) != q.get("response_sha256"):
        return None
    n = caom_count_of(raw.encode("utf-8"))
    return n if n is not None and n == q.get("count") else None


def checked_counts(queries: list[dict], sector: int) -> dict[str, tuple]:
    """A round's checked counts for ``sector`` by rights (``PUBLIC``, ``any``): each one query
    whose count checks (``count_of_query``), as ``(count, requested, completed)``; the times are
    None unless both parse and the request is not after the completion (a verified count with
    unusable times still counts as seen, but cannot time anything). The times are also None
    unless the query's earlier attempts check (``retries_ok``; APPLY-V0519 item 4). An earlier
    attempt with a verified count above zero is seen first, with unusable times, so a repeat
    after it can never hide it (Codex lock round 13, finding 2). A query that does not check is
    left out."""
    got = {}
    for rights in ("PUBLIC", None):
        key = rights or "any"
        q = [x for x in queries if x.get("sector") == sector and x.get("rights") == key]
        if len(q) != 1:
            continue
        earlier = q[0].get("earlier_attempts")
        if isinstance(earlier, list):
            for attempt in earlier:
                if not isinstance(attempt, dict):
                    continue
                n = count_of_query(attempt, sector, rights)
                if n is not None and n > 0:
                    got[key] = (n, None, None)
                    break
            if key in got:
                continue
        n = count_of_query(q[0], sector, rights)
        if n is None:
            continue
        try:
            t0, t1 = parse_utc(q[0]["requested_utc"]), parse_utc(q[0]["completed_utc"])
        except (KeyError, ValueError, TypeError):
            t0 = t1 = None
        usable = t0 is not None and t0 <= t1 and retries_ok(q[0], sector, rights)
        got[key] = (n, t0, t1) if usable else (n, None, None)
    return got


def observation(queries: list[dict], sector: int) -> dict | None:
    """One observation of a sector: its PUBLIC and its unfiltered count, both checked with
    usable times (``checked_counts``), with the earliest request and the latest completion time;
    None otherwise (a failed or untimed query is no evidence of when)."""
    got = checked_counts(queries, sector)
    if set(got) != {"PUBLIC", "any"} or any(v[1] is None for v in got.values()):
        return None
    return {"public": got["PUBLIC"][0], "any": got["any"][0],
            "requested": min(got["PUBLIC"][1], got["any"][1]),
            "completed": max(got["PUBLIC"][2], got["any"][2])}  # fmt: skip


def zero_count_ok(rec: dict, sector: int, lock_utc: str) -> str | None:
    """None if the committed pre-lock record shows zero SPOC 2-minute timeseries for ``sector``,
    with and without the rights filter (``observation``), completed before the lock; otherwise
    why not."""
    ob = observation(rec.get("queries") or [], sector)
    if ob is None:
        return f"no checked pre-lock count for sector {sector}"
    if not ob["completed"] < parse_utc(lock_utc):
        return "the pre-lock count was not completed before the lock"
    if ob["public"] != 0 or ob["any"] != 0:
        return f"the pre-lock count is {ob['public']} public, {ob['any']} in all, not zero"
    return None


def sector_eligibility(sector: int, lock_utc: str, locked_drn: set[int] | None,
                       zero_why: str | None, rounds: list[dict], release: dict | None,
                       cutoff_utc: str = RELEASE_CUTOFF_UTC) -> dict:  # fmt: skip
    """The pool rule, section 2, under ELIG-V0519 item 1. ``rounds`` are the post-lock count
    steps in their committed order, each ``{"step", "push_utc", "queries"}`` (``push_utc``: the
    created_at of the step commit's push run, or None). Eligible only if the locked release-note
    index parsed whole and does not list the sector, the pre-lock count is zero
    (``zero_count_ok``), and the round of the sector's first checked PUBLIC count above zero is a
    public observation (``PUBLICLY_AVAILABLE``: both counts checked, the unfiltered one not below
    the PUBLIC one), completed and pushed at or before the release cutoff, its push not before
    its completion, preceded by a zero observation (both counts checked and zero) requested after
    the lock timestamp and pushed, not before its completion, before the public observation was
    requested. Times of this machine and GitHub's are compared with CLOCK_TOLERANCE_S, against
    eligibility. Then the supporting condition (pool rule amendment 1, section 3;
    ``RELEASE_EVIDENCE``): ``release``, the sector's checked release query
    (``release_of_record``), must show rows, every one with a ``t_obs_release``, not fewer than
    the first PUBLIC count, and its earliest date must be strictly after the lock timestamp (the
    lock commit's push). The date is not compared with the counts' times (a nominal midnight date
    can precede the first load: the amendment's limit 3). The bracket's zero is the latest zero
    observation pushed before the public request (Codex lock round 11, finding 1). Listed in the
    index: not eligible. No checked pre-lock zero (finding 3), a first public count without such
    a pair or witnesses, a zero after a positive count, before or after the first public count
    (not monotonic; finding 2), a count query of the sector recorded ``unfinished`` in a round up
    to the deciding one (Codex lock round 15, finding 3: an unknown outcome; polling stops after
    it, so no later round replaces it), no checked release query, a failed supporting condition,
    and anything else missing or ambiguous: unresolved."""
    out = {"sector": int(sector), "eligible": False}

    def unresolved(why: str) -> dict:
        return out | {"state": "unresolved", "why": why}

    if locked_drn is None:
        return unresolved("the locked release-note index has no parse")
    if sector in locked_drn:
        return out | {"state": "not eligible", "why": "listed in the locked release-note index"}
    if zero_why is not None:  # Codex lock round 11, finding 3: missing evidence is unresolved
        return unresolved(f"no checked pre-lock zero count: {zero_why}")
    tol = dt.timedelta(seconds=CLOCK_TOLERANCE_S)
    lock_t, cut = parse_utc(lock_utc), parse_utc(cutoff_utc)
    zeros, positive = [], None  # zeros: (step, push) in order; positive: a listed count's step
    for i, r in enumerate(rounds):
        if sector in unfinished_sectors([r]):  # Codex lock round 15, finding 3: checked first
            return unresolved(f"{r.get('step')}: a count query of the sector is unfinished (an "
                              "attempt with no recorded outcome)")  # fmt: skip
        got = checked_counts(r.get("queries") or [], sector)
        ob = observation(r.get("queries") or [], sector)
        try:
            pushed = parse_utc(r.get("push_utc"))
        except (ValueError, TypeError):
            pushed = None
        step = r.get("step")
        if got.get("PUBLIC", (0,))[0] > 0:  # the first checked public count decides
            if ob is None or ob["any"] < ob["public"]:
                return unresolved(f"{step}: the first public count is not a consistent, timed "
                                  "pair")  # fmt: skip
            if pushed is None or pushed + tol < ob["completed"]:
                return unresolved(f"{step}: no push witness of the first public count")
            if not (ob["completed"] <= cut and pushed <= cut):
                return unresolved("the first public count is not witnessed by the cutoff")
            # the latest zero pushed before the public request (Codex lock round 11, finding 1)
            zero = next((z for z in reversed(zeros) if z[1] + tol <= ob["requested"]), None)
            if zero is None:
                return unresolved("no qualifying zero count precedes the first public request")
            for later in rounds[i + 1 :]:  # round 11, finding 2: a later zero contradicts it
                lob = observation(later.get("queries") or [], sector)
                if lob is not None and lob["public"] == lob["any"] == 0:
                    return unresolved(f"{later.get('step')}: a zero count after the positive "
                                      f"count of {step}")  # fmt: skip
            bracket = {"last_zero": zero[0], "first_public": step}
            if not isinstance(release, dict):
                return unresolved("no checked release query (t_obs_release)")
            if release["n"] == 0 or release["n_dated"] != release["n"]:
                return unresolved("the release query shows no rows, or a row without a release "
                                  "date")  # fmt: skip
            if release["n"] < ob["public"]:
                return unresolved("the release query shows fewer rows than the first public "
                                  "count")  # fmt: skip
            d = mjd_utc(release["first_mjd"])
            if not d > lock_t:
                return unresolved("the earliest release date is not strictly after the lock push")
            why = ("zero after the lock; first public count by the cutoff; earliest t_obs_release "
                   "after the lock push")  # fmt: skip
            return out | {"eligible": True, "state": "eligible", "bracket": bracket,
                          "t_obs_release_utc": utc_text(d), "why": why}  # fmt: skip
        if got.get("any", (0,))[0] > 0:
            positive = positive or step  # listed but not public: no later zero can bracket
        elif ob is not None and positive is not None:
            return unresolved(f"{step}: a zero count after the positive count of {positive}")
        elif ob is not None and ob["requested"] > lock_t + tol and pushed is not None and (
                pushed + tol >= ob["completed"]):  # fmt: skip
            zeros.append((step, pushed))
    return unresolved("no public count witnessed by the cutoff")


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


def exposed_tool(root: Path = ROOT):
    """``lock/tools/exposed_tics.py`` (hashed in the lock): its REQUIRED and ``required_check``."""
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("exposed_tics_v0519", root / EXPOSED_TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def exposure_exclusions(exposed: dict, lock_parent: str, record: Callable[[str], bytes],
                        parent_file: Callable[[str], bytes], tool=None) -> set[int]:  # fmt: skip
    """The pool rule, section 4.1 (LOCKPREP-V0519, item 4): the locked inventory, checked whole.
    Its schema and provenance (run on the lock commit's parent); its required records equal to
    ``exposed_tics.required_check`` recomputed here on the files of the lock commit's parent
    against the inventory's union (each REQUIRED source and field read, nonempty, in the union).
    Each gap needs a disposition ``{"record": <a path in the lock commit>, "record_sha256": <its
    SHA-256>}`` whose record (``record`` returns its bytes at the lock commit) has the schema
    GAP_SCHEMA, names this gap (``gap`` equal to the gap's ``source``), a ``kind`` ``bounded`` or
    ``superset``, and the TICs it excludes (``tics``): those TICs, read from the authenticated
    record itself, are excluded. A gap is never assumed harmless: anything else raises
    ``ValueError`` (the frame is unresolved)."""
    if exposed.get("schema") != EXPOSED_SCHEMA:
        raise ValueError("the exposed-TIC inventory is not of the locked schema")
    if exposed.get("repository_head") != lock_parent:
        raise ValueError("the exposed-TIC inventory was not run on the lock commit's parent")
    tics, gaps = exposed.get("tics"), exposed.get("gaps")
    if not isinstance(tics, list) or not all(is_tic(t) for t in tics) or not isinstance(gaps, list):
        raise ValueError("the exposed-TIC inventory has no TIC list or no gap list")
    out = set(tics)
    tool = tool or exposed_tool()
    want = tool.required_check({p: parent_file(p) for p, _k in tool.REQUIRED}, out)
    if exposed.get("required") != want or not all(r.get("ok") is True for r in want):
        raise ValueError("the required exposure records are not read whole into the union")
    for g in gaps:
        d = g.get("disposition") if isinstance(g, dict) else None
        if not isinstance(d, dict) or not isinstance(d.get("record"), str):
            raise ValueError(f"an exposure gap without a disposition: {g!r}"[:300])
        raw = record(d["record"])
        if sha_bytes(raw) != d.get("record_sha256"):
            raise ValueError(f"the disposition record {d['record']} does not check")
        ev = json.loads(raw)
        ev = ev if isinstance(ev, dict) else {}
        tics_ok = isinstance(ev.get("tics"), list) and all(is_tic(t) for t in ev["tics"])
        if (ev.get("schema") != GAP_SCHEMA or ev.get("gap") != g.get("source")
                or ev.get("kind") not in ("bounded", "superset") or not tics_ok):  # fmt: skip
            raise ValueError(f"the disposition record {d['record']} is not this gap's evidence")
        out |= set(ev["tics"])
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


def take_lock(lock: Path) -> None:
    """A writer's lock, created exclusively (``JournalError`` if it exists: another writer, or a
    crash, never recovered by code)."""
    lock.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError as exc:
        raise JournalError(f"{lock.name} exists: another writer, or a crash") from exc
    try:  # a failed write keeps the lock file (a stop for the maintainer); round 17, n1
        os.write(fd, str(os.getpid()).encode())
    finally:
        os.close(fd)


def release_lock(lock: Path) -> None:
    if lock.is_file():
        lock.unlink()


class Journal:
    """An append-only JSON-lines journal. Each record carries ``prev``, the SHA-256 of the
    previous line (the header's is ``None``); a torn, malformed or unchained line refuses. One
    writer at a time: ``lock`` is created exclusively (``take_lock``; with ``held``, the caller
    already holds it and releases it if construction fails) and removed by ``close``; a lock
    left by a crash is never recovered by code (the run stops for the maintainer)."""

    def __init__(self, path: Path, header: dict, lock: Path, *, held: bool = False) -> None:
        self.path, self.lock, self.closed = path, lock, True
        path.parent.mkdir(parents=True, exist_ok=True)
        if not held:
            take_lock(lock)
        self.closed = False
        try:
            self.recs, self.last = read_chain(path)
            if not self.recs:
                self.append(header)
            elif {k: v for k, v in self.recs[0].items() if k != "prev"} != header:
                raise JournalError(f"{path.name}: the header is not this run's")
        except Exception:
            if held:  # a held lock is its caller's to release (Codex lock round 17, finding 1)
                self.closed = True
            else:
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
        """Releases the lock once: a second call never removes a later writer's lock."""
        if not self.closed:
            self.closed = True
            release_lock(self.lock)


def read_chain(path: Path) -> tuple[list[dict], str | None]:
    """Every record of a journal and the SHA-256 of its last line; refuses (``JournalError``) a
    torn last line, a line that is not JSON or a broken chain."""
    if not path.is_file():
        return [], None
    return chain_of(path.read_bytes(), path.name)


def chain_of(raw: bytes, name: str) -> tuple[list[dict], str | None]:
    """``read_chain`` on a journal's bytes (a pushed blob, for the results)."""
    if raw and not raw.endswith(b"\n"):
        raise JournalError(f"{name}: the last line is torn")
    out, last = [], None
    for i, line in enumerate(raw.splitlines(), 1):
        try:
            rec = json.loads(line)
        except ValueError as exc:
            raise JournalError(f"{name}: line {i} is not JSON") from exc
        if not isinstance(rec, dict) or rec.get("prev") != last:  # Codex lock round 15, n1
            raise JournalError(f"{name}: line {i} breaks the chain")
        out.append(rec)
        last = sha_bytes(line)
    return out, last


def check_caps(used: dict, next_cost: dict, caps: dict = CAPS) -> str | None:
    """A cap stop when the next step could take any resource above CAP_STOP_FRACTION of its cap."""
    for k, cap in caps.items():
        if used.get(k, 0) + next_cost.get(k, 0) > CAP_STOP_FRACTION * cap:
            return f"cap reached: {k} would pass {CAP_STOP_FRACTION:.0%} of {cap:g}"
    return None


def star_cpu_check(used_cpu: float, costs: list[float], first_bound: float) -> str | None:
    """ELIG-V0519 item 3, before each star is sized or scored: the CPU used so far plus the
    largest per-star cost measured in this run (``first_bound`` before any) must stay within
    CAP_STOP_FRACTION of the CPU cap; otherwise why not."""
    return check_caps({"cpu_s": used_cpu}, {"cpu_s": max(costs) if costs else first_bound},
                      {"cpu_s": CAPS["cpu_s"]})  # fmt: skip


class CapReached(Exception):  # noqa: N818 (a registered stop, not a bug)
    pass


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
    SECTOR are not the assigned TIC and sector). Only astropy's documented FITS format errors
    (``OSError``, ``VerifyError``) make "not a readable FITS file"; any other exception
    propagates (the reader turns it into a ``WalkStop``: nothing consumed)."""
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
    except (OSError, fits.VerifyError) as exc:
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


def panel_identity(walk_res: dict, positions: list[dict]) -> list[list]:
    """The panel's star list the walk fixes: (class, TIC, sector, file, product SHA-256, A) of
    every admitted TIC, quiet then active, each in walk order, from its position record."""
    by_tic = {r["tic"]: r for r in positions if r.get("kind", "position") == "position"}
    return [[cls, tic, by_tic[tic]["sector"], by_tic[tic]["file"], by_tic[tic]["sha256"],
             by_tic[tic]["A"]] for cls in ("quiet", "active")
            for tic in walk_res["admitted"][cls]]  # fmt: skip


def freeze_panel(walk_res: dict, positions: list[dict], seed: str, lc_dir: Path,
                 bitmask: int, used_cpu: float = 0.0, cpu=time.process_time) -> dict:  # fmt: skip
    """The panel of every admitted TIC (``panel_identity``): its product (the bytes the walk
    classified, by SHA-256) and the harness's 20 slots; bound to the finished walk's admissions
    and journal. Before each star is sized, ``star_cpu_check`` (ELIG-V0519 item 3); a stop raises
    ``CapReached``."""
    stars, costs = [], []
    for cls, tic, sector, file, sha, a in panel_identity(walk_res, positions):
        why = star_cpu_check(used_cpu, costs, SIZE_CPU_RESERVE_S)
        if why:
            raise CapReached(f"the panel's sizing stops before TIC {tic}: {why}")
        c0 = cpu()
        t, f, s = h.curve_from_product(product_bytes(lc_dir, sha), bitmask)
        stars.append({"class": cls, "tic": tic, "sector": sector, "file": file,
                      "product_sha256": sha, "A": a,
                      "manifest": h.size_star(t, f, s, seed, tic)})  # fmt: skip
        costs.append(cpu() - c0)
        used_cpu += costs[-1]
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
        costs: list[float] = []

        def close(reason: str, detail: str = "") -> str:
            j.append({"kind": "closed", "reason": reason, "detail": detail[:300],
                      "utc": utc_text(now())})  # fmt: skip
            return reason

        for star in panel["stars"]:
            tic = star["tic"]
            why = star_cpu_check(used.get("cpu_s", 0.0), costs, MEASURE_CPU_RESERVE_S)
            if why:
                return close("cap reached", f"before TIC {tic}: {why}")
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
            costs.append(took)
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


def measurement_state(panel: dict, recs: list[dict], started: bool, lost: bool = False) -> str:
    """The deterministic measurement status (L4; scope: every admitted star, locked). ``not
    run``: no pushed start record. ``complete``: the journal is verified and closed ``done``, and
    every panel star has its verified rows, and the working journal is the pushed one. ``lost``
    (the working journal missing or differing from the pushed one; Codex lock round 8, finding
    4) and every other start (no journal, no closure, any other closure, a missing star):
    ``interrupted``: the batch did not complete or local state was lost; nothing is ever
    rescored."""
    if not started:
        return "not run"
    if not recs or lost:
        return "interrupted"
    got = verified_records(panel, recs)
    if recs[-1].get("kind") != "closed" or recs[-1].get("reason") != "done":
        return "interrupted"
    ok = all((got.get(s["tic"]) or {}).get("rows") is not None for s in panel["stars"])
    return "complete" if ok else "interrupted"


def final_decision(panel: dict | None, recs: list[dict], started: bool, upstream=(),
                   lost: bool = False) -> dict:  # fmt: skip
    """``decide`` under Path 2. No finished walk (``panel`` None) gives ``results`` None. Every
    admitted TIC of the panel is passed, with empty rows where it has no verified rows; ``lost``
    as in ``measurement_state``."""
    if panel is None:
        return h.decide(None, PATH, "not run", upstream)
    state = measurement_state(panel, recs, started, lost)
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

PREVIOUS = {"frame": "eligibility", "order": "frame", "walk": "order", "panel": "walk",
            "measure-start": "panel"}  # fmt: skip
COUNT_STEP = re.compile(r"count-(\d{3})")


def count_step(k: int) -> str:
    """The k-th post-lock count step (``count-001`` follows the lock record)."""
    return f"count-{k:03d}"


def prev_ok(step: str, prev_step: str | None) -> bool:
    """The registered predecessor: ``count-001`` follows the lock record and each count the one
    before it; the eligibility follows the last count (or the lock record when no count exists);
    the other steps follow PREVIOUS."""
    m = COUNT_STEP.fullmatch(step)
    if m:
        k = int(m.group(1))
        return prev_step == ("lock-record" if k == 1 else count_step(k - 1))
    if step == "eligibility":
        return prev_step == "lock-record" or bool(COUNT_STEP.fullmatch(prev_step or ""))
    want = PREVIOUS.get(step)
    return want is None or prev_step == want


class StepRefused(Exception):  # noqa: N818 (a refusal, not a bug)
    """A step's precondition does not hold; nothing was written."""


class NotPushed(StepRefused):
    """A file's last commit is not in ``origin/main`` (committed locally, never pushed)."""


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
        raise NotPushed(f"{rel}: commit {commit} is not pushed")
    return {"path": rel, "commit": commit}


def ever_committed(root: Path, rel: str) -> bool:
    return bool(git_out(root, "log", "-1", "--format=%H", "--", rel))


def commit_checked(root: Path, msg: Path) -> None:
    """The staged paths committed through ``scripts/commit_checked.py`` with the message file."""
    r = subprocess.run([sys.executable, "scripts/commit_checked.py", "-F", str(msg)], cwd=root,  # noqa: S603
                       capture_output=True, text=True, check=False)  # fmt: skip
    if r.returncode != 0:
        raise StepRefused(f"commit refused: {r.stdout.strip()} {r.stderr.strip()}"[:500])


def git_publish(root: Path, paths: list[str], message: str, commit=None) -> str:
    """Commit ``paths`` (``commit``: through ``scripts/commit_checked.py``; an order proof, no test
    job) and push that exact commit to ``main`` as one fast-forward. Runner publications are
    serialized in the checkout (Codex lock round 16, finding 2): after a fresh fetch, ``HEAD`` must
    be ``origin/main`` and the index clean, so a local-only commit (a failed push) or a divergent
    one stops every later publication for the maintainer; the new commit's parent must be the
    fetched tip and its changed paths exactly the staged ones, and ``origin/main`` must be that
    commit after the push. Codex lock round 17, findings 2 and 3: one exclusive checkout-wide
    publication lock (``PUBLISH_LOCK``) is held from before the fetch to the last check (a lock
    left by a crash is a stop); the staged paths must be among ``paths`` (anything else refuses
    before the commit); with nothing staged, ``HEAD`` must still be the fetched tip and each
    path's working bytes must be its blob at that tip, and the commit returned is the tip's last
    commit touching them."""
    commit = commit or (lambda msg: commit_checked(root, msg))
    lock = root / PUBLISH_LOCK
    try:
        take_lock(lock)
    except JournalError as exc:
        raise StepRefused(f"the publication lock is held ({exc}): stop for the maintainer") from exc
    try:
        git_out(root, "fetch", "origin", "main")
        tip = git_out(root, "rev-parse", "origin/main")
        if git_out(root, "rev-parse", "HEAD") != tip:
            raise StepRefused("HEAD is not origin/main (a commit never pushed, or a divergent "
                              "one): nothing is published; stop for the maintainer")  # fmt: skip
        if git_out(root, "diff", "--cached", "--name-only"):
            raise StepRefused("the index is not clean: nothing is published; stop for the "
                              "maintainer")  # fmt: skip
        git_out(root, "add", "--", *paths)
        staged = set(git_out(root, "diff", "--cached", "--name-only").splitlines())
        if not staged <= set(paths):
            raise StepRefused(f"paths other than {paths} are staged: {sorted(staged - set(paths))}"
                              ": nothing is published; stop for the maintainer")  # fmt: skip
        if not staged:  # nothing new: each path must be in the fetched tip as it is here
            if git_out(root, "rev-parse", "HEAD") != tip:
                raise StepRefused("HEAD moved during the publication: stop for the maintainer")
            for p in paths:
                here = git_out(root, "hash-object", "--", p)
                if git_out(root, "rev-parse", f"{tip}:{p}") != here:
                    raise StepRefused(f"{p} is not origin/main's: stop for the maintainer")
            head = git_out(root, "log", "-1", "--format=%H", tip, "--", *paths)
            if not head:
                raise StepRefused(f"{paths} were never committed")
            return head
        msg = root / RUN_DIR_REL / "commit-message.txt"
        msg.parent.mkdir(parents=True, exist_ok=True)
        msg.write_text(f"{message}\n\nCI: order-proof\n", encoding="utf-8", newline="\n")
        commit(msg)
        head = git_out(root, "rev-parse", "HEAD")
        changed = set(git_out(root, "diff-tree", "--no-commit-id", "--name-only", "-r",
                              head).splitlines())  # fmt: skip
        if git_out(root, "rev-parse", f"{head}^") != tip or changed != staged:
            raise StepRefused(f"the commit {head} is not one commit of the staged paths on "
                              "origin/main: stop for the maintainer")  # fmt: skip
        git_out(root, "push", "origin", f"{head}:refs/heads/main")
        git_out(root, "fetch", "origin", "main")
        if git_out(root, "rev-parse", "origin/main") != head:
            raise StepRefused(f"origin/main is not {head} after the push: stop for the maintainer")
        return head
    finally:
        release_lock(lock)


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
    ``code_hash`` (the working tree's), ``tree_hash`` (a commit's), ``blob`` (a file's bytes
    at a commit), ``pushed`` (the last commit of ``origin/main`` touching a file, or None) and
    ``last`` (the last commit of HEAD touching a file, or None); ``fetch`` (brings
    ``origin/main`` up to date before the pushed history is read); ``synced`` (``HEAD`` is
    ``origin/main``: no local-only commit, such as one whose push failed)."""

    def __init__(self, root: Path = ROOT, *, evidence=None, publish=None, get_json=github_json,
                 now: Callable[[], dt.datetime] = utc_now, code_hash=None, tree_hash=None,
                 committed=None, parent=None, ancestor=None, blob=None, pushed=None,
                 last=None, fetch=None, synced=None):  # fmt: skip
        self.fetch = fetch or (lambda: git_out(self.root, "fetch", "origin", "main"))
        self.synced = synced or (lambda: git_out(self.root, "rev-parse", "HEAD") == git_out(
            self.root, "rev-parse", "origin/main"))  # fmt: skip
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
        self.blob = blob or (lambda c, rel: subprocess.run(  # noqa: S603, S607
            ["git", "cat-file", "blob", f"{c}:{rel}"], cwd=self.root, capture_output=True,
            check=True).stdout)  # fmt: skip
        self.pushed = pushed or (lambda rel: git_out(  # the last pushed commit touching rel
            self.root, "log", "-1", "--format=%H", "origin/main", "--", rel) or None)  # fmt: skip
        self.last = last or (lambda rel: git_out(  # the last local commit touching rel
            self.root, "log", "-1", "--format=%H", "HEAD", "--", rel) or None)  # fmt: skip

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
        prev = art.get("prev")
        if step not in ("lock-record", "results") and not prev_ok(step, (prev or {}).get("step")):
            raise StepRefused(f"{rel} does not follow its registered predecessor")
        if prev is not None and prev != {"step": prev.get("step"),
                                         "sha256": self.load(prev["step"])["_sha256"]}:  # fmt: skip
            raise StepRefused(f"{rel} is not bound to the committed {prev.get('step')}")
        return art | {"_sha256": sha_bytes(raw), "_commit": ev["commit"]}

    def write(self, step: str, body: dict, prev: str | None = None, also: tuple = ()) -> dict:
        """Write a step once (never rewritten), bound to its committed predecessor, then commit
        and push it (with ``also``, more paths). A step present locally, ever committed or pushed
        refuses; the file is created exclusively, so of two writers that both passed that check
        the second refuses and leaves the first one's bytes untouched (Codex lock round 17,
        finding 4)."""
        rel = self.rel(step)
        if self.exists(step) or self.committed(rel) or self.pushed(rel) is not None:
            raise StepRefused(f"{rel} exists or was committed; a step is never rewritten")
        prev = prev or PREVIOUS.get(step)
        art = {"step": step, "schema": SCHEMA, "labels": LABELS} | body
        if prev is not None:
            art["prev"] = {"step": prev, "sha256": self.load(prev)["_sha256"]}
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with path.open("xb") as f:
                f.write((json.dumps(art, sort_keys=True, indent=1) + "\n").encode("ascii"))
        except FileExistsError as exc:
            why = f"{rel} was written by another writer: stop for the maintainer"
            raise StepRefused(why) from exc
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
    """After the lock is pushed, before anything else: the lock timestamp (the lock commit's push
    run), the locked files' SHA-256, the pins (the runner and the harness as committed in the
    lock, and the lock tree's code hash) and the seed (``harness19.pool_seed``). The driver then
    runs the first post-lock count (``step_count``) at once (ELIG-V0519 item 1 (b))."""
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


def count_steps(run: Run) -> list[dict]:
    """The committed post-lock count steps, in order (each loaded and chain-checked). A count
    committed once or pushed but missing locally refuses (a lost record; Codex lock round 14,
    finding 3)."""
    out, k = [], 1
    while run.exists(count_step(k)):
        out.append(run.load(count_step(k)))
        k += 1
    rel = run.rel(count_step(k))
    if run.committed(rel) or run.pushed(rel):
        raise StepRefused(f"{count_step(k)} was committed but is missing: stop for the maintainer")
    return out


def recorded(run: Run, step: str) -> bool:
    """A step written locally, ever committed, or pushed (Codex lock round 14, finding 3)."""
    rel = run.rel(step)
    return run.exists(step) or bool(run.committed(rel)) or run.pushed(rel) is not None


def attempt_rel(key: str) -> str:
    """The committed path of an attempt record."""
    return f"{RUN_DOC_REL}/attempts/{key}.jsonl"


class AttemptLedger:
    """An attempt record (``open_ledger``): its journal, every record of which is committed and
    pushed to origin (``Run.publish``) before the runner goes on. A failed push raises: the
    request after a start is then never sent, and a restart stops for the maintainer."""

    def __init__(self, journal: Journal, publish: Callable[[], object]) -> None:
        self.journal, self._publish = journal, publish

    @property
    def recs(self) -> list[dict]:
        return self.journal.recs

    def append(self, rec: dict) -> dict:
        out = self.journal.append(rec)
        self._publish()
        return out

    def close(self) -> None:
        self.journal.close()


def open_ledger(run: Run, key: str, binding: dict) -> AttemptLedger:
    """The authoritative attempt record of one request (APPLY-V0519 item 4; ADOPT2-V0519 item 4;
    Codex lock round 14, findings 1 and 4; round 15, finding 1): a chained journal committed and
    pushed under ``RUN_DOC_REL/attempts/<key>.jsonl`` after every record, whose header binds it
    to the lock commit, the step, the sector and the exact request; a writer's lock in the run's
    cache allows one writer at a time, and it is taken before the record is read, checked or
    restored and held through every append and push (Codex lock round 16, finding 1: a caller
    that cannot take it leaves the file untouched). The pushed history decides (the caller
    fetches origin first): a record never pushed must be absent locally (or hold only its
    header, written before a first push that did not happen) and never committed; a pushed one
    must be the last local commit touching it, and the working file must equal its pushed blob
    (a missing file is restored from the blob). A missing, empty, shorter or diverging local
    record, another binding, a torn or unchained line, or a writer's lock left by a crash never
    authorizes a request or a fresh budget: a stop for the maintainer."""
    rel = attempt_rel(key)
    path = run.root / rel
    header = {"schema": SCHEMA, "kind": "attempt-ledger"} | binding

    def stop(why: str) -> StepRefused:
        return StepRefused(f"the attempt record {key} {why}: stop for the maintainer")

    lock = run.cache / "attempts" / f"{key}.lock"
    try:
        take_lock(lock)  # before the record is read, checked or restored
    except JournalError as exc:
        raise stop(f"does not check ({exc})") from exc
    try:
        pushed = run.pushed(rel)
        if pushed is None:
            if run.committed(rel):
                raise stop("was committed but never pushed")
            if path.exists():
                recs, _last = read_chain(path)
                if [{k: v for k, v in x.items() if k != "prev"} for x in recs] != [header]:
                    raise stop("exists locally but was never pushed")
        else:
            if run.last(rel) != pushed:
                raise stop("has a local history that is not its pushed record")
            blob = run.blob(pushed, rel)
            if not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(blob)
            elif path.read_bytes() != blob:
                raise stop("differs from its pushed record")
        journal = Journal(path, header, lock, held=True)
    except JournalError as exc:
        release_lock(lock)
        raise stop(f"does not check ({exc})") from exc
    except BaseException:
        release_lock(lock)
        raise
    return AttemptLedger(journal, lambda: run.publish(
        [rel], f"v0.5.19 run: attempt record {key} (#218, #224)"))  # fmt: skip


def fetched(run: Run) -> None:
    """Origin fetched, and the checkout on it: a commit that is not on ``origin/main`` (a failed
    push of a step or an attempt record) stops the step before any record is opened or any
    request sent (Codex lock round 16, finding 2)."""
    run.fetch()
    if not run.synced():
        raise StepRefused("the checkout has a commit that is not on origin/main (a failed push): "
                          "stop for the maintainer")  # fmt: skip


def record_pushed(run: Run, key: str) -> bool:
    """An attempt record exists in the pushed history (it was reserved at least once)."""
    return run.pushed(attempt_rel(key)) is not None


def unfinished_sectors(rounds: list[dict]) -> set[int]:
    """The sectors with a count query recorded ``unfinished`` in any round (Codex lock round 15,
    finding 3): never polled again, and unresolved."""
    return {q.get("sector") for c in rounds for q in c.get("queries") or []
            if isinstance(q, dict) and q.get("attempt_state") == UNFINISHED}  # fmt: skip


def step_count(run: Run, poster=caom_post, sleep=time.sleep) -> dict:
    """ELIG-V0519 item 1 (b) and (c): one round of count-only queries (``caom_query``, PUBLIC
    and with no rights filter) for each priority sector without a checked public count yet,
    committed and pushed as the next ``count-NNN`` step, each query repeated only while it has no
    complete, verified answer (``count_query``); it first waits until CLOCK_TOLERANCE_S
    after the lock timestamp. Refused once the eligibility is written or at or after the release
    cutoff (a later count is no evidence). Each query has its attempt record (``open_ledger``,
    keyed by the step, the sector and the rights filter, pushed to origin; Codex lock round 14,
    finding 4; round 15, finding 1), so a restart of an unfinished round resumes each query from
    its pushed record and the round keeps its number; the step's commit stays the round's push
    witness. A sector with a query recorded ``unfinished`` is not polled again: in its round its
    unsent companion is skipped, and later rounds leave it out (round 15, finding 3)."""
    fetched(run)
    run.final()
    if recorded(run, "eligibility"):
        raise StepRefused("the eligibility is written: no more counts")
    lock = run.lock()
    wait = parse_utc(lock["timestamp_utc"]) + dt.timedelta(seconds=CLOCK_TOLERANCE_S) - run.now()
    if wait.total_seconds() > 0:
        sleep(wait.total_seconds() + 1)
    if run.now() >= parse_utc(RELEASE_CUTOFF_UTC):
        raise StepRefused("the release cutoff passed: no more counts")
    done = count_steps(run)
    public = {s for c in done for s in SECTOR_PRIORITY
              if checked_counts(c["queries"], s).get("PUBLIC", (0,))[0] > 0}  # fmt: skip
    stopped = unfinished_sectors(done)
    sectors = [s for s in SECTOR_PRIORITY if s not in public and s not in stopped]
    if not sectors:
        raise StepRefused("no priority sector is left to count (each has a public count or an "
                          "unfinished query): no more counts")  # fmt: skip
    step, queries = count_step(len(done) + 1), []
    for s in sectors:
        unfinished = False
        for rights in ("PUBLIC", None):
            key = f"{step}-{s}-{rights or 'any'}"
            if unfinished and not record_pushed(run, key):
                continue  # the unsent companion of an unfinished query
            led = open_ledger(run, key, {
                "lock_commit": lock["lock_commit"], "step": step, "sector": s,
                "rights": rights or "any", "url": CAOM_URL,
                "request": caom_request(s, rights)})  # fmt: skip
            try:
                q = count_query(s, rights, run.now, poster, sleep, ledger=led)
            finally:
                led.close()
            if q is not None:  # one with no attempt sent before the cutoff is left out
                queries.append(q)
                unfinished = unfinished or q.get("attempt_state") == UNFINISHED
    if not queries:
        raise StepRefused("the release cutoff passed before any query was sent: no round")
    prev = done[-1]["step"] if done else "lock-record"
    body = {"sectors": sectors, "queries": queries, "definition": PUBLICLY_AVAILABLE}
    return run.write(step, body, prev=prev)


def step_eligibility(run: Run, getter=None, sleep=time.sleep) -> dict:
    """At the release cutoff, inside its window, before any TIC is extracted: each priority
    sector's state (``sector_eligibility``) from the locked index, the locked pre-lock count,
    the committed post-lock counts, each with its push run's time (None when there is not exactly
    one), each count's commit a descendant of, and not, its predecessor's (from the lock
    record's), and the sector's release query (``release_capture``, made now, metadata only;
    checked by ``release_of_record``); bound to the last count. Refused once the eligibility is
    written, committed or pushed, before any request (Codex lock round 13, finding 4; round 14,
    finding 3). Each sector's supporting request has its attempt record (``open_ledger``, bound
    to the lock commit, the sector, the exact TAP URL and the window's moment, pushed to origin;
    round 14, finding 1; round 15, findings 1 and 2): before a request its numbered attempt is
    reserved and pushed, then the clock is read (outside the window: closed as ``not sent``), and
    its complete outcome is pushed before any wait, the next sector or the return. A restart
    reuses a verified answer, resumes after recorded failures at the next attempt with the
    remaining limit, the original window and the wait, and closes an attempt started without a
    recorded outcome as ``unfinished`` and sends nothing more (the sector is then
    unresolved)."""
    from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

    fetched(run)
    run.final()
    if recorded(run, "eligibility"):
        raise StepRefused("the eligibility is recorded: no supporting request is repeated")
    lock = run.lock()
    moment = _in_window(run)
    drn = drn_sectors(run.locked(lock, "drn"))
    zero = json.loads(run.locked(lock, "zero_count"))
    rounds, before = [], run.load("lock-record")["_commit"]
    for c in count_steps(run):
        if c["_commit"] == before or not run.ancestor(before, c["_commit"]):
            raise StepRefused(f"{c['step']} is not committed after its predecessor")
        before = c["_commit"]
        runs = fetch_push_runs(REPOSITORY, c["_commit"], run.get_json)
        try:
            push = push_record(c["_commit"], runs)["timestamp_utc"]
        except StepRefused:
            push = None
        rounds.append({"step": c["step"], "push_utc": push, "queries": c["queries"]})
    out, dates = [], {}
    for s in SECTOR_PRIORITY:
        zwhy = zero_count_ok(zero, s, lock["timestamp_utc"])
        led = open_ledger(run, f"eligibility-{s}", {
            "lock_commit": lock["lock_commit"], "step": "eligibility", "sector": s,
            "url": tap_release_url(s), "moment": utc_text(moment)})  # fmt: skip
        try:
            dates[str(s)] = release_capture(s, moment, run.now, getter=getter, sleep=sleep,
                                            ledger=led)  # fmt: skip
        finally:
            led.close()
        rel = release_of_record(dates[str(s)], s)
        out.append(sector_eligibility(s, lock["timestamp_utc"], drn, zwhy, rounds, rel))
    witnesses = [{"step": r["step"], "push_utc": r["push_utc"]} for r in rounds]
    return run.write("eligibility", {
        "sectors": out, "eligible": [r["sector"] for r in out if r["eligible"]],
        "counts": witnesses, "definition": PUBLICLY_AVAILABLE,
        "release_evidence": RELEASE_EVIDENCE, "release_dates": dates,
    }, prev=rounds[-1]["step"] if rounds else "lock-record")  # fmt: skip


def step_frame(run: Run, getter=None, sleep=time.sleep) -> dict:
    """At the release cutoff, inside the capture window, after the eligibility is pushed: the
    target-list captures, the exclusions, the frame (``harness19.build_frame``), and the validated
    lookup from each eligible sector's bulk script, captured here (the product lookup only; it is
    no eligibility evidence). Anything that cannot be frozen leaves the frame unresolved."""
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

        def record(rel: str) -> bytes:
            return run.blob(lock["lock_commit"], rel)

        def parent_file(rel: str) -> bytes:
            return run.blob(lock["lock_parent"], rel)

        excluded |= exposure_exclusions(json.loads(run.locked(lock, "exposed")),
                                        lock["lock_parent"], record, parent_file,
                                        exposed_tool(run.root))  # pinned (Run.lock)  # fmt: skip
    except (ValueError, KeyError, TypeError, OSError, StepRefused,
            subprocess.CalledProcessError) as exc:  # fmt: skip
        return unresolved(f"the exclusions do not check: {exc}")
    fr = h.build_frame(lists, sectors, excluded)
    assigned = fr["assigned"]
    mine = {}
    for s in sectors:
        script = grab(f"script_{s}", LC_SCRIPT_URL.format(sector=s))
        if script is None:
            return unresolved(f"the sector {s} bulk script was not captured")
        lookup = lc_lookup(script, s)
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
    """After the walk is pushed: the frozen panel of the replayed walk's admissions (each star's
    sizing CPU checked before it runs, ELIG-V0519 item 3; the total recorded). A cap stop is
    written as the panel step with no panel, its reason and the CPU spent: a terminal stop."""
    run.final()
    prel = run.rel("panel")
    if run.exists("panel") or run.committed(prel) or run.pushed(prel):
        raise StepRefused("the panel step exists: no second sizing")
    lock = run.lock()
    _w, res, recs, last = finished_walk(run)
    positions = [r for r in recs if r.get("kind") == "position"]
    c0 = cpu()
    try:
        panel = freeze_panel(res | {"journal_sha256": last}, positions, lock["seed"],
                             run.cache / "lc", quality_bitmask(run.root),
                             journal_usage(recs)["cpu_s"], cpu)  # fmt: skip
    except CapReached as exc:
        return run.write("panel", {"panel": None, "stop": str(exc),
                                   "cpu_s": round(cpu() - c0, 6)})  # fmt: skip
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


def step_measure(run: Run, scorer=None, cpu=time.process_time, sleep=time.sleep) -> dict:
    """The one attempt. Preflight (nothing written if it fails): no start record exists, locally
    or pushed; the lock pins; a panel; its stars, in order, are the replayed walk's admissions
    with their position records (``panel_identity``) and the panel is bound to that walk and its
    journal; the claim and the launch approval; every product in the cache by SHA-256; then,
    last, before the phase deadline. Then the start record and the header-only measurement
    journal are committed and pushed (``measure-start``); the panel is scored, once, in one batch
    (each star's CPU checked before it, ELIG-V0519 item 3), only if the start's push run is read
    and is before the phase deadline (otherwise the journal is closed, unscored, ``start witness
    unavailable`` or ``start witness late``: interrupted). The journal is then committed and
    pushed."""
    from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

    run.final()
    jrel = f"{RUN_DOC_REL}/{MEASURE_JOURNAL}"
    srel = run.rel("measure-start")
    if (run.exists("measure-start") or run.committed(srel) or run.pushed(srel)
            or run.path(jrel).exists()):  # fmt: skip
        raise StepRefused("a measurement start exists: no second start (the run is interrupted)")
    lock, p = run.lock(), run.load("panel")
    _w, res, recs, last = finished_walk(run)
    panel = p["panel"]
    if panel is None:
        raise StepRefused(f"the panel's sizing stopped ({p.get('stop')}): no measurement")
    positions = [r for r in recs if r.get("kind") == "position"]
    stars = [[s["class"], s["tic"], s["sector"], s["file"], s["product_sha256"], s["A"]]
             for s in panel["stars"]]  # fmt: skip
    bound = (panel["walk_admitted"], panel["walk_stop"], panel["walk_journal_sha256"])
    if stars != panel_identity(res, positions) or bound != (res["admitted"], res["stop"], last):
        raise StepRefused("the panel is not the replayed walk's admissions and journal")
    _claim, claim = claim_of(run, lock, p)
    for s in panel["stars"]:
        try:
            product_bytes(run.cache / "lc", s["product_sha256"])
        except (OSError, h.HarnessRefused) as exc:
            raise StepRefused(f"TIC {s['tic']}: product not in the cache ({exc})") from exc
    used = journal_usage(recs)
    used["cpu_s"] += float(p.get("cpu_s", 0.0))
    deadline = parse_utc(PHASE_DEADLINE_UTC)
    if run.now() >= deadline:
        raise StepRefused("the phase deadline passed: no measurement starts")
    header = measure_header(panel, lock["lock_commit"])
    Journal(run.path(jrel), header, run.cache / "measure.lock").close()
    hsha = read_chain(run.path(jrel))[1]
    run.write("measure-start", {"lock_commit": lock["lock_commit"], "panel_sha256": p["_sha256"],
                                "claim": claim, "journal_header_sha256": hsha,
                                "utc": utc_text(run.now())}, also=(jrel,))  # fmt: skip
    witness = None
    for k in range(WITNESS_ATTEMPTS):
        try:
            commit = run.load("measure-start")["_commit"]
            witness = push_record(commit, fetch_push_runs(REPOSITORY, commit, run.get_json))
            break
        except Exception:  # noqa: BLE001 (not read yet: no witness)
            if k + 1 < WITNESS_ATTEMPTS:
                sleep(WITNESS_WAIT_S)
    if witness is None or parse_utc(witness["timestamp_utc"]) >= deadline:
        reason = "start witness unavailable" if witness is None else "start witness late"
        j = Journal(run.path(jrel), header, run.cache / "measure.lock")
        try:
            if len(j.recs) != 1:
                raise JournalError("the measurement journal holds more than its header")
            j.append({"kind": "closed", "reason": reason, "utc": utc_text(run.now()),
                      "detail": "no push witness of the start before the phase deadline: "
                                "it stands, unscored"})  # fmt: skip
        finally:
            j.close()
        run.publish([jrel], f"v0.5.19 run: measurement closed ({reason}) (#218, #224)")
        return {"state": "closed", "reason": reason}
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
    their window (after it ended); a pushed measurement start (complete or interrupted; a start
    committed but not pushed is a stop for the maintainer); the panel's sizing stopped on a cap;
    or, with no measurement start, the phase deadline passed or the maintainer's
    ``abandon_line`` decision (verified through the API). Bound to the claim, both journals and
    the start record's push run. After a pushed start (Codex lock round 7): first, the journal's
    last local commit must be its last pushed one (else a stop: nothing is pushed with results);
    then the journal is read from that pushed blob, never the working file (a working file
    missing or differing from it makes the measurement ``interrupted``, the pushed rows, closure
    and journal hash kept as evidence; Codex lock round 8, finding 4); only then is the start's
    push run looked up. Without it, the result is written (closure and journal hash
    kept, the lookup's failure recorded) only if the journal holds no scored star; otherwise the
    step refuses, to be run again."""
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
        upstream.append("eligibility and frame were not both recorded before the release-cutoff "
                        "window closed")  # Codex lock round 14, non-blocking  # fmt: skip
    body: dict = {}
    srel = run.rel("measure-start")
    start_commit = run.pushed(srel)  # the pushed history decides, not the local file
    if start_commit is None and (run.committed(srel) or run.exists("measure-start")):
        raise StepRefused("a start record exists but is not pushed: stop for the maintainer")
    if start_commit is not None:
        from refute.selection.publication import fetch_push_runs  # noqa: PLC0415

        jrel = f"{RUN_DOC_REL}/{MEASURE_JOURNAL}"
        jlast, jpushed = run.last(jrel), run.pushed(jrel)
        if jlast != jpushed:  # e.g. a closure whose push failed: never pushed with results
            raise StepRefused(f"{jrel}: committed but not pushed (last commit {jlast}, last pushed "
                              f"{jpushed}): stop for the maintainer")  # fmt: skip
        p = run.load("panel")
        recs, mlast, st, raw = [], None, None, None
        body["start_commit"] = start_commit
        try:
            st = run.load("measure-start")
            if jpushed is None:
                raise StepRefused(f"{jrel} was never pushed")
            raw = run.blob(jpushed, jrel)  # the pushed journal decides, not the working file
            recs, mlast = chain_of(raw, MEASURE_JOURNAL)
            if sha_bytes(raw.split(b"\n", 1)[0]) != st["journal_header_sha256"]:
                raise JournalError("the journal does not begin with the started header")
        except (StepRefused, OSError, JournalError, ValueError,
                subprocess.CalledProcessError) as exc:  # fmt: skip
            recs, mlast = [], None  # lost state: interrupted, never rescored
            body["start_problem"] = str(exc)[:300]
        if raw is not None:
            loc = run.path(jrel)
            body["journal_local"] = ("missing" if not loc.is_file() else
                                     "same" if loc.read_bytes() == raw else "differs")  # fmt: skip
        if recs and recs[-1].get("kind") == "closed":
            body["closure"] = recs[-1].get("reason")
        if st is not None:
            try:
                body["start_push"] = push_record(st["_commit"], fetch_push_runs(
                    REPOSITORY, st["_commit"], run.get_json))  # fmt: skip
            except Exception as exc:  # noqa: BLE001 (recorded; a scored journal waits for it)
                if any(x.get("kind") == "start" for x in recs):
                    raise StepRefused(
                        f"the start's push run is not readable ({exc}): run "
                        "the results again; a lasting failure is a stop"
                    ) from exc
                body["start_push"], body["witness_problem"] = None, str(exc)[:300]
        lost = body.get("journal_local") in ("missing", "differs")  # round 8, finding 4
        dec = final_decision(p["panel"], recs, True, upstream, lost)
        body |= {"decision": dec, "claim": st["claim"] if st else None,
                 "measure_journal_sha256": mlast,
                 "walk_journal_sha256": p["panel"]["walk_journal_sha256"]}  # fmt: skip
        return run.write("results", body, prev="measure-start" if st else "panel")
    if run.exists("panel") and run.load("panel")["panel"] is None:
        ps = run.load("panel")
        upstream.append(f"the panel's sizing stopped: {ps['stop']}")
        body["panel_stop"] = {"commit": ps["_commit"], "sha256": ps["_sha256"],
                              "cpu_s": ps.get("cpu_s")}  # fmt: skip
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
    ap.add_argument("step", choices=["lock-record", "count", "eligibility", "frame", "order",
                                     "walk", "panel", "measure", "results"])  # fmt: skip
    ap.add_argument("--lock-commit")
    ap.add_argument("--abandon", help="the maintainer's ABANDON-V0519 comment URL")
    a = ap.parse_args(argv)
    run = Run()
    if a.step == "lock-record":  # the first post-lock count follows at once (ELIG-V0519 1 (b))
        out = {"lock_record": step_lock_record(run, a.lock_commit), "count": step_count(run)}
    elif a.step == "results":
        out = step_results(run, a.abandon)
    else:
        fn = {"count": step_count, "eligibility": step_eligibility, "frame": step_frame,
              "order": step_order, "walk": step_walk, "panel": step_panel,
              "measure": step_measure}[a.step]  # fmt: skip
        out = fn(run)
    print(json.dumps(out if isinstance(out, dict) else {"state": out}, sort_keys=True)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
