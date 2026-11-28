"""Step 3 (#224), Part R's screening (the approved plan, sections 3 and 8 items 2 and 3; AO1 to
AO5, #218).

    s3_screen.py manifest                  # the screening manifest, from step3/pools.json
    s3_screen.py screen <manifest> <part>  # the MAST reads and the activity classification
                                           # (only after the maintainer's approval)

**The manifest** freezes, from the committed ``step3/pools.json`` (its SHA-256 recorded): the
DEV-H and DEV-T screening lists (at most 40 each, in the frozen order), each star's exact product
(sector, file name, SHA-256 and its evidence), its masks (DEV-T from the TOI snapshot; DEV-H from
its stage-1 verdict, the rule adopted by the maintainer in AO5), the quality bitmask value, the
activity rule and the selection rule, and the code SHA-256 of this tool and of the adapter.

**The screening** walks DEV-H in its frozen order, then DEV-T for a class shortfall only:
- before each read, the star and its product are checked against the manifest (eligible, in the
  list), and the decision and its reason are appended to the log with a timestamp, flushed;
- the read: the exact file from MAST (``mast:TESS/product/<file>``), refused unless its SHA-256
  equals the manifest's (fail closed), read by ``refute.packs.tess.adapter.read_spoc_lightcurve``
  (the quality bitmask, finite time, flux and error, the sector's median normalization); cadences
  with a non-positive error are dropped;
- the masks: every cadence within ``half_width_days`` of a predicted transit centre of any mask
  entry is removed;
- **the activity statistic** ``A``: nonoverlapping two-hour bins anchored at the first remaining
  cadence; a bin counts with at least 45 cadences; at least 24 such bins are needed, otherwise the
  star is ``unusable``; ``m_b`` the bin's inverse-variance weighted mean and ``W_b`` its weight
  sum; ``A = sqrt(mean((m_b - mean(m_b))^2)) / sqrt(mean(1 / W_b))``;
- the class: ``quiet`` if ``A < 1.5``, ``active`` if ``A >= 3``, otherwise ``intermediate``;
- the selection: the first 20 quiet and the first 20 active stars in the frozen order; DEV-H is
  walked until both classes are filled or its 40 stars are screened; then DEV-T is walked for the
  short class(es) only, until filled or its 40 stars are screened. A class shortfall leaves the
  real-curve check unmet.
Each part stops starting reads after 25 minutes; a star's record is written when it is complete;
a resumed part skips complete records. Downloads are sequential (one at a time). The inbound
bytes are written to ``transfer.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
POOLS = "docs/validation/v0.5.13/step3/pools.json"
SCHEMA = "refute-v0513-s3-screening-manifest-1"
CAP = 40
GOAL = 20
BIN_DAYS = 2.0 / 24.0
MIN_PER_BIN = 45
MIN_BINS = 24
QUIET_BELOW = 1.5
ACTIVE_FROM = 3.0
PART_SECONDS = 25 * 60
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/"
CODE = [
    "docs/validation/v0.5.13/tools/s3_screen.py",
    "src/refute/packs/tess/adapter.py",
    "uv.lock",
]


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(rel: str) -> str:
    return sha_bytes((ROOT / rel).read_bytes())


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


# --- the activity statistic and the masks --------------------------------------------------------


def apply_masks(t: np.ndarray, masks: list[dict]) -> np.ndarray:
    """True where a cadence is kept (outside every mask window)."""
    keep = np.ones(t.size, dtype=bool)
    for m in masks:
        p, e, hw = m["period_days"], m["epoch_btjd"], m["half_width_days"]
        k = np.floor((t - e) / p + 0.5)
        keep &= np.abs(t - (e + k * p)) > hw
    return keep


def activity(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> dict:
    if t.size == 0:
        return {"A": None, "bins": 0, "class": "unusable"}
    idx = np.floor((t - t[0]) / BIN_DAYS).astype(np.int64)
    w = 1.0 / s**2
    n = np.bincount(idx)
    wb = np.bincount(idx, weights=w)
    fb = np.bincount(idx, weights=w * f)
    ok = n >= MIN_PER_BIN
    if int(ok.sum()) < MIN_BINS:
        return {"A": None, "bins": int(ok.sum()), "class": "unusable"}
    m = fb[ok] / wb[ok]
    a = math.sqrt(float(np.mean((m - m.mean()) ** 2))) / math.sqrt(float(np.mean(1.0 / wb[ok])))
    cls = "quiet" if a < QUIET_BELOW else ("active" if a >= ACTIVE_FROM else "intermediate")
    return {"A": a, "bins": int(ok.sum()), "class": cls}


def walk(order_h: list[int], order_t: list[int], classify) -> dict:
    """The selection walk; ``classify(pool, tic)`` returns the class (it does the read)."""
    chosen = {"quiet": [], "active": []}
    screened = []
    for tic in order_h[:CAP]:
        if all(len(v) >= GOAL for v in chosen.values()):
            break
        cls = classify("DEV-H", tic)
        screened.append({"pool": "DEV-H", "tic": tic, "class": cls})
        if cls in chosen and len(chosen[cls]) < GOAL:
            chosen[cls].append(tic)
    short = {k for k, v in chosen.items() if len(v) < GOAL}
    for tic in order_t[:CAP] if short else []:
        if all(len(chosen[k]) >= GOAL for k in short):
            break
        cls = classify("DEV-T", tic)
        screened.append({"pool": "DEV-T", "tic": tic, "class": cls})
        if cls in short and len(chosen[cls]) < GOAL:
            chosen[cls].append(tic)
    return {
        "screened": screened,
        "selected": chosen,
        "shortfall": {k: GOAL - len(v) for k, v in chosen.items() if len(v) < GOAL},
    }


# --- the manifest --------------------------------------------------------------------------------


def manifest() -> int:
    from refute.packs.tess.adapter import _quality_bitmask_value  # noqa: PLC0415

    pools = json.loads((ROOT / POOLS).read_text(encoding="utf-8"))
    by_tic = {r["tic"]: r for r in pools["stars"]}
    lists = {}
    for pool in ("DEV-H", "DEV-T"):
        rows = []
        for rank, tic in enumerate(pools["screened"][pool][:CAP], 1):
            r = by_tic[tic]
            if r["pool"] != pool or r["status"] != "eligible":
                raise SystemExit(f"{tic}: not eligible in {pool}")
            rows.append({"rank": rank, "tic": tic, "order_sha256": r["order_sha256"],
                         "product": r["product"], "mask": r["mask"]})  # fmt: skip
        lists[pool] = rows
    bitmask = _quality_bitmask_value("default")
    if bitmask is None:
        raise SystemExit("the quality bitmask value is unknown")
    doc = {
        "schema": SCHEMA,
        "labels": ["exploratory", "method_status: not_validated"],
        "decisions": "the approved step 3 plan (AM), AO1 to AO5 (#218)",
        "tool": CODE[0],
        "code_sha256": {rel: sha_file(rel) for rel in CODE},
        "pools_record": {"path": POOLS, "sha256": sha_file(POOLS)},
        "pools_counts": pools["counts"],
        "pools_inputs_sha256": pools["inputs_sha256"],
        "census": {
            k: {x: v.get(x) for x in ("path", "sha256", "used", "rows")}
            for k, v in pools["census"].items()
        },  # fmt: skip
        "stage1": pools["stage1"],
        "declared_limits": pools["declared_limits"],
        "ao5": (
            "Adopted by the maintainer in AO5 (#218): the DEV-H stars from the v0.4 funnel have a "
            "periodic signal recorded in their verdict.json ('candidate': period, t0, duration); "
            "it is masked as the plan masks DEV-T transits, within one recorded duration either "
            "side of each predicted centre; a star with an incomplete ephemeris is skipped."
        ),
        "protected_identifiers_ao4": [
            "the TIC in any row of the route (d1) census (both arms, all rows)",
            "a (TIC, sector) in a hidden window or holdout not yet revealed: a star whose "
            "evidence source has no recorded final verdict or outcome",
            f"a sector above {pools['s_max']}, the last sector recorded as available",
        ],
        "order_rule": "SHA-256 of 'v0513-f1-real-20261126/<TIC>' ascending, then numeric TIC",
        "read": {
            "source": MAST + "<file>",
            "refuse_unless_sha256_equals": "the product's sha256",
            "reader": "refute.packs.tess.adapter.read_spoc_lightcurve",
            "quality_bitmask_value": bitmask,
            "error_rule": "cadences with a non-positive or non-finite error are dropped",
            "downloads": "sequential, one at a time",
        },
        "activity": {
            "bin_days": BIN_DAYS,
            "anchor": "the first remaining cadence after the masks",
            "min_cadences_per_bin": MIN_PER_BIN,
            "min_bins": MIN_BINS,
            "A": "sqrt(mean((m_b - mean(m_b))^2)) / sqrt(mean(1/W_b))",
            "quiet": f"A < {QUIET_BELOW}",
            "active": f"A >= {ACTIVE_FROM}",
        },
        "selection": {
            "goal_per_class": GOAL,
            "cap_per_pool": CAP,
            "rule": "DEV-H in order until both classes are filled or 40 screened; then DEV-T for "
            "the short class(es) only, until filled or 40 screened; a class shortfall leaves "
            "the real-curve check unmet",
        },
        "lists": lists,
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-screening-manifest.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({k: len(v) for k, v in lists.items()}))
    return 0


# --- the screening -------------------------------------------------------------------------------


def screen(man_rel: str, part: str) -> int:
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    man_path = ROOT / man_rel
    man = json.loads(man_path.read_text(encoding="utf-8"))
    if man.get("schema") != SCHEMA or man["code_sha256"].get(CODE[0]) != sha_file(CODE[0]):
        print(json.dumps({"refused": "the manifest does not bind this tool's bytes"}))
        return 2
    folder = ROOT / ".cache" / "v0513" / "s3-screen" / sha_bytes(man_path.read_bytes())[:16]
    (folder / "stars").mkdir(parents=True, exist_ok=True)
    lc_dir = ROOT / ".cache" / "v0513" / "s3-screen" / "lc"
    lc_dir.mkdir(parents=True, exist_ok=True)
    log = folder / "log.jsonl"
    rows = {p: {r["tic"]: r for r in man["lists"][p]} for p in ("DEV-H", "DEV-T")}
    t0 = time.monotonic()
    inbound = 0

    def append(entry: dict) -> None:
        with log.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(entry) + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    class PartTimeError(Exception):
        pass

    def classify(pool: str, tic: int) -> str:
        nonlocal inbound
        rec_path = folder / "stars" / f"{pool}-{tic}.json"
        if rec_path.is_file():
            return json.loads(rec_path.read_text(encoding="utf-8"))["class"]
        if time.monotonic() - t0 > PART_SECONDS:
            raise PartTimeError
        row = rows[pool].get(tic)
        if row is None:
            append({"utc": now(), "pool": pool, "tic": tic, "decision": "refused",
                    "reason": "not in the pushed screening manifest"})  # fmt: skip
            return "refused"
        prod = row["product"]
        append({"utc": now(), "pool": pool, "tic": tic, "decision": "read",
                "reason": "eligible and listed in the pushed screening manifest",
                "product": prod["file"], "sha256": prod["sha256"]})  # fmt: skip
        path = lc_dir / f"{prod['sha256']}.fits"
        if not path.is_file() or sha_bytes(path.read_bytes()) != prod["sha256"]:
            with urllib.request.urlopen(MAST + prod["file"], timeout=300) as resp:  # noqa: S310
                data = resp.read()
            inbound += len(data)
            if sha_bytes(data) != prod["sha256"]:
                rec = {"pool": pool, "tic": tic, "class": "unusable",
                       "reason": "the downloaded file's SHA-256 differs (fail closed)"}  # fmt: skip
                rec_path.write_text(json.dumps(rec) + "\n", encoding="utf-8", newline="\n")
                return "unusable"
            path.write_bytes(data)
        lc = read_spoc_lightcurve(path, int(man["read"]["quality_bitmask_value"]))
        t, f, s = lc["time"], lc["flux"], lc["flux_err"]
        good = np.isfinite(s) & (s > 0) & np.isfinite(f) & np.isfinite(t)
        t, f, s = t[good], f[good], s[good]
        keep = apply_masks(t, row["mask"])
        res = activity(t[keep], f[keep], s[keep])
        rec = {"pool": pool, "tic": tic, "product": prod, "cadences": int(t.size),
               "masked_out": int((~keep).sum()), **res}  # fmt: skip
        rec_path.write_text(json.dumps(rec) + "\n", encoding="utf-8", newline="\n")
        return res["class"]

    order_h = [r["tic"] for r in man["lists"]["DEV-H"]]
    order_t = [r["tic"] for r in man["lists"]["DEV-T"]]
    out = Path(os.environ["REFUTE_RUN_OUT"])
    complete = True
    try:
        result = walk(order_h, order_t, classify)
    except PartTimeError:
        complete, result = False, None
    (out / "transfer.json").write_text(json.dumps({"inbound_bytes": inbound}) + "\n",
                                       encoding="utf-8")  # fmt: skip
    if complete:
        stars = [json.loads(p.read_text(encoding="utf-8"))
                 for p in sorted((folder / "stars").glob("*.json"))]  # fmt: skip
        doc = {
            "schema": "refute-v0513-s3-screening-log-1",
            "labels": ["exploratory", "method_status: not_validated"],
            "manifest": man_rel,
            "manifest_sha256": sha_bytes(man_path.read_bytes()),
            "log_sha256": sha_bytes(log.read_bytes()) if log.is_file() else None,
            **result,
            "stars": stars,
        }
        (out / "s3-screening-log.json").write_text(
            json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    print(json.dumps({"part": part, "complete": complete, "inbound_bytes": inbound}))
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "manifest":
        return manifest()
    if mode == "screen" and len(sys.argv) == 4:
        return screen(sys.argv[2], sys.argv[3])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
