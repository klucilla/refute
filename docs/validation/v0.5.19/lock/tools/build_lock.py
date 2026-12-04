"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (d)): the deterministic lock-build script.

Labels: ``exploratory``, ``method_status: not_validated`` (it builds inputs; it decides nothing).
Run only after the maintainer's lock approval, on the approved commit, which becomes the lock
commit's parent. It writes the lock inputs that ``runner19.LOCKED_FILES`` names (except the
zero-count source, already committed) and one disposition record per exposure gap, and stops
(``Stop``, exit 3, nothing committed) on any difference:

1. **Preflight.** ``HEAD`` is the approved commit (40 hex), equal to ``origin/main``; the working
   tree is clean (``git status --porcelain --untracked-files=all`` is empty); no lock input exists
   yet (a lock input is never overwritten). The state folder is the build's own (``own_state``:
   ``.cache/v0519-lockbuild*``, new, or a resume of this same approved parent); it is the only
   folder excluded from the scan. A resumed scan is checked against the folders as they are now
   (``scan_shards.merge``), and each superset against its merged scan (``check_superset``).
2. **Scan** (before anything is fetched). The content scan of ``exposed_tics.py`` over the Drive
   archive and ``.cache``, sharded and resumable (``scan_shards``), the build's own state folder
   excluded (its files are this build's outputs: a later scan would read them as exposure); then
   ``exposed_tics.main`` itself on ``HEAD`` (``scan_shards.inventory``): ``repository_head`` must be
   ``HEAD`` and every required record read. ``--expect <root>=<sha256>`` stops if a root's scan
   digest (``scan_digest``: its sources, gaps, union and file count) differs from a recorded one.
3. **Dispositions.** Every gap gets one record of schema ``refute-v0519-gap-disposition-1``
   (``dispose``): a file that does not parse, its every 1-to-12-digit integer (a superset); a
   root's unread content and a binary history blob, ``gap_superset``'s rules by format; the Zenodo
   records, ``zenodo_superset``; the excluded state folder, no TIC (its bound). Residual bytes
   must match a declared bound (``gap_superset.BOUNDS``); an unbound residual, a gap with no rule,
   or an unreadable file stops. ``kind`` is ``superset`` when nothing residual remains, else
   ``bounded`` with each bound's reason and evidence.
4. **Fetch** (after the scan). The DRN index, the target-lists index, the ExoFOP TOI table and
   the TESS-EBs v1.0 catalogue: each retrieved twice, the two byte-identical, HTTP 200, a declared
   Content-Length (when the server declares one) equal to the bytes, and each page closed by
   ``</html>``. The catalogue's link is the HLSP page's one link that ``EB_HREF`` matches, and it
   must equal exactly the one the stored page record holds (``EB_RECORD``:
   ``..._lcf-ffi_...`` on ``archive.stsci.edu/hlsps/tess-ebs/``; the page's text also names
   ``..._lcf_...``, which it does not link); the catalogue must be answered from that URL itself
   (no redirect). Each table is read strictly (``column_tics``): exactly one header cell ``TIC
   ID`` (TOI) or ``tess_id`` (EB), every row as wide as the header, every value through
   ``harness19.canonical_tic``; any other table stops (no row is skipped).
5. **Stage, check, install.** Every file is first staged in memory; git must store each unchanged
   (``git hash-object --path`` equal to ``--no-filters``); the runner's own checks run on the
   staged bytes: ``runner19.drn_sectors`` (a complete capture), ``runner19.list_versions``,
   ``runner19.exposure_exclusions`` (the inventory, every disposition record and its SHA-256) and
   the TOI and EB lists. Then ``origin/main`` is fetched again and the preflight repeated (the
   parent, a clean tree, no lock input); only then is each file written and read back. A build
   record lists every file's SHA-256 and every retrieval. ``verify --lock-commit <sha>`` checks a
   lock commit: its one parent is the record's ``lock_parent`` and every recorded file is in it
   with the recorded bytes.

The raw TOI and EB tables stay in the state folder under their SHA-256 (``.cache``; archived to
the Drive by the repository's rule); only TIC numbers enter the lock.

    python build_lock.py build --approved-parent <sha> [--workers 2] [--minutes 25]
                         [--state .cache/v0519-lockbuild] [--expect <root>=<sha256>]...
    python build_lock.py preflight --approved-parent <sha>
    python build_lock.py verify --lock-commit <sha>
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1] / "tools"))

