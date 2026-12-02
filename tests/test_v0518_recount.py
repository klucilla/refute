"""v0.5.18 NR-R5 artifact recount (block CZ, #218): fabricated per-star records only; no light
curve, no oracle and no F1 call, no record of the real run."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

if sys.platform != "win32":
    pytest.skip(
        "runlog18 imports jobrun, which uses the Windows job-object API", allow_module_level=True
    )

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.18/tools"))

import nrr5  # noqa: E402
import nrr5_recount as rc  # noqa: E402
import runlog18  # noqa: E402


def _seed(cls: str, arm: str) -> int:
    return {"quiet": 11, "active": 22}[cls] * 10 + (arm == "red")


def _star(tic: int, cls: str) -> dict:
    slots = [{"slot": k, "evaluable": k != 49, "reason": "too few cadences"} for k in range(50)]
    return {"tic": tic, "class": cls, "slots": slots}


def _a_rows(fail_null: int) -> list[dict]:
    rows = []
    for k in range(50):
        for arm in nrr5.ARMS:
            if k == 49:
                rows.append({"slot": k, "arm": arm, "state": "not_assessed", "reason": "short"})
            else:
                bad = (arm == "red") or k < fail_null
                rows.append({"slot": k, "arm": arm, "state": "fail" if bad else "pass"})
    return rows


def _b_rows(fail_null: int) -> list[dict]:
    rows = []
    for r in _a_rows(fail_null):
        row = {"slot": r["slot"], "arm": r["arm"], "state": r["state"]}
        row["lost_reason"] = "short" if r["state"] == "not_assessed" else None
        rows.append(row)
    return rows


def _world(tmp: Path, b_override: dict | None = None, skip: tuple = ()) -> tuple:
    """A run folder of two fabricated stars, its manifest, manifest R and result R."""
    man = {"stars": [_star(101, "quiet"), _star(202, "active")]}
    run_dir = tmp / "run"
    (run_dir / "nrr5-stars").mkdir(parents=True)
    per_star = {"quiet": [], "active": []}
    for i, st in enumerate(man["stars"]):
        name = f"nrr5-stars/star-{i:02d}-{st['tic']}"
        a = _a_rows(i + 1)
        b = (b_override or {}).get(i, {"rows": _b_rows(i), "gaps": []})
        content = {
            f"{name}.a.json": json.dumps({"rows": a}) + "\n",
            f"{name}.b.started": "",
            f"{name}.b.json": json.dumps(b) + "\n",
        }
        for path, text in content.items():
            if path not in skip:
                (run_dir / path).write_text(text, encoding="utf-8")
        counts = {arm: nrr5._counts([r for r in a if r["arm"] == arm]) for arm in nrr5.ARMS}
        per_star[st["class"]].append({"tic": st["tic"], **counts})
    result = {
        "classes": {
            cls: {
                "per_star": per_star[cls],
                "null": {"n": 50, "fail": 1, "not_assessed": 1},
                "red": {"n": 50, "fail": 49, "not_assessed": 1},
                "null_cluster_95": [0.0, 0.1],
                "red_cluster_95": [0.9, 1.0],
            }
            for cls in ("quiet", "active")
        }
    }
    files = sorted(p for p in run_dir.rglob("*") if p.is_file())
    run_manifest = {
        "run_dir": rc.RUN_DIR,
        "files": [
            {
                "path": p.relative_to(run_dir).as_posix(),
                "bytes": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            }
            for p in files
        ],
    }
    return run_dir, run_manifest, man, result


def test_complete_records_equal_summarize_on_the_same_rows(tmp_path):
    run_dir, rm, man, result = _world(tmp_path)
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert "stopped" not in doc and doc["file_problems"] == []
    assert doc["not_artifact_eligible"] == []
    assert doc["stage_a_excluded_from_baseline"] == []
    stars = list(enumerate(man["stars"]))
    stars_a = [{"star": i, "class": s["class"], "rows": _a_rows(i + 1)} for i, s in stars]
    stars_b = [{"star": i, "class": s["class"], "rows": _b_rows(i)} for i, s in stars]
    assert doc["report"] == nrr5.summarize(stars_a, stars_b, _seed)
    q = doc["report"]["quiet"]["null"]
    assert q["baseline_f1_774ce6e8"]["rejected"] == 1 and q["correction_5"]["rejected"] == 0
    assert doc["baseline_s3_result_r"]["active"]["red"]["fail"] == 49
    assert "artifact recount (verification)" in doc["labels"]


def test_a_missing_b_json_is_listed_and_counted_as_missing(tmp_path):
    skip = ("nrr5-stars/star-01-202.b.json",)
    run_dir, rm, man, result = _world(tmp_path, skip=skip)
    rm["files"] = [f for f in rm["files"] if f["path"] not in skip]
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert [s["star"] for s in doc["not_artifact_eligible"]] == [1]
    act = doc["report"]["active"]["null"]["correction_5"]
    assert act["lost"] == 50 and act["lost_by_reason"] == {"missing row": 50}
    assert doc["report"]["active"]["stars_completed_stage_b"] == 0


def test_an_unaccounted_missing_b_row_is_not_established(tmp_path):
    rows = [r for r in _b_rows(0) if not (r["slot"] == 3 and r["arm"] == "red")]
    run_dir, rm, man, result = _world(tmp_path, b_override={0: {"rows": rows, "gaps": []}})
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert [s["star"] for s in doc["not_artifact_eligible"]] == [0]
    # the same missing row named by a Stage B gap is a complete account
    gaps = ["slot 3 red: input SHA-256 differs at stage B"]
    run_dir2, rm2, man2, result2 = _world(
        tmp_path / "w2", b_override={0: {"rows": rows, "gaps": gaps}}
    )
    doc2 = rc.recount(run_dir2, rm2, man2, result2, _seed)
    assert doc2["not_artifact_eligible"] == []
    assert doc2["stage_b_gaps"] == ["star 0 (101): slot 3 red: input SHA-256 differs at stage B"]


def test_a_hash_mismatch_or_an_extra_file_stops_with_no_aggregate(tmp_path):
    run_dir, rm, man, result = _world(tmp_path)
    p = run_dir / "nrr5-stars/star-00-101.a.json"
    p.write_text(p.read_text(encoding="utf-8").replace("pass", "fail", 1), encoding="utf-8")
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert "report" not in doc and doc["stopped"]
    assert any("differs from the manifest" in x for x in doc["file_problems"])
    run_dir2, rm2, man2, result2 = _world(tmp_path / "w2")
    (run_dir2 / "extra.txt").write_text("x", encoding="utf-8")
    doc2 = rc.recount(run_dir2, rm2, man2, result2, _seed)
    assert "report" not in doc2 and any("not in the manifest" in x for x in doc2["file_problems"])


def test_stage_a_counts_are_compared_with_result_r(tmp_path):
    run_dir, rm, man, result = _world(tmp_path)
    result["classes"]["quiet"]["per_star"][0]["null"]["fail"] += 1
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert [d["star"] for d in doc["stage_a_excluded_from_baseline"]] == [0]
    # its baseline rows are excluded (missing), and its Stage B is not eligible
    base = doc["report"]["quiet"]["null"]["baseline_f1_774ce6e8"]
    assert base["lost_by_reason"] == {"missing row": 50}
    assert [d["star"] for d in doc["not_artifact_eligible"]] == [0]


def _log(cur: dict, exit_code: int = 1) -> list[dict]:
    return [
        {"event": "before", "seq": 5, "attempt": "nrr5-1", "executed_sha256": dict(cur)},
        {"event": "after", "seq": 5, "exit_code": exit_code},
    ]


def test_receipt_problems():
    cur = {p: "a" * 64 for p in rc.RECEIPT_FILES}
    assert rc.receipt_problems(_log(cur), cur) == []
    bad = dict(cur) | {rc.RECEIPT_FILES[0]: "b" * 64}
    assert len(rc.receipt_problems(_log(cur), bad)) == 1
    assert rc.receipt_problems(_log(cur, exit_code=0), cur) != []
    assert rc.receipt_problems([], cur) != []


def test_a_bad_receipt_reads_no_artifact_and_aggregates_nothing(monkeypatch):
    cur = {p: "a" * 64 for p in rc.RECEIPT_FILES}
    bad = dict(cur) | {rc.RECEIPT_FILES[1]: "c" * 64}

    def forbidden(*_a, **_k):
        raise AssertionError("an artifact was read or aggregated")

    monkeypatch.setattr(rc, "check_files", forbidden)
    monkeypatch.setattr(nrr5, "summarize", forbidden)
    doc = rc.guarded(_log(cur), bad, forbidden)
    assert doc["stopped"] and "report" not in doc and doc["receipt_problems"]


def test_an_embedded_baseline_gap_cannot_account_for_a_missing_row(tmp_path):
    rows = [r for r in _b_rows(0) if not (r["slot"] == 3 and r["arm"] == "red")]
    gaps = ["slot 3 red: the embedded baseline differs from A"]
    run_dir, rm, man, result = _world(tmp_path, b_override={0: {"rows": rows, "gaps": gaps}})
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert [s["star"] for s in doc["not_artifact_eligible"]] == [0]
    # with the row present, the same gap is allowed (it accompanies a row)
    run_dir2, rm2, man2, result2 = _world(
        tmp_path / "w2", b_override={0: {"rows": _b_rows(0), "gaps": gaps}}
    )
    assert rc.recount(run_dir2, rm2, man2, result2, _seed)["not_artifact_eligible"] == []


def test_invalid_or_duplicate_stage_a_rows_never_enter_the_baseline(tmp_path):
    run_dir, rm, man, result = _world(tmp_path)
    p = run_dir / "nrr5-stars/star-01-202.a.json"
    rows = json.loads(p.read_text(encoding="utf-8"))["rows"]
    rows[1] = dict(rows[0])  # a duplicate key replaces (0, red)
    p.write_text(json.dumps({"rows": rows}) + "\n", encoding="utf-8")
    for f in rm["files"]:
        if f["path"] == "nrr5-stars/star-01-202.a.json":
            f["bytes"] = p.stat().st_size
            f["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
    doc = rc.recount(run_dir, rm, man, result, _seed)
    assert [d["star"] for d in doc["stage_a_excluded_from_baseline"]] == [1]
    base = doc["report"]["active"]["red"]["baseline_f1_774ce6e8"]
    assert base["rejected"] == 0 and base["lost_by_reason"] == {"missing row": 50}
    rows[1] = rows[1] | {"slot": 0, "arm": "red", "state": "maybe"}  # an invalid state
    assert rc._valid_keys(rows) is None


def test_counts_follow_nrr5():
    rows = _a_rows(3)
    for arm in nrr5.ARMS:
        sub = [r for r in rows if r["arm"] == arm]
        assert rc._counts(sub) == nrr5._counts(sub)


def test_the_launcher_checks_the_receipt_before_its_before_line():
    executed = runlog18.executed_shas()
    files = runlog18.CHAIN["recount-1"]["receipt"]["files"]
    good = [
        {
            "event": "before",
            "seq": 5,
            "attempt": "nrr5-1",
            "executed_sha256": {p: executed[p] for p in files},
        },
        {"event": "after", "seq": 5, "exit_code": 1},
    ]
    spec = runlog18.CHAIN["recount-1"]["receipt"]
    assert runlog18.receipt_problems(spec, good, executed) == []
    good[1]["exit_code"] = 0
    assert runlog18.receipt_problems(spec, good, executed) != []
    good[1]["exit_code"] = 1
    good[0]["executed_sha256"][files[0]] = "0" * 64
    assert runlog18.receipt_problems(spec, good, executed) != []


def test_a_complete_fabricated_recount_loads_neither_oracle_nor_f1(tmp_path):
    code = (
        "import sys, pathlib; sys.path.insert(0, 'tests'); "
        "sys.path.insert(0, 'docs/validation/v0.5.18/tools'); "
        "import test_v0518_recount as t, nrr5_recount as rc; "
        f"d = rc.recount(*t._world(pathlib.Path(r'{tmp_path}')), t._seed); "
        "assert 'report' in d and not d['not_artifact_eligible']; "
        "print(any(m in sys.modules for m in rc.FORBIDDEN_MODULES))"
    )
    out = subprocess.run(
        [sys.executable, "-B", "-c", code], cwd=ROOT, capture_output=True, text=True, check=True
    )
    assert out.stdout.strip() == "False"


def test_the_launcher_chain_has_recount_1():
    spec = runlog18.CHAIN["recount-1"]
    assert spec["output"] == "docs/validation/v0.5.18/nrr5/nrr5-recount.json"
    assert spec["after"] == [] and not spec.get("night") and not spec.get("frozen")
    assert spec["argv"][0].endswith("nrr5_recount.py")
