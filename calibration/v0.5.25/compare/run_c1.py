"""The run of C1 (charter, section 5), local and offline. Standard library and ``git`` only.

    python -I -B calibration/v0.5.25/compare/run_c1.py --commit K --lock-sha256 D --repo R --out DIR

``K`` is the lock commit and ``D`` the SHA-256 of its ``claim.lock.json``, both from the receipt of
the check before the run (``check_bundle.py``). The maintainer's approval names the frozen commit
``V``, and that check shows that ``K`` is ``V`` with the lock's two files added; ``R`` is the cached
repository of the author; ``DIR`` is a new folder. It runs from a clean clone of ``K``.

- **Before the start** the bundle is checked against the lock (``bundle.load``). If it is not the
  locked one, or ``DIR`` is there, nothing is written and the exit code is 3: a known non-start.
- **The start** is the creation of ``DIR``. From then on the run counts, whatever happens.
- Each input is read once, from the pinned commit's objects with their SHA-1 recomputed, into
  memory. Its SHA-256 must be the one that E2b gave (``expected_inputs.json``). That one buffer is
  what C1 evaluates, what is compared with ``SHA256SUMS`` and what the provenance records. Other
  bytes give no value and never reach the evaluator. No code path fetches anything.
- The four outputs (``c1.json``, ``integrity.json``, ``verdicts.json``, ``provenance.json``) are
  written to ``DIR/results.partial``, which is renamed to ``DIR/results`` as the last act.

What it prints never depends on the result. ``effective.py`` says which verdict takes effect.
"""

from __future__ import annotations

import csv
import io
import json
import os
import platform
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _folder in (HERE, HERE.parent):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import c1  # noqa: E402
import inputs  # noqa: E402
import verdict  # noqa: E402

HEX = frozenset("0123456789abcdef")
OUTPUTS = ("c1.json", "integrity.json", "verdicts.json")
SUMS = "SHA256SUMS"
OUTPUT_CAP = 4 << 20  # each output is at most this many bytes, or the run is not completed
NOT_STARTED = 3


def author_sums(text: str) -> tuple[dict[str, str], int, set[str]]:
    """The lines of ``SHA256SUMS`` as ``{path: digest}``, the number of malformed lines (not two
    fields, or a digest that is not 64 hexadecimal digits) and the paths listed more than once.
    Those are left out of the map: they are no evidence either way."""
    seen: dict[str, str] = {}
    repeated: set[str] = set()
    malformed = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        digest = parts[0].lower()
        if len(parts) != 2 or len(digest) != 64 or not set(digest) <= HEX:
            malformed += 1
            continue
        name = parts[1].strip().lstrip("*")
        if name in seen:
            repeated.add(name)
        seen[name] = digest
    return {k: v for k, v in seen.items() if k not in repeated}, malformed, repeated


def integrity_of(files, verified: dict[str, str], sums: dict[str, str], repeated=frozenset()):
    """``checked`` counts the comparisons made and ``pin_failures`` those that differ. ``unlisted``:
    the author's list does not name the file. ``not_compared``: Refute could not compare it."""
    out = dict.fromkeys(verdict.COUNTERS, 0) | {"total": len(files)}
    for name in files:
        if name in repeated or name not in verified:
            out["not_compared"] += 1
        elif name not in sums:
            out["unlisted"] += 1
        else:
            out["checked"] += 1
            out["pin_failures"] += int(verified[name] != sums[name])
    return out


class Source:
    """The pinned commit's files, each read once from a verified object and held in memory."""

    def __init__(self, repo: Path, commit: str, fixed: dict[str, str]):
        inputs.local(str(repo))
        self.fixed = fixed
        self.buffers: dict[str, bytes] = {}
        self.verified: dict[str, str] = {}
        self.refused: dict[str, str] = {}
        self.objs = inputs.Objects(inputs.git_dir_of(repo))
        try:
            entries, problems = inputs.scan_tree(self.objs, commit)
            if problems:
                raise inputs.InputError("unsafe_tree")
        except BaseException:
            self.objs.close()
            raise
        self.tree = {name: (mode, oid) for mode, name, oid in entries}

    def _read(self, name: str) -> bytes:
        mode, oid = self.tree.get(name, (None, None))
        if mode not in ("100644", "100755"):
            raise inputs.InputError("absent")
        data = self.objs.get(oid, "blob")
        if self.fixed.get(name) != bundle.sha256(data):
            raise inputs.InputError("not_fixed")  # these bytes never reach the evaluator
        return data

    def __call__(self, name: str) -> bytes:
        if name not in self.buffers and name not in self.refused:
            try:
                data = self._read(name)
            except inputs.InputError as exc:
                self.refused[name] = exc.args[0]
            except (OSError, ValueError):
                self.refused[name] = "unreadable"
            else:
                self.buffers[name], self.verified[name] = data, bundle.sha256(data)
        if name in self.refused:
            raise c1.InputError(self.refused[name])
        return self.buffers[name]

    def close(self) -> None:
        self.objs.close()


