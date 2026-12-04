"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (d)): the deterministic lock-build script.

Labels: ``exploratory``, ``method_status: not_validated`` (it builds inputs; it decides nothing).
Run only after the maintainer's lock approval, on the approved commit, which becomes the lock
commit's parent. It writes the lock inputs that ``runner19.LOCKED_FILES`` names (except the
zero-count source, already committed) and one disposition record per exposure gap, and stops
(``Stop``, exit 3, nothing committed) on any difference:

1. **Preflight.** ``HEAD`` is the approved commit (40 hex), equal to ``origin/main``; the working
   tree is clean (``git status --porcelain --untracked-files=all`` is empty); no lock input exists
   yet (a lock input is never overwritten).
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
   the TESS-EBs v1.0 catalogue (its one link on the HLSP page whose name matches ``EB_HREF``; zero
   or several stop): each retrieved twice, the two byte-identical, HTTP 200, a declared
   Content-Length (when the server declares one) equal to the bytes, and each page closed by
   ``</html>`` (the HLSP page is served chunked: ``sources/eb-page-2026-12-04.json``; its text
   names the v1.0 file ``..._lcf_...`` and its one link reads ``..._lcf-ffi_...``). Every TOI
   ``TIC ID`` and every EB ``tess_id`` must pass
   ``harness19.canonical_tic``; one that does not stops (never skipped).
5. **Write and check.** Each file is written, read back (same bytes) and hashed; git must store
   it unchanged (``git hash-object --path`` equal to ``--no-filters``). Then the runner's own
   checks: ``runner19.drn_sectors`` (a complete capture), ``runner19.exposure_exclusions`` (the
   inventory, every disposition record and its SHA-256) and the TOI and EB lists as
   ``runner19.step_frame`` reads them. A build record lists every written file's SHA-256 and every
   retrieval.

