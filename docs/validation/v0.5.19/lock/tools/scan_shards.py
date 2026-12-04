"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519 item 2 (a)): the content scan of an off-repository
root, sharded and resumable, with the result of ``exposed_tics.scan_extra(root, False)`` except
that a secret-named file (``gap_superset.secret``) is never opened: ``scan_extra`` would read it
when it is a small text file, here it is listed as unread (``SECRET_KIND``), its path's tokens
kept. On a root with no secret-named file the two are equal.

Labels: ``exploratory``, ``method_status: not_validated``. It reads only the project's own folders
and keeps only TIC numbers, paths, sizes and hashes. ``exposed_tics.py`` (pinned by the lock) is
imported, never edited: every file is read by its own ``tokens``, ``extract``, ``TEXT`` and
``MAX_BYTES``, and the per-file steps below are those of its ``scan_extra``. A FITS file whose
name gives a TIC is read by name here, as ``scan_extra`` does, and also listed (``also_read``) so
that ``gap_superset`` reads its content.

Resuming is bound to the folders' state: each shard records the digest of its listing (names,
sizes, modification times, subfolders), taken before and after its scan; ``merge`` takes the plan
again (``check_plan``) and every shard's listing again, and stops on any difference.

- ``plan``: a names-only walk of the root splits it into shards in ``os.walk`` order: a folder
  whose subtree holds more than ``--split`` files becomes a shard of its own files followed by its
  subfolders' shards; any other folder is one shard with its whole subtree.
- ``run``: the pending shards, in a process pool (``--workers``); each finished shard is written
  whole (a ``.part`` file renamed to ``.json``, so a state file is never half written);
  ``--minutes`` stops launching shards after that time (a batch; ``run`` again resumes).
- ``merge``: the shards concatenated in plan order give ``scan_extra``'s ``(sources, gaps, union,
  n)``: the per-file gaps and traversal errors in walk order, then the root's "content not read"
  gap and its "no file listed" gap; plus every file whose content is not read (path, kind, size).
- ``inventory``: ``exposed_tics.main`` itself, with ``--extra`` for each merged root and its
  ``scan_extra`` answered from the merged shards: the inventory the serial run would write.

