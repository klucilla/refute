"""Block BP (#218): stage A of correction 4's calibration, an exploratory, post hoc rerun on
exposed data only (Process diet 2, item 4). Its plan is
``docs/validation/v0.5.13/step3/c4a/plan.md``.

    c4a_stage_a.py run    # through launch_v9.py, unit c4a-stage-a, once; writes c4a-stage-a.json

**The question.** Does rule 3 of specification correction 4, exactly as written in
``docs/plans/v0.5.13-spec-correction-4.md`` (SHA-256
``5f11c32761e352e236c8376adae170a7921d58cbf412dd7d66eefad64504d490``), meet the panel's gates for
any ν₀ in the frozen grid {2, 4, 8, 16, 32, 64}? Correction 4 and amendment 10 revision 2 are not
adopted; their blind review returned ``NOT_APPROVABLE``.

**The cases.** Only the 40 stars of manifest R. For every evaluable slot and each of the four
arms (null, red, white, alternating), the frozen input is rebuilt with ``s3_panel``'s functions
and checked against manifest R's SHA-256 (any difference fails closed). The panel's detrend (AM2)
is repeated, and ``src``'s F1 (``screen_d5.f1_box``, correction 3, unchanged) scores the case
ONCE. Nothing from S2. No DEV-T position from 121 on, and no download (the cached screened
curves of ``v0513-s3-screen-2``, checked by SHA-256).

**Rule 3** (correction 4, section 4.1), computed here outside ``src/`` from the same valid set,
weights and in-transit selection as ``_f1_box``, with correction 3's ``s2`` and ``σ_r²`` from F1's
own metrics:
- for each parity p and each epoch k with at least one valid in-transit point, the weighted mean
  ``m_k`` and the weight sum ``W_k``; the model variance ``V_k = s2/W_k + σ_r²``;
- the parity's centre ``m̃_p = Σ (m_k/V_k) / Σ (1/V_k)``;
- ``ν = K_odd + K_even − 2``, ``Q = Σ_p Σ_k (m_k − m̃_p)² / V_k``, ``φ = Q/ν`` (``φ = 1`` when
  ``ν = 0``);
- for each ν₀: ``φ̂ = max(1, (ν φ + ν₀)/(ν + ν₀))``, both parity variances multiplied by φ̂, and
  OE_box recomputed as ``|m_odd − m_even| / sqrt(φ̂ v_odd + φ̂ v_even)``, failing above 3.0. The
  decision uses its exact equivalent, F1's recorded ``oe_box / sqrt(φ̂)``, so that rule 3 is
  identical to correction 3 at φ̂ = 1 (Codex BP round 1, item 1);
- a case that correction 3 leaves ``not_assessed`` is ``not_assessed`` for every ν₀ (it
  disqualifies the value in the null and red arms; white and alternating are report-only), and
  the table and an exit are always written;
- the refusals of section 4.1 (a ``V_k`` not finite and positive, a centre, Q, φ or φ̂ not finite,
  an inflated variance not finite and positive) give ``not_assessed``.

The oracle also checks that its own ``|m_odd − m_even| / sqrt(v_odd + v_even)`` equals F1's
recorded ``oe_box`` (a relative 1e-9); a mismatch is reported per case and counted.

**The gates** (frozen; correction 4, section 4.3, item 2, the panel's part): per class, null fails
at most 3 and red fails at least 937, as absolute counts of the 1,000 planned rows; the 23 rows of
the calibration-only exception (manifest R's non-evaluable ``(TIC, slot)`` pairs) are not scored
and count neither as fails nor as ``not_assessed``; every other planned null and red row must be
assessed. The white and alternating arms are report-only. **No choice rule:** the output reports
the full table, ``meets_every_gate`` per ν₀, and the exit (1: no value meets every gate in both
classes; 2: one or more do).

**Single use.** It refuses unless the maintainer's approval record ``step3/c4a/rerun-approval.json``
(unit ``c4a-approval``) is committed as it is and is the output of a successful metered launch, its
hashed body holds ``APPROVE-C4A <plan SHA-256>`` alone on a line and names this tool's, its unit's
and the approval checker's SHA-256 and the procedure's commit; the plan, the tool, the unit and
the records are committed as they are; this is the live run of the unit's only launch (the
journal's last, open entry, its own run folder, launch_v9.py, the unit's exact argv, no approval
and no retry) and the meter's child; the exclusive marker ``step3/c4a/c4a-stage-a-consumed.json``
does not exist (it is created before any curve is read).

Labels: exploratory, post hoc, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if os.environ.get("REFUTE_RUN_OUT"):
    sys.pycache_prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")
sys.path.insert(0, str(TOOLS))

import numpy as np  # noqa: E402
import s3_panel as sp  # noqa: E402
import s3_screen as sc  # noqa: E402

ROOT = TOOLS.parents[3]
SCHEMA = "refute-v0513-c4a-stage-a-1"
LABELS = ["exploratory", "post hoc", "method_status: not_validated"]
UNIT_NAME = "c4a-stage-a"
LAUNCHER = "launch_v9.py"
PLAN = "docs/validation/v0.5.13/step3/c4a/plan.md"
TOOL = "docs/validation/v0.5.13/tools/c4a_stage_a.py"
UNIT = "docs/validation/v0.5.13/units/c4a-stage-a.json"
CHECKER = "docs/validation/v0.5.13/tools/c4a_approval.py"
CHECKER_UNIT = "docs/validation/v0.5.13/units/c4a-approval.json"
APPROVAL = "docs/validation/v0.5.13/step3/c4a/rerun-approval.json"
APPROVAL_SCHEMA = "refute-v0513-c4a-rerun-approval-1"
APPROVAL_LINE = "APPROVE-C4A {sha}"
MARKER = "docs/validation/v0.5.13/step3/c4a/c4a-stage-a-consumed.json"
MAINTAINER = "klucilla"
CORRECTION_4 = "docs/plans/v0.5.13-spec-correction-4.md"
CORRECTION_4_SHA256 = "5f11c32761e352e236c8376adae170a7921d58cbf412dd7d66eefad64504d490"
MANIFEST_R = sp.MANIFEST_R
MANIFEST_R_SHA256 = "fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391"
RECORD_FILES = (MANIFEST_R, CORRECTION_4)
GRID = (2, 4, 8, 16, 32, 64)
THRESHOLD = 3.0
NULL_MAX = 3
RED_MIN = 937
ARMS = ("null", "alternating", "white", "red")
GATED_ARMS = ("null", "red")
REL_TOL = 1e-9


# --- rule 3, pure (tested on synthetic data) ------------------------------------------------------


def epoch_terms(t, f, s, period, t0, duration, s2, sigma_r2) -> dict:
    """Rule 3's per-case quantities, from the same valid set, weights and in-transit selection as
    ``screen_d5._f1_box``. Returns the parity means and correction 3's parity variances, ν, Q, φ,
    and a refusal reason (or None)."""
    from refute.packs.tess import screen_d5 as d5  # noqa: PLC0415

    t, f, s, _ = d5._valid(t, f, s)  # noqa: SLF001
    w = d5._weights(s)  # noqa: SLF001
    k = d5._epochs(t, period, t0)  # noqa: SLF001
    in_tr = np.abs(t - (t0 + k * period)) <= duration / 2.0
    out = {"refusal": None}
    if not (math.isfinite(s2) and s2 > 0 and math.isfinite(sigma_r2) and sigma_r2 >= 0):
        out["refusal"] = "s2 or sigma_r^2 not usable"
        return out
    q_total, k_total = 0.0, 0
    for parity, name in ((1, "odd"), (0, "even")):
        sel = in_tr & (np.mod(k, 2) == parity)
        ks, inv = np.unique(k[sel], return_inverse=True)
        wk = np.bincount(inv.ravel(), weights=w[sel], minlength=ks.size)
        fk = np.bincount(inv.ravel(), weights=w[sel] * f[sel], minlength=ks.size)
        w_par = float(np.sum(wk))
        if ks.size == 0 or not (w_par > 0):
            out["refusal"] = f"no in-transit epoch for the {name} parity"
            return out
        m_k = fk / wk
        n_eff = w_par**2 / float(np.sum(wk**2))
        m_in = float(np.sum(w[sel] * f[sel]) / w_par)
        v_par = s2 / w_par + sigma_r2 / n_eff
        v_k = s2 / wk + sigma_r2
        if not np.all(np.isfinite(v_k) & (v_k > 0)):
            out["refusal"] = "a V_k not finite and positive"
            return out
        centre = float(np.sum(m_k / v_k) / np.sum(1.0 / v_k))
        if not math.isfinite(centre):
            out["refusal"] = "a parity centre not finite"
            return out
        q_total += float(np.sum((m_k - centre) ** 2 / v_k))
        k_total += int(ks.size)
        out[name] = {"m_in": m_in, "v": v_par, "K": int(ks.size)}
    nu = k_total - 2
    if not math.isfinite(q_total):  # checked before the division (section 4.1's order)
        out["refusal"] = "Q not finite"
        return out
    phi = q_total / nu if nu >= 1 else 1.0
    if not math.isfinite(phi):
        out["refusal"] = "phi not finite"
        return out
    out |= {"nu": nu, "Q": q_total, "phi": phi}
    return out


def phi_hat(nu: int, phi: float, nu0: float) -> float:
    return max(1.0, (nu * phi + nu0) / (nu + nu0))


def oe_rule3(terms: dict, nu0: float) -> tuple[float | None, str | None]:
    """Rule 3's OE_box for one ν₀: both parity variances multiplied by φ̂."""
    if terms.get("refusal"):
        return None, terms["refusal"]
    ph = phi_hat(terms["nu"], terms["phi"], nu0)
    if not math.isfinite(ph):
        return None, "phi-hat not finite"
    v_odd, v_even = ph * terms["odd"]["v"], ph * terms["even"]["v"]
    if not (math.isfinite(v_odd) and v_odd > 0 and math.isfinite(v_even) and v_even > 0):
        return None, "an inflated variance not finite and positive"
    return abs(terms["odd"]["m_in"] - terms["even"]["m_in"]) / math.sqrt(v_odd + v_even), None


