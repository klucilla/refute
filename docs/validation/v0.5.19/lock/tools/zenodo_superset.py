"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (b)): the evidence of the "Zenodo records"
exposure gap: every file of every Zenodo record of the project, read with the rules of
``exposed_tics.py`` (through ``gap_superset.member_tics``).

Labels: ``exploratory``, ``method_status: not_validated``. It reads only the project's own
published records through Zenodo's public API (no token): each API answer is kept with its URL,
UTC time and SHA-256; each file is downloaded, its MD5 checked against the record's checksum, and
read by format; a member of an archive that is a blob of this repository's history (its git blob
ID is in ``git cat-file --batch-all-objects``) was read by the history scan. The raw files stay
under ``.cache`` (regenerable from Zenodo; a file already stored under its MD5 is reused); only TIC
numbers, keys, sizes and hashes are kept.

The records: the version lists (``hits.total`` must fit one page) of the project's records
(``SEEDS``: the software concept 23301000, through version 24595367, and the data records
23898648, 23874043, 24485272 and 24697706). Every Zenodo record ID the repository's ``HEAD``
mentions (``mentioned``) must be one of those versions or their concept IDs, or the run stops.

    python zenodo_superset.py <out.json> [--store .cache/v0519dn/zenodo]
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import io
import json
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import gap_superset as gs  # noqa: E402

ROOT = HERE.parents[4]
SCHEMA = "refute-v0519-zenodo-superset-1"
API = "https://zenodo.org/api/records/{id}/versions?size=25"
SEEDS = (24595367, 23898648, 23874043, 24485272, 24697706)
UA = {"User-Agent": "refute-capture"}
BOUND = 400_000_000
MENTION = re.compile(
    r"(?:zenodo\.org/(?:records?|api/records)/|10\.5281/zenodo\.)([0-9]{5,9})(?![0-9])"
)


def utc() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def fetch(url: str) -> tuple[bytes, dict]:
    t0 = utc()
    req = urllib.request.Request(url, headers=UA)  # noqa: S310
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310
        data = r.read(BOUND + 1)
        status = r.status
    if len(data) > BOUND:
        raise ValueError(f"{url}: above {BOUND} bytes")
    return data, {"url": url, "start_utc": t0, "end_utc": utc(), "status": status,
                  "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}  # fmt: skip


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True).stdout  # noqa: S603, S607


def history_blobs(root: Path) -> set[str]:
    out = git(root, "cat-file", "--batch-all-objects", "--batch-check").decode()
    return {ln.split()[0] for ln in out.splitlines() if ln.split()[1] == "blob"}


def mentioned(root: Path) -> set[int]:
    """Every Zenodo record ID that a file of ``HEAD`` names (URL or DOI)."""
    try:
        pattern = r"zenodo\.org/(records?|api/records)/[0-9]+|10\.5281/zenodo\.[0-9]+"
        out = git(root, "grep", "-h", "-o", "-I", "-E", pattern, "HEAD")
    except subprocess.CalledProcessError:  # no match
        return set()
    return {int(m) for m in MENTION.findall(out.decode("utf-8", "replace"))}


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def collect(store: Path, root: Path = ROOT, getter=fetch, seeds=SEEDS) -> dict:
    """Every file of every version of the seeds' records, read; ValueError on any difference."""
    store.mkdir(parents=True, exist_ok=True)
    known = history_blobs(root)
    captures, records, seen, concepts = [], [], set(), set()
    for seed in seeds:
        raw, cap = getter(API.format(id=seed))
        if cap.get("status") != 200:
            raise ValueError(f"{cap['url']}: HTTP {cap.get('status')}")
        cap["text_base64"] = base64.b64encode(raw).decode("ascii")
        captures.append(cap)
        page = json.loads(raw)["hits"]
        if page["total"] > len(page["hits"]):
            raise ValueError(f"record {seed}: {page['total']} versions do not fit one page")
        for hit in page["hits"]:
            concepts.add(int(hit["conceptrecid"]))
            if hit["id"] in seen:
                continue
            seen.add(hit["id"])
            rec = {"id": hit["id"], "doi": hit.get("doi"), "conceptrecid": hit.get("conceptrecid"),
                   "version": hit["metadata"].get("version"), "files": []}  # fmt: skip
            for f in hit["files"]:
                md5_want = f["checksum"].removeprefix("md5:")
                kept = store / f"md5-{md5_want}"
                if kept.is_file():
                    data = kept.read_bytes()
                    digest = hashlib.sha256(data).hexdigest()
                    fcap = {"url": f["links"]["self"], "reused": kept.as_posix(),
                            "bytes": len(data), "sha256": digest}  # fmt: skip
                else:
                    data, fcap = getter(f["links"]["self"])
                md5 = hashlib.md5(data, usedforsecurity=False).hexdigest()
                if md5 != md5_want:
                    raise ValueError(f"{f['key']}: MD5 {md5} is not {f['checksum']}")
                kept.write_bytes(data)
                tics, residual = gs.member_tics(f["key"], data)
                in_history = []
                if f["key"].lower().endswith(".zip"):
                    with zipfile.ZipFile(io.BytesIO(data)) as z:
                        members = {i.filename: z.read(i) for i in z.infolist()
                                   if not i.is_dir() and not gs.secret(i.filename)}  # fmt: skip
                    left = []
                    for res in residual:
                        name = res.split("!", 1)[1] if "!" in res else res
                        if name in members and blob_id(members[name]) in known:
                            in_history.append(name)
                        else:
                            left.append(res)
                    residual = left
                bounds: dict[str, int] = {}
                for x in residual:
                    b = gs.bound_of(x)
                    if b:
                        bounds[b] = bounds.get(b, 0) + 1
                rec["files"].append({"key": f["key"], "size": f["size"], "md5": md5,
                                     "capture": fcap, "tics": sorted(tics),
                                     "residual_in_history": len(in_history),
                                     "residual": residual,
                                     "residual_bounds": dict(sorted(bounds.items()))})  # fmt: skip
            records.append(rec)
    ids = {r["id"] for r in records} | concepts
    missing = sorted(mentioned(root) - ids)
    if missing:
        raise ValueError(f"Zenodo records named in the repository but not read: {missing}")
    union: set[int] = set()
    unbound = []
    for rec in records:
        for f in rec["files"]:
            union |= set(f["tics"])
            unbound += [f"{rec['id']}/{x}" for x in f["residual"] if gs.bound_of(x) is None]
    return {"schema": SCHEMA, "labels": ["exploratory", "method_status: not_validated"],
            "seeds": list(seeds), "captures": captures, "records": records,
            "concepts": sorted(concepts), "mentioned": sorted(mentioned(root)),
            "tics": sorted(union), "unbound": unbound}  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--store", default=".cache/v0519dn/zenodo")
    a = ap.parse_args(argv)
    out = collect(Path(a.store))
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(out["records"]), "records", sum(len(r["files"]) for r in out["records"]), "files",
          len(out["tics"]), "TICs", len(out["unbound"]), "unbound")  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
