"""A read-only split of v0.5.13's journal between the v0.5.12 package maintenance done while the
phase was open and the rest (block BU, item 2c, #218 comment 7278600121): accounting, not a
rerun. It runs no case, reads no curve and writes only its report.

    unit bu2-maint-split:  {python} -I -B docs/validation/v0.5.13/tools/bu2_maint_split.py

**The cursor** is this unit's own ``before`` entry (its run folder is
``bu2-maint-split__<the attempt's first 12 hex characters>``); every journal entry before it is
read. Each ``before`` entry is charged by the caps ledger's rule, as ``br_reconcile.py`` does:
its measured use when an ``after`` with complete telemetry closes it, otherwise the larger of its
reservation and any measured use.

**The groups**, by rules fixed here before the run:
- ``package``: the units that exist only for the package work (decisions D4, D5, F2, F3, G1, G7,
  I5 of #218): ``PACKAGE_UNITS``.
- ``package_line_endings``: ``g2-normalize`` and ``g8-restore`` (G2, G8). They normalized
  working-tree line endings that G1's check of the package export found; listed apart.
- ``shared_named``: a shared unit (git, gh, commit, push, ruff, pytest, Codex, CI evidence...)
  whose arguments name the package work: an argument containing one of ``PACKAGE_TOKENS``, equal
  to one of ``PACKAGE_EXACT``, or a prefix (7 or more hex characters) of one of the package
  commits ``PACKAGE_COMMITS``.
- ``shared_in_window``: any other entry between the first and the last ``package`` entry, by
  journal order. It cannot be attributed from the journal: Part A's work ran in the same blocks.
- ``outside_window``: every other entry, before or after that window.

The outside-meter estimates of ``exceptions.jsonl`` are reported as one total: their records do
not separate the two kinds of work. Exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PHASE = ROOT / "docs" / "validation" / "v0.5.13"
LOG = PHASE / "log.jsonl"
EXCEPTIONS = PHASE / "exceptions.jsonl"
UNIT_NAME = "bu2-maint-split"
PACKAGE_UNITS = frozenset({
    "check-m45", "uv-lock", "testpypi-fetch", "check-f2", "make-pypi-readme", "build-wheel",
    "g1-prepare", "g1-build", "check-f2-g1", "g7-prepare", "g7-build", "check-f2-g7",
    "pypi-fetch", "make-tag", "cleanup-i5",
})  # fmt: skip
LINE_ENDING_UNITS = frozenset({"g2-normalize", "g8-restore"})
# Substrings of an argument; ``v0.5.12`` counts only as a whole argument (the tag), because many
# shared units run tools stored under ``docs/validation/v0.5.12/``.
PACKAGE_TOKENS = ("release.yml", "pypi", "make_pypi_readme")
PACKAGE_EXACT = ("v0.5.12",)
PACKAGE_COMMITS = (
    "124bdd92a2be870ca16d53e280a1d84ac07986f9",
    "3dbb713c7fa40960d8f7941826e0a9c91a4b1b74",
    "dbf960a63a0da0185e81debfb1239692a308f9f7",
)
GROUPS = ("package", "package_line_endings", "shared_named", "shared_in_window", "outside_window")


def numbered(data: bytes) -> list[tuple[int, dict]]:
    out = []
    for n, line in enumerate(data.decode("utf-8").split("\n"), start=1):
        if line.strip():
            out.append((n, json.loads(line)))
    return out


def cursor(entries: list[tuple[int, dict]], run_out: str | None) -> int | None:
    if not run_out:
        return None
    m = re.fullmatch(re.escape(UNIT_NAME) + r"__([0-9a-f]{12})", Path(run_out).parent.name)
    if not m:
        return None
    hits = [
        k
        for k, (_, e) in enumerate(entries)
        if e.get("event") == "before"
        and e.get("unit") == UNIT_NAME
        and str(e.get("attempt_id", "")).startswith(m.group(1))
    ]
    return hits[0] if len(hits) == 1 else None


def names_package(before: dict) -> bool:
    for tok in before.get("argv", []):
        t = str(tok).lower()
        if t in PACKAGE_EXACT or any(p in t for p in PACKAGE_TOKENS):
            return True
        if len(t) >= 7 and re.fullmatch(r"[0-9a-f]+", t):
            if any(c.startswith(t) for c in PACKAGE_COMMITS):
                return True
    return False


def charge(before: dict, after: dict | None) -> tuple[float, int, bool]:
    res = before["reserve"]
    if after is not None and after.get("telemetry_complete"):
        return float(after["cpu_s"]), int(after.get("download_bytes", 0)), True
    cpu = max(res["cpu_s"], (after or {}).get("cpu_s", 0.0))
    down = max(res.get("download_bytes", 0), (after or {}).get("download_bytes", 0))
    return float(cpu), int(down), False


def run() -> int:
    if len(sys.argv) != 1:
        sys.stderr.write(__doc__)
        return 2
    run_out = os.environ.get("REFUTE_RUN_OUT")
    log_bytes, exc_bytes = LOG.read_bytes(), EXCEPTIONS.read_bytes()
    all_entries = numbered(log_bytes)
    k = cursor(all_entries, run_out)
    if k is None or not run_out:
        print(json.dumps({"refused": "not this unit's metered launch (no cursor)"}))
        return 1
    line, own = all_entries[k]
    prefix_bytes = b"\n".join(log_bytes.split(b"\n")[: line - 1]) + b"\n"
    pairs = all_entries[:k]
    afters = {e["attempt_id"]: e for _, e in pairs if e.get("event") == "after"}
    befores = [(n, e) for n, e in pairs if e.get("event") == "before"]
    pkg_lines = [n for n, e in befores if e["unit"] in PACKAGE_UNITS]
    first, last = (min(pkg_lines), max(pkg_lines)) if pkg_lines else (None, None)
    totals = {g: {"entries": 0, "cpu_s": 0.0, "download_bytes": 0, "unsettled": 0} for g in GROUPS}
    listed: dict[str, list] = {"package": [], "package_line_endings": [], "shared_named": []}
    per_unit: dict[str, dict[str, int]] = {g: {} for g in GROUPS}
    for n, b in befores:
        unit = b["unit"]
        if unit in PACKAGE_UNITS:
            g = "package"
        elif unit in LINE_ENDING_UNITS:
            g = "package_line_endings"
        elif names_package(b):
            g = "shared_named"
        elif first is not None and first <= n <= last:
            g = "shared_in_window"
        else:
            g = "outside_window"
        cpu, down, settled = charge(b, afters.get(b["attempt_id"]))
        t = totals[g]
        t["entries"] += 1
        t["cpu_s"] += cpu
        t["download_bytes"] += down
        t["unsettled"] += 0 if settled else 1
        per_unit[g][unit] = per_unit[g].get(unit, 0) + 1
        if g in listed:
            listed[g].append({"line": n, "unit": unit, "utc": b.get("utc"),
                              "argv_tail": b.get("argv", [])[-4:], "cpu_s": round(cpu, 3),
                              "download_bytes": down})  # fmt: skip
    for t in totals.values():
        t["cpu_s"] = round(t["cpu_s"], 3)
    exc = [e for _, e in numbered(exc_bytes) if e.get("event") == "exception-open"]
    exc_cpu = round(sum(float(x.get("estimate", {}).get("cpu_s", 0.0)) for x in exc), 3)
    exc_down = sum(int(x.get("estimate", {}).get("download_bytes", 0)) for x in exc)
    window = None
    if first is not None:
        utc = {n: e.get("utc") for n, e in befores}
        window = {"first_line": first, "last_line": last, "first_utc": utc[first],
                  "last_utc": utc[last]}  # fmt: skip
    report = {
        "schema": "refute-v0513-bu2-maint-split-1",
        "labels": ["exploratory", "accounting, not a rerun", "method_status: not_validated"],
        "cursor": {"line": line, "attempt_id": own["attempt_id"], "utc": own.get("utc"),
                   "read": f"journal lines 1 to {line - 1}"},
        "inputs_sha256": {"journal_prefix": hashlib.sha256(prefix_bytes).hexdigest(),
                          "exceptions": hashlib.sha256(exc_bytes).hexdigest()},
        "rules": {"package_units": sorted(PACKAGE_UNITS),
                  "line_ending_units": sorted(LINE_ENDING_UNITS),
                  "package_tokens": list(PACKAGE_TOKENS),
                  "package_exact_arguments": list(PACKAGE_EXACT),
                  "package_commits": list(PACKAGE_COMMITS)},
        "window": window,
        "totals": totals,
        "per_unit": per_unit,
        "outside_meter_estimates": {"entries": len(exc), "cpu_s": exc_cpu,
                                    "download_bytes": exc_down,
                                    "note": "not separable: the records do not say which work"},
        "listed": listed,
    }  # fmt: skip
    text = json.dumps(report, indent=1) + "\n"
    (Path(run_out) / "bu2-maint-split.json").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"window": window, "totals": totals}))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