def grid_states(state3: str, oe3_f1: float | None, terms: dict) -> dict:
    """Rule 3 for every ν₀, decided from F1's own recorded ``oe_box`` (Codex BP round 1, item 1).

    Both parity variances are multiplied by the same φ̂, so rule 3's OE_box is exactly
    ``oe3 / sqrt(φ̂)``. Using F1's ``oe_box`` keeps rule 3 identical to correction 3 at φ̂ = 1. A
    case that correction 3 left ``not_assessed``, or that rule 3 refuses, is ``not_assessed`` for
    every ν₀. In the null and red arms that disqualifies the value; in the white and alternating
    arms it is reported only."""
    out = {}
    for nu0 in GRID:
        if state3 not in ("pass", "fail") or oe3_f1 is None or terms.get("refusal"):
            why = terms.get("refusal") or "correction 3 not_assessed"
            out[str(nu0)] = {"oe": None, "phi_hat": None, "state": "not_assessed", "why": why}
            continue
        ph = phi_hat(terms["nu"], terms["phi"], nu0)
        ok_v = all(
            math.isfinite(ph * terms[p]["v"]) and ph * terms[p]["v"] > 0 for p in ("odd", "even")
        )
        if not (math.isfinite(ph) and ok_v):
            out[str(nu0)] = {"oe": None, "phi_hat": None, "state": "not_assessed",
                             "why": "phi-hat or an inflated variance not usable"}  # fmt: skip
            continue
        oe4 = oe3_f1 / math.sqrt(ph)
        out[str(nu0)] = {"oe": oe4, "phi_hat": ph, "state": state_rule3(state3, oe4, None)}
    return out


