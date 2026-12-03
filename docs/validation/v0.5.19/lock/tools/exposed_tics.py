"""v0.5.19 (#218, #224, block DF): the exposed-TIC inventory of the pool rule, section 4, item 1.

Labels: ``exploratory``, ``method_status: not_validated``. It reads only the project's own records
(the repository's history and, with ``--extra``, the project's off-repository folders), never a
prospective target list or product, and only TIC identifiers. Revision 2 applies Codex lock
round 1, finding 6.

Rules, by format (every rule applies to every source; a TIC found by any rule counts):

- JSON and JSONL: the values of keys whose name contains a TIC word (``tic``, ``tics``,
  ``tic_id``, ``ticid``, ``tic ids``, ``exposed_tics``, ``host_tic``..., any case; and ``tid``):
  integers, digit strings, ``TIC <n>`` strings, or lists of them; and every integer inside a list
  held, at any depth, under a pool key (``POOL_KEYS``: ``order``, ``pool``, ``DEV-H``, ``DEV-T``,
  ``admitted``, ``walked``...); and any string value that is a whole ``TIC <n>`` token;
- CSV: the columns whose header cell contains a TIC word;
- every source, whatever its format: whole ``TIC <n>`` tokens, and the 16-digit TIC field of
  product names (``tess<13>-s<4>-<16>-<4>-...`` and HLSP ``-s<4>-<16>`` names).

A source that does not parse (a JSON file, a JSONL line) is read by tokens and product names only
and is listed as a gap, unbounded. ``REQUIRED`` names the pool and exposure records that must be
read with their own fields; the run fails if any is missing or empty there. Sources: every blob of
every path in the repository's history (``git rev-list --objects --all``), so that a file since
deleted still counts; with ``--extra <dir>`` (repeatable), every file under that folder: its
path, and the content of text files up to the size bound (``--names-only``: paths only, every
text file a gap). A binary blob or file whose name or content names a TIC and that is not read is
a gap, unbounded, and so is every declared off-repository area not scanned. The lock requires no
unbounded gap, or the maintainer's recorded decision on each.

Revision 3 (Codex lock round 2, finding 6): a folder that cannot be traversed, an ``--extra`` root
that lists no file, and a ``.fits`` file whose name carries no TIC are gaps; every gap has a
``disposition`` field (``None`` here), which the lock's ``exposed.json`` fills from the
maintainer's record and which ``runner19.exposure_gap_exclusions`` enforces in the frame. The
pool keys may take integers that are not TICs: that only excludes more (it is conservative).

    python exposed_tics.py <out.json> [--extra <dir>]... [--names-only]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCHEMA = "refute-v0519-exposed-tics-3"
TIC_WORD = re.compile(r"(?:^|[^a-z])(?:tics?|tic_?ids?|ticids?)(?:$|[^a-z])|^tid$", re.I)
POOL_KEYS = {"order", "orders", "pool", "pools", "frame", "walked", "admitted", "quiet",
             "active", "dev-h", "dev-t", "dev", "members", "selected", "reserve", "holdout",
             "targets", "exposed"}  # fmt: skip
TOKEN = re.compile(r"\bTIC[ _-]?0*([1-9][0-9]{0,11})\b")
PRODUCT = re.compile(r"(?:tess\d{13}-s\d{4}-|[-_]s\d{4}-)0*([1-9]\d{0,15})(?=[-_.])")
WHOLE = re.compile(r"^\s*(?:TIC[ _-]?)?0*([1-9][0-9]{0,11})\s*$")
TEXT = {".json", ".jsonl", ".csv", ".tsv", ".txt", ".md", ".log", ".yaml", ".yml", ".py",
        ".sh", ".ps1", ".html", ".xml", ".ecsv", ".dat"}  # fmt: skip
MAX_BYTES = 64 * 1024 * 1024
REQUIRED = [  # (path, key path): read with their own fields; must be nonempty and in the union
    ("docs/validation/v0.5.6/part-b-exposure.json", ("exposed_tics",)),
    ("docs/validation/v0.5.13/step3/pools-r3.json", ("order", "DEV-H")),
    ("docs/validation/v0.5.13/step3/pools-r3.json", ("order", "DEV-T")),
    ("docs/validation/v0.5.13/manifests/s3-manifest-r.json", ("stars",)),
]
OFF_REPOSITORY = [
    {"area": "the Drive archives", "path": "K:/Meu Drive/Pessoal/Projetos/refute",
     "scope": "raw outputs above 5 MB, retired caches, census target lists, git bundles, the "
              "decommissioned VMs' runs"},
    {"area": "the project cache", "path": ".cache",
     "scope": "product caches and run folders named by TIC"},
    {"area": "the Zenodo records", "path": None,
     "scope": "copies of committed records, synthetic data and Drive-archived raw outputs"},
]  # fmt: skip


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout  # noqa: S603, S607


def git_input(args: list[str], text: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,  # noqa: S603, S607
                          input=text.encode()).stdout  # fmt: skip


def read_blobs(oids: list[str]):
    """Each blob's bytes, through one ``git cat-file --batch`` process."""
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,  # noqa: S603, S607
                          stdout=subprocess.PIPE) as p:  # fmt: skip
        for oid in oids:
            p.stdin.write(f"{oid}\n".encode())
            p.stdin.flush()
            head = p.stdout.readline().split()
            size = int(head[2])
            data = p.stdout.read(size)
            p.stdout.read(1)
            yield oid, data
        p.stdin.close()