import gap_superset as gs  # noqa: E402
import scan_shards as ss  # noqa: E402

ROOT = HERE.parents[4]
LOCK_REL = "docs/validation/v0.5.19/lock"
SCHEMA = "refute-v0519-lock-build-1"
GAP_SCHEMA = "refute-v0519-gap-disposition-1"
LABELS = ["exploratory", "method_status: not_validated"]
DRIVE = "K:/Meu Drive/Pessoal/Projetos/refute"
CACHE = ".cache"
STATE = ".cache/v0519-lockbuild"
SPLIT = 2000
DRN_URL = "https://archive.stsci.edu/tess/tess_drn.html"
TARGET_LISTS_URL = "https://tess.mit.edu/observations/target-lists"
TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
EB_PAGE = "https://archive.stsci.edu/hlsp/tess-ebs"
EB_HREF = re.compile(
    r"""href=["']([^"']*hlsp_tess-ebs_tess_lcf[^"'/]*_s0001-s0026_tess_v1\.0_cat\.csv)["']""", re.I
)
EB_RECORD = f"{LOCK_REL}/sources/eb-page-2026-12-04.json"  # the link it records is the only one
EB_PREFIX = "https://archive.stsci.edu/hlsps/tess-ebs/"
STATE_PREFIX = "v0519-lockbuild"
TOI_COLUMN, EB_COLUMN = "TIC ID", "tess_id"
UA = {"User-Agent": "refute-capture"}
BOUND = 200_000_000
OUT = {
    "drn": f"{LOCK_REL}/captures/tess_drn.html",
    "target_lists_index": f"{LOCK_REL}/captures/target-lists-index.html",
    "exposed": f"{LOCK_REL}/exclusions/exposed.json",
    "toi": f"{LOCK_REL}/exclusions/toi.json",
    "ebs": f"{LOCK_REL}/exclusions/ebs.json",
}
DISPOSITIONS = f"{LOCK_REL}/dispositions"
RECORD = f"{LOCK_REL}/build/lock-build-record.json"
PARSE_GAP = re.compile(r"^(JSON does not parse|\d+ JSONL lines do not parse)")
EXCLUDED_BOUND = (
    "the lock build's own working state (scan shards, merged scans, supersets, the Zenodo copies "
    "and the raw TOI and EB tables): outputs this build derived from the scanned files, the "
    "Zenodo records and the lock-time tables, whose TICs are in the inventory, the Zenodo "
    "disposition and the TOI and EB lists"
)


class Stop(Exception):  # noqa: N818 (a stop, not a bug)
    """The build stops: nothing is committed."""


def utc() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True).stdout  # noqa: S603, S607


# --- 1. preflight --------------------------------------------------------------------------------