def oe_correction3(terms: dict) -> float | None:
    if terms.get("refusal"):
        return None
    d = terms["odd"]["m_in"] - terms["even"]["m_in"]
    return abs(d) / math.sqrt(terms["odd"]["v"] + terms["even"]["v"])


def state_rule3(state3: str, oe4: float | None, refusal: str | None) -> str:
    if state3 not in ("pass", "fail"):
        return "not_assessed"
    if refusal is not None or oe4 is None:
        return "not_assessed"
    return "fail" if oe4 > THRESHOLD else "pass"


def row_state(r: dict, nu0: float) -> str:
    """A row's rule 3 state for ν₀; a row with no rule 3 result is ``not_assessed`` (never an
    error, so the table and an exit are always written)."""
    return ((r.get("rule3") or {}).get(str(nu0)) or {}).get("state", "not_assessed")


def gate_counts(rows: list[dict], nu0: float, exceptions: set) -> dict:
    """Per class and arm: planned, scored, fails and not_assessed under rule 3 for ν₀."""
    out = {}
    for cls in ("quiet", "active"):
        per = {}
        for arm in ARMS:
            sel = [r for r in rows if r["class"] == cls and r["arm"] == arm]
            scored = [
                r for r in sel if not (arm in GATED_ARMS and (r["tic"], r["slot"]) in exceptions)
            ]
            states = [row_state(r, nu0) for r in scored]
            per[arm] = {"rows": len(sel), "scored": len(scored),
                        "fail": states.count("fail"),
                        "not_assessed": states.count("not_assessed")}  # fmt: skip
        null_ok = per["null"]["fail"] <= NULL_MAX and per["null"]["not_assessed"] == 0
        red_ok = per["red"]["fail"] >= RED_MIN and per["red"]["not_assessed"] == 0
        out[cls] = {**per, "null_ok": null_ok, "red_ok": red_ok}
    out["meets_every_gate"] = all(
        out[c]["null_ok"] and out[c]["red_ok"] for c in ("quiet", "active")
    )
    return out