def as_tics(v, ints: bool = True) -> set[int]:
    out: set[int] = set()
    if isinstance(v, bool):
        return out
    if isinstance(v, int):
        if v > 0 and ints:
            out.add(v)
    elif isinstance(v, str):
        m = WHOLE.match(v)
        if m:
            out.add(int(m.group(1)))
    elif isinstance(v, list):
        for x in v:
            out |= as_tics(x, ints)
    return out


def from_json(obj) -> set[int]:
    out: set[int] = set()
    stack = [(obj, False)]
    while stack:
        o, pooled = stack.pop()
        if isinstance(o, dict):
            for k, v in o.items():
                key = k.strip() if isinstance(k, str) else ""
                if TIC_WORD.search(key):
                    out |= as_tics(v)
                stack.append((v, pooled or key.lower() in POOL_KEYS))
        elif isinstance(o, list):
            for x in o:
                if pooled and isinstance(x, int) and not isinstance(x, bool) and x > 0:
                    out.add(x)
                stack.append((x, pooled))
        elif isinstance(o, str) and o.lstrip().upper().startswith("TIC"):
            out |= as_tics(o)
    return out


def tokens(text: str) -> set[int]:
    return {int(x) for x in TOKEN.findall(text)} | {int(x) for x in PRODUCT.findall(text)}


def extract(path: str, data: bytes) -> tuple[set[int], str, str | None]:
    """(TICs, method, a parse problem or None)."""
    text = data.decode("utf-8", "replace")
    low = path.lower()
    found = tokens(text) | tokens(path)
    if low.endswith(".json"):
        try:
            return from_json(json.loads(text)) | found, "json", None
        except ValueError:
            return found, "tokens", "JSON does not parse: tokens and product names only"
    if low.endswith(".jsonl"):
        bad = 0
        for line in text.splitlines():
            if not line.strip():
                continue
            try:
                found |= from_json(json.loads(line))
            except ValueError:
                bad += 1
        return found, "jsonl", (f"{bad} JSONL lines do not parse: tokens only" if bad else None)
    if low.endswith((".csv", ".tsv")):
        delim = "\t" if low.endswith(".tsv") else ","
        rows = [r for r in csv.reader(io.StringIO(text), delimiter=delim)
                if r and not r[0].startswith("#")]  # fmt: skip
        if rows:
            cols = [i for i, c in enumerate(rows[0]) if TIC_WORD.search(c.strip())]
            for r in rows[1:]:
                for i in cols:
                    if i < len(r):
                        found |= as_tics(r[i].strip())
        return found, "csv", None
    return found, "tokens", None


def required_check(head_files: dict[str, bytes], union: set[int]) -> list[dict]:
    out = []
    for path, keys in REQUIRED:
        rec = {"path": path, "keys": list(keys)}
        try:
            node = json.loads(head_files[path])
            for k in keys:
                node = node[k]
            want = from_json({"order": node})
        except (KeyError, TypeError, ValueError) as exc:
            out.append(rec | {"ok": False, "why": f"not read: {type(exc).__name__}"})
            continue
        missing = want - union
        out.append(rec | {"ok": bool(want) and not missing, "tics": len(want),
                          "missing_from_union": len(missing)})  # fmt: skip
    return out


