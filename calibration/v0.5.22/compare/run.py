"""Entry point of the v0.5.22 comparator, run in its own network-less container.

    python -I -B run.py --config DIR --reference DIR --scratch DIR --regen DIR --meta DIR
                        --c4 DIR --results DIR --scratch-root /work

It reads the reference tree, the host's copies of the regenerated paths (``regen``), the
author's scratch (only for the search command's log) and the host's records, all read-only, and
writes JSON files to the results folder only. It never prints a value and never raises: a claim
it cannot complete is recorded with an exception token and judged INCONCLUSIVE, with the
expected coverage frozen in the bundle.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import attribution  # noqa: E402
import c1  # noqa: E402
import c2  # noqa: E402
import c3  # noqa: E402
import c4  # noqa: E402
import verdict  # noqa: E402
from common import InputError, read_bytes, read_text, sha256_bytes  # noqa: E402

C3_INPUT_PREFIXES = ("selection/raw/",)
SEARCH_SCRIPTS = ("selection/run_all.sh",)


def author_sums(reference: Path) -> dict[str, str]:
    out = {}
    for line in read_text(reference / "SHA256SUMS").splitlines():
        if line.strip():
            digest, rel = line.split(None, 1)
            out[rel.strip().lstrip("*")] = digest.lower()
    return out


def integrity_of(files: list[str], reference: Path, sums: dict[str, str]) -> dict:
    """``k of K`` for the files a claim reads. A file that ``SHA256SUMS`` does not list is
    counted as ``unlisted``: its bytes are still fixed by the pinned commit (fetched by SHA, its
    ``HEAD`` checked), so it is not a pin failure, but it is never counted as checked."""
    checked = failures = unlisted = 0
    for rel in files:
        if rel not in sums:
            unlisted += 1
            continue
        try:
            ok = sha256_bytes(read_bytes(reference / rel)) == sums[rel]
        except InputError:
            ok = False
        checked += int(ok)
        failures += int(not ok)
    return {"checked": checked, "total": len(files), "pin_failures": failures, "unlisted": unlisted}


def c3_inputs(reference: Path) -> list[str]:
    """The search's inputs, listed from the files of the reference tree (never from
    ``SHA256SUMS``): every file under ``selection/raw/``, every top-level ``selection/*.py``
    and ``selection/run_all.sh``."""
    out = []
    for dirpath, _dirnames, filenames in os.walk(reference):
        for name in filenames:
            rel = (Path(dirpath) / name).relative_to(reference).as_posix()
            if (
                rel.startswith(C3_INPUT_PREFIXES)
                or (rel.startswith("selection/") and rel.count("/") == 1 and rel.endswith(".py"))
                or rel in SEARCH_SCRIPTS
            ):
                out.append(rel)
    return sorted(out)


def expected_units(config: Path) -> dict[str, int]:
    """The frozen expected coverage: the manifest's rows, the inventory's paths, six values."""
    with open(config / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        n1 = sum(1 for _ in csv.DictReader(f))
    with open(config / "c2_inventory.csv", encoding="utf-8", newline="") as f:
        n2 = sum(1 for _ in csv.DictReader(f))
    return {"C1": n1, "C2": n2, "C3": len(c3.EXPECTED)}


def reference_matches(reference: Path, recorded: dict) -> bool:
    """The reference tree still has the SHA-256 the host recorded at the fetch (step 1)."""
    if not recorded:
        return False
    seen = set()
    for dirpath, _dirnames, filenames in os.walk(reference):
        for name in filenames:
            rel = (Path(dirpath) / name).relative_to(reference).as_posix()
            seen.add(rel)
            try:
                if sha256_bytes(read_bytes(reference / rel)) != recorded.get(rel):
                    return False
            except InputError:
                return False
    return seen == set(recorded)


def write(results: Path, name: str, data) -> None:
    (results / name).write_text(json.dumps(data, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for opt in ("config", "reference", "scratch", "regen", "meta", "c4", "results"):
        ap.add_argument(f"--{opt}", required=True, type=Path)
    ap.add_argument("--scratch-root", required=True)
    a = ap.parse_args(argv)
    errors: dict[str, str] = {}
    expected = expected_units(a.config)
    meta = json.loads((a.meta / "host.json").read_text(encoding="utf-8"))
    commands = meta.get("commands", [])
    recorded = json.loads((a.meta / "reference.json").read_text(encoding="utf-8"))
    if not reference_matches(a.reference, recorded):
        # the reference changed after step 1: nothing is compared, every claim is INCONCLUSIVE
        for claim in ("C1", "C2", "C3"):
            errors[claim] = "reference_changed"

    def guarded(claim, fn):
        try:
            return fn()
        except Exception as exc:  # recorded as a token; the claim becomes INCONCLUSIVE
            errors[claim] = attribution.exception_token(type(exc).__name__)
            return None

    r1 = (
        None
        if "C1" in errors
        else guarded("C1", lambda: c1.run(a.config / "c1_manifest.csv", a.reference))
    )
    r2 = (
        None
        if "C2" in errors
        else guarded(
            "C2",
            lambda: c2.run(
                a.config / "c2_inventory.csv",
                a.config / "c2_volatile.csv",
                commands,
                a.regen,
                a.reference,
            ),
        )
    )
    search = next((c for c in commands if int(c["index"]) == 0), {"skipped": True})
    r3 = (
        None
        if "C3" in errors
        else guarded(
            "C3",
            lambda: c3.run(
                a.regen,
                search.get("exit_code"),
                bool(search.get("skipped")),
                search.get("outputs") or {},
            ),
        )
    )
    r4 = guarded(
        "C4",
        lambda: c4.run(
            a.config / "c4_seeds.json", a.config / "c4_baselines.json", a.reference, a.c4
        ),
    )

    pinned: set[str] = set()
    try:
        sums = author_sums(a.reference)
        pinned = set(sums)
    except InputError:
        sums = {}
        errors.setdefault("integrity", "absent")
    attr = {}
    for c in commands:
        attr[int(c["index"])] = guarded(
            "attribution",
            lambda c=c: attribution.classify_command(c, a.meta, a.scratch, a.scratch_root, pinned),
        ) or {"attribution": "unknown", "exception": "none"}
    tree_ok = int(bool(meta.get("author_commit_ok")))
    wheels = meta.get("install", {})
    integrity = {
        "C1": integrity_of(sorted(r1["files_read"]) if r1 else [], a.reference, sums),
        "C2": {
            "checked": tree_ok + int(wheels.get("wheels_verified", 0)),
            "total": 1 + int(wheels.get("wheels_total", 0)),
            "pin_failures": int(not tree_ok),
            "unlisted": 0,
        },
        # C3's inputs are enumerated from the reference tree itself, so a raw file or a script
        # that SHA256SUMS omits is still counted, as ``unlisted``
        "C3": integrity_of(c3_inputs(a.reference), a.reference, sums),
    }
    for claim in ("C1", "C3"):
        integrity[claim]["pin_failures"] += int(not tree_ok)
    verdicts = verdict.claim_verdicts(r1, r2, r3, attr, wheels, integrity, errors, expected)
    write(a.results, "c1.json", r1 or {"claim": "C1", "rows": [], "files_read": []})
    write(a.results, "c2.json", r2 or {"claim": "C2", "items": []})
    write(a.results, "c3.json", r3 or {"claim": "C3", "units": []})
    write(a.results, "c4.json", r4 or {"diagnostic": "C4", "status": "not_run", "seeds": []})
    write(a.results, "c5.json", {"diagnostic": "C5", "status": "not_assessed_artifact_missing"})
    write(a.results, "attribution.json", {str(k): v for k, v in sorted(attr.items())})
    write(a.results, "integrity.json", integrity)
    write(a.results, "verdicts.json", {"verdicts": verdicts, "comparator_errors": errors})
    return 0


if __name__ == "__main__":
    sys.exit(main())