A folder whose name contains "seguran" stops the plan: the maintainer's security folder is never
opened. A folder given by ``--exclude`` (the build's own state, inside the root) is never walked
and is reported as a gap of its own (``EXCLUDED_SCOPE``): its files are this tool's outputs, which
a later scan would otherwise read as exposure.

    python scan_shards.py plan <root> <state> [--split N] [--exclude <folder>]...
    python scan_shards.py run <state> [--workers W] [--minutes M]
    python scan_shards.py merge <state>
    python scan_shards.py inventory <out.json> <state>...
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
import zipfile
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from gap_superset import secret  # noqa: E402

SCHEMA = "refute-v0519-scan-shards-2"
FORBIDDEN = "seguran"
EXCLUDED_SCOPE = "excluded from the scan: the lock build's own working state (never walked)"
SECRET_KIND = "secret-named files (key material or credentials): not opened"


def tool():
    """``lock/tools/exposed_tics.py``, imported from its file (pinned by the lock)."""
    spec = importlib.util.spec_from_file_location("exposed_tics_v0519", HERE / "exposed_tics.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write_whole(path: Path, obj) -> None:
    part = path.with_suffix(".part")
    part.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(part, path)


def _norm(p: str) -> str:
    return os.path.normcase(os.path.abspath(p))


def plan(root: str, split: int, exclude: list[str] | tuple[str, ...] = ()) -> dict:
    """The shards of ``root`` in ``os.walk`` order (names only; no content is read). Each folder
    of ``exclude`` (inside ``root``) is never walked; its ancestors become ``files`` shards (so no
    ``tree`` shard holds it), and ``merge`` reports it as a gap (``EXCLUDED_SCOPE``)."""
    skip = {_norm(x) for x in exclude}
    for x in exclude:
        if not _norm(x).startswith(_norm(root) + os.sep):
            raise SystemExit(f"refused: {x} is not inside {root}")
    forced = set()
    for x in skip:
        d = os.path.dirname(x)
        while d.startswith(_norm(root)) and d not in forced:
            forced.add(d)
            d = os.path.dirname(d)
    listing: dict[str, tuple[list[str], int]] = {}
    for dirpath, dirs, files in os.walk(root, onerror=lambda exc: None):
        for d in dirs:
            if FORBIDDEN in d.casefold():
                raise SystemExit(f"refused: a folder named {d!r} under {dirpath}")
        dirs[:] = [d for d in dirs if _norm(os.path.join(dirpath, d)) not in skip]
        listing[dirpath] = (list(dirs), len(files))
    subtree: dict[str, int] = {}

    def count(d: str) -> int:
        dirs, n = listing.get(d, ([], 0))
        subtree[d] = n + sum(count(os.path.join(d, s)) for s in dirs)
        return subtree[d]

    count(root)
    shards: list[dict] = []

    def gen(d: str, top: bool) -> None:
        if d in listing and (top or subtree[d] > split or _norm(d) in forced):
            shards.append({"kind": "files", "path": d})
            for s in listing[d][0]:
                gen(os.path.join(d, s), False)
        else:
            shards.append({"kind": "tree", "path": d})

    gen(root, True)
    return {"schema": SCHEMA, "root": root, "split": split, "files_listed": subtree[root],
            "excluded": [Path(x).as_posix() for x in exclude],
            "shards": [s | {"id": i} for i, s in enumerate(shards)]}  # fmt: skip


def shard_listing(shard: dict) -> list:
    """What a shard covers, names and metadata only (no content): each folder with its subfolder
    names, each file with its size and modification time (or the error of its ``stat``)."""
    out: list = []
    walker = os.walk(shard["path"], onerror=lambda exc: out.append(["error", str(exc.filename)]))
    steps = walker if shard["kind"] == "tree" else [next(walker, None)]
    for step in steps:
        if step is None:
            continue
        dirpath, dirs, files = step
        out.append([Path(dirpath).as_posix(), sorted(dirs)])
        for name in sorted(files):
            p = Path(dirpath) / name
            try:
                st = p.stat()
                out.append([p.as_posix(), st.st_size, st.st_mtime_ns])
            except OSError as exc:
                out.append([p.as_posix(), type(exc).__name__])
    return out


def digest(listing: list) -> str:
    return hashlib.sha256(json.dumps(listing, sort_keys=True).encode("utf-8")).hexdigest()


def scan_shard(shard: dict) -> dict:
    """One shard, with ``scan_extra``'s per-file steps (``names_only`` false), except that a
    secret-named file (``gap_superset.secret``, on its path and its resolved path) is never
    opened: it is listed as unread (``SECRET_KIND``). A FITS file whose name gives a TIC is also
    listed (``also_read``) so that its content is read as well. The shard's listing is taken
    before and after the scan; they must be equal, and ``merge`` checks it again."""
    et = tool()
    t0, c0 = time.time(), time.process_time()
    before = digest(shard_listing(shard))
    events: list[dict] = []  # the gaps, in walk order
    sources, unread, also, union, n, read_bytes = [], [], [], set(), 0, 0

    def walk_error(exc: OSError) -> None:
        if FORBIDDEN in str(exc.filename or "").casefold():
            raise SystemExit(f"refused: {exc.filename}")
        src = Path(exc.filename or shard["path"]).as_posix()
        scope = f"not traversed: {type(exc).__name__}"
        events.append({"source": src, "bounded": False, "scope": scope})

    walker = os.walk(shard["path"], onerror=walk_error)
    steps = walker if shard["kind"] == "tree" else [next(walker, None)]
    for step in steps:
        if step is None:
            continue
        dirpath, dirs, files = step
        if any(FORBIDDEN in d.casefold() for d in dirs) or FORBIDDEN in dirpath.casefold():
            raise SystemExit(f"refused: a forbidden folder under {dirpath}")
        for name in files:
            n += 1
            p = Path(dirpath) / name
            rel = p.as_posix()
            got = et.tokens(rel)
            suffix = p.suffix.lower()
            try:
                size = p.stat().st_size
                if secret(rel) or secret(os.path.realpath(p)):
                    unread.append([rel, SECRET_KIND, size])  # never opened
                elif suffix == ".zip":
                    with zipfile.ZipFile(p) as z:
                        got |= et.tokens("\n".join(z.namelist()))
                    unread.append([rel, "zip members' content", size])
                elif suffix in et.TEXT and size <= et.MAX_BYTES:
                    data = p.read_bytes()
                    read_bytes += len(data)
                    tics, _m, problem = et.extract(rel, data)
                    got |= tics
                    if problem:
                        events.append({"source": rel, "scope": problem, "bounded": False})
                elif suffix in et.TEXT:
                    unread.append([rel, "text files", size])
                elif suffix != ".fits":
                    unread.append([rel, f"binary files ({suffix or 'no suffix'})", size])
                elif not got:
                    unread.append([rel, "FITS files whose name carries no TIC", size])
                else:
                    also.append([rel, "FITS files whose name carries a TIC", size])
            except (OSError, zipfile.BadZipFile) as exc:
                events.append({"source": rel, "scope": f"unreadable: {type(exc).__name__}",
                               "bounded": False})  # fmt: skip
            if got:
                union |= got
                sources.append({"path": rel, "location": "off-repository",
                                "distinct_tics": len(got)})  # fmt: skip
    after = digest(shard_listing(shard))
    if after != before:
        raise ValueError(f"shard {shard.get('id')}: its listing changed during the scan")
    return {"schema": SCHEMA, "shard": shard, "listing": after, "n": n, "gaps": events,
            "sources": sources, "union": sorted(union), "unread": unread, "also_read": also,
            "read_bytes": read_bytes, "wall_s": round(time.time() - t0, 3),
            "cpu_s": round(time.process_time() - c0, 3)}  # fmt: skip


def _work(args: tuple[dict, str]) -> int:
    shard, state = args
    write_whole(Path(state) / f"{shard['id']:05d}.json", scan_shard(shard))
    return shard["id"]


def run(state: Path, workers: int, minutes: float) -> dict:
    pl = json.loads((state / "plan.json").read_text(encoding="utf-8"))
    todo = [s for s in pl["shards"] if not (state / f"{s['id']:05d}.json").is_file()]
    t_end = time.time() + 60 * minutes
    done, pending = 0, set()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        it = iter(todo)
        while True:
            while len(pending) < workers and time.time() < t_end:
                s = next(it, None)
                if s is None:
                    break
                pending.add(ex.submit(_work, (s, str(state))))
            if not pending:
                break
            fin, pending = wait(pending, return_when=FIRST_COMPLETED)
            for f in fin:
                f.result()
                done += 1
    left = sum(not (state / f"{s['id']:05d}.json").is_file() for s in pl["shards"])
    return {"shards": len(pl["shards"]), "done_now": done, "left": left}


def merge(state: Path) -> dict:
    """``scan_extra(root, False)``'s answer from the finished shards, plus the unread files. The
    plan must be the root's current one (``check_plan``) and each shard's listing must equal the
    one it was scanned on, taken again now (a resumed shard of a changed folder stops the merge)."""
    pl = json.loads((state / "plan.json").read_text(encoding="utf-8"))
    check_plan(pl)
    root = Path(pl["root"])
    sources, gaps, union, unread, also, n = [], [], set(), [], [], 0
    wall = cpu = read_bytes = 0.0
    digests = []
    for s in pl["shards"]:
        r = json.loads((state / f"{s['id']:05d}.json").read_text(encoding="utf-8"))
        if r["shard"] != s:
            raise ValueError(f"shard {s['id']} is not the planned one")
        if r.get("listing") != digest(shard_listing(s)):
            raise ValueError(f"shard {s['id']}: its folder changed since it was scanned")
        digests.append(r["listing"])
        sources += r["sources"]
        gaps += r["gaps"]
        union |= set(r["union"])
        unread += r["unread"]
        also += r.get("also_read", [])
        n += r["n"]
        wall += r["wall_s"]
        cpu += r["cpu_s"]
        read_bytes += r["read_bytes"]
    for x in pl.get("excluded", []):
        gaps.append({"source": x, "bounded": False, "scope": EXCLUDED_SCOPE})
    counts: dict[str, list[int]] = {}
    for _rel, kind, size in unread:
        c = counts.setdefault(kind, [0, 0])
        c[0] += 1
        c[1] += size
    if counts:
        kinds = "; ".join(f"{k}: {c[0]} files, {c[1]} bytes" for k, c in sorted(counts.items()))
        gaps.append({"source": root.as_posix(), "bounded": False,
                     "scope": f"content not read (paths read): {kinds}"})  # fmt: skip
    if n == 0:
        gaps.append({"source": root.as_posix(), "bounded": False,
                     "scope": "no file listed: missing, empty or inaccessible"})  # fmt: skip
    return {"schema": SCHEMA, "root": pl["root"], "excluded": pl.get("excluded", []),
            "listing": digest(digests), "sources": sources, "gaps": gaps,
            "union": sorted(union), "n": n, "unread": unread, "also_read": also,
            "totals": {"shards": len(pl["shards"]), "files": n, "read_bytes": int(read_bytes),
                       "shard_wall_s": round(wall, 1), "shard_cpu_s": round(cpu, 1)}}  # fmt: skip


def check_plan(pl: dict) -> None:
    """The plan must be the one ``plan`` gives the root now (same shards, same exclusions)."""
    again = plan(pl["root"], pl["split"], pl.get("excluded", []))
    if again["shards"] != pl["shards"]:
        raise ValueError(f"{pl['root']}: its folders changed since the plan")


def inventory(out: str, states: list[Path], et=None) -> int:
    """``exposed_tics.main`` with ``--extra`` for each merged root, its ``scan_extra`` answered
    from the shards (a root that is not a folder is scanned by ``scan_extra`` itself). ``et`` is a
    fresh import of the tool (tests set its ``ROOT``); its ``scan_extra`` is replaced."""
    et = et or tool()
    merged = {}
    for st in states:
        m = merge(st)
        merged[Path(m["root"]).as_posix()] = m
    serial = et.scan_extra

    def from_shards(root: Path, names_only: bool):
        m = merged.get(Path(root).as_posix())
        if m is None or names_only or not Path(root).is_dir():
            return serial(root, names_only)
        return list(m["sources"]), list(m["gaps"]), set(m["union"]), m["n"]

    et.scan_extra = from_shards
    argv = [out]
    for root in merged:
        argv += ["--extra", root]
    return et.main(argv)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("root")
    p.add_argument("state")
    p.add_argument("--split", type=int, default=2000)
    p.add_argument("--exclude", action="append", default=[])
    r = sub.add_parser("run")
    r.add_argument("state")
    r.add_argument("--workers", type=int, default=2)
    r.add_argument("--minutes", type=float, default=25.0)
    m = sub.add_parser("merge")
    m.add_argument("state")
    i = sub.add_parser("inventory")
    i.add_argument("out")
    i.add_argument("states", nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        st = Path(a.state)
        st.mkdir(parents=True, exist_ok=True)
        if (st / "plan.json").exists():
            raise SystemExit(f"{st / 'plan.json'} exists: a plan is never replaced")
        pl = plan(a.root, a.split, a.exclude)
        write_whole(st / "plan.json", pl)
        print(len(pl["shards"]), "shards,", pl["files_listed"], "files listed")
    elif a.cmd == "run":
        print(json.dumps(run(Path(a.state), a.workers, a.minutes)))
    elif a.cmd == "merge":
        mg = merge(Path(a.state))
        write_whole(Path(a.state) / "merged.json", mg)
        print(json.dumps(mg["totals"]), len(mg["gaps"]), "gaps", len(mg["union"]), "TICs")
    else:
        return inventory(a.out, [Path(s) for s in a.states])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
