"""Step 3 (#224), Part R's screening (the approved plan, sections 3 and 8 items 2 and 3; AO1 to
AO5, #218), revised after Codex's rounds 1 and 2 on the screening manifest.

    s3_screen.py manifest                  # the screening manifest, from step3/pools-r3.json
    s3_screen.py screen <manifest> <part>  # the MAST reads and the activity classification
                                           # (only after the maintainer's approval)

**The manifest** freezes, from the committed ``step3/pools-r3.json`` (its SHA-256 recorded): the
DEV-H and DEV-T screening lists (at most 40 each, in the frozen order); for each star its chosen
product and every eligible product with its provenance, its masks (DEV-T from the dated ExoFOP
snapshot; DEV-H from its stage-1 verdict, the rule adopted by the maintainer in AO5), whether a
mask covers every phase, and its stage-1 manifest and verdict hashes; the quality bitmask value,
the activity and selection rules, the frozen part IDs, and the code SHA-256 of this tool, the
adapter and ``uv.lock``.

**The screening** runs only if all of these hold, checked before any access:
- ``s3_gate.check("screen", <manifest>)``: the committed approval record, written by
  ``s3_approval.py`` from the maintainer's unedited #218 comment holding
  ``APPROVE-S3-SCREEN <this manifest's SHA-256>`` alone on a line, and this manifest's passed
  order-proof receipt (the launcher also requires it);
- the tool, the gate, the adapter and ``uv.lock`` have the manifest's SHA-256;
- the part is one of the manifest's frozen part IDs; parts run in their frozen order; a part is
  marked started by an exclusive, fsynced file, and a part that started cannot run again without
  an approval.

It walks DEV-H in its frozen order, then DEV-T for a class shortfall only:
- a star whose masks cover every phase is classified ``unusable`` with no access (every cadence
  would be masked); it counts as screened;
- otherwise, before the access, a durable ``<star>.started`` marker is written and the decision
  with its reason (listed and eligible in the pushed manifest, the product's SHA-256, the checked
  code hashes) is appended to the log with a timestamp, flushed; a star that started without a
  complete record refuses the run (a repeated read needs an approval);
- the read: the exact file from MAST (``mast:TESS/product/<file>``); its bytes are read once,
  refused unless their SHA-256 equals the manifest's (fail closed), and parsed from those same
  bytes by ``refute.packs.tess.adapter.read_spoc_lightcurve`` (the quality bitmask, finite time,
  flux and error, the sector's median normalization); cadences with a non-positive error dropped;
- the masks: every cadence within ``half_width_days`` of a predicted transit centre is removed;
- **the activity statistic** ``A``: nonoverlapping two-hour bins anchored at the first remaining
  cadence; a bin counts with at least 45 cadences; at least 24 such bins are needed, otherwise the
  star is ``unusable``; ``m_b`` the bin's inverse-variance weighted mean and ``W_b`` its weight
  sum; ``A = sqrt(mean((m_b - mean(m_b))^2)) / sqrt(mean(1 / W_b))``;
- the class: ``quiet`` if ``A < 1.5``, ``active`` if ``A >= 3``, otherwise ``intermediate``;
- the selection: the first 20 quiet and the first 20 active stars in the frozen order; DEV-H until
  both classes are filled or its 40 stars are screened; then DEV-T for the short class(es) only,
  until filled or its 40 stars are screened. A class shortfall leaves the real-curve check unmet.
Each star's record is written atomically with the SHA-256 of its content; a resumed part trusts a
record only if that hash checks and it matches the manifest's SHA-256, the pool, the TIC and the
product's SHA-256. A part stops starting stars after 25 minutes. Downloads are
sequential. The inbound bytes are written to ``transfer.json``. The selection log is pushed with
its order proof before manifest R and before any F1 call on a real curve. Labels: exploratory,
method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import io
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
POOLS = "docs/validation/v0.5.13/step3/pools-r3.json"
APPROVAL = "docs/validation/v0.5.13/step3/prereg-approval-screen.json"
SCHEMA = "refute-v0513-s3-screening-manifest-3"
CAP = 40
GOAL = 20
BIN_DAYS = 2.0 / 24.0
MIN_PER_BIN = 45
MIN_BINS = 24
QUIET_BELOW = 1.5
ACTIVE_FROM = 3.0
PART_SECONDS = 25 * 60
PARTS = [f"part-{i}" for i in range(1, 13)]
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/"
CODE = [
    "docs/validation/v0.5.13/tools/s3_screen.py",
    "docs/validation/v0.5.13/tools/s3_gate.py",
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


def write_record(path: Path, rec: dict) -> None:
    body = json.dumps(rec, sort_keys=True)
    doc = {"record": rec, "record_sha256": sha_bytes(body.encode("utf-8"))}
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_record(path: Path) -> dict | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    body = json.dumps(doc.get("record"), sort_keys=True)
    return doc["record"] if sha_bytes(body.encode("utf-8")) == doc.get("record_sha256") else None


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
            rows.append(
                {
                    "rank": rank,
                    "tic": tic,
                    "order_sha256": r["order_sha256"],
                    "product": r["product"],
                    "eligible_products": r["eligible_products"],
                    "mask": r["mask"],
                    "mask_covers_every_phase": r["mask_covers_every_phase"],
                    "position_deg": r["position_deg"],
                    "stage1": r["stage1"],
                }
            )
        lists[pool] = rows
    bitmask = _quality_bitmask_value("default")
    if bitmask is None:
        raise SystemExit("the quality bitmask value is unknown")
    doc = {
        "schema": SCHEMA,
        "labels": ["exploratory", "method_status: not_validated"],
        "decisions": "the approved step 3 plan (AM), AO1 to AO5 (#218); Codex screening round 1",
        "tool": CODE[0],
        "code_sha256": {rel: sha_file(rel) for rel in CODE},
        "pools_record": {"path": POOLS, "sha256": sha_file(POOLS)},
        "pools_counts": pools["counts"],
        "pools_inputs_sha256": pools["inputs_sha256"],
        "census": pools["census"],
        "unresolved_catalogue_rows": {
            k: pools["unresolved_catalogue_rows"][k]
            for k in ("count", "without_position", "match_arcsec")
        },
        "dev_t_mask_source": pools["dev_t_mask_source"],
        "tie_breaker": pools["tie_breaker"],
        "stage1": pools["stage1"],
        "declared_limits": pools["declared_limits"],
        "screened_mask_covers_every_phase": pools["screened_mask_covers_every_phase"],
        "ao5": (
            "Adopted by the maintainer in AO5 (#218): the DEV-H stars from the v0.4 funnel have a "
            "periodic signal recorded in their verdict.json ('candidate': period, t0, duration); "
            "it is masked as the plan masks DEV-T transits, within one recorded duration either "
            "side of each predicted centre; a star with an incomplete ephemeris is skipped."
        ),
        "protected_identifiers_ao4": [
            "the TIC in any row of either AO1 census file (both required, fail closed)",
            "a (TIC, sector) not shown to be read by a completed run with no window left hidden",
            f"a sector above {pools['s_max']}, the last sector recorded as available",
        ],
        "order_rule": "SHA-256 of 'v0513-f1-real-20261126/<TIC>' ascending, then numeric TIC",
        "approval_gate": {
            "record": APPROVAL,
            "rule": "s3_gate.check('screen'): the record committed and equal to HEAD, written by "
            "s3_approval.py from an unedited #218 comment by the maintainer holding "
            "'APPROVE-S3-SCREEN <this manifest's SHA-256>' alone on a line; this manifest's "
            "order-proof receipt passed, with its evidence commit an ancestor of HEAD",
        },
        "resumption": "parts run in their frozen order; each part and each star's access is "
        "marked by an exclusive, fsynced start file; a started part or star without its end "
        "or record refuses the run (a rerun needs an approval); a reused record must match "
        "the manifest's SHA-256, the pool, the TIC and the product's SHA-256",
        "outer_limit": "the unit's timeout is 1,800 s; a part starts no star after 1,500 s",
        "parts": PARTS,
        "read": {
            "source": MAST + "<file>",
            "refuse_unless_sha256_equals": "the product's sha256",
            "parse": "from the same bytes that were hashed",
            "reader": "refute.packs.tess.adapter.read_spoc_lightcurve",
            "quality_bitmask_value": bitmask,
            "error_rule": "cadences with a non-positive or non-finite error are dropped",
            "full_phase_mask": "classified unusable with no access; counts as screened",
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
            "after": "the selection log is pushed with its order proof before manifest R and "
            "before any F1 call on a real curve",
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


def preflight(man: dict, man_rel: str, part: str, gate_check=None) -> str | None:
    if man.get("schema") != SCHEMA:
        return "not a screening manifest of this schema"
    for rel in CODE:
        if man["code_sha256"].get(rel) != sha_file(rel):
            return f"{rel} differs from the manifest"
    if part not in man["parts"]:
        return "not a frozen part ID"
    if gate_check is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import s3_gate  # noqa: PLC0415

        gate_check = s3_gate.check
    return gate_check("screen", man_rel)


def create_exclusive(path: Path, text: str) -> bool:
    """Create ``path`` durably, only if it does not exist; False if it existed."""
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return False
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return True


def part_may_start(parts_dir: Path, parts: list[str], part: str) -> str | None:
    k = parts.index(part)
    for earlier in parts[:k]:
        if not (parts_dir / f"{earlier}.started").exists():
            return f"{earlier} has not run: parts run in their frozen order"
        if not (parts_dir / f"{earlier}.ended").exists():
            return f"{earlier} started without ending (a rerun needs an approval)"
    for later in parts[k:]:
        if (parts_dir / f"{later}.started").exists():
            return f"{later} already started (a rerun needs an approval)"
    return None


def record_matches(rec: dict | None, man_sha: str, pool: str, tic: int, row: dict | None) -> bool:
    if rec is None or rec.get("manifest_sha256") != man_sha:
        return False
    if rec.get("pool") != pool or rec.get("tic") != tic:
        return False
    if rec.get("class") not in ("quiet", "active", "intermediate", "unusable"):
        return False
    prod = rec.get("product")
    return prod is None or (row is not None and prod.get("sha256") == row["product"]["sha256"])


def screen(man_rel: str, part: str) -> int:
    from refute.packs.tess.adapter import read_spoc_lightcurve  # noqa: PLC0415

    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()
    man_sha = sha_bytes(man_bytes)
    man = json.loads(man_bytes.decode("utf-8"))
    why = preflight(man, man_rel, part)
    if why:
        print(json.dumps({"refused": why}))
        return 2
    folder = ROOT / ".cache" / "v0513" / "s3-screen" / man_sha[:16]
    (folder / "stars").mkdir(parents=True, exist_ok=True)
    (folder / "parts").mkdir(parents=True, exist_ok=True)
    why = part_may_start(folder / "parts", man["parts"], part)
    if why or not create_exclusive(folder / "parts" / f"{part}.started", now() + "\n"):
        print(json.dumps({"refused": why or f"{part} already started"}))
        return 4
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

    class StartedError(Exception):
        pass

    def classify(pool: str, tic: int) -> str:
        nonlocal inbound
        rec_path = folder / "stars" / f"{pool}-{tic}.json"
        started = folder / "stars" / f"{pool}-{tic}.started"
        row = rows[pool].get(tic)
        if rec_path.is_file():
            rec = read_record(rec_path)
            if not record_matches(rec, man_sha, pool, tic, row):
                raise StartedError(f"{pool} {tic}: a record that does not check")
            return rec["class"]
        if started.exists():
            raise StartedError(f"{pool} {tic}")
        if time.monotonic() - t0 > PART_SECONDS:
            raise PartTimeError
        if row is None:
            append({"utc": now(), "part": part, "pool": pool, "tic": tic, "decision": "refused",
                    "reason": "not in the pushed screening manifest"})  # fmt: skip
            return "refused"
        base = {"manifest_sha256": man_sha, "pool": pool, "tic": tic}
        if row["mask_covers_every_phase"]:
            append({"utc": now(), "part": part, **base, "decision": "no access",
                    "reason": "a mask covers every phase"})  # fmt: skip
            write_record(rec_path, {**base, "class": "unusable",
                                    "reason": "a mask covers every phase (no access)"})  # fmt: skip
            return "unusable"
        prod = row["product"]
        if not create_exclusive(started, now() + "\n"):
            raise StartedError(f"{pool} {tic}")
        append({"utc": now(), "part": part, **base, "decision": "read",
                "reason": "listed and eligible in the pushed screening manifest; approval gate "
                "and code hashes checked at the start of the part",
                "product": prod["file"], "sha256": prod["sha256"],
                "eligibility_evidence": prod.get("evidence")})  # fmt: skip
        path = lc_dir / f"{prod['sha256']}.fits"
        data = path.read_bytes() if path.is_file() else b""
        if sha_bytes(data) != prod["sha256"]:
            with urllib.request.urlopen(MAST + prod["file"], timeout=300) as resp:  # noqa: S310
                data = resp.read()
            inbound += len(data)
            if sha_bytes(data) != prod["sha256"]:
                write_record(rec_path, {**base, "product": prod, "class": "unusable",
                             "reason": "the file's SHA-256 differs (fail closed)"})  # fmt: skip
                return "unusable"
            path.write_bytes(data)
        lc = read_spoc_lightcurve(io.BytesIO(data), int(man["read"]["quality_bitmask_value"]))
        t, f, s = lc["time"], lc["flux"], lc["flux_err"]
        good = np.isfinite(s) & (s > 0) & np.isfinite(f) & np.isfinite(t)
        t, f, s = t[good], f[good], s[good]
        keep = apply_masks(t, row["mask"])
        res = activity(t[keep], f[keep], s[keep])
        write_record(rec_path, {**base, "product": prod, "cadences": int(t.size),
                                "masked_out": int((~keep).sum()), **res})  # fmt: skip
        return res["class"]

    order_h = [r["tic"] for r in man["lists"]["DEV-H"]]
    order_t = [r["tic"] for r in man["lists"]["DEV-T"]]
    out = Path(os.environ["REFUTE_RUN_OUT"])
    complete, result, refused = True, None, None
    try:
        result = walk(order_h, order_t, classify)
    except PartTimeError:
        complete = False
    except StartedError as exc:
        complete, refused = False, f"{exc} started without a complete record (needs an approval)"
    (out / "transfer.json").write_text(json.dumps({"inbound_bytes": inbound}) + "\n",
                                       encoding="utf-8")  # fmt: skip
    (folder / "parts" / f"{part}.ended").write_text(now() + "\n", encoding="utf-8")
    if complete:
        stars = [read_record(p) for p in sorted((folder / "stars").glob("*.json"))]
        doc = {
            "schema": "refute-v0513-s3-screening-log-1",
            "labels": ["exploratory", "method_status: not_validated"],
            "manifest": man_rel,
            "manifest_sha256": man_sha,
            "log_sha256": sha_bytes(log.read_bytes()) if log.is_file() else None,
            **result,
            "stars": stars,
        }
        (out / "s3-screening-log.json").write_text(
            json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    print(json.dumps({"part": part, "complete": complete, "refused": refused,
                      "inbound_bytes": inbound}))  # fmt: skip
    return 4 if refused else 0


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
