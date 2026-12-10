"""The offline C1 comparator of v0.5.23 (lock-spec, section 5). Standard library only; it imports no
network module and starts no process.

    python -I -B run_c1.py --config DIR --work DIR

``--config`` holds ``c1_manifest.csv`` and ``pins.json`` (the bundle, or a synthetic case);
``--work`` is the folder ``fetch.py`` filled. It reads ``work/fetch.json`` and ``work/reference/``.
It writes ``c1.json``, ``integrity.json``, ``verdicts.json`` and ``provenance.json`` (the SHA-256 of
every input and output) into ``work/results.partial/`` and, as its last act, renames that folder
to ``work/results/``: a ``results/`` folder is always complete. An existing ``results/`` or
``results.partial/`` stops it before anything is written (exit code 3); the phase caps are enforced
from outside by the launcher ``budget.py``. It never prints a value; a step it cannot complete is
recorded as a token and C1 becomes INCONCLUSIVE.

Integrity compares, for each file the rows read, the SHA-256 the fetch recorded from the pinned
commit's verified objects (the same bytes ``reference_matches`` has just re-hashed on disk) with the
author's ``SHA256SUMS`` line. The ``SHA256SUMS`` bytes parsed are those whose SHA-256 equals the one
recorded from the pinned blob; a path listed twice is never evidence. Files are hashed in chunks
with no size cap (the 64 MiB cap of ``common.py`` bounds only what C1 parses).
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

CHUNK = 1 << 20
HEX64 = frozenset("0123456789abcdef")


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


def author_sums(text: str) -> tuple[dict[str, str], int, set[str]]:
    """The ``SHA256SUMS`` lines as ``{path: digest}``, the count of malformed lines (not two fields,
    or a digest that is not 64 hexadecimal digits), and the paths listed more than once. A path
    listed more than once is left out of the map: it is never evidence of a pin failure."""
    seen: dict[str, str] = {}
    duplicated: set[str] = set()
    malformed = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        digest = parts[0].lower()
        if len(parts) != 2 or len(digest) != 64 or not set(digest) <= HEX64:
            malformed += 1
            continue
        rel = parts[1].strip().lstrip("*")
        if rel in seen:
            duplicated.add(rel)
        seen[rel] = digest
    return {k: v for k, v in seen.items() if k not in duplicated}, malformed, duplicated


def read_sums(reference: Path, recorded: dict[str, str]) -> tuple[str, str | None]:
    """The exact bytes of ``SHA256SUMS`` that are parsed, checked first against the SHA-256 the
    fetch recorded from the pinned commit's verified blob. Returns (text, error token)."""
    try:
        data = (reference / "SHA256SUMS").read_bytes()
    except OSError:
        return "", "sums_unreadable"
    if hashlib.sha256(data).hexdigest() != recorded.get("SHA256SUMS"):
        return "", "sums_changed"
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError:
        return "", "sums_unreadable"


def integrity_of(
    files: list[str],
    recorded: dict[str, str],
    sums: dict[str, str],
    duplicated: set[str] = frozenset(),
) -> dict:
    """``k of K`` for the files C1 read. A file ``SHA256SUMS`` does not list is ``unlisted`` (its
    bytes are fixed by the pinned commit, never counted as checked). A listed file is compared:
    ``checked`` counts every comparison made; one whose recorded SHA-256 differs from the listed
    digest is a pin failure. A file with no recorded SHA-256 is ``not_compared`` (Refute's side)."""
    checked = failures = unlisted = not_compared = 0
    for rel in files:
        if rel in duplicated:
            not_compared += 1  # listed twice: never evidence either way
        elif rel not in sums:
            unlisted += 1
        elif rel not in recorded:
            not_compared += 1
        else:
            checked += 1
            failures += int(recorded[rel] != sums[rel])
    return {
        "checked": checked,
        "total": len(files),
        "pin_failures": failures,
        "unlisted": unlisted,
        "not_compared": not_compared,
    }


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


OUTPUTS = ("c1.json", "integrity.json", "verdicts.json")


def write(results: Path, name: str, data) -> None:
    (results / name).write_text(json.dumps(data, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(args[::2], args[1::2], strict=True))
    config, work = Path(opts["--config"]), Path(opts["--work"])
    results, partial = work / "results", work / "results.partial"
    if results.exists() or partial.exists():
        print("compare: refused, results exist")  # an earlier output is never overwritten
        return 3
    partial.mkdir()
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
    recorded = record.get("reference_files", {})
    reference = work / "reference"
    if not record.get("tree_ok") or record.get("author_commit") != pins["author_commit"]:
        errors["fetch"] = "tree_not_verified"
    elif not reference_matches(reference, recorded):
        errors["fetch"] = "reference_changed"
    r1 = None
    if not errors:
        try:
            r1 = c1.run(config / "c1_manifest.csv", reference)
        except Exception as exc:  # recorded as a token; C1 becomes INCONCLUSIVE
            errors["c1"] = type(exc).__name__[:60]
    integrity = {"checked": 0, "total": 0, "pin_failures": 0, "unlisted": 0, "not_compared": 0}
    if r1 is not None:
        text, problem = read_sums(reference, recorded)
        sums, malformed, duplicated = author_sums(text)
        files = sorted(r1["files_read"])
        integrity = integrity_of(files, recorded, sums, duplicated)
        if problem:
            errors["integrity"] = problem
            integrity["pin_failures"] = 0  # no defect rests on checksum bytes not verified
        elif malformed or duplicated:
            errors["integrity"] = "sums_malformed"
        elif integrity["not_compared"]:
            errors["integrity"] = "not_compared"
    v = verdict.c1_verdict(r1, integrity, errors, expected)
    write(partial, "c1.json", r1 or {"claim": "C1", "rows": [], "files_read": []})
    write(partial, "integrity.json", integrity)
    write(partial, "verdicts.json", {"verdicts": {"C1": v}, "comparator_errors": errors})
    inputs = {
        "c1_manifest.csv": file_sha256(config / "c1_manifest.csv"),
        "pins.json": file_sha256(config / "pins.json"),
        "fetch.json": file_sha256(work / "fetch.json"),
        "SHA256SUMS": file_sha256(reference / "SHA256SUMS"),
    }
    read = {rel: file_sha256(reference / rel) for rel in (r1 or {}).get("files_read", [])}
    outputs = {n: file_sha256(partial / n) for n in OUTPUTS}
    times = os.times()
    write(
        partial,
        "provenance.json",
        {
            "inputs": inputs,
            "reference_files_read": read,
            "outputs": outputs,
            "disclosure": verdict.DISCLOSURE,
            "python_cpu_seconds": round(times.user + times.system, 3),
        },
    )
    os.replace(partial, results)  # the last act: results/ appears only complete
    print("compare: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