def scan_extra(root: Path, names_only: bool) -> tuple[list[dict], list[dict], set[int], int]:
    """Every file under ``root``: its path's TICs, and a text file's content (or its zip
    members' names); a file whose content is not read and may name a TIC is a gap."""
    sources, gaps, union, n = [], [], set(), 0
    unread: dict[str, list[int]] = {}  # kind -> [files, bytes] whose content is not read

    def skip(kind: str, size: int) -> None:
        c = unread.setdefault(kind, [0, 0])
        c[0] += 1
        c[1] += size

    def walk_error(exc: OSError) -> None:
        gaps.append({"source": Path(exc.filename or root).as_posix(), "bounded": False,
                     "scope": f"not traversed: {type(exc).__name__}"})  # fmt: skip

    if not root.is_dir():
        walk_error(FileNotFoundError(2, "no such folder", str(root)))
    for dirpath, _dirs, files in os.walk(root, onerror=walk_error):
        for name in files:
            n += 1
            p = Path(dirpath) / name
            rel = p.as_posix()
            got = tokens(rel)
            suffix = p.suffix.lower()
            try:
                size = p.stat().st_size
                if suffix == ".zip":
                    with zipfile.ZipFile(p) as z:
                        got |= tokens("\n".join(z.namelist()))
                    skip("zip members' content", size)
                elif suffix in TEXT and not names_only and size <= MAX_BYTES:
                    tics, _m, problem = extract(rel, p.read_bytes())
                    got |= tics
                    if problem:
                        gaps.append({"source": rel, "scope": problem, "bounded": False})
                elif suffix in TEXT:
                    skip("text files", size)
                elif suffix != ".fits":
                    skip(f"binary files ({suffix or 'no suffix'})", size)
                elif not got:  # a product named by its hash: its TIC is not in its name
                    skip("FITS files whose name carries no TIC", size)
            except (OSError, zipfile.BadZipFile) as exc:
                gaps.append({"source": rel, "scope": f"unreadable: {type(exc).__name__}",
                             "bounded": False})  # fmt: skip
            if got:
                union |= got
                sources.append({"path": rel, "location": "off-repository",
                                "distinct_tics": len(got)})  # fmt: skip
    if unread:
        kinds = "; ".join(f"{k}: {c[0]} files, {c[1]} bytes" for k, c in sorted(unread.items()))
        gaps.append({"source": root.as_posix(), "bounded": False,
                     "scope": f"content not read (paths read): {kinds}"})  # fmt: skip
    if n == 0:
        gaps.append({"source": root.as_posix(), "bounded": False,
                     "scope": "no file listed: missing, empty or inaccessible"})  # fmt: skip
    return sources, gaps, union, n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--names-only", action="store_true")
    a = ap.parse_args(argv)
    head = git("rev-parse", "HEAD").decode().strip()
    objs = git("rev-list", "--objects", "--all").decode("utf-8", "replace").splitlines()
    paths: dict[str, str] = {}
    for line in objs:
        oid, _, path = line.partition(" ")
        if path and oid not in paths:
            paths[oid] = path
    check = git_input(["cat-file", "--batch-check"], "".join(f"{o}\n" for o in paths))
    blobs = []
    sources, gaps, union = [], [], set()
    for line in check.decode().splitlines():
        oid, kind, size = line.split()
        if kind != "blob":
            continue
        if int(size) > MAX_BYTES:
            gaps.append({"source": paths[oid], "blob": oid, "scope": f"{size} bytes, above the "
                         "bound", "bounded": False})  # fmt: skip
            continue
        blobs.append(oid)
    for oid, data in read_blobs(blobs):
        path = paths[oid]
        if b"\0" in data[:8192]:
            if b"TIC" in data or PRODUCT.search(data.decode("latin-1")):
                gaps.append({"source": path, "blob": oid, "scope": "a binary blob naming a TIC",
                             "bounded": False})  # fmt: skip
            continue
        tics, method, problem = extract(path, data)
        if problem:
            gaps.append({"source": path, "blob": oid, "scope": problem, "bounded": False})
        if tics:
            union |= tics
            sources.append({"path": path, "blob": oid, "sha256": hashlib.sha256(data).hexdigest(),
                            "method": method, "distinct_tics": len(tics)})  # fmt: skip
    head_files = {p: git("show", f"HEAD:{p}") for p, _k in REQUIRED}
    required = required_check(head_files, union)
    scanned = []
    for d in a.extra:
        s, g, u, n = scan_extra(Path(d), a.names_only)
        sources += s
        gaps += g
        union |= u
        scanned.append({"path": Path(d).as_posix(), "files": n, "names_only": a.names_only})
    for area in OFF_REPOSITORY:
        here = (ROOT / area["path"]).resolve() if area["path"] else None
        done = here is not None and any(Path(x["path"]).resolve() == here for x in scanned
                                        if not x["names_only"] and x["files"])  # fmt: skip
        if not done:
            gaps.append({"source": area["area"], "scope": area["scope"], "bounded": False,
                         "needs": "a content scan (--extra) or an ID-only manifest"})  # fmt: skip
    for g in gaps:  # the lock's exposed.json carries each gap's recorded disposition
        g.setdefault("disposition", None)
    rec = {"schema": SCHEMA, "labels": ["exploratory", "method_status: not_validated"],
           "repository_head": head, "blobs_read": len(blobs), "extra": scanned,
           "required": required, "sources": sorted(sources, key=lambda s: (s["path"],
                                                                           s.get("blob", ""))),
           "gaps": gaps, "unbounded_gaps": sum(not g["bounded"] for g in gaps),
           "distinct_tics": len(union), "tics": sorted(union)}  # fmt: skip
    Path(a.out).write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(head, len(blobs), len(sources), len(gaps), rec["unbounded_gaps"], len(union),
          all(x["ok"] for x in required))  # fmt: skip
    return 0 if all(x["ok"] for x in required) else 2


if __name__ == "__main__":
    raise SystemExit(main())
