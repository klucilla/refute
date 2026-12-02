"""v0.5.18 NR-R5 artifact recount (block CZ, the maintainer's decision D1 of 2026-12-02 on #218;
Process diet 2, item 4: a read-only recount, verification, not a rerun).

    nrr5_recount.py run <out.json>   # once, launched by runlog18.py (attempt recount-1)

Labels: exploratory, method_status: not_validated, post hoc, NR-R5 (reported only), artifact
recount (verification). NR-R5's gap 1 (``docs/validation/v0.5.18/nrr5/gap-1.md``) stays recorded.

**What it reads, and nothing else:** the per-star records the attempt ``nrr5-1`` (run-log seq 5)
left in ``.cache/v0518/runs/0005/``, each checked against the committed SHA-256 manifest
``docs/validation/v0.5.18/nrr5/run-0005-manifest.json`` before it is parsed; manifest R and
``s3-result-r.json`` (committed blobs); the run log (the receipt of seq 5). It never imports the
oracle (``f1c5``) or Panel R's harness (``s3_panel``), so neither correction 5 nor F1 is called on
any star; the output records that neither module was loaded.

**The receipt:** ``nrr5.py`` and ``seeds18.py`` must have the SHA-256 that seq 5's launch
receipt recorded, so ``summarize()``, ``star_bootstrap()`` and the seeds are the ones the run would
have used.

**Completeness, per manifest star** (``star-<index>-<tic>``): the presence and hash check of its
``.a.json``, ``.b.started`` and ``.b.json``; Stage A's rows exactly the manifest's 50 slots x 2
arms; Stage B's rows a duplicate-free subset of them, each missing row named by one of the star's
Stage B gaps (``slot <s> <arm>: ...``). Stage A's per-star counts are compared again with
``s3-result-r.json``.

**Inclusion in Stage B** is *established by the records* when the star's three files check and
its Stage A and Stage B rows are complete in that sense. A star whose inclusion is not established
is listed and its correction 5 rows enter ``summarize()`` as missing (lost, reason "missing row"),
as ``run()`` treated a star Stage B did not complete; it is never counted silently. Limit (Codex
round 8, item 2): the original ``run()``'s in-memory Stage B inclusion set and controller-side gaps
cannot be recovered from file presence alone (a worker could have written its ``.b.json`` and then
failed).

**Aggregation:** ``nrr5.summarize()`` unchanged, with ``seeds18.nrr5_seed``, over every manifest
star's Stage A rows and the established stars' Stage B rows; beside it, ``s3-result-r.json``'s
class counts for the null and red arms (the recorded F1 baseline at the original 5 sigma_ref).

**Stops:** a file missing, extra or not matching the manifest, a receipt mismatch, or a manifest
naming another run: the output records the problems with no aggregate and the tool exits 3.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
import nrr5  # noqa: E402  (summarize, star_bootstrap and _counts; no oracle import at module level)
import seeds18 as sd  # noqa: E402

LABELS = [*nrr5.LABELS, "artifact recount (verification)"]
RUN_DIR = ".cache/v0518/runs/0005"
RUN_MANIFEST = "docs/validation/v0.5.18/nrr5/run-0005-manifest.json"
RUN_LOG = "docs/validation/v0.5.18/run-log.jsonl"
GAP = "docs/validation/v0.5.18/nrr5/gap-1.md"
SEQ = 5
ATTEMPT = "nrr5-1"
RECEIPT_FILES = (
    "docs/validation/v0.5.18/tools/nrr5.py",
    "docs/validation/v0.5.18/tools/seeds18.py",
)
FORBIDDEN_MODULES = ("f1c5", "s3_panel")
GAP_SLOT = re.compile(r"^slot (\d+) (null|red):")


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _blob(rel: str) -> bytes:
    """The committed blob at HEAD, required equal to the working file."""
    out = subprocess.run(
        ["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, check=True
    ).stdout
    if (ROOT / rel).read_bytes() != out:
        raise SystemExit(f"refused: {rel} differs from its committed blob")
    return out


def receipt_problems(log: list[dict], current: dict) -> list[str]:
    """``current`` maps each receipt file to its SHA-256 now; seq 5's before line must agree."""
    bs = [e for e in log if e.get("event") == "before" and e.get("seq") == SEQ]
    if len(bs) != 1 or bs[0].get("attempt") != ATTEMPT:
        return [f"run-log seq {SEQ} is not the single {ATTEMPT} launch"]
    rec = bs[0].get("executed_sha256", {})
    return [
        f"{path} differs from seq {SEQ}'s receipt"
        for path in RECEIPT_FILES
        if rec.get(path) is None or rec.get(path) != current.get(path)
    ]


