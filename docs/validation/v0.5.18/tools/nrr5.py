"""v0.5.18 NR-R5 (the charter, section 5; OPEN-V0518, item 5; AMEND-V0518-1, item 2): Panel R's
null and red arms, rebuilt from the local cache and scored once with correction 5. Reported only.

    nrr5.py run <out.json>     # once, launched by runlog18.py (attempt nrr5-1); workers from
                               # REFUTE_WORKERS

Labels: exploratory, method_status: not_validated; post hoc. Nothing is downloaded. Panel R's
recorded harness (``docs/validation/v0.5.13/tools/s3_panel.py``) is imported as a library only;
its single-use ``run`` is never called.

**Stage A** (every star, before any correction 5 call; the D1 record, section 5): the product's
bytes against manifest R's SHA-256 (``s3_panel.lc_bytes``), the normalized curve against
``curve_input_sha256``, and, on every evaluable slot, the null and red arms rebuilt by the recorded
path (``s3_panel.run_case``: injection, the input SHA-256 checked before F1, AM2, F1 at 774ce6e8);
each star's null and red fail and ``not_assessed`` counts over its 50 planned slots against
``docs/validation/v0.5.13/step3/s3-result-r.json``. A missing input, a SHA-256 mismatch or a count
mismatch is a gap: the run records it and exits 3 before the first correction 5 call. A row whose
recomputed OE_box differs from the batch record is reported, not a stop.

**Stage B** (only if Stage A has no gap): the same inputs scored once with
``f1c5(..., mode="am2", sector=<the product's sector>)``; its embedded baseline compared with
Stage A's row (a difference is recorded as a gap of that row, reported). Per class and arm, both
versions: planned, rejected, lost (by reason), with 95 % star-bootstrap intervals (2,000 resamples,
the same resamples for both versions: seed ``v0518-nrr5/bootstrap/<class>/<arm>``), at the
original 5 sigma_ref of manifest R's red control.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.13/tools"))

LABELS = ["exploratory", "method_status: not_validated", "post hoc", "NR-R5 (reported only)"]
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
RESULT_R = "docs/validation/v0.5.13/step3/s3-result-r.json"
BATCHES = ".cache/v0513/s3-panel/fc0affe14f512f22"
ARMS = ("null", "red")
SLOTS = 50
BOOTSTRAP = 2000
OE_REPORT_TOL = 1e-9  # relative: Stage A's OE_box against the batch record (reported only)


def _blob(rel: str) -> bytes:
    """The committed blob at HEAD, required equal to the working file."""
    out = subprocess.run(
        ["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, check=True
    ).stdout
    if (ROOT / rel).read_bytes() != out:
        raise SystemExit(f"refused: {rel} differs from its committed blob")
    return out


def load_inputs() -> tuple[dict, dict, str]:
    man_bytes = _blob(MANIFEST_R)
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    result = json.loads(_blob(RESULT_R).decode("utf-8"))
    if result["manifest_sha256"] != man_sha:
        raise SystemExit("refused: the result names another manifest")
    return json.loads(man_bytes.decode("utf-8")), result, man_sha


def _counts(rows: list[dict]) -> dict:
    """Over the 50 planned slots of one arm: fail and not_assessed (a missing row counts as
    not_assessed, as Panel R's decision counts it)."""
    got = {r["slot"]: r for r in rows}
    fail = sum(1 for s in range(SLOTS) if got.get(s, {}).get("state") == "fail")
    na = sum(
        1 for s in range(SLOTS) if got.get(s, {}).get("state", "not_assessed") == "not_assessed"
    )
    return {"n": SLOTS, "fail": fail, "not_assessed": na}


def _batch_rows(index: int, tic: int) -> dict | None:
    p = ROOT / BATCHES / f"star-{index:02d}-{tic}.json"
    if not p.is_file():
        return None
    rec = json.loads(p.read_text("utf-8"))["record"]
    return {(r["slot"], r["arm"]): r for r in rec["rows"]}


def stage_a(args: tuple) -> dict:
    """One star: hashes and the recorded path's baseline; no correction 5 call."""
    import s3_panel as sp  # noqa: PLC0415

    index, star, bitmask, expect, out_dir = args
    t_cpu = time.process_time()
    name = f"star-{index:02d}-{star['tic']}"
    gaps, rows = [], []
    try:
        data = sp.lc_bytes(star["product"]["sha256"])
    except (OSError, SystemExit) as exc:
        return {
            "star": index,
            "tic": star["tic"],
            "gaps": [f"product: {exc}"],
            "rows": [],
            "cpu_s": time.process_time() - t_cpu,
        }
    t, f, s = sp.star_curve(data, bitmask, star["mask"])
    if sp.input_sha256(t, f, s) != star["curve_input_sha256"]:
        return {
            "star": index,
            "tic": star["tic"],
            "gaps": ["the normalized curve differs"],
            "rows": [],
            "cpu_s": time.process_time() - t_cpu,
        }
    sector = int(star["product"]["sector"])
    batch = _batch_rows(index, star["tic"])
    oe_diffs = []
    for slot in star["slots"]:
        for arm in ARMS:
            row = {"slot": slot["slot"], "arm": arm}
            if not slot.get("evaluable"):
                rows.append(
                    row | {"state": "not_assessed", "reason": slot["reason"], "evaluable": False}
                )
                continue
            g = slot["geometry"]
            res = sp.run_case(
                t,
                f,
                s,
                sector,
                g["period_days"],
                g["t0_btjd"],
                slot["arms"][arm],
                False,
                slot["input_sha256"][arm],
            )
            if res["state"] == "refused":
                gaps.append(f"slot {slot['slot']} {arm}: {res['reason']}")
                continue
            rows.append(
                row
                | {
                    "state": res["state"],
                    "reason": res["reason"],
                    "oe_box": res["oe_box"],
                    "evaluable": True,
                }
            )
            rec = (batch or {}).get((slot["slot"], arm))
            if (
                rec is None
                or rec["state"] != res["state"]
                or (
                    rec.get("oe_box") is not None
                    and res["oe_box"] is not None
                    and abs(rec["oe_box"] - res["oe_box"]) > OE_REPORT_TOL * abs(rec["oe_box"])
                )
            ):
                oe_diffs.append(
                    {
                        "slot": slot["slot"],
                        "arm": arm,
                        "recorded": None if rec is None else [rec["state"], rec.get("oe_box")],
                        "now": [res["state"], res["oe_box"]],
                    }
                )
    counts = {arm: _counts([r for r in rows if r["arm"] == arm]) for arm in ARMS}
    for arm in ARMS:
        # a missing expected TIC or arm count is a recorded Stage A gap (Codex round 4, item 1)
        try:
            want = {k: expect[arm][k] for k in ("n", "fail", "not_assessed")}
        except (KeyError, TypeError):
            gaps.append(f"{arm}: the result has no per-star counts for this star")
            continue
        if counts[arm] != want:
            gaps.append(f"{arm}: per-star counts {counts[arm]} differ from the result's {want}")
    Path(out_dir, f"{name}.a.json").write_text(json.dumps({"rows": rows}) + "\n", encoding="utf-8")
    return {
        "star": index,
        "tic": star["tic"],
        "class": star["class"],
        "gaps": gaps,
        "counts": counts,
        "rows": rows,
        "batch_record_found": batch is not None,
        "oe_box_differences": oe_diffs,
        "sector": sector,
        "arrays": (t, f, s),  # the verified arrays, handed to Stage B
        "cpu_s": time.process_time() - t_cpu,
    }


def stage_b(args: tuple) -> dict:
    """One star: correction 5 (AM2, the product's sector) on the arrays Stage A verified."""
    import f1c5 as c5  # noqa: PLC0415
    import s3_panel as sp  # noqa: PLC0415

    index, star, arrays, a_rows, out_dir = args
    t_cpu = time.process_time()
    name = f"star-{index:02d}-{star['tic']}"
    fd = os.open(Path(out_dir, f"{name}.b.started"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    os.close(fd)
    t, f, s = arrays
    if sp.input_sha256(t, f, s) != star["curve_input_sha256"]:
        raise ValueError("the normalized curve differs at stage B")
    sector = int(star["product"]["sector"])
    a_by = {(r["slot"], r["arm"]): r for r in a_rows}
    rows, gaps = [], []
    for slot in star["slots"]:
        for arm in ARMS:
            a = a_by[(slot["slot"], arm)]
            row = {
                "slot": slot["slot"],
                "arm": arm,
                "baseline_state": a["state"],
                "baseline_reason": a.get("reason"),
                "baseline_oe_box": a.get("oe_box"),
            }
            if not slot.get("evaluable"):
                rows.append(
                    row
                    | {
                        "state": "not_assessed",
                        "reason": slot["reason"],
                        "lost_reason": slot["reason"],
                    }
                )
                continue
            g = slot["geometry"]
            f_in = sp.inject(t, f, g["period_days"], g["t0_btjd"], slot["arms"][arm])
            if sp.input_sha256(t, f_in, s) != slot["input_sha256"][arm]:
                gaps.append(f"slot {slot['slot']} {arm}: input SHA-256 differs at stage B")
                continue
            r = c5.f1c5(
                t, f_in, s, g["period_days"], g["t0_btjd"], sp.BOX_DAYS, mode="am2", sector=sector
            )
            base = r.get("baseline") or {}
            b_oe = (base.get("metrics") or {}).get("oe_box")
            if base.get("state") != a["state"] or (
                b_oe is not None
                and a.get("oe_box") is not None
                and abs(b_oe - a["oe_box"]) > OE_REPORT_TOL * abs(a["oe_box"])
            ):
                gaps.append(f"slot {slot['slot']} {arm}: the embedded baseline differs from A")
            m = r.get("metrics") or {}
            rows.append(
                row
                | {
                    "state": r["state"],
                    "reason": r["reason"],
                    "lost_reason": r["reason"] if r["state"] == "not_assessed" else None,
                    "oe5": m.get("oe5"),
                    "floor_used": m.get("floor_used"),
                    "v_over_v_f1": m.get("v_over_v_f1"),
                    "spectral_negative_fraction": m.get("spectral_negative_fraction"),
                    "lag_support_k": m.get("lag_support_k"),
                }
            )
    Path(out_dir, f"{name}.b.json").write_text(
        json.dumps({"rows": rows, "gaps": gaps}) + "\n", encoding="utf-8"
    )
    return {
        "star": index,
        "tic": star["tic"],
        "class": star["class"],
        "rows": rows,
        "gaps": gaps,
        "cpu_s": time.process_time() - t_cpu,
    }


def star_bootstrap(per_star: list[tuple[int, int]], seed: int) -> list[float] | None:
    """Panel R's star-cluster bootstrap (s3_panel.cluster_interval's rule, 2,000 resamples) with
    the given seed; the same seed gives the same star resamples to both versions."""
    if not per_star:
        return None
    rng = np.random.Generator(np.random.PCG64(seed))
    num = np.array([a for a, _ in per_star], dtype=float)
    den = np.array([b for _, b in per_star], dtype=float)
    idx = rng.integers(0, len(per_star), size=(BOOTSTRAP, len(per_star)))
    rates = num[idx].sum(axis=1) / np.maximum(den[idx].sum(axis=1), 1.0)
    return [float(np.quantile(rates, 0.025)), float(np.quantile(rates, 0.975))]


def summarize(stars_a: list[dict], stars_b: list[dict], seed_of) -> dict:
    """Per class and arm, both versions: planned, rejected, lost (by reason), star-bootstrap
    intervals of the rejected and lost fractions over planned rows. The baseline comes from Stage
    A's rows, independently of Stage B's completion; a star Stage B did not complete counts its
    correction 5 rows as missing (lost) (Codex round 4, item 1)."""
    b_by = {s["star"]: s for s in stars_b}
    out = {}
    for cls in ("quiet", "active"):
        sa = [s for s in stars_a if s.get("class") == cls]
        out[cls] = {"stars": len(sa), "stars_completed_stage_b": sum(s["star"] in b_by for s in sa)}
        for arm in ARMS:
            seed = seed_of(cls, arm)
            arm_out = {}
            for version, key in (
                ("baseline_f1_774ce6e8", "state"),
                ("correction_5", "state"),
            ):
                per_rej, per_lost, reasons = [], [], {}
                for s in sa:
                    src = s if version == "baseline_f1_774ce6e8" else b_by.get(s["star"], {})
                    rows = [r for r in src.get("rows", []) if r["arm"] == arm]
                    by_slot = {r["slot"]: r for r in rows}
                    rej = sum(1 for k in range(SLOTS) if by_slot.get(k, {}).get(key) == "fail")
                    lost = SLOTS - sum(
                        1 for k in range(SLOTS) if by_slot.get(k, {}).get(key) in ("pass", "fail")
                    )
                    per_rej.append((rej, SLOTS))
                    per_lost.append((lost, SLOTS))
                    for k in range(SLOTS):
                        r = by_slot.get(k)
                        if r is None:
                            why = "missing row"
                        elif r.get(key) in ("pass", "fail"):
                            continue
                        elif version == "correction_5":
                            why = r.get("lost_reason") or "unknown"
                        else:
                            why = r.get("reason") or "unknown"
                        reasons[why] = reasons.get(why, 0) + 1
                planned = SLOTS * len(sa)
                rejected = sum(a for a, _ in per_rej)
                lost = sum(a for a, _ in per_lost)
                arm_out[version] = {
                    "planned": planned,
                    "rejected": rejected,
                    "lost": lost,
                    "rejected_fraction": rejected / planned if planned else None,
                    "rejected_star_bootstrap_95": star_bootstrap(per_rej, seed),
                    "lost_star_bootstrap_95": star_bootstrap(per_lost, seed),
                    "lost_by_reason": dict(sorted(reasons.items())),
                }
            arm_out["bootstrap_seed"] = seed
            out[cls][arm] = arm_out
    return out


def _collect(ex, fn, args_list: list, stars: list) -> list[dict]:
    """Every star's result in order; an exception from ``submit()`` or ``result()`` is a recorded
    worker gap of that star (Codex round 5, item 3)."""
    futs = []
    for a in args_list:
        try:
            futs.append(ex.submit(fn, a))
        except Exception as exc:  # noqa: BLE001
            futs.append(exc)
    res = []
    for a, fut in zip(args_list, futs, strict=True):
        try:
            if isinstance(fut, Exception):
                raise fut
            res.append(fut.result())
        except Exception as exc:  # noqa: BLE001
            i = a[0]
            res.append(
                {
                    "star": i,
                    "tic": stars[i]["tic"],
                    "class": stars[i].get("class"),
                    "gaps": [f"worker failure: {type(exc).__name__}: {exc}"],
                    "rows": [],
                    "failed": True,
                    "cpu_s": 0.0,
                }
            )
    return res


def run(out: Path) -> int:
    import seeds18 as sd  # noqa: PLC0415

    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    t_cpu, t_wall = time.process_time(), time.perf_counter()
    man, result, man_sha = load_inputs()
    bitmask = int(man["read"]["quality_bitmask_value"])
    # per-star markers and records stay out of git: the launcher's run folder under .cache
    out_dir = Path(os.environ.get("REFUTE_RUN_OUT", str(out.parent))) / "nrr5-stars"
    out_dir.mkdir(parents=True, exist_ok=False)
    workers = int(os.environ.get("REFUTE_WORKERS", "10"))
    expect = {}
    for cls in ("quiet", "active"):
        for p in result["classes"][cls]["per_star"]:
            expect[p["tic"]] = p  # a missing arm becomes Stage A's gap (Codex round 5, item 3)
    stars = man["stars"]
    doc = {
        "schema": "refute-v0518-nrr5-1",
        "labels": LABELS,
        "manifest": MANIFEST_R,
        "manifest_sha256": man_sha,
        "result_r": RESULT_R,
        "stage_a": None,
        "stage_b": None,
        "gaps": [],
    }
    with ProcessPoolExecutor(max_workers=workers) as ex:
        a_args = [
            (i, st, bitmask, expect.get(st["tic"]) or {a: {} for a in ARMS}, str(out_dir))
            for i, st in enumerate(stars)
        ]
        a_res = _collect(ex, stage_a, a_args, stars)
        gaps_a = [f"star {r['star']} ({r['tic']}): {g}" for r in a_res for g in r["gaps"]]
        if len(stars) != 40 or len(expect) != 40:
            gaps_a.append("manifest R or the result does not list 40 stars")
        doc["stage_a"] = {
            "stars": len(a_res),
            "batch_records_found": sum(1 for r in a_res if r.get("batch_record_found")),
            "oe_box_differences_reported": [
                d | {"star": r["star"]} for r in a_res for d in r.get("oe_box_differences", [])
            ],
            "per_star_counts": [
                {"star": r["star"], "tic": r["tic"], **r.get("counts", {})} for r in a_res
            ],
            "cpu_s_workers": sum(r["cpu_s"] for r in a_res),
        }
        if gaps_a:
            doc["gaps"] = gaps_a
            doc["stopped"] = "stage A: a gap; no correction 5 call was made"
            write(out, doc, t_cpu, t_wall)
            print(json.dumps({"stopped": doc["stopped"], "gaps": len(gaps_a)}))
            return 3
        b_args = [
            (r["star"], stars[r["star"]], r.pop("arrays"), r["rows"], str(out_dir)) for r in a_res
        ]
        b_all = _collect(ex, stage_b, b_args, stars)
    done = {p.name for p in out_dir.glob("*.b.json")}
    gaps_b = [f"star {r['star']} ({r['tic']}): {g}" for r in b_all for g in r["gaps"]]
    b_res = [r for r in b_all if not r.get("failed")]
    for i, st in enumerate(stars):
        if f"star-{i:02d}-{st['tic']}.b.json" not in done:
            gaps_b.append(f"star {i}: interrupted at stage B (a recorded gap, never rescored)")
    doc["gaps"] = gaps_b
    doc["stage_b"] = {"stars": len(b_res), "cpu_s_workers": sum(r["cpu_s"] for r in b_res)}
    doc["report"] = summarize(a_res, b_res, sd.nrr5_seed)
    doc["rows"] = [
        {"star": r["star"], "tic": r["tic"], "class": r["class"], "rows": r["rows"]} for r in b_res
    ]
    write(out, doc, t_cpu, t_wall)
    print(
        json.dumps(
            {
                "stage_b_gaps": len(gaps_b),
                "report": {
                    c: {
                        a: {
                            v: [x["rejected"], x["lost"], x["planned"]]
                            for v, x in doc["report"][c][a].items()
                            if isinstance(x, dict)
                        }
                        for a in ARMS
                    }
                    for c in ("quiet", "active")
                },
            }
        )
    )
    return 0


def write(out: Path, doc: dict, t_cpu: float, t_wall: float) -> None:
    doc["parent_cpu_s"] = time.process_time() - t_cpu
    doc["wall_s"] = time.perf_counter() - t_wall
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=1, allow_nan=False, default=str) + "\n")


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "run":
        return run(Path(sys.argv[2]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
