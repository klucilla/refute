"""v0.5.18 NR-R5 artifact recount (block CZ, the maintainer's decision D1 of 2026-12-02 on #218;
Process diet 2, item 4: a read-only recount, verification, not a rerun).

    nrr5_recount.py run <out.json>   # once, launched by runlog18.py (attempt recount-1)

Labels: exploratory, method_status: not_validated, post hoc, NR-R5 (reported only), artifact
recount (verification). NR-R5's gap 1 (``docs/validation/v0.5.18/nrr5/gap-1.md``) stays recorded.

**What it reads, and nothing else:** the run log (seq 5's receipt), manifest R and
``s3-result-r.json`` (committed blobs), the committed SHA-256 manifest
``docs/validation/v0.5.18/nrr5/run-0005-manifest.json``, and the per-star records the attempt
``nrr5-1`` left in ``.cache/v0518/runs/0005/``, each checked against that manifest before it is
parsed. It never imports the oracle (``f1c5``) or Panel R's harness and F1 (``s3_panel``,
``s3_screen``, ``m227_sc3_probe_v2``); the output records that none was loaded.

**Order** (Codex round 9, items 1 and 3): "Verify seq 5's receipt before importing the aggregation
modules or reading any per-star artifact. On mismatch, stop without calling ``summarize()``." The
receipt is seq 5's single ``nrr5-1`` launch, its exit-1 ``after`` line, and the SHA-256 of
``nrr5.py`` and ``seeds18.py`` it recorded; the launcher checks it, and the manifest/result link,
before appending its ``before`` line. "After launch, record artifact integrity failures as exit 3
with no aggregate."

**Rows and eligibility, per manifest star** (Codex round 9, item 2): "Validate row types, states
and unique keys. Require missing Stage B keys to equal the input SHA-256 gap keys. Embedded-baseline
gaps require a present row. List ineligible stars and count their correction 5 rows as missing.
Exclude incomplete or count-mismatched Stage A rows from the reconstructed baseline and report the
discrepancy. Artifact eligibility does not establish inclusion in the original controller report."
Here a star's Stage A rows are complete when they are exactly the manifest's 50 slots x 2 arms,
valid and unique, and their counts equal ``s3-result-r.json``'s; a star is artifact-eligible when
its ``.a.json``, ``.b.started`` and ``.b.json`` are present and checked, its Stage A rows are
complete, its Stage B rows are valid, unique and among the manifest's keys, its missing Stage B keys
equal its input SHA-256 gap keys, its embedded-baseline gaps name present rows, and it has no other
gap. Limit (Codex round 8, item 2): the original ``run()``'s in-memory Stage B inclusion set and
controller-side gaps cannot be recovered from file presence alone.

**Aggregation:** ``nrr5.summarize()`` unchanged, with ``seeds18.nrr5_seed``: over every manifest
star, its Stage A rows if complete (otherwise none: missing rows), and the eligible stars' Stage B
rows; beside it, ``s3-result-r.json``'s class counts for the null and red arms (the recorded F1
baseline at the original 5 sigma_ref).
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

LABELS = [
    "exploratory",
    "method_status: not_validated",
    "post hoc",
    "NR-R5 (reported only)",
    "artifact recount (verification)",
]
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
RESULT_R = "docs/validation/v0.5.13/step3/s3-result-r.json"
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
FORBIDDEN_MODULES = ("f1c5", "s3_panel", "s3_screen", "m227_sc3_probe_v2")
ARMS = ("null", "red")
SLOTS = 50
STATES = ("pass", "fail", "not_assessed")
GAP_SLOT = re.compile(r"^slot (\d+) (null|red): (.*)$")
INPUT_GAP = "input SHA-256 differs at stage B"
BASELINE_GAP = "the embedded baseline differs from A"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def receipt_problems(log: list[dict], current: dict) -> list[str]:
    """Seq 5 must be the single ``nrr5-1`` launch, ended with exit 1, and ``current`` (each receipt
    file's SHA-256 now) must equal what its ``before`` line recorded."""
    bs = [e for e in log if e.get("event") == "before" and e.get("seq") == SEQ]
    af = [e for e in log if e.get("event") == "after" and e.get("seq") == SEQ]
    if len(bs) != 1 or bs[0].get("attempt") != ATTEMPT:
        return [f"run-log seq {SEQ} is not the single {ATTEMPT} launch"]
    if [e for e in log if e.get("event") == "before" and e.get("attempt") == ATTEMPT] != bs:
        return [f"{ATTEMPT} has more than one launch"]
    if len(af) != 1 or af[0].get("exit_code") != 1:
        return [f"run-log seq {SEQ} has no single after line with exit code 1"]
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


def _valid_keys(rows: list) -> list[tuple[int, str]] | None:
    """The rows' (slot, arm) keys, or None if any row has a wrong type or state or a key repeats."""
    keys = []
    for r in rows:
        if not isinstance(r, dict):
            return None
        slot, arm, state = r.get("slot"), r.get("arm"), r.get("state")
        if not isinstance(slot, int) or isinstance(slot, bool) or arm not in ARMS:
            return None
        if state not in STATES:
            return None
        keys.append((slot, arm))
    return keys if len(keys) == len(set(keys)) else None


def _counts(rows: list[dict]) -> dict:
    """nrr5._counts's rule: fail and not_assessed over the 50 planned slots (a missing row counts
    as not_assessed)."""
    got = {r["slot"]: r for r in rows}
    fail = sum(1 for s in range(SLOTS) if got.get(s, {}).get("state") == "fail")
    na = sum(
        1 for s in range(SLOTS) if got.get(s, {}).get("state", "not_assessed") == "not_assessed"
    )
    return {"n": SLOTS, "fail": fail, "not_assessed": na}


def star_status(index: int, star: dict, files: dict, want: dict | None) -> dict:
    """Completeness of one manifest star's records, its Stage A completeness and its artifact
    eligibility (Codex round 9, item 2)."""
    name = f"nrr5-stars/star-{index:02d}-{star['tic']}"
    expected = {(s["slot"], arm) for s in star["slots"] for arm in ARMS}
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
    # Stage A: exactly the manifest's keys, valid and unique, with result R's counts
    a_rows = a_doc["rows"] if a_doc else []
    a_keys = _valid_keys(a_rows)
    st["a_rows"] = len(a_rows)
    a_ok = a_doc is not None and a_keys is not None and set(a_keys) == expected
    if not a_ok:
        st["problems"].append("Stage A rows are not exactly the manifest's valid, unique keys")
    st["a_counts"] = (
        {arm: _counts([r for r in a_rows if r["arm"] == arm]) for arm in ARMS} if a_ok else None
    )
    ref = (
        None
        if want is None
        else {arm: {k: want[arm][k] for k in ("n", "fail", "not_assessed")} for arm in ARMS}
    )
    st["a_counts_match_result_r"] = a_ok and st["a_counts"] == ref
    if a_ok and not st["a_counts_match_result_r"]:
        st["problems"].append("Stage A counts differ from s3-result-r.json")
    st["a_complete"] = bool(a_ok and st["a_counts_match_result_r"])
    # Stage B: valid, unique, among the manifest's keys; missing keys = input SHA-256 gap keys
    b_rows = b_doc["rows"] if b_doc else []
    b_gaps = b_doc.get("gaps", []) if b_doc else []
    if not isinstance(b_gaps, list):
        b_gaps = []
        st["problems"].append("Stage B gaps are not a list")
        b_doc = None
    b_keys = _valid_keys(b_rows)
    input_gaps, baseline_gaps, other_gaps = set(), set(), []
    for g in b_gaps:
        m = GAP_SLOT.match(str(g))
        key = (int(m.group(1)), m.group(2)) if m else None
        if m and m.group(3) == INPUT_GAP:
            input_gaps.add(key)
        elif m and m.group(3) == BASELINE_GAP:
            baseline_gaps.add(key)
        else:
            other_gaps.append(str(g))
    st["b_rows"] = len(b_rows)
    st["b_gaps"] = [str(g) for g in b_gaps]
    present = set(b_keys or [])
    st["b_missing_rows"] = sorted([list(k) for k in expected - present])
    b_ok = (
        b_doc is not None
        and b_keys is not None
        and present <= expected
        and expected - present == input_gaps
        and baseline_gaps <= present
        and not other_gaps
    )
    if b_doc is not None and not b_ok:
        st["problems"].append(
            "Stage B rows and gaps fail the rule (valid unique keys; missing keys = input "
            "SHA-256 gap keys; baseline gaps on present rows; no other gap)"
        )
    st["artifact_eligible"] = bool(st["b_started"] and st["a_complete"] and b_ok)
    st["_a_rows"] = a_rows if st["a_complete"] else []
    st["_b_rows"] = b_rows if st["artifact_eligible"] else []
    return st


def recount(run_dir: Path, run_manifest: dict, man: dict, result: dict, seed_of) -> dict:
    """The recount after the receipt check: artifact integrity, then rows, then ``summarize()``."""
    files, problems = check_files(run_dir, run_manifest)
    doc = {
        "schema": "refute-v0518-nrr5-recount-1",
        "labels": LABELS,
        "decision": "the maintainer's decision D1 of 2026-12-02 (#218), given in chat",
        "gap": GAP,
        "run_dir": RUN_DIR,
        "run_manifest": RUN_MANIFEST,
        "file_problems": problems,
        "limit": "Artifact eligibility does not establish inclusion in the original controller "
        "report: the original run()'s in-memory Stage B inclusion set and controller-side gaps "
        "cannot be recovered from file presence alone (Codex rounds 8 and 9).",
    }
    if problems:
        doc["stopped"] = "a run file is missing, extra or does not match the manifest; no aggregate"
        return doc
    import nrr5  # noqa: PLC0415  (after the receipt and the integrity checks; no oracle import)

    expect = {
        p["tic"]: p for cls in ("quiet", "active") for p in result["classes"][cls]["per_star"]
    }
    stars = [star_status(i, s, files, expect.get(s["tic"])) for i, s in enumerate(man["stars"])]
    stars_a = [{"star": s["star"], "class": s["class"], "rows": s["_a_rows"]} for s in stars]
    stars_b = [
        {"star": s["star"], "class": s["class"], "rows": s["_b_rows"]}
        for s in stars
        if s["artifact_eligible"]
    ]
    doc["stars"] = len(stars)
    doc["completeness"] = [{k: v for k, v in s.items() if not k.startswith("_")} for s in stars]
    doc["stage_a_excluded_from_baseline"] = [
        {"star": s["star"], "tic": s["tic"], "class": s["class"], "problems": s["problems"]}
        for s in stars
        if not s["a_complete"]
    ]
    doc["not_artifact_eligible"] = [
        {"star": s["star"], "tic": s["tic"], "class": s["class"], "problems": s["problems"]}
        for s in stars
        if not s["artifact_eligible"]
    ]
    doc["stage_b_gaps"] = [
        f"star {s['star']} ({s['tic']}): {g}" for s in stars for g in s["b_gaps"]
    ]
    doc["report"] = nrr5.summarize(stars_a, stars_b, seed_of)
    doc["baseline_s3_result_r"] = {
        cls: {
            arm: {k: result["classes"][cls][arm][k] for k in ("n", "fail", "not_assessed")}
            | {"cluster_95": result["classes"][cls][f"{arm}_cluster_95"]}
            for arm in ARMS
        }
        for cls in ("quiet", "active")
    }
    doc["unavailable"] = [
        "Stage A's oe_box_differences_reported and batch_records_found (never written)",
        "run()'s CPU summaries",
    ]
    return doc


def guarded(log: list[dict], current: dict, load) -> dict:
    """The receipt first (Codex round 9, item 1); only then ``load()`` reads the inputs and the
    artifacts and returns the recount."""
    rp = receipt_problems(log, current)
    if rp:
        return {
            "schema": "refute-v0518-nrr5-recount-1",
            "labels": LABELS,
            "receipt_problems": rp,
            "stopped": "the receipt of seq 5 does not match; no artifact read, no aggregate",
        }
    doc = load()
    doc["receipt_problems"] = []
    return doc


def _blob(rel: str) -> bytes | None:
    """The committed blob at HEAD if it equals the working file, else None."""
    try:
        out = subprocess.run(
            ["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, check=True
        ).stdout
    except subprocess.CalledProcessError:
        return None
    return out if (ROOT / rel).is_file() and (ROOT / rel).read_bytes() == out else None


def _load() -> dict:
    blobs = {p: _blob(p) for p in (MANIFEST_R, RESULT_R, RUN_MANIFEST)}
    bad = [f"{p} is not the committed blob at HEAD" for p, b in blobs.items() if b is None]
    if not bad:
        result = json.loads(blobs[RESULT_R].decode("utf-8"))
        if result.get("manifest_sha256") != _sha(blobs[MANIFEST_R]):
            bad.append("s3-result-r.json names another manifest")
    if bad:
        return {
            "schema": "refute-v0518-nrr5-recount-1",
            "labels": LABELS,
            "file_problems": bad,
            "stopped": "an input is not committed or not linked; no aggregate",
        }
    import seeds18 as sd  # noqa: PLC0415

    doc = recount(
        ROOT / RUN_DIR,
        json.loads(blobs[RUN_MANIFEST].decode("utf-8")),
        json.loads(blobs[MANIFEST_R].decode("utf-8")),
        result,
        sd.nrr5_seed,
    )
    doc["inputs_sha256"] = {p: _sha(b) for p, b in blobs.items()}
    return doc


def run(out: Path) -> int:
    if out.exists():
        raise SystemExit(f"refused: {out} exists")
    # the working log: the launcher has just appended this attempt's before line
    log_text = (ROOT / RUN_LOG).read_text(encoding="utf-8")
    log = [json.loads(x) for x in log_text.splitlines() if x.strip()]
    current = {p: _sha((ROOT / p).read_bytes()) for p in RECEIPT_FILES}
    sys.path.insert(0, str(HERE))
    doc = guarded(log, current, _load)
    doc["receipt_sha256_now"] = current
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
                "file_problems": len(doc.get("file_problems", [])),
                "stage_a_excluded": len(doc.get("stage_a_excluded_from_baseline", [])),
                "not_eligible": len(doc.get("not_artifact_eligible", [])),
                "stage_b_gaps": len(doc.get("stage_b_gaps", [])),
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