def rows_of(manifest: bytes, source) -> tuple[list[dict], list[str]]:
    """Each row of the manifest evaluated and compared, and the files the rows read. ``c1.run`` does
    the same from a path; here the bytes are the snapshot's. A value that the evidence cannot hold
    is named by its type, and never passes."""
    ctx, out = c1.Context(source), []
    for row in csv.DictReader(io.StringIO(manifest.decode("utf-8"), newline="")):
        item = {"id": row["id"], "predicate": row["predicate"], "value": None}
        try:
            value = c1.evaluate(row["expr"], ctx)
            ok = c1.check_predicate(value, row["predicate"], row["printed_value"], row["scale"])
            item["value"] = c1._public_value(value)
            if item["value"] is None:
                item["value_type"] = type(value).__name__
                if ok:
                    raise c1.EvalError("not_recordable")
            item["status"] = "pass" if ok else "fail"
        except c1.EvalError as exc:
            item |= {"status": "error", "value": None, "error_class": exc.args[0]}
        except (ArithmeticError, ValueError, TypeError):
            item |= {"status": "error", "value": None, "error_class": "evaluation"}
        out.append(item)
    return out, sorted(ctx.read)


def compare(snapshot: bundle.Snapshot, repo: Path, partial: Path, top: Path) -> None:
    pins = bundle.strict_json(snapshot.files["pins.json"])
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])["c1_inputs"]
    expected_ids = list(pins["c1_expected_ids"])
    errors: dict[str, str] = {}
    rows: list[dict] = []
    files: list[str] = []
    integrity = dict.fromkeys(verdict.COUNTERS, 0)
    source = None
    try:
        source = Source(repo, pins["author_commit"], fixed)
    except (inputs.InputError, OSError, ValueError, IndexError):
        errors["inputs"] = "tree_not_verified"
    if source is not None:
        try:
            rows, files = rows_of(snapshot.files["c1_manifest.csv"], source)
            try:
                sums, malformed, repeated = author_sums(source(SUMS).decode("utf-8"))
            except (c1.InputError, UnicodeDecodeError):
                errors["integrity"] = "sums_unreadable"
                integrity |= {"total": len(files), "not_compared": len(files)}
            else:
                integrity = integrity_of(files, source.verified, sums, repeated)
                if malformed or repeated:
                    errors["integrity"] = "sums_malformed"
                elif integrity["not_compared"]:
                    errors["integrity"] = "not_compared"
        finally:
            source.close()
        if source.refused:
            errors["inputs"] = "an_input_was_refused"
    if bundle.changed_since(snapshot, top):
        errors["bundle"] = "changed_during_the_run"
    record = verdict.c1_verdict(rows, integrity, errors, expected_ids)
    written = {
        "c1.json": {"claim": "C1", "rows": rows, "files_read": files},
        "integrity.json": integrity,
        "verdicts.json": {"verdicts": {"C1": record}, "comparator_errors": errors},
    }
    digests = {name: write(partial, name, data) for name, data in written.items()}
    provenance = {
        "commit": snapshot.commit,
        "lock_sha256": snapshot.lock_sha256,
        "bundle_sha256": snapshot.digests(),
        "author_commit": pins["author_commit"],
        "files_read": dict(sorted(source.verified.items())) if source is not None else {},
        "outputs": digests,
        "python": platform.python_version(),
    }
    write(partial, "provenance.json", provenance)


def write(folder: Path, name: str, data) -> str:
    text = (json.dumps(data, sort_keys=True, indent=1, allow_nan=False) + "\n").encode("utf-8")
    if len(text) > OUTPUT_CAP:
        raise ValueError(f"{name} passes its bound")
    with open(folder / name, "xb") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    return bundle.sha256(text)


def main(argv=None, top: Path = bundle.TOP) -> int:
    names = ("--commit", "--lock-sha256", "--repo", "--out")
    opts = inputs.options(list(sys.argv[1:] if argv is None else argv), names)
    if opts is None:
        print("usage: run_c1.py --commit K --lock-sha256 D --repo GITDIR --out DIR")
        return 2
    out = Path(opts["--out"])
    if os.path.lexists(out):
        print("compare: not started; the output folder is there")
        return NOT_STARTED
    try:
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
    except bundle.BundleError as exc:
        print(f"compare: not started; the bundle is not the locked one ({exc.args[0]})")
        return NOT_STARTED
    out.mkdir()  # the start
    partial = out / "results.partial"
    partial.mkdir()
    compare(snapshot, Path(opts["--repo"]), partial, top)
    os.replace(partial, out / "results")  # the last act
    print("compare: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