The raw TOI and EB tables stay in the state folder under their SHA-256 (``.cache``; archived to
the Drive by the repository's rule); only TIC numbers enter the lock.

    python build_lock.py build --approved-parent <sha> [--workers 2] [--minutes 25]
                         [--state .cache/v0519-lockbuild] [--expect <root>=<sha256>]...
    python build_lock.py preflight --approved-parent <sha>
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


def bounds_of(residual: list[str]) -> tuple[str, list[dict]]:
    """The kind and the evidence of a residual list: every member under a declared bound."""
    by: dict[str, int] = {}
    unbound = []
    for x in residual:
        b = gs.bound_of(x)
        if b is None:
            unbound.append(x)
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
    """One GET: HTTP 200, at most BOUND bytes, a declared Content-Length equal to the bytes."""
    t0 = utc()
    req = urllib.request.Request(url, headers=UA)  # noqa: S310
    with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310
        status, declared = resp.status, resp.headers.get("Content-Length")
        data = resp.read(BOUND + 1)
    return data, {"url": url, "start_utc": t0, "end_utc": utc(), "status": status,
                  "declared": None if declared is None else int(declared), "bytes": len(data),
                  "sha256": sha(data)}  # fmt: skip


def twice(url: str, getter: Callable[[str], tuple[bytes, dict]], *,
          html: bool = False) -> tuple[bytes, list[dict]]:  # fmt: skip
    """Two retrievals, byte-identical, each HTTP 200 within BOUND. A declared Content-Length must
    equal the bytes; a server that declares none (chunked) shows completeness only by the two
    identical retrievals, and a page (``html``) must also close with ``</html>``. Anything else
    stops."""
    got = [getter(url) for _ in range(2)]
    for data, rec in got:
        if rec.get("status") != 200 or len(data) > BOUND:
            raise Stop(f"{url}: HTTP {rec.get('status')}, {len(data)} bytes")
        if rec.get("declared") is not None and rec["declared"] != len(data):
            raise Stop(f"{url}: declared Content-Length {rec['declared']} is not {len(data)}")
        if html and b"</html>" not in data.lower():
            raise Stop(f"{url}: the page does not close with </html>")
    if got[0][0] != got[1][0]:
        raise Stop(f"{url}: the two retrievals differ")
    return got[0][0], [r for _d, r in got]


def column_tics(data: bytes, column: str, canonical: Callable) -> tuple[list[int], int]:
    """Every value of ``column`` (lines starting with ``#`` skipped) as a TIC; any failure stops."""
    lines = [ln for ln in data.decode("utf-8-sig").splitlines() if not ln.startswith("#")]
    rows = list(csv.DictReader(lines))
    if not rows or column not in rows[0]:
        raise Stop(f"no {column!r} column")
    out = set()
    for i, row in enumerate(rows):
        try:
            out.add(canonical(row[column]))
        except (ValueError, TypeError) as exc:
            raise Stop(f"row {i + 1}: {column} {row[column]!r} is not a TIC") from exc
    return sorted(out), len(rows)


def eb_link(page: bytes) -> str:
    hrefs = sorted(set(EB_HREF.findall(page.decode("utf-8", "replace"))))
    if len(hrefs) != 1:
        raise Stop(f"the HLSP page links {len(hrefs)} TESS-EBs v1.0 catalogues: {hrefs}")
    return urllib.parse.urljoin(EB_PAGE, hrefs[0])


# --- 5. write and check --------------------------------------------------------------------------


def write(root: Path, rel: str, data: bytes) -> str:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    if p.read_bytes() != data:
        raise Stop(f"{rel}: the bytes read back differ")
    stored = git(root, "hash-object", f"--path={rel}", rel).strip()
    plain = git(root, "hash-object", "--no-filters", rel).strip()
    if stored != plain:
        raise Stop(f"{rel}: git would store other bytes (a filter in .gitattributes)")
    return sha(data)


def build(root: Path, approved: str, *, state: Path, workers: int, minutes: float,
          expect: dict[str, str], drive: str = DRIVE, getter=fetch, zenodo=None, runner=None,
          et=None) -> dict:  # fmt: skip
    """The whole build (steps 1 to 5). ``getter``, ``zenodo``, ``runner`` and ``et`` are
    injectable (tests: synthetic answers, the real runner functions)."""
    t0 = utc()
    head = preflight(root, approved)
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
        supersets[Path(rd).as_posix()] = gs.files(st / "merged.json", st / "superset.json",
                                                  workers, state / "git-tmp")  # fmt: skip
    try:
        zen = zenodo(root, state) if zenodo is not None else None
    except (ValueError, KeyError, OSError) as exc:
        raise Stop(f"the Zenodo records: {exc}") from exc
    ctx = {"root": root, "supersets": supersets, "zenodo": zen,
           "excluded": {Path(x).as_posix() for x in excluded}}  # fmt: skip
    files: dict[str, str] = {}
    for i, g in enumerate(inv["gaps"]):
        rel = f"{DISPOSITIONS}/{i:04d}.json"
        files[rel] = write(root, rel, dump(dispose(g, ctx)))
        g["disposition"] = {"record": rel, "record_sha256": files[rel]}
    caps: dict[str, list[dict]] = {}
    drn, caps["drn"] = twice(DRN_URL, getter, html=True)
    tl, caps["target_lists_index"] = twice(TARGET_LISTS_URL, getter, html=True)
    toi_csv, caps["toi"] = twice(TOI_URL, getter)
    page, caps["eb_page"] = twice(EB_PAGE, getter, html=True)
    eb_url = eb_link(page)
    eb_csv, caps["ebs"] = twice(eb_url, getter)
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
    files[OUT["drn"]] = write(root, OUT["drn"], drn)
    files[OUT["target_lists_index"]] = write(root, OUT["target_lists_index"], tl)
    toi = {"schema": "refute-v0519-toi-1", "labels": LABELS, "url": TOI_URL, "column": TOI_COLUMN,
           "retrievals": caps["toi"], "csv_sha256": sha(toi_csv), "rows": toi_rows,
           "tics": toi_tics}  # fmt: skip
    ebs = {"schema": "refute-v0519-ebs-1", "labels": LABELS, "page": EB_PAGE, "url": eb_url,
           "column": EB_COLUMN, "page_retrievals": caps["eb_page"], "retrievals": caps["ebs"],
           "csv_sha256": sha(eb_csv), "rows": eb_rows, "tics": eb_tics}  # fmt: skip
    files[OUT["toi"]] = write(root, OUT["toi"], dump(toi))
    files[OUT["ebs"]] = write(root, OUT["ebs"], dump(ebs))
    files[OUT["exposed"]] = write(root, OUT["exposed"], dump(inv))
    excl = r.exposure_exclusions(json.loads((root / OUT["exposed"]).read_bytes()), head,
                                 lambda rel: (root / rel).read_bytes(),
                                 lambda rel: git(root, "show", f"{head}:{rel}"),
                                 et)  # fmt: skip
    for name in ("toi", "ebs"):
        excl |= {r.h.canonical_tic(t) for t in json.loads((root / OUT[name]).read_bytes())["tics"]}
    record = {"schema": SCHEMA, "labels": LABELS, "lock_parent": head, "start_utc": t0,
              "end_utc": utc(), "state": state.as_posix(), "excluded": sorted(ctx["excluded"]),
              "scans": {rd: m["totals"] | {"digest": scan_digest(m), "gaps": len(m["gaps"]),
                                           "tics": len(m["union"])} for rd, m in merged.items()},
              "inventory": {"tics": len(inv["tics"]), "gaps": len(inv["gaps"]),
                            "kinds": sorted({json.loads((root / g["disposition"]["record"])
                                             .read_bytes())["kind"] for g in inv["gaps"]})},
              "retrievals": caps, "eb_url": eb_url, "excluded_tics": len(excl),
              "files": dict(sorted(files.items()))}  # fmt: skip
    write(root, RECORD, dump(record))
    return record


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "preflight"])
    ap.add_argument("--approved-parent", required=True)
    ap.add_argument("--state", default=STATE)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=25.0)
    ap.add_argument("--expect", action="append", default=[])
    a = ap.parse_args(argv)
    try:
        if a.cmd == "preflight":
            print(preflight(ROOT, a.approved_parent))
            return 0
        import zenodo_superset as zs  # noqa: PLC0415

        expect = dict(x.split("=", 1) for x in a.expect)
        rec = build(ROOT, a.approved_parent, state=Path(a.state), workers=a.workers,
                    minutes=a.minutes, expect=expect,
                    zenodo=lambda root, st: zs.collect(st / "zenodo", root=root))  # fmt: skip
    except Stop as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 3
    print(json.dumps(rec["inventory"]), rec["excluded_tics"], "excluded TICs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
