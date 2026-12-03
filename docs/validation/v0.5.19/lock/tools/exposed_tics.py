"""v0.5.19 (#218, #224, block DF): the exposed-TIC inventory of the pool rule, section 4, item 1.

Labels: ``exploratory``, ``method_status: not_validated``. It reads only the repository's own
records, never a prospective target list or product, and only TIC identifier fields:

- JSON and JSONL: the values of keys named like a TIC field (``tic``, ``tic_id``, ``ticid``,
  ``tid``, ``tics``, ``tic_ids``, ``host_tic``, ``target_tic``, any case), integers or digit
  strings or lists of them, and any string value that is a whole ``TIC <n>`` token;
- CSV: the column whose header cell is named like a TIC field (or ``TIC ID``);
- every other text file: whole ``TIC <n>`` tokens (``TIC``, an optional space, ``_`` or ``-``,
  digits).

Sources: every blob of every path in the repository's history (``git rev-list --objects --all``),
so that a file since deleted still counts; binary blobs and blobs above 64 MB are listed as gaps.
Material outside git is listed in ``GAPS`` with its scope and the committed record that bounds it.
The output is one JSON: each source (path, blob ID, SHA-256, distinct TIC count, method), the
union, the gaps.

    python exposed_tics.py <out.json>
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
KEY = re.compile(r"^(?:tic|tic_?id|ticid|tid|tics|tic_?ids|host_?tic|target_?tic|tic ?id)$", re.I)
TOKEN = re.compile(r"\bTIC[ _-]?0*([1-9][0-9]{0,11})\b")
WHOLE = re.compile(r"^\s*(?:TIC[ _-]?)?0*([1-9][0-9]{0,11})\s*$")
MAX_BYTES = 64 * 1024 * 1024
GAPS = [
    {"source": "the Drive archives (K:/Meu Drive/Pessoal/Projetos/refute/...)",
     "scope": "raw outputs above 5 MB and retired caches; each archive's inputs are named by a "
              "committed script, manifest or run log, whose TICs this inventory reads",
     "bound": "bounded by the committed records that produced each archive"},
    {"source": "the Zenodo records of the project",
     "scope": "copies of committed records and synthetic data",
     "bound": "bounded by the committed files they copy"},
    {"source": ".cache/ (git-ignored product caches and run folders)",
     "scope": "products named by TIC; every walk or screening that filled them logged its TICs "
              "in a committed manifest or run log",
     "bound": "bounded by the committed manifests and run logs"},
    {"source": "the Hyper-V VMs' paper runs (v0.3 onward)",
     "scope": "third-party paper reproductions; no TESS pool was drawn there",
     "bound": "no TIC-level TESS exposure expected; any TIC named is in the committed dossiers"},
]  # fmt: skip


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def git_input(args: list[str], text: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          input=text.encode()).stdout  # fmt: skip


def read_blobs(oids: list[str]):
    """Each blob's bytes, through one ``git cat-file --batch`` process."""
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,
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


def as_tics(v) -> set[int]:
    out: set[int] = set()
    if isinstance(v, bool):
        return out
    if isinstance(v, int):
        if v > 0:
            out.add(v)
    elif isinstance(v, str):
        m = WHOLE.match(v)
        if m:
            out.add(int(m.group(1)))
    elif isinstance(v, list):
        for x in v:
            out |= as_tics(x)
    return out


def from_json(obj) -> set[int]:
    out: set[int] = set()
    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(k, str) and KEY.match(k.strip()):
                    out |= as_tics(v)
                stack.append(v)
        elif isinstance(o, list):
            stack.extend(o)
        elif isinstance(o, str) and o.lstrip().upper().startswith("TIC"):
            out |= as_tics(o)
    return out


def extract(path: str, data: bytes) -> tuple[set[int], str]:
    text = data.decode("utf-8", "replace")
    low = path.lower()
    if low.endswith(".json"):
        try:
            return from_json(json.loads(text)) | {int(x) for x in TOKEN.findall(text)}, "json"
        except ValueError:
            pass
    if low.endswith(".jsonl"):
        got: set[int] = set()
        for line in text.splitlines():
            try:
                got |= from_json(json.loads(line))
            except ValueError:
                continue
        return got | {int(x) for x in TOKEN.findall(text)}, "jsonl"
    if low.endswith(".csv"):
        got = set()
        rows = [r for r in csv.reader(io.StringIO(text)) if r and not r[0].startswith("#")]
        if rows:
            cols = [i for i, c in enumerate(rows[0]) if KEY.match(c.strip())]
            for r in rows[1:]:
                for i in cols:
                    if i < len(r):
                        got |= as_tics(r[i].strip())
        return got | {int(x) for x in TOKEN.findall(text)}, "csv"
    return {int(x) for x in TOKEN.findall(text)}, "token"


def main() -> int:
    out_path = Path(sys.argv[1])
    head = git("rev-parse", "HEAD").decode().strip()
    objs = git("rev-list", "--objects", "--all").decode("utf-8", "replace").splitlines()
    paths: dict[str, str] = {}
    for line in objs:
        oid, _, path = line.partition(" ")
        if path and oid not in paths:
            paths[oid] = path
    check = git_input(["cat-file", "--batch-check"], "".join(f"{o}\n" for o in paths))
    blobs = []
    sources, gaps, union = [], list(GAPS), set()
    for line in check.decode().splitlines():
        oid, kind, size = line.split()
        if kind != "blob":
            continue
        if int(size) > MAX_BYTES:
            gaps.append({"source": paths[oid], "blob": oid, "scope": f"{size} bytes, above the "
                         "bound", "bound": "unbounded until read"})  # fmt: skip
            continue
        blobs.append(oid)
    seen = set(blobs)
    for oid, data in read_blobs(blobs):
        path = paths[oid]
        if b"\0" in data[:8192]:
            if b"TIC" in data:
                gaps.append({"source": path, "blob": oid, "scope": "a binary blob naming TIC",
                             "bound": "unbounded until read"})  # fmt: skip
            continue
        tics, method = extract(path, data)
        if tics:
            union |= tics
            sources.append({"path": path, "blob": oid, "sha256": hashlib.sha256(data).hexdigest(),
                            "method": method, "distinct_tics": len(tics)})  # fmt: skip
    rec = {"schema": "refute-v0519-exposed-tics-1",
           "labels": ["exploratory", "method_status: not_validated"],
           "repository_head": head, "blobs_read": len(seen),
           "sources": sorted(sources, key=lambda s: (s["path"], s["blob"])),
           "gaps": gaps, "distinct_tics": len(union), "tics": sorted(union)}  # fmt: skip
    out_path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(head, len(seen), len(sources), len(gaps), len(union))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
