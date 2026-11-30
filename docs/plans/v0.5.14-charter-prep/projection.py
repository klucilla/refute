"""The caps projection of the v0.5.14 charter draft (#218, block BW, item 2, "the caps").

    projection.py <cost-basis.json> <output.json>

Read only, offline; the output must not exist. Every measured figure is read from the cost basis
(``cost_basis.py``'s output: v0.5.13's charged costs by unit); every planning count, multiplier and
bound is a literal below, with its reason. The reading is amendment 9's: a projection fits a
ceiling only if ``consumed + 1.1 x (projection + reserves) <= ceiling``; the phase opens with
nothing consumed. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# The scientific items: (item, basis unit, multiplier of that unit's charged CPU, reason).
SCIENCE = (
    ("E1-R: the panel part of E1 (3 phantom detrends per slot and the null and red arms again)",
     "s3-panel-run", 4.0, "about 10,000 detrend-and-F1 equivalents against the panel's 8,040 "
     "cases (1.24 passes), a new tool: 4 passes"),
    ("E2-A: the panel stage of E2 (correction 5 on the 40 stars)", "s3-panel-run", 4.0,
     "the real-arm contrasts with the operator, and the model predictions for every eligible E1 "
     "phantom phase, a new tool: 4 passes"),
    ("S3: the manifest freeze", "s3-synth2-freeze", 1.25, "S2's freeze, same size"),
    ("S3: the run", "s3-synth2-run", 1.25, "S2's run, same size (the changed F1 is estimated)"),
    ("R2: the panel run", "s3-panel-run", 4.0,
     "the first panel, with correction 5's term: 4 passes"),
)  # fmt: skip

# E1-S and E2-B: S2's per-case cost x the cases re-scored x a factor (Codex BW3 round 1, item 6:
# E1-S also computes three phantom phases with their `_noise_f1` grids per case, so x 3; E2-B
# re-scores by correction 5's unchanged no-detrend path, the same arithmetic as S2's run: x 1.25).
S2_CASES, RESCORED = 36000, 33000  # S2's 10 cells x (3,000 null + 300 white + 300 red); null + red
# Codex BW3 round 2, item 3: E1-S is four S2-equivalent passes (three phantom phases and one
# baseline-oracle computation on the original case).
S2_ITEMS = (
    ("E1-S: the S2 part of E1 (30,000 null and 3,000 red-control cases)", 4.0),
    ("E2-B: the S2 stage of E2 (if the panel stage passes)", 1.25),
)

# The peak disk: v0.5.13's charged peak (its screening cache, runs and records), plus the new
# screening's products at their transfer bound, plus a bound for this phase's batch records, raw
# outputs kept in .cache, retry remnants and the seal's environments.
DISK_PHASE_BOUND = 1_000_000_000

# Bounds and planning estimates: (item, CPU-s, reason).
BOUNDS = (
    ("S3: the decision", 300.0, "a bound (S2's decision unit was far smaller)"),
    ("The screening from position 121: the manifest freeze and its parts", 300.0,
     "a bound (v0.5.13: 17.2 and 14.5 CPU-s for 113 stars read)"),
    ("Manifest R2's freeze", 100.0, "a bound (v0.5.13: 15.7 CPU-s)"),
    ("The decisions of E1, E2 and R2 (S3's is the row above)", 60.0, "3 at 20, a bound"),
    ("Step 0: the meter v0.5.14 (launch_v10.py), its tests and its demonstration", 600.0,
     "a planning estimate"),
    ("Step 4: the reason map (code, tests)", 3600.0, "the v0.5.13 charter's reservation, 1 CPU-h"),
    ("Step 5: the seal (ID-AFTER, CI evidence, the reconciliation, the local review tail)", 5400.0,
     "the v0.5.13 charter's reservation, 1.5 CPU-h"),
    ("Outside-meter executions (the agent's shell calls, X2)", 1200.0,
     "v0.5.13's outside-meter estimates were 1,190.8 CPU-s in all (its report)"),
)  # fmt: skip

# Tests and #227: (item, unit, rows, per-row statistic, reason).
TESTS = (
    (
        "Correction 5's tests and the suite runs",
        "pytest",
        12,
        "max",
        "12 runs at the largest recent pytest run",
    ),
)
M227_UNITS = ("m227-expect", "m227-sc3-write", "m227-sc3-probe-v2", "junit-ids")
M227_FACTOR = 3.0

# Routine units: (unit or units, planned rows, reason). CPU at the unit's mean per row; downloads
# at its mean per row (the declared estimate for network units).
ROUTINE = (
    (("codex",), 30, "up to 3 rounds for each of about 9 closed questions, and the final review"),
    (("gh2", "gh3", "gh4", "gh5", "gh6", "gh7", "gh"), 150, "posts, reads and CI states"),
    (("push",), 60, "one push per batch"),
    (("commit-check",), 150, "commits"),
    (("stage",), 150, "stagings"),
    (("ruff",), 150, "lint runs"),
    (("git-read",), 150, "git reads"),
    (("store-file",), 100, "stored prompts, answers and records"),
    (("bd3-blob-sha", "bytes-vs-head"), 50, "SHA-256 reads and byte checks"),
    (("order-proof-v2",), 12, "order-proof receipts"),
    (("s3-approval",), 10, "approval recorders"),
    (("ci-evidence",), 6, "fast CI evidence reads"),
    (("ay2-ci-evidence",), 4, "full CI evidence reads (the src/ commit, S3, R2, the seal)"),
)  # fmt: skip

# Downloads with no CPU line: (item, bytes, reason). The scientific units (E1, E2, S3, R2) are
# bound to zero inbound bytes: they read only the verified screening cache and frozen manifests.
DOWNLOADS = (
    ("The screening from position 121: at most 167 products at the 4,000,001-byte transfer bound",
     167 * 4_000_001, "BJ2's transfer bound; v0.5.13 read 216,408,960 bytes for 113 stars"),
)  # fmt: skip

# The proposed ceilings: 23 CPU-h and 5 GB (the declared slack is what remains after the 1.1
# reading); the peak disk as in v0.5.13.
CAPS = {"cpu_s": 82800.0, "download_bytes": 5_000_000_000, "disk_bytes": 5_000_000_000}


def main() -> int:
    if len(sys.argv) != 3:
        print(json.dumps({"ok": False, "error": "usage: projection.py <cost-basis> <output>"}))
        return 2
    basis_rel, out_rel = sys.argv[1], sys.argv[2]
    out_path = ROOT / out_rel
    if out_path.exists():
        print(json.dumps({"ok": False, "error": "the output exists"}))
        return 2
    raw = (ROOT / basis_rel).read_bytes()
    basis = json.loads(raw)
    by_unit = basis["by_unit"]
    cpu_rows, dl_rows = [], []
    for item, unit, mult, why in SCIENCE:
        base = by_unit[unit]["cpu_s_max"]
        cpu_rows.append({"item": item, "basis": f"{unit} {base} x {mult}", "why": why,
                         "cpu_s": round(base * mult, 1)})  # fmt: skip
    per_case = by_unit["s3-synth2-run"]["cpu_s_max"] / S2_CASES
    for item, factor in S2_ITEMS:
        v = per_case * RESCORED * factor
        cpu_rows.append({"item": item, "why": f"S2's per-case cost x 33,000 cases x {factor}",
                         "basis": f"s3-synth2-run {by_unit['s3-synth2-run']['cpu_s_max']} / "
                                  f"{S2_CASES} x {RESCORED} x {factor}",
                         "cpu_s": round(v, 1)})  # fmt: skip
    for item, cpu, why in BOUNDS:
        cpu_rows.append({"item": item, "basis": "a bound or planning estimate", "why": why,
                         "cpu_s": cpu})  # fmt: skip
    for item, unit, rows, stat, why in TESTS:
        base = (
            by_unit[unit]["cpu_s_max"]
            if stat == "max"
            else (by_unit[unit]["cpu_s_sum"] / by_unit[unit]["rows"])
        )
        cpu_rows.append({"item": item, "basis": f"{unit} {stat} {round(base, 3)} x {rows}",
                         "why": why, "cpu_s": round(base * rows, 1)})  # fmt: skip
    m227 = sum(by_unit[u]["cpu_s_sum"] for u in M227_UNITS)
    m227_units = ", ".join(M227_UNITS)
    cpu_rows.append({"item": "#227: the F1 assertions derived again and the 183-assertion run",
                     "basis": f"v0.5.13's {m227_units}: {round(m227, 3)} x {M227_FACTOR}",
                     "why": "the same work as v0.5.13's correction 3 path, x 3",
                     "cpu_s": round(m227 * M227_FACTOR, 1)})  # fmt: skip
    for units, rows, why in ROUTINE:
        n = sum(by_unit[u]["rows"] for u in units if u in by_unit)
        c = sum(by_unit[u]["cpu_s_sum"] for u in units if u in by_unit)
        d = sum(by_unit[u]["download_bytes_sum"] for u in units if u in by_unit)
        name = "+".join(units)
        seen = f"{n} rows in v0.5.13"
        cpu_rows.append({"item": f"Routine: {name}", "why": why,
                         "basis": f"{rows} rows x mean {round(c / n, 3)} CPU-s ({seen})",
                         "cpu_s": round(c / n * rows, 1)})  # fmt: skip
        if d:
            dl_rows.append({"item": f"Routine: {name}", "why": why,
                            "basis": f"{rows} rows x mean {round(d / n)} bytes ({seen})",
                            "bytes": round(d / n * rows)})  # fmt: skip
    for item, b, why in DOWNLOADS:
        dl_rows.append({"item": item, "basis": "a bound", "why": why, "bytes": b})
    cpu_total = round(sum(r["cpu_s"] for r in cpu_rows), 1)
    dl_total = sum(r["bytes"] for r in dl_rows)
    v0513_peak = int(basis["ledger_charged"]["disk_peak_bytes"])
    disk_total = v0513_peak + 167 * 4_000_001 + DISK_PHASE_BOUND
    out = {
        "schema": "refute-v0514-charter-projection-3",
        "labels": ["exploratory", "method_status: not_validated"],
        "cost_basis": {
            "path": basis_rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "commit": basis.get("commit"),
        },  # fmt: skip
        "disk_rows": [
            {"item": "v0.5.13's charged peak disk", "bytes": v0513_peak},
            {
                "item": "the new screening's products at the transfer bound",
                "bytes": 167 * 4_000_001,
            },
            {
                "item": "this phase's records, raw outputs in .cache, retry remnants, the seal",
                "bytes": DISK_PHASE_BOUND,
            },
        ],  # fmt: skip
        "disk_total": disk_total,
        "disk_high_end_x1_1": round(1.1 * disk_total),
        "reading": "fits only if consumed + 1.1 x (projection + reserves) <= ceiling; consumed 0",
        "cpu_rows": cpu_rows,
        "download_rows": dl_rows,
        "cpu_total": cpu_total,
        "download_total": dl_total,
        "cpu_high_end_x1_1": round(1.1 * cpu_total, 1),
        "download_high_end_x1_1": round(1.1 * dl_total),
        "caps_proposed": CAPS,
        "fits": {
            "cpu": 1.1 * cpu_total <= CAPS["cpu_s"],
            "downloads": 1.1 * dl_total <= CAPS["download_bytes"],
            "disk": 1.1 * disk_total <= CAPS["disk_bytes"],
        },
        "slack": {
            "cpu_s": round(CAPS["cpu_s"] - 1.1 * cpu_total, 1),
            "download_bytes": CAPS["download_bytes"] - round(1.1 * dl_total),
            "disk_bytes": CAPS["disk_bytes"] - round(1.1 * disk_total),
        },
    }
    data = (json.dumps(out, indent=1) + "\n").encode("utf-8")
    out_path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(json.dumps({"ok": True, "cpu_total": cpu_total, "download_total": dl_total,
                      "fits": out["fits"], "sha256": digest}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