def check_files(run_dir: Path, manifest: dict) -> tuple[dict, list[str]]:
    """Every listed file's bytes, after its size and SHA-256 check; files missing, extra or not
    matching are problems."""
    problems, got = [], {}
    if manifest.get("run_dir") != RUN_DIR:
        problems.append(f"the manifest names another run folder: {manifest.get('run_dir')}")
    listed = {f["path"]: f for f in manifest.get("files", [])}
    on_disk = (
        {p.relative_to(run_dir).as_posix() for p in run_dir.rglob("*") if p.is_file()}
        if run_dir.is_dir()
        else set()
    )
    for extra in sorted(on_disk - set(listed)):
        problems.append(f"{extra}: not in the manifest")
    for path, f in sorted(listed.items()):
        p = run_dir / path
        if not p.is_file():
            problems.append(f"{path}: missing")
            continue
        raw = p.read_bytes()
        if len(raw) != f["bytes"] or _sha(raw) != f["sha256"]:
            problems.append(f"{path}: differs from the manifest")
            continue
        got[path] = raw
    return got, problems


def _parse(raw: bytes | None) -> dict | None:
    if raw is None:
        return None
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    return doc if isinstance(doc, dict) and isinstance(doc.get("rows"), list) else None


def _keys(rows: list) -> tuple[list[tuple[int, str]], bool]:
    keys, ok = [], True
    for r in rows:
        if not isinstance(r, dict) or "slot" not in r or "arm" not in r or "state" not in r:
            ok = False
            continue
        keys.append((r["slot"], r["arm"]))
    return keys, ok


def star_status(index: int, star: dict, files: dict) -> dict:
    """Completeness of one manifest star's records and whether its Stage B inclusion is
    established by them."""
    name = f"nrr5-stars/star-{index:02d}-{star['tic']}"
    expected = {(s["slot"], arm) for s in star["slots"] for arm in nrr5.ARMS}
    a_doc = _parse(files.get(f"{name}.a.json"))
    b_doc = _parse(files.get(f"{name}.b.json"))
    st = {
        "star": index,
        "tic": star["tic"],
        "class": star["class"],
        "a_json": f"{name}.a.json" in files,
        "b_started": f"{name}.b.started" in files,
        "b_json": f"{name}.b.json" in files,
        "a_parsed": a_doc is not None,
        "b_parsed": b_doc is not None,
        "problems": [],
    }
    a_rows = a_doc["rows"] if a_doc else []
    a_keys, a_ok = _keys(a_rows)
    st["a_rows"] = len(a_rows)
    st["a_complete"] = (
        a_doc is not None and a_ok and len(a_keys) == len(set(a_keys)) and set(a_keys) == expected
    )
    if not st["a_complete"]:
        st["problems"].append("Stage A rows are not exactly the manifest's slots x arms")
    b_rows = b_doc["rows"] if b_doc else []
    b_gaps = b_doc.get("gaps", []) if b_doc else []
    if not isinstance(b_gaps, list):
        b_gaps, b_doc = [], None
        st["problems"].append("Stage B gaps are not a list")
    b_keys, b_ok = _keys(b_rows)
    named = set()
    for g in b_gaps:
        m = GAP_SLOT.match(str(g))
        if m:
            named.add((int(m.group(1)), m.group(2)))
    missing = expected - set(b_keys)
    st["b_rows"] = len(b_rows)
    st["b_gaps"] = [str(g) for g in b_gaps]
    st["b_missing_rows"] = sorted([list(k) for k in missing])
    b_complete = (
        b_doc is not None
        and b_ok
        and len(b_keys) == len(set(b_keys))
        and set(b_keys) <= expected
        and missing <= named
    )
    if b_doc is not None and not b_complete:
        st["problems"].append("Stage B rows are not a complete account of the slots x arms")
    st["stage_b_inclusion_established"] = bool(st["b_started"] and st["a_complete"] and b_complete)
    st["_a_rows"] = a_rows if a_doc else []
    st["_b_rows"] = b_rows
    return st