def preflight(root: Path, approved: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", approved or ""):
        raise Stop("the approved parent is not a full commit SHA")
    head = git(root, "rev-parse", "HEAD").decode().strip()
    if head != approved:
        raise Stop(f"HEAD {head} is not the approved parent {approved}")
    if git(root, "rev-parse", "origin/main").decode().strip() != head:
        raise Stop("HEAD is not origin/main")
    if git(root, "status", "--porcelain", "--untracked-files=all").strip():
        raise Stop("the working tree is not clean")
    there = [p for p in [*OUT.values(), DISPOSITIONS, RECORD] if (root / p).exists()]
    if there:
        raise Stop(f"lock inputs already exist: {there}")
    return head


# --- 2. scan -------------------------------------------------------------------------------------


def scan_digest(m: dict) -> str:
    """A root's scan, without its timings: its sources, gaps, union and file count."""
    body = {"sources": m["sources"], "gaps": m["gaps"], "union": m["union"], "n": m["n"]}
    return sha(json.dumps(body, sort_keys=True, separators=(",", ":")).encode())


def scan(root_dir: str, state: Path, workers: int, minutes: float, exclude: list[str]) -> dict:
    """``scan_shards`` plan (once), run until no shard is left (resumable), merge."""
    state.mkdir(parents=True, exist_ok=True)
    if not (state / "plan.json").exists():
        ss.write_whole(state / "plan.json", ss.plan(root_dir, SPLIT, exclude))
    while ss.run(state, workers, minutes)["left"]:
        pass
    m = ss.merge(state)
    ss.write_whole(state / "merged.json", m)
    return m


# --- 3. dispositions -----------------------------------------------------------------------------


def bounds_of(residual: list) -> tuple[str, list[dict]]:
    """The kind and the evidence of a residual list: every member under a declared bound (a name,
    or a bound a reader verified: ``gap_superset.classify``)."""
    by: dict[str, int] = {}
    unbound = []
    for x in residual:
        member, b = gs.classify(x)
        if b is None:
            unbound.append(member)
        else:
            by[b] = by.get(b, 0) + 1
    if unbound:
        raise Stop(f"{len(unbound)} residual files under no bound, e.g. {unbound[:3]}")
    ev = [{"bound": b["id"], "reason": b["bound"], "evidence": b["evidence"], "files": by[b["id"]]}
          for b in gs.BOUNDS if b["id"] in by]  # fmt: skip
    return ("bounded" if ev else "superset"), ev


def dispose(g: dict, ctx: dict) -> dict:
    """One gap's evidence record (schema GAP_SCHEMA), by the gap's kind; no rule stops."""
    src, scope = g["source"], g.get("scope", "")
    rec = {"schema": GAP_SCHEMA, "gap": src, "scope": scope, "labels": LABELS}
    if g.get("blob"):
        data = git(ctx["root"], "cat-file", "blob", g["blob"])
        rec |= {"blob": g["blob"], "sha256": sha(data)}
        if PARSE_GAP.match(scope):
            return rec | {"kind": "superset", "rule": "every 1-to-12-digit integer of the blob",
                          "tics": sorted(gs.all_integers(data))}  # fmt: skip
        tics, res = gs.member_tics(src, data)
        kind, ev = bounds_of(res)
        return rec | {"kind": kind, "rule": "gap_superset.member_tics on the blob",
                      "bounds": ev, "tics": sorted(tics)}  # fmt: skip
    if src in ctx["supersets"] and scope.startswith("content not read"):
        sup = ctx["supersets"][src]
        kind, ev = bounds_of(
            [x for f in sup["files"] for x in f["residual"]]
            + [x for v in sup["git_dirs"].values() for x in v.get("residual", [])]
        )
        return rec | {"kind": kind, "rule": "gap_superset.files on every unread file of the root",
                      "files": len(sup["files"]), "git_dirs": len(sup["git_dirs"]), "bounds": ev,
                      "tics": sup["tics"]}  # fmt: skip
    if src == "the Zenodo records" and ctx.get("zenodo") is not None:
        z = ctx["zenodo"]
        res = [x for r in z["records"] for f in r["files"] for x in f["residual"]]
        kind, ev = bounds_of(res)
        return rec | {"kind": kind, "rule": "zenodo_superset: every file of every version",
                      "records": [r["id"] for r in z["records"]], "bounds": ev,
                      "captures": [c["sha256"] for c in z["captures"]],
                      "tics": z["tics"]}  # fmt: skip
    if src in ctx["excluded"]:
        return rec | {"kind": "bounded", "rule": "excluded state folder",
                      "bounds": [{"bound": "lock-build-state", "reason": EXCLUDED_BOUND,
                                  "evidence": "docs/validation/v0.5.19/lock/tools/build_lock.py",
                                  "files": 1}],  # the folder, never walked
                      "tics": []}  # fmt: skip
    if PARSE_GAP.match(scope):
        path = Path(src) if Path(src).is_absolute() else ctx["root"] / src
        data = path.read_bytes()
        return rec | {"kind": "superset", "rule": "every 1-to-12-digit integer of the file",
                      "sha256": sha(data), "tics": sorted(gs.all_integers(data))}  # fmt: skip
    raise Stop(f"no disposition rule for the gap {src!r}: {scope!r}")


def dump(obj) -> bytes:
    return (json.dumps(obj, indent=1) + "\n").encode("utf-8")


# --- 4. fetch ------------------------------------------------------------------------------------


def fetch(url: str) -> tuple[bytes, dict]:
    """One GET: HTTP 200, at most BOUND bytes, a declared Content-Length equal to the bytes; the
    URL finally answered (after any redirect) is recorded."""
    t0 = utc()
    req = urllib.request.Request(url, headers=UA)  # noqa: S310
    with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310
        status, declared = resp.status, resp.headers.get("Content-Length")
        final = resp.geturl()
        data = resp.read(BOUND + 1)
    return data, {"url": url, "final_url": final, "start_utc": t0, "end_utc": utc(),
                  "status": status, "declared": None if declared is None else int(declared),
                  "bytes": len(data), "sha256": sha(data)}  # fmt: skip


def twice(url: str, getter: Callable[[str], tuple[bytes, dict]], *, html: bool = False,
          same_url: bool = False) -> tuple[bytes, list[dict]]:  # fmt: skip
    """Two retrievals, byte-identical, each HTTP 200 within BOUND. A declared Content-Length must
    equal the bytes; a server that declares none (chunked) shows completeness only by the two
    identical retrievals, and a page (``html``) must also close with ``</html>``. With
    ``same_url`` the answer must come from ``url`` itself (no redirect). Anything else stops."""
    got = [getter(url) for _ in range(2)]
    for data, rec in got:
        if rec.get("status") != 200 or len(data) > BOUND:
            raise Stop(f"{url}: HTTP {rec.get('status')}, {len(data)} bytes")
        if same_url and rec.get("final_url") != url:
            raise Stop(f"{url}: answered from {rec.get('final_url')}")
        if rec.get("declared") is not None and rec["declared"] != len(data):
            raise Stop(f"{url}: declared Content-Length {rec['declared']} is not {len(data)}")
        if html and b"</html>" not in data.lower():
            raise Stop(f"{url}: the page does not close with </html>")
    if got[0][0] != got[1][0]:
        raise Stop(f"{url}: the two retrievals differ")
    return got[0][0], [r for _d, r in got]


def column_tics(data: bytes, column: str, canonical: Callable) -> tuple[list[int], int]:
    """Every value of ``column`` as a TIC, strictly: lines starting with ``#`` skipped, exactly one
    header cell equal to ``column``, every row as wide as the header, every value a TIC (one that
    is not stops; none is skipped)."""
    lines = [ln for ln in data.decode("utf-8-sig").splitlines() if not ln.startswith("#")]
    rows = list(csv.reader(lines))
    if not rows:
        raise Stop("an empty table")
    header, body = rows[0], rows[1:]
    if [c.strip() for c in header].count(column) != 1:
        raise Stop(f"the header holds {column!r} {header.count(column)} times, not once")
    j = [c.strip() for c in header].index(column)
    out = set()
    for i, row in enumerate(body):
        if len(row) != len(header):
            raise Stop(f"row {i + 1}: {len(row)} cells, the header has {len(header)}")
        try:
            out.add(canonical(row[j]))
        except (ValueError, TypeError) as exc:
            raise Stop(f"row {i + 1}: {column} {row[j]!r} is not a TIC") from exc
    if not body:
        raise Stop("a table with no row")
    return sorted(out), len(body)


def recorded_eb_url() -> str:
    """The one TESS-EBs v1.0 link the stored HLSP page record holds (``sources``)."""
    rec = json.loads((ROOT / EB_RECORD).read_text(encoding="utf-8"))
    links = rec["links_matching_eb_href"]
    if len(links) != 1 or not links[0].startswith(EB_PREFIX):
        raise Stop(f"{EB_RECORD}: not one MAST HTTPS link: {links}")
    return links[0]


def eb_link(page: bytes, recorded: str | None = None) -> str:
    """The page's one link that ``EB_HREF`` matches; it must be the recorded one, exactly."""
    hrefs = sorted(set(EB_HREF.findall(page.decode("utf-8", "replace"))))
    if len(hrefs) != 1:
        raise Stop(f"the HLSP page links {len(hrefs)} TESS-EBs v1.0 catalogues: {hrefs}")
    url = urllib.parse.urljoin(EB_PAGE, hrefs[0])
    want = recorded or recorded_eb_url()
    if url != want:
        raise Stop(f"the HLSP page links {url}, not the recorded {want}")
    return url


# --- 5. stage, check, install --------------------------------------------------------------------


def stage_check(root: Path, rel: str, data: bytes) -> str:
    """A staged file: git must store it unchanged (``hash-object --path`` equal to
    ``--no-filters``)."""
    stored = subprocess.run(["git", "hash-object", f"--path={rel}", "--stdin"], cwd=root,  # noqa: S603, S607
                            input=data, check=True, capture_output=True).stdout.strip()  # fmt: skip
    plain = subprocess.run(["git", "hash-object", "--no-filters", "--stdin"], cwd=root,  # noqa: S603, S607
                           input=data, check=True, capture_output=True).stdout.strip()  # fmt: skip
    if stored != plain:
        raise Stop(f"{rel}: git would store other bytes (a filter in .gitattributes)")
    return sha(data)


def install(root: Path, staged: dict[str, bytes]) -> None:
    """The staged files written, each read back (the same bytes)."""
    for rel, data in staged.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        if p.read_bytes() != data:
            raise Stop(f"{rel}: the bytes read back differ")


def own_state(root: Path, state: Path, head: str) -> None:
    """The build's own state folder: under ``.cache``, named ``v0519-lockbuild...``, new or holding
    a ``build.json`` of this approved parent (a resume); anything else stops. Only this folder is
    excluded from the scan."""
    rp = (root / state).resolve() if not state.is_absolute() else state.resolve()
    cache = (root / CACHE).resolve()
    if rp.parent != cache or not rp.name.startswith(STATE_PREFIX):
        raise Stop(f"the state folder must be .cache/{STATE_PREFIX}*: {state}")
    mark = rp / "build.json"
    want = {"schema": SCHEMA, "lock_parent": head}
    if rp.exists():
        if not mark.is_file() or json.loads(mark.read_text(encoding="utf-8")) != want:
            raise Stop(f"{state} exists and is not this build's state for {head}")
        return
    rp.mkdir()
    mark.write_text(json.dumps(want) + "\n", encoding="utf-8", newline="\n")


def check_superset(sup: dict, m: dict) -> None:
    """A superset must be of this merged scan: its root, its listing and its unread files."""
    rows = [*m["unread"], *m.get("also_read", [])]
    want = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    if (sup.get("root"), sup.get("listing"), sup.get("unread_sha256")) != (
        m["root"],
        m.get("listing"),
        want,
    ):
        raise Stop(f"the superset of {m['root']} is not of its merged scan")


def build(root: Path, approved: str, *, state: Path, workers: int, minutes: float,
          expect: dict[str, str], drive: str = DRIVE, getter=fetch, zenodo=None, runner=None,
          et=None, refresh=None, eb_url_recorded: str | None = None) -> dict:  # fmt: skip
    """The whole build (steps 1 to 5). ``getter``, ``zenodo``, ``runner``, ``et``, ``refresh``
    (``git fetch origin main``) and ``eb_url_recorded`` are injectable (tests: synthetic answers,
    the real runner functions). Nothing is written to the repository before every check passed."""
    t0 = utc()
    head = preflight(root, approved)
    own_state(root, state, head)
    excluded = [state.as_posix()]
    roots = {drive: state / "scan-drive", CACHE: state / "scan-cache"}
    merged = {}
    for rd, st in roots.items():
        m = scan(rd, st, workers, minutes, [x for x in excluded if x.startswith(rd + "/")])
        merged[Path(m["root"]).as_posix()] = m
        want = expect.get(Path(rd).as_posix())
        if want is not None and scan_digest(m) != want:
            raise Stop(f"the scan of {rd} differs from the recorded one ({want})")
    inv_path = state / "inventory.json"
    et = et or ss.tool()
    if ss.inventory(str(inv_path), list(roots.values()), et=et) != 0:
        raise Stop("the required exposure records are not all read")
    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    if inv["repository_head"] != head:
        raise Stop("the inventory did not run on the approved parent")
    supersets = {}
    for rd, st in roots.items():
        sup = gs.files(st / "merged.json", st / "superset.json", workers, state / "git-tmp")
        check_superset(sup, merged[Path(rd).as_posix()])
        supersets[Path(rd).as_posix()] = sup
    try:
        zen = zenodo(root, state) if zenodo is not None else None
    except (ValueError, KeyError, OSError) as exc:
        raise Stop(f"the Zenodo records: {exc}") from exc
    ctx = {"root": root, "supersets": supersets, "zenodo": zen,
           "excluded": {Path(x).as_posix() for x in excluded}}  # fmt: skip
    staged: dict[str, bytes] = {}
    for i, g in enumerate(inv["gaps"]):
        rel = f"{DISPOSITIONS}/{i:04d}.json"
        staged[rel] = dump(dispose(g, ctx))
        g["disposition"] = {"record": rel, "record_sha256": sha(staged[rel])}
    caps: dict[str, list[dict]] = {}
    drn, caps["drn"] = twice(DRN_URL, getter, html=True)
    tl, caps["target_lists_index"] = twice(TARGET_LISTS_URL, getter, html=True)
    toi_csv, caps["toi"] = twice(TOI_URL, getter)
    page, caps["eb_page"] = twice(EB_PAGE, getter, html=True)
    eb_url = eb_link(page, eb_url_recorded)
    eb_csv, caps["ebs"] = twice(eb_url, getter, same_url=True)
    r = runner
    if r is None:
        import runner19 as r  # noqa: PLC0415  (harness19 checks its pinned files at import)
    toi_tics, toi_rows = column_tics(toi_csv, TOI_COLUMN, r.h.canonical_tic)
    eb_tics, eb_rows = column_tics(eb_csv, EB_COLUMN, r.h.canonical_tic)
    for data in (toi_csv, eb_csv):
        (state / "raw").mkdir(parents=True, exist_ok=True)
        (state / "raw" / sha(data)).write_bytes(data)
    if r.drn_sectors(drn) is None:
        raise Stop("the DRN index capture is not complete")
    if not r.list_versions(tl):
        raise Stop("the target-lists index links no target list")
    toi = {"schema": "refute-v0519-toi-1", "labels": LABELS, "url": TOI_URL, "column": TOI_COLUMN,
           "retrievals": caps["toi"], "csv_sha256": sha(toi_csv), "rows": toi_rows,
           "tics": toi_tics}  # fmt: skip
    ebs = {"schema": "refute-v0519-ebs-1", "labels": LABELS, "page": EB_PAGE, "url": eb_url,
           "column": EB_COLUMN, "page_retrievals": caps["eb_page"], "retrievals": caps["ebs"],
           "csv_sha256": sha(eb_csv), "rows": eb_rows, "tics": eb_tics}  # fmt: skip
    staged[OUT["drn"]] = drn
    staged[OUT["target_lists_index"]] = tl
    staged[OUT["toi"]] = dump(toi)
    staged[OUT["ebs"]] = dump(ebs)
    staged[OUT["exposed"]] = dump(inv)
    files = {rel: stage_check(root, rel, data) for rel, data in staged.items()}

    def read_lock(rel: str) -> bytes:
        return staged[rel] if rel in staged else (root / rel).read_bytes()

    excl = r.exposure_exclusions(json.loads(staged[OUT["exposed"]]), head, read_lock,
                                 lambda rel: git(root, "show", f"{head}:{rel}"), et)  # fmt: skip
    for name in ("toi", "ebs"):
        excl |= {r.h.canonical_tic(t) for t in json.loads(staged[OUT[name]])["tics"]}
    (refresh or (lambda rt: git(rt, "fetch", "-q", "origin", "main")))(root)
    if preflight(root, approved) != head:  # again, just before anything is written
        raise Stop("the approved parent changed during the build")
    record = {"schema": SCHEMA, "labels": LABELS, "lock_parent": head, "start_utc": t0,
              "end_utc": utc(), "state": state.as_posix(), "excluded": sorted(ctx["excluded"]),
              "scans": {rd: m["totals"] | {"digest": scan_digest(m), "listing": m["listing"],
                                           "gaps": len(m["gaps"]), "tics": len(m["union"])}
                        for rd, m in merged.items()},
              "inventory": {"tics": len(inv["tics"]), "gaps": len(inv["gaps"]),
                            "kinds": sorted({json.loads(staged[g["disposition"]["record"]])["kind"]
                                             for g in inv["gaps"]})},
              "retrievals": caps, "eb_url": eb_url, "excluded_tics": len(excl),
              "files": dict(sorted(files.items()))}  # fmt: skip
    staged[RECORD] = dump(record)
    stage_check(root, RECORD, staged[RECORD])
    install(root, staged)
    return record


def verify(root: Path, lock: str) -> dict:
    """A lock commit: its parent is the build record's ``lock_parent`` and every file the record
    lists (and the record itself) is in it with the recorded SHA-256. Paths the commit changes
    beyond those are listed."""
    record = json.loads(git(root, "show", f"{lock}:{RECORD}"))
    parents = git(root, "rev-list", "--parents", "-n", "1", lock).decode().split()[1:]
    if parents != [record["lock_parent"]]:
        raise Stop(f"{lock}: parents {parents}, not {record['lock_parent']}")
    for rel, digest in record["files"].items():
        if sha(git(root, "show", f"{lock}:{rel}")) != digest:
            raise Stop(f"{lock}: {rel} is not the recorded bytes")
    changed = set(git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", lock)
                  .decode().split("\n")) - {""}  # fmt: skip
    missing = sorted({*record["files"], RECORD} - changed)
    if missing:
        raise Stop(f"{lock}: does not add {missing[:3]}")
    return {"lock": lock, "parent": parents[0], "files": len(record["files"]),
            "other_paths": sorted(changed - {*record["files"], RECORD})}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "preflight", "verify"])
    ap.add_argument("--approved-parent")
    ap.add_argument("--lock-commit")
    ap.add_argument("--state", default=STATE)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=25.0)
    ap.add_argument("--expect", action="append", default=[])
    a = ap.parse_args(argv)
    try:
        if a.cmd == "verify":
            print(json.dumps(verify(ROOT, a.lock_commit or "")))
            return 0
        if a.cmd == "preflight":
            print(preflight(ROOT, a.approved_parent or ""))
            return 0
        import zenodo_superset as zs  # noqa: PLC0415

        expect = dict(x.split("=", 1) for x in a.expect)
        rec = build(ROOT, a.approved_parent or "", state=Path(a.state), workers=a.workers,
                    minutes=a.minutes, expect=expect,
                    zenodo=lambda root, st: zs.collect(st / "zenodo", root=root))  # fmt: skip
    except Stop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 3
    print(json.dumps(rec["inventory"]), rec["excluded_tics"], "excluded TICs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