STATE_CODE = {"pass": "P", "fail": "F", "not_assessed": "N"}


def compact_row(r: dict) -> dict:
    """The stored form of one case: rule 3's states over the grid as one string (P, F or N per
    ν₀, in the grid's order); φ̂ and rule 3's OE_box follow from ν, φ and oe3 by arithmetic."""
    terms = r.get("terms") or {}
    return {
        "tic": r["tic"], "class": r["class"], "slot": r["slot"], "arm": r["arm"],
        "state3": r["state3"], "oe3": r.get("oe3"), "oracle_match": r.get("oe3_oracle_match"),
        "nu": terms.get("nu"), "Q": terms.get("Q"), "phi": terms.get("phi"),
        "refusal": terms.get("refusal"),
        "states": "".join(STATE_CODE[row_state(r, n)] for n in GRID),
    }  # fmt: skip


def quantiles(x: list[float]) -> dict:
    a = np.array([v for v in x if v is not None and math.isfinite(v)], dtype=float)
    if a.size == 0:
        return {"n": 0}
    return {"n": int(a.size), "median": float(np.median(a)), "q10": float(np.quantile(a, 0.1)),
            "q90": float(np.quantile(a, 0.9)), "frac_above_1": float(np.mean(a > 1.0))}  # fmt: skip


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(float(x)) else None
    if isinstance(x, np.integer):
        return int(x)
    return x


# --- the guards (pure) ----------------------------------------------------------------------


def has_token(body: str, token: str) -> bool:
    return re.search(rf"(?<![0-9a-fA-F]){re.escape(token)}(?![0-9a-fA-F])", body) is not None


def approval_problems(rec: dict | None, plan: str, tool: str, unit: str, checker: str,
                      commit: str) -> list[str]:  # fmt: skip
    if not rec:
        return ["no approval record"]
    bad = []
    if rec.get("schema") != APPROVAL_SCHEMA or rec.get("issue") != 218:
        bad.append("the approval record's schema or issue does not match")
    created, updated = rec.get("created_at"), rec.get("updated_at")
    if not (isinstance(created, str) and created and created == updated):
        bad.append("the approval comment's timestamps are missing or differ (edited)")
    if rec.get("author") != MAINTAINER or rec.get("unedited") is not True:
        bad.append("the approval comment is not the maintainer's or is edited")
    line = APPROVAL_LINE.format(sha=plan)
    if rec.get("line") != line or rec.get("line_alone_on_a_line") is not True:
        bad.append("the approval record's line does not name this plan alone on a line")
    body = rec.get("body")
    if not isinstance(body, str) or hashlib.sha256(body.encode("utf-8")).hexdigest() != rec.get(
        "body_sha256"
    ):
        return [*bad, "the approval record does not hold the comment's body"]
    if line not in [x.strip() for x in body.replace("\r\n", "\n").split("\n")]:
        bad.append("the comment's body does not hold the approval line alone on a line")
    for name, tok in (("tool", tool), ("unit", unit), ("checker", checker), ("commit", commit)):
        if not tok or not has_token(body, tok):
            bad.append(f"the approval comment does not name this {name}")
    return bad