def recount(run_dir: Path, run_manifest: dict, man: dict, result: dict, seed_of) -> dict:
    files, problems = check_files(run_dir, run_manifest)
    doc = {
        "schema": "refute-v0518-nrr5-recount-1",
        "labels": LABELS,
        "decision": "the maintainer's decision D1 of 2026-12-02 (#218), given in chat",
        "gap": GAP,
        "run_dir": RUN_DIR,
        "run_manifest": RUN_MANIFEST,
        "file_problems": problems,
        "limit": "The original run()'s in-memory Stage B inclusion set and controller-side gaps "
        "cannot be recovered from file presence alone (Codex round 8, item 2).",
    }
    if problems:
        doc["stopped"] = "a run file is missing, extra or does not match the manifest; no aggregate"
        return doc
    expect = {
        p["tic"]: p for cls in ("quiet", "active") for p in result["classes"][cls]["per_star"]
    }
    stars = [star_status(i, s, files) for i, s in enumerate(man["stars"])]
    count_diffs = []
    for st in stars:
        want = expect.get(st["tic"])
        for arm in nrr5.ARMS:
            got = nrr5._counts([r for r in st["_a_rows"] if r.get("arm") == arm])
            ref = None if want is None else {k: want[arm][k] for k in ("n", "fail", "not_assessed")}
            if got != ref:
                count_diffs.append({"star": st["star"], "tic": st["tic"], "arm": arm, "now": got})
    stars_a = [{"star": s["star"], "class": s["class"], "rows": s["_a_rows"]} for s in stars]
    stars_b = [
        {"star": s["star"], "class": s["class"], "rows": s["_b_rows"]}
        for s in stars
        if s["stage_b_inclusion_established"]
    ]
    doc["stars"] = len(stars)
    doc["completeness"] = [{k: v for k, v in s.items() if not k.startswith("_")} for s in stars]
    doc["stage_b_inclusion_not_established"] = [
        {"star": s["star"], "tic": s["tic"], "class": s["class"], "problems": s["problems"]}
        for s in stars
        if not s["stage_b_inclusion_established"]
    ]
    doc["stage_b_gaps"] = [
        f"star {s['star']} ({s['tic']}): {g}" for s in stars for g in s["b_gaps"]
    ]
    doc["stage_a_counts_differing_from_result_r"] = count_diffs
    doc["report"] = nrr5.summarize(stars_a, stars_b, seed_of)
    doc["baseline_s3_result_r"] = {
        cls: {
            arm: {k: result["classes"][cls][arm][k] for k in ("n", "fail", "not_assessed")}
            | {"cluster_95": result["classes"][cls][f"{arm}_cluster_95"]}
            for arm in nrr5.ARMS
        }
        for cls in ("quiet", "active")
    }
    doc["unavailable"] = [
        "Stage A's oe_box_differences_reported and batch_records_found (never written)",
        "run()'s CPU summaries",
    ]
    return doc


def run(out: Path) -> int:
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    man_bytes = _blob(nrr5.MANIFEST_R)
    result = json.loads(_blob(nrr5.RESULT_R).decode("utf-8"))
    if result["manifest_sha256"] != _sha(man_bytes):
        raise SystemExit("refused: the result names another manifest")
    run_manifest_bytes = _blob(RUN_MANIFEST)
    # the working log: the launcher has just appended this attempt's before line
    log_text = (ROOT / RUN_LOG).read_text(encoding="utf-8")
    log = [json.loads(x) for x in log_text.splitlines() if x.strip()]
    current = {p: _sha((ROOT / p).read_bytes()) for p in RECEIPT_FILES}
    doc = recount(
        ROOT / RUN_DIR,
        json.loads(run_manifest_bytes.decode("utf-8")),
        json.loads(man_bytes.decode("utf-8")),
        result,
        sd.nrr5_seed,
    )
    doc["inputs_sha256"] = {
        nrr5.MANIFEST_R: _sha(man_bytes),
        nrr5.RESULT_R: _sha(_blob(nrr5.RESULT_R)),
        RUN_MANIFEST: _sha(run_manifest_bytes),
        **current,
    }
    rp = receipt_problems(log, current)
    doc["receipt_problems"] = rp
    if rp:
        doc.pop("report", None)
        doc["stopped"] = "the receipt of seq 5 does not match; no aggregate"
    doc["modules_loaded"] = {m: m in sys.modules for m in FORBIDDEN_MODULES}
    if any(doc["modules_loaded"].values()):
        doc.pop("report", None)
        doc["stopped"] = "the oracle or Panel R's harness was loaded; no aggregate"
    out.parent.mkdir(parents=True, exist_ok=True)  # gap 1's cause: the folder must exist
    with out.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=1, allow_nan=False) + "\n")
    print(
        json.dumps(
            {
                "stopped": doc.get("stopped"),
                "file_problems": len(doc["file_problems"]),
                "not_established": len(doc.get("stage_b_inclusion_not_established", [])),
                "stage_b_gaps": len(doc.get("stage_b_gaps", [])),
                "count_diffs": len(doc.get("stage_a_counts_differing_from_result_r", [])),
            }
        )
    )
    return 3 if doc.get("stopped") else 0


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "run":
        return run(Path(sys.argv[2]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
