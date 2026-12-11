"""The offline C1 comparator of v0.5.24 (lock-spec, section 5). Standard library and the ``git``
program only; it imports no network module.

    python -I -B run_c1.py --config DIR --repo GITDIR

Started only by ``launch.py`` (step ``run``), in its own working folder. ``--config`` holds
``c1_manifest.csv``, ``pins.json`` and ``inputs.json`` (the bundle, or a synthetic case);
``--repo`` is the cached clone. Each file C1 reads is read once, from the pinned commit's objects
(its git SHA-1 recomputed by ``inputs.Objects``), into memory; that one buffer is what C1
evaluates, what integrity compares with ``SHA256SUMS`` and what the provenance hashes (R3-2). Its
SHA-256 must equal the one ``inputs.json`` fixed before the lock; any other is a Refute-side
failure (``input_not_fixed``). Nothing is exported to disk.

It writes ``c1.json``, ``integrity.json``, ``verdicts.json`` and ``provenance.json`` into
``results.partial/`` and, as its last act, renames that folder to ``results/``: a ``results/``
folder is always complete. An existing ``results/`` or ``results.partial/`` stops it before
anything is written (exit code 3). It never prints a value; a step it cannot complete is recorded
as a token and C1 becomes INCONCLUSIVE.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import c1  # noqa: E402
import inputs  # noqa: E402
import verdict  # noqa: E402

HEX64 = frozenset("0123456789abcdef")
OUTPUTS = ("c1.json", "integrity.json", "verdicts.json")
SUMS = "SHA256SUMS"
OUTPUT_CAP = 4 << 20  # R2-B2: each output file is at most this many bytes, or it is not written


class OutputTooLargeError(Exception):
    """An output past ``OUTPUT_CAP``: nothing of it is written (lock-spec, section 7)."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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


def integrity_of(files, recorded, sums, duplicated=frozenset()) -> dict:
    """``k of K`` for the files C1 read. A file ``SHA256SUMS`` does not list is ``unlisted`` (its
    bytes are fixed by the pinned commit, never counted as checked). A listed file is compared:
    ``checked`` counts every comparison made; one whose SHA-256 differs from the listed digest is
    a pin failure. A file with no SHA-256 recorded is ``not_compared`` (Refute's side)."""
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


class Source:
    """The pinned commit's files, each read once from verified objects and held in memory."""

    def __init__(self, repo: Path, commit: str, fixed: dict[str, str]):
        self.objs = inputs.Objects(inputs.git_dir_of(repo))
        self.fixed = fixed
        self.buffers: dict[str, bytes] = {}
        self.digests: dict[str, str] = {}
        self.not_fixed: set[str] = set()
        entries, problems = inputs.scan_tree(self.objs, commit)
        if problems:
            raise inputs.InputError("unsafe_tree")
        self.tree = {rel: (mode, oid) for mode, rel, oid in entries}

    def __call__(self, rel: str) -> bytes:
        if rel not in self.buffers:
            mode, oid = self.tree.get(rel, (None, None))
            if mode not in ("100644", "100755"):
                raise c1.InputError("absent")
            try:
                data = self.objs.get(oid, "blob")
            except inputs.InputError as exc:
                raise c1.InputError(exc.args[0]) from None
            self.digests[rel] = sha256(data)
            if self.fixed.get(rel) != self.digests[rel]:
                # B6: bytes not fixed before the lock never reach the evaluator; the Refute-side
                # error is kept (``input_not_fixed``) and the row gets no value from them
                self.not_fixed.add(rel)
                raise c1.InputError("not_fixed")
            self.buffers[rel] = data
        return self.buffers[rel]

    def close(self) -> None:
        self.objs.close()


def write(results: Path, name: str, data) -> None:
    text = (json.dumps(data, sort_keys=True, indent=1) + "\n").encode("utf-8")
    if len(text) > OUTPUT_CAP:
        raise OutputTooLargeError(name)
    (results / name).write_bytes(text)


def compare(config: Path, repo: Path, partial: Path) -> None:
    errors: dict[str, str] = {}
    pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    fixed = json.loads((config / "inputs.json").read_text(encoding="utf-8"))["c1_inputs"]
    expected_ids = list(pins["c1_expected_ids"])
    with open(config / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        ids = [row["id"] for row in csv.DictReader(f)]
    if sorted(ids) != sorted(expected_ids) or len(ids) != len(set(ids)):
        errors["manifest"] = "row_ids"
    source = None
    r1 = None
    try:
        source = Source(repo, pins["author_commit"], fixed)
    except (inputs.InputError, OSError, ValueError, IndexError) as exc:
        errors["inputs"] = "tree_not_verified"
        del exc
    if source is not None and not errors:
        try:
            r1 = c1.run(config / "c1_manifest.csv", source)
        except Exception as exc:  # recorded as a token; C1 becomes INCONCLUSIVE
            errors["c1"] = type(exc).__name__[:60]
    integrity = {"checked": 0, "total": 0, "pin_failures": 0, "unlisted": 0, "not_compared": 0}
    if r1 is not None:
        files = sorted(r1["files_read"])
        try:
            text = source(SUMS).decode("utf-8")
        except (c1.InputError, UnicodeDecodeError):
            text, errors["integrity"] = "", "sums_unreadable"
        sums, malformed, duplicated = author_sums(text)
        integrity = integrity_of(files, source.digests, sums, duplicated)
        if source.not_fixed:
            errors["inputs"] = "input_not_fixed"
            integrity["pin_failures"] = 0  # no defect rests on bytes not fixed before the lock
        elif "integrity" in errors:
            integrity["pin_failures"] = 0
        elif malformed or duplicated:
            errors["integrity"] = "sums_malformed"
        elif integrity["not_compared"]:
            errors["integrity"] = "not_compared"
    if source is not None:
        source.close()
    v = verdict.c1_verdict(r1, integrity, errors, len(expected_ids))
    write(partial, "c1.json", r1 or {"claim": "C1", "rows": [], "files_read": []})
    write(partial, "integrity.json", integrity)
    write(partial, "verdicts.json", {"verdicts": {"C1": v}, "comparator_errors": errors})
    config_files = ("c1_manifest.csv", "pins.json", "inputs.json")
    write(
        partial,
        "provenance.json",
        {
            "author_commit": pins["author_commit"],
            "inputs": {n: sha256((config / n).read_bytes()) for n in config_files},
            "files_read": dict(sorted(source.digests.items())) if source is not None else {},
            "outputs": {n: sha256((partial / n).read_bytes()) for n in OUTPUTS},
            "disclosure": verdict.DISCLOSURE,
        },
    )


def main(argv=None) -> int:
    opts = inputs.options(list(sys.argv[1:] if argv is None else argv), ("--config", "--repo"))
    if opts is None:
        print("usage: run_c1.py --config DIR --repo GITDIR")
        return 2
    work = Path.cwd()
    results, partial = work / "results", work / "results.partial"
    if results.exists() or partial.exists():
        print("compare: refused, results exist")  # an earlier output is never overwritten
        return 3
    partial.mkdir()
    try:
        compare(Path(opts["--config"]), Path(opts["--repo"]), partial)
    except OutputTooLargeError:
        print("compare: an output passes its bound; results not completed")
        return 3
    os.replace(partial, results)  # the last act: results/ appears only complete
    print("compare: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