def approval_provenance_problems(entries: list[dict], record_sha: str | None, checker_argv: list,
                                 url: str | None, checker_sha: str | None) -> list:  # fmt: skip
    """The committed record is the output of a successful launch of ``c4a-approval`` by
    launch_v9.py, with the checker unit's exact argv plus the comment's URL, and with this
    checker's committed SHA-256 in that launch's identity (Codex BP round 1, item 4) (pure)."""
    befores = {e.get("attempt_id"): e for e in entries if e.get("event") == "before"}
    for e in entries:
        if not (e.get("event") == "after" and e.get("unit") == "c4a-approval"
                and e.get("exit_code") == 0
                and (e.get("outputs_sha256") or {}).get(APPROVAL) == record_sha):  # fmt: skip
            continue
        b = befores.get(e.get("attempt_id")) or {}
        if (
            b.get("unit") == "c4a-approval"
            and b.get("launcher") == LAUNCHER
            and b.get("argv") == [*checker_argv, url]
            and (b.get("identity_sha256") or {}).get(CHECKER) == checker_sha
            and b.get("retry") is None
        ):
            return []
    return [
        "the approval record is not the output of a metered c4a-approval launch of this checker"
    ]


def single_launch_problems(
    entries: list[dict], out: Path, runs: Path, unit_argv: list
) -> list[str]:
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == UNIT_NAME]
    if len(befores) != 1:
        return [f"the journal holds {len(befores)} launches of {UNIT_NAME}, not exactly one"]
    own = befores[0]
    bad = []
    folder = out.resolve().parent
    tag = str(own.get("attempt_id", ""))[:12]
    if out.name != "out" or folder.parent != runs.resolve() or folder.name != f"{UNIT_NAME}__{tag}":
        bad.append("this is not the run folder of the unit's launch")
    if entries[-1] is not own or any(
        e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own.get("attempt_id")
        for e in entries
    ):
        bad.append("the unit's launch is not the journal's last, open entry")
    if own.get("launcher") != LAUNCHER:
        bad.append(f"the unit was not launched by {LAUNCHER}")
    if own.get("argv") != unit_argv:
        bad.append("the launch carried arguments")
    if own.get("approval_or_trigger") is not None or own.get("retry") is not None:
        bad.append("the launch carried an approval or a retry")
    return bad


# --- the per-star work ----------------------------------------------------------------------


def detrend_flux(t, f, s, sector, period, t0):
    """The panel's detrend (AM2), the trend only; the upper-clip mask is not counted."""
    from refute.packs.tess.detrend import detrend_parts  # noqa: PLC0415
    from refute.packs.tess.params import DetrendParams  # noqa: PLC0415
    from refute.packs.tess.types import LightCurveData  # noqa: PLC0415

    params = DetrendParams()
    width = 2.0 * params.transit_mask_half_width_durations * sp.BOX_DAYS
    mask = sp.in_box(t, period, t0, width=width)
    n = t.size
    lc = LightCurveData(t, f, s, np.full(n, int(sector)), np.zeros(n, dtype=int))
    trend = detrend_parts(lc, params, mask)[1]
    return f / trend, s / trend


def score_case(t, f, s, sector, period, t0, depths, want_sha) -> dict:
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    f_in = sp.inject(t, f, period, t0, depths)
    if sp.input_sha256(t, f_in, s) != want_sha:
        return {"refused": "the input differs from manifest R"}
    ff, ss = detrend_flux(t, f_in, s, sector, period, t0)
    res = f1_box(t, ff, ss, period, t0, sp.BOX_DAYS)
    return case_row(t, ff, ss, period, t0, res)


def sr2_of(sigma_r) -> float:
    return float(sigma_r) ** 2 if sigma_r is not None else float("nan")


