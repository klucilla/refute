"""The offline C1 comparator of v0.5.23 (lock-spec, section 5). Standard library only; it imports no
network module and starts no process.

    python -I -B run_c1.py --config DIR --work DIR

``--config`` holds ``c1_manifest.csv`` and ``pins.json`` (the bundle, or a synthetic case);
``--work`` is the folder ``fetch.py`` filled. It reads ``work/fetch.json`` and ``work/reference/``
and writes ``work/results/`` (a new folder): ``c1.json``, ``integrity.json``, ``verdicts.json`` and,
last, ``provenance.json`` with the SHA-256 of every input and output. It never prints a value. An
existing ``results/`` stops it (``FileExistsError``) before anything is written; after that it
never raises: a step it cannot complete is recorded as a token and C1 becomes INCONCLUSIVE. Files
are hashed in chunks with no size cap (the 64 MiB cap of ``common.py`` bounds only what C1 parses).
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import c1  # noqa: E402
import verdict  # noqa: E402
from common import InputError, read_text  # noqa: E402

CHUNK = 1 << 20


def stream_sha256(path: Path) -> str | None:
    """SHA-256 of a regular file, read in chunks; None for anything else (a link, a folder)."""
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            return None
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(CHUNK), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def author_sums(reference: Path) -> dict[str, str]:
    out = {}
    for line in read_text(reference / "SHA256SUMS").splitlines():
        if line.strip():
            digest, rel = line.split(None, 1)
            out[rel.strip().lstrip("*")] = digest.lower()
    return out


def integrity_of(files: list[str], reference: Path, sums: dict[str, str]) -> dict:
    """``k of K`` for the files C1 read: a file ``SHA256SUMS`` does not list is ``unlisted`` (its
    bytes are fixed by the pinned commit, never counted as checked); a listed file whose SHA-256
    differs is a pin failure."""
    checked = failures = unlisted = 0
    for rel in files:
        if rel not in sums:
            unlisted += 1
            continue
        ok = stream_sha256(reference / rel) == sums[rel]
        checked += int(ok)
        failures += int(not ok)
    return {"checked": checked, "total": len(files), "pin_failures": failures, "unlisted": unlisted}


def reference_matches(reference: Path, recorded: dict) -> bool:
    """The reference tree still holds exactly the files and SHA-256 the fetch recorded."""
    if not recorded:
        return False
    seen = set()
    for dirpath, _dirnames, filenames in os.walk(reference):
        for name in filenames:
            rel = (Path(dirpath) / name).relative_to(reference).as_posix()
            seen.add(rel)
            digest = stream_sha256(reference / rel)
            if digest is None or digest != recorded.get(rel):
                return False
    return seen == set(recorded)


def file_sha256(path: Path) -> str:
    return stream_sha256(path) or "unreadable"


def write(results: Path, name: str, data) -> None:
    (results / name).write_text(json.dumps(data, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(args[::2], args[1::2], strict=True))
    config, work = Path(opts["--config"]), Path(opts["--work"])
    results = work / "results"
    results.mkdir()  # a fresh results folder: an earlier one is never overwritten
    errors: dict[str, str] = {}
    pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    expected = int(pins["c1_expected_rows"])
    with open(config / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        if sum(1 for _ in csv.DictReader(f)) != expected:
            errors["manifest"] = "row_count"
    try:
        record = json.loads((work / "fetch.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        record = {}
    reference = work / "reference"
    if not record.get("tree_ok") or record.get("author_commit") != pins["author_commit"]:
        errors["fetch"] = "tree_not_verified"
    elif not reference_matches(reference, record.get("reference_files", {})):
        errors["fetch"] = "reference_changed"
    r1 = None
    if not errors:
        try:
            r1 = c1.run(config / "c1_manifest.csv", reference)
        except Exception as exc:  # recorded as a token; C1 becomes INCONCLUSIVE
            errors["c1"] = type(exc).__name__[:60]
    integrity = {"checked": 0, "total": 0, "pin_failures": 0, "unlisted": 0}
    if r1 is not None:
        try:
            integrity = integrity_of(sorted(r1["files_read"]), reference, author_sums(reference))
        except InputError as exc:
            errors["integrity"] = exc.args[0]
    v = verdict.c1_verdict(r1, integrity, errors, expected)
    write(results, "c1.json", r1 or {"claim": "C1", "rows": [], "files_read": []})
    write(results, "integrity.json", integrity)
    write(results, "verdicts.json", {"verdicts": {"C1": v}, "comparator_errors": errors})
    inputs = {
        "c1_manifest.csv": file_sha256(config / "c1_manifest.csv"),
        "pins.json": file_sha256(config / "pins.json"),
    }
    if (work / "fetch.json").is_file():
        inputs["fetch.json"] = file_sha256(work / "fetch.json")
    read = {}
    for rel in (r1 or {}).get("files_read", []):
        read[rel] = stream_sha256(reference / rel) or "unreadable"
    outputs = {n: file_sha256(results / n) for n in ("c1.json", "integrity.json", "verdicts.json")}
    times = os.times()
    write(
        results,
        "provenance.json",
        {
            "inputs": inputs,
            "reference_files_read": read,
            "outputs": outputs,
            "disclosure": verdict.DISCLOSURE,
            "python_cpu_seconds": round(times.user + times.system, 3),
        },
    )
    print("compare: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
