"""Table 1 of the v0.5.14 note (the charter, sections 2 and 3): recorded values only.

    make_table.py <commit> <output-folder>

Read only, offline. It reads three committed records at ``<commit>`` (``git show``), never the
working tree, and writes ``table1.csv`` and ``table1.md`` into ``<output-folder>`` (which must not
hold them yet). It formats recorded values and does direct arithmetic on them (a count over its
denominator, a ratio of two recorded rates, a minimum and a maximum over the recorded grid). It
computes no new diagnostic, estimate, proxy, threshold or score (the charter, item 2, as Codex
wrote it). It prints the inputs' and outputs' SHA-256. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PANEL = "docs/validation/v0.5.13/step3/s3-result-r.json"
BM = "docs/validation/v0.5.13/step3/bm/bm-diagnostic-v2.json"
STAGE_A = "docs/validation/v0.5.13/step3/c4a/c4a-stage-a.json"
CLASSES = ("quiet", "active")


def _blob(commit: str, rel: str) -> bytes:
    got = subprocess.run(  # noqa: S603
        ["git", "show", f"{commit}:{rel}"],
        cwd=ROOT,
        capture_output=True,
        check=False,  # noqa: S607
    )
    if got.returncode != 0:
        raise SystemExit(f"{rel} is not committed at {commit}")
    return got.stdout


def _rate(x: float) -> str:
    return f"{x:.4f}"


def rows(panel: dict, bm: dict, stage_a: dict) -> list[list[str]]:
    out = [["Quantity", "Quiet (20 stars)", "Active (20 stars)", "Record"]]
    p = {c: panel["classes"][c] for c in CLASSES}
    b = {c: bm["classes"][c] for c in CLASSES}
    out.append(["Null (equal-depth) slots planned; not assessed",
                *[f"{p[c]['null']['n']}; {p[c]['null']['not_assessed']}" for c in CLASSES],
                "panel R"])  # fmt: skip
    out.append(["Null slots failed by F1 (OE_box > 3)",
                *[str(p[c]["null"]["fail"]) for c in CLASSES], "panel R"])  # fmt: skip
    out.append(["Null fail fraction of planned slots; star-cluster 95% interval",
                *[f"{_rate(p[c]['null']['fail'] / p[c]['null']['n'])}; "
                  f"[{p[c]['null_cluster_95'][0]}, {p[c]['null_cluster_95'][1]}]" for c in CLASSES],
                "panel R"])  # fmt: skip
    ratio = []
    for c in CLASSES:
        obs = b[c]["recorded_oe_box"]["frac_above"]["3.0"]
        ref = b[c]["recorded_oe_box"]["half_normal_expected_above"]["3.0"]
        ratio.append(f"{_rate(obs)} vs {_rate(ref)} ({obs / ref:.1f}x); n = "
                     f"{b[c]['recorded_oe_box']['n']}")  # fmt: skip
    out.append(["Fraction of scored null slots with OE_box > 3, vs the Gaussian reference",
                *ratio, "BM (post hoc)"])  # fmt: skip
    out.append(["Red-control slots rejected (of 1,000); not assessed (gate: >= 937 and 0)",
                *[f"{p[c]['red']['fail']}; {p[c]['red']['not_assessed']}" for c in CLASSES],
                "panel R"])  # fmt: skip
    out.append(["Median reduced chi-square: in-window epoch means vs baseline bins",
                *[f"{b[c]['chi2_window']['median']:.2f} vs {b[c]['chi2_bins']['median']:.2f}"
                  for c in CLASSES], "BM (post hoc)"])  # fmt: skip
    grid = [str(v) for v in stage_a["grid"]]
    for arm, label in (("null", "Stage A null fails"), ("red", "Stage A red-control fails")):
        cells = []
        for c in CLASSES:
            fails = [stage_a["table"][g][c][arm]["fail"] for g in grid]
            scored = {stage_a["table"][g][c][arm]["scored"] for g in grid}
            cells.append(f"{min(fails)} to {max(fails)} of {'/'.join(map(str, sorted(scored)))}")
        out.append([f"{label}, nu0 in {{{', '.join(grid)}}}", *cells, "stage A (post hoc)"])
    return out


def main() -> int:
    if len(sys.argv) != 3:
        print(json.dumps({"ok": False, "error": "usage: make_table.py <commit> <output-folder>"}))
        return 2
    commit, folder = sys.argv[1], ROOT / sys.argv[2]
    raws = {rel: _blob(commit, rel) for rel in (PANEL, BM, STAGE_A)}
    table = rows(*(json.loads(raws[r]) for r in (PANEL, BM, STAGE_A)))
    folder.mkdir(parents=True, exist_ok=True)
    csv_path, md_path = folder / "table1.csv", folder / "table1.md"
    if csv_path.exists() or md_path.exists():
        print(json.dumps({"ok": False, "error": "an output exists"}))
        return 2
    buf = io.StringIO(newline="")
    csv.writer(buf, lineterminator="\n").writerows(table)
    csv_path.write_bytes(buf.getvalue().encode("utf-8"))
    md = ["| " + " | ".join(table[0]) + " |", "| " + " | ".join("---" for _ in table[0]) + " |"]
    md += ["| " + " | ".join(r) + " |" for r in table[1:]]
    md_path.write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    out = {
        "ok": True,
        "commit": commit,
        "inputs": {r: hashlib.sha256(b).hexdigest() for r, b in raws.items()},
        "outputs": {
            p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (csv_path, md_path)
        },
    }
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