def case_row(t, ff, ss, period, t0, res: dict) -> dict:
    """One scored case from F1's result: correction 3's state and ``oe_box``, rule 3's terms, the
    oracle's self-check, and rule 3's states for every ν₀ (``grid_states``). A correction 3
    ``not_assessed`` case still gets its states (all ``not_assessed``), so the table is always
    written (Codex BP round 1, item 1)."""
    m = res.get("metrics") or {}
    row = {"state3": res["state"], "oe3": m.get("oe_box")}
    if res["state"] in ("pass", "fail"):
        sigma_r = m.get("sigma_r")
        terms = epoch_terms(t, ff, ss, period, t0, sp.BOX_DAYS, float(m.get("s2", float("nan"))),
                            sr2_of(sigma_r))  # fmt: skip
        own = oe_correction3(terms)
        row["oe3_oracle_match"] = (
            own is not None and row["oe3"] is not None
            and abs(own - row["oe3"]) <= REL_TOL * max(1.0, abs(row["oe3"]))
        )  # fmt: skip
    else:
        terms = {"refusal": "correction 3 not_assessed"}
    row["terms"] = {k: terms.get(k) for k in ("refusal", "nu", "Q", "phi")}
    row["rule3"] = grid_states(res["state"], row["oe3"], terms)
    return row


def star_work(args) -> dict:
    index, man_sha = args
    man_bytes = (ROOT / MANIFEST_R).read_bytes()
    if hashlib.sha256(man_bytes).hexdigest() != man_sha:
        return {"star": index, "refused": "manifest R's bytes changed"}
    man = json.loads(man_bytes.decode("utf-8"))
    star = man["stars"][index]
    data = sp.lc_bytes(star["product"]["sha256"])  # fails closed if missing or different
    t, f, s = sp.star_curve(data, int(man["read"]["quality_bitmask_value"]), star["mask"])
    if sp.input_sha256(t, f, s) != star["curve_input_sha256"]:
        return {"star": index, "refused": "the uninjected curve differs from manifest R"}
    sector = int(star["product"]["sector"])
    rows = []
    for slot in star["slots"]:
        if not slot.get("evaluable"):
            for arm in ARMS:
                rows.append({"tic": star["tic"], "class": star["class"], "slot": slot["slot"],
                             "arm": arm, "state3": "not_assessed", "manifest_non_evaluable": True,
                             "rule3": {str(n): {"state": "not_assessed"}
                                       for n in GRID}})  # fmt: skip
            continue
        g = slot["geometry"]
        for arm in ARMS:
            row = score_case(t, f, s, sector, g["period_days"], g["t0_btjd"], slot["arms"][arm],
                             slot["input_sha256"][arm])  # fmt: skip
            if row.get("refused"):
                return {"star": index, "refused": f"slot {slot['slot']} {arm}: {row['refused']}"}
            rows.append({"tic": star["tic"], "class": star["class"], "slot": slot["slot"],
                         "arm": arm, **row})  # fmt: skip
    return {"star": index, "rows": rows}


# --- the run --------------------------------------------------------------------------------------


def worker_init() -> None:
    """Every worker imports ``refute`` from ``src/`` (as the panel's workers do)."""
    bad = sc.refute_origin_problems()
    if bad:
        raise RuntimeError("; ".join(bad))


def procedure_commit() -> str:
    paths = (PLAN, TOOL, UNIT, CHECKER)
    out = sc._git("log", "-1", "--format=%H", "HEAD", "--", *paths)  # noqa: SLF001
    return out.stdout.decode().strip() if out.returncode == 0 else ""


def exceptions_of(man: dict) -> set:
    return {(s["tic"], slot["slot"]) for s in man["stars"] for slot in s["slots"]
            if not slot.get("evaluable")}  # fmt: skip


def exclusive_marker(text: str) -> bool:
    try:
        fd = os.open(ROOT / MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return False
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return True


def run() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    entries = sp.journal()
    committed = (PLAN, TOOL, UNIT, CHECKER, APPROVAL, *RECORD_FILES)
    bad = [f"{r} is not committed as it is" for r in committed if not sc.git_clean(r)]
    if sc.blob_sha(CORRECTION_4) != CORRECTION_4_SHA256:
        bad.append("correction 4 is not the reviewed text")
    if sc.blob_sha(MANIFEST_R) != MANIFEST_R_SHA256:
        bad.append("manifest R is not the recorded one")
    rec = None
    if not bad:
        unit_argv = json.loads(sc.head_text(UNIT))["argv"]
        bad += single_launch_problems(entries, out, ROOT / ".cache" / "v0513" / "runs", unit_argv)
        bad += sp.launcher_cmdline_problems(
            sp.split_cmdline(sp.launcher_cmdline() or ""), UNIT
        )  # the meter's own child
        rec = json.loads(sc.head_text(APPROVAL))
        bad += approval_provenance_problems(
            entries, sc.blob_sha(APPROVAL), json.loads(sc.head_text(CHECKER_UNIT))["argv"],
            rec.get("url"), sc.blob_sha(CHECKER),
        )  # fmt: skip
        bad += sc.refute_origin_problems()
        bad += approval_problems(rec, sc.blob_sha(PLAN), sc.blob_sha(TOOL), sc.blob_sha(UNIT),
                                 sc.blob_sha(CHECKER), procedure_commit())  # fmt: skip
    if (ROOT / MARKER).exists():
        bad.append("the consumption marker exists (single use)")
    if bad:
        print(json.dumps({"refused": bad}))
        return 4
    if not exclusive_marker(json.dumps({"unit": UNIT_NAME, "approval": rec["url"]}) + "\n"):
        print(json.dumps({"refused": "the consumption marker exists (single use)"}))
        return 4
    man_bytes = (ROOT / MANIFEST_R).read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    with ProcessPoolExecutor(max_workers=sp.workers(), initializer=worker_init) as pool:
        work = list(pool.map(star_work, [(i, man_sha) for i in range(len(man["stars"]))]))
    refused = [w for w in work if w.get("refused")]
    if refused:
        print(json.dumps({"refused": refused[0]}))
        return 4
    rows = [r for w in work for r in w["rows"]]
    exceptions = exceptions_of(man)
    table = {str(n): gate_counts(rows, n, exceptions) for n in GRID}
    meeting = [n for n in GRID if table[str(n)]["meets_every_gate"]]
    phi_summary = {}
    for cls in ("quiet", "active"):
        cls_rows = [r for r in rows if r["class"] == cls and r.get("rule3", {}).get("2", {}).get(
            "phi_hat") is not None]  # fmt: skip
        phi_summary[cls] = {
            "phi": quantiles([r["terms"]["phi"] for r in cls_rows]),
            "nu": quantiles([float(r["terms"]["nu"]) for r in cls_rows]),
            "phi_hat": {
                str(n): quantiles([r["rule3"][str(n)]["phi_hat"] for r in cls_rows]) for n in GRID
            },  # fmt: skip
        }
    doc = {
        "schema": SCHEMA,
        "labels": LABELS,
        "plan": PLAN,
        "plan_sha256": sc.blob_sha(PLAN),
        "tool_sha256": sc.blob_sha(TOOL),
        "unit_sha256": sc.blob_sha(UNIT),
        "approval": rec["url"],
        "correction_4_sha256": CORRECTION_4_SHA256,
        "manifest_r_sha256": man_sha,
        "grid": list(GRID),
        "gates": {
            "null_max_fail": NULL_MAX,
            "red_min_fail": RED_MIN,
            "not_assessed": 0,
            "exception_pairs": sorted([list(p) for p in exceptions]),
        },  # fmt: skip
        "oracle_match": {
            "cases": sum(1 for r in rows if "oe3_oracle_match" in r),
            "mismatches": sum(1 for r in rows if r.get("oe3_oracle_match") is False),
        },  # fmt: skip
        "correction_3_recount_not_a_record": "the correction 3 states below are this rerun's, "
        "reported beside the panel's recorded result, which they do not replace",
        "table": table,
        "meets_every_gate": meeting,
        "exit": "exit 2: one or more values meet every gate; stop, nothing is frozen"
        if meeting
        else "exit 1: no value meets every gate in both classes; stage A ends",
        "phi_summary_post_hoc": phi_summary,
        "rows_grid_order": list(GRID),
        "rows": [compact_row(r) for r in rows],
    }
    text = json.dumps(clean(doc), allow_nan=False, separators=(",", ":")) + "\n"
    (out / "c4a-stage-a.json").write_text(text, encoding="utf-8", newline="\n")
    # the meter's count of case values (Codex BP round 1, item 6): the rows scored by F1
    n_cases = sum(1 for r in rows if not r.get("manifest_non_evaluable"))
    (out / "case-outputs.json").write_text(json.dumps({"case_outputs": n_cases}) + "\n",
                                           encoding="utf-8", newline="\n")  # fmt: skip
    print(json.dumps({"written": "c4a-stage-a.json", "exit": 2 if meeting else 1}))
    return 0


def main() -> int:
    if sys.argv[1:] == ["run"]:
        return run()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
