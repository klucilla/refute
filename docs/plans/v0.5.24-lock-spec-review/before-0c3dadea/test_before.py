"""Charter, section 3, rows marked T: the same properties asserted against v0.5.23's bundle.

``calibration/v0.5.23/`` is unchanged since ``0c3dadea`` (its ``git diff`` from ``0c3dadea`` is
empty). Each test states a property the v0.5.24 tool must have (its passing counterpart is in
``tests/test_v0524_c1.py``) and is expected to FAIL here, for the stated reason; a ``control`` test
is expected to pass in both. Run outside ``tests/`` (not collected by CI), by
``scripts/run_tests_affinity.ps1 -Tests <this file>``; counts from its JUnit file. Synthetic data
only; no network.
"""

from __future__ import annotations

import contextlib
import csv
import hashlib
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
OLD = ROOT / "calibration" / "v0.5.23"
MODULES = ("c1", "common", "verdict", "run_c1", "effective", "budget")
PINNED = b"star,n\nA,4\nB,5\n"  # two rows
OTHER = b"star,n\nA,4\nB,5\nC,6\n"  # three rows, other valid bytes
COMMIT = "5" * 40


@pytest.fixture
def old(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    for name in MODULES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(OLD))
    monkeypatch.syspath_prepend(str(OLD / "compare"))
    yield {n: importlib.import_module(n) for n in ("run_c1", "effective", "budget", "common")}
    for name in MODULES:
        sys.modules.pop(name, None)


def _case(tmp_path: Path) -> tuple[Path, Path]:
    """A v0.5.23 config folder and a work folder as its fetch would leave them."""
    config, work = tmp_path / "config", tmp_path / "work"
    config.mkdir()
    reference = work / "reference"
    reference.mkdir(parents=True)
    (reference / "candidates_final.csv").write_bytes(PINNED)
    digest = hashlib.sha256(PINNED).hexdigest()
    sums = f"{digest}  candidates_final.csv\n".encode()
    (reference / "SHA256SUMS").write_bytes(sums)
    recorded = {"candidates_final.csv": digest, "SHA256SUMS": hashlib.sha256(sums).hexdigest()}
    fetch = {"tree_ok": True, "author_commit": COMMIT, "reference_files": recorded}
    (work / "fetch.json").write_text(json.dumps(fetch), encoding="utf-8")
    with open(config / "c1_manifest.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "check_line", "page", "printed_form", "expr", "scale", "predicate",
                    "printed_value", "note"])  # fmt: skip
        w.writerow(["C1-01", 1, 1, "2", "len(ROWS())", "1", "exact", "2", ""])
    pins = {"author_commit": COMMIT, "c1_expected_rows": 1}
    (config / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    return config, work


def _run(old, config, work) -> dict:
    assert old["run_c1"].main(["--config", str(config), "--work", str(work)]) == 0
    return json.loads((work / "results" / "c1.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- R3-2 (bytes checked vs evaluated)


def test_r3_2_the_value_comes_from_the_verified_bytes(old, tmp_path, monkeypatch):
    """A reader serving pinned bytes (the check), then other valid bytes (the evaluation), then
    pinned bytes (the provenance): value and digest must both come from the verified bytes."""
    config, work = _case(tmp_path)
    real = old["common"].read_bytes

    def other_when_evaluated(path, cap=old["common"].MAX_BYTES):
        if Path(path).name == "candidates_final.csv":
            return OTHER
        return real(path, cap)

    monkeypatch.setattr(old["common"], "read_bytes", other_when_evaluated)
    c1 = _run(old, config, work)
    prov = json.loads((work / "results" / "provenance.json").read_text(encoding="utf-8"))
    assert (
        prov["reference_files_read"]["candidates_final.csv"] == hashlib.sha256(PINNED).hexdigest()
    )
    assert c1["rows"][0]["value"] == 2 and c1["rows"][0]["status"] == "pass"


# ---------------------------------------------------------------- R3-1 (digest inventory)


@pytest.mark.parametrize(
    "edit",
    [
        pytest.param(lambda p: p["reference_files_read"].clear(), id="deleted_entry"),
        pytest.param(lambda p: p["inputs"].update({"pins.json": "0" * 64}), id="wrong_digest"),
        pytest.param(
            lambda p: p["reference_files_read"].update({"candidates_final.csv": None}),
            id="null",
        ),
    ],
)
def test_r3_1_a_provenance_gap_leaves_criterion_3_unmet(old, tmp_path, edit):
    config, work = _case(tmp_path)
    _run(old, config, work)
    path = work / "results" / "provenance.json"
    prov = json.loads(path.read_text(encoding="utf-8"))
    edit(prov)
    path.write_text(json.dumps(prov), encoding="utf-8")
    record = old["effective"].effective(work, "none")
    assert not record["criterion_3_met"] and record["outcome"] == "INCONCLUSIVE"


# ---------------------------------------------------------------- R3-3 (refusal before any run)


def test_r3_3_a_refusal_before_any_launch_is_not_run(old, tmp_path):
    record = old["effective"].effective(tmp_path / "never-created", "none")
    assert record["outcome"] == "not_run"


# ---------------------------------------------------------------- R3-4, R3-5, R3-7 (the launcher)

MARKER = "open('launched.txt', 'w').write('x')"


def _step(old, phase, tmp_path, inputs=(), reserve=0) -> bool:
    """Starts a step that writes a marker; True if it was launched."""
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    cwd = os.getcwd()
    os.chdir(work)
    try:
        old["budget"].run_step(phase, "compare", work, list(inputs), reserve,
                               [sys.executable, "-c", MARKER])  # fmt: skip
    finally:
        os.chdir(cwd)
    return (work / "launched.txt").exists()


def test_r3_4_a_torn_tail_is_kept_and_blocks_the_next_launch(old, tmp_path):
    phase = tmp_path / "phase"
    phase.mkdir()
    torn = b'{"kind": "start", "attempt": "a"}\n{"kind": "end", "att'
    (phase / "ledger.jsonl").write_bytes(torn)
    launched = _step(old, phase, tmp_path)
    assert not launched and (phase / "ledger.jsonl").read_bytes() == torn


def test_r3_5_a_start_above_the_disk_reservation_is_refused(old, tmp_path):
    """Disk used 0.79 GB of 1 GB; a step that must reserve 50 MB of disk would pass 0.8 GB."""
    phase = tmp_path / "phase"
    old["budget"].append(phase, {"kind": "start", "attempt": "a", "reserve_bytes": 0})
    old["budget"].append(phase, {"kind": "end", "attempt": "a", "cpu_seconds": 1.0,
                                 "disk_peak": 790_000_000, "bytes_received": 0})  # fmt: skip
    assert not _step(old, phase, tmp_path, reserve=50_000_000)


def test_r3_5_a_hung_job_with_a_child_is_ended_by_the_launcher(old, tmp_path):
    """A step that sleeps with a child of its own (a hang uses no CPU): the launcher must end the
    job, child included, before it finishes by itself."""
    phase, work = tmp_path / "phase", tmp_path / "work"
    work.mkdir()
    inner = "import time; time.sleep(5)"
    code = (
        "import subprocess, sys, time; "
        f"subprocess.Popen([sys.executable, '-c', {inner!r}]); time.sleep(5)"
    )
    old["budget"].run_step(phase, "compare", work, [], 0, [sys.executable, "-c", code])
    end = [e for e in old["budget"].entries(phase) if e.get("kind") == "end"][-1]
    assert end["stopped"], "the job ran to its end: nothing limits a step's time"


def test_r3_7_a_missing_pdf_fails_closed_without_a_download(old, tmp_path, monkeypatch):
    """The preprint is not where it should be: the step must fail, never try the network."""
    sys.path.insert(0, str(OLD))
    sys.modules.pop("fetch", None)
    fetch = importlib.import_module("fetch")
    calls = []

    def export(git_dir, commit, dest):
        dest.mkdir(parents=True)
        return {"files": {}, "skipped": []}

    def urlopen(url, timeout=None):
        calls.append(url)
        raise OSError("no network in tests")

    monkeypatch.setattr(fetch, "export_tree", export)
    monkeypatch.setattr(fetch, "git_dir_of", lambda repo: repo)
    pins = {
        "author_commit": COMMIT,
        "zenodo_url_template": "https://zenodo.org/records/{record}/files/{file}",
        "preprint": {
            "record": "1",
            "file": "p.pdf",
            "bytes": 3,
            "sha256": "0" * 64,
            "md5": "0" * 32,
        },
    }
    try:
        with contextlib.suppress(Exception):
            fetch.fetch(pins, tmp_path / "work", tmp_path, tmp_path / "absent.pdf", urlopen=urlopen)
    finally:
        sys.modules.pop("fetch", None)
    assert not calls, f"a download was attempted: {calls}"


@pytest.mark.skipif(os.name != "nt", reason="UNC paths are Windows paths")
def test_r3_7_a_remote_alternate_is_refused_before_launch(old, tmp_path):
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    info = repo / ".git" / "objects" / "info"
    info.mkdir(parents=True, exist_ok=True)
    (info / "alternates").write_text("\\\\remote-host\\share\\objects\n", encoding="ascii")
    assert not _step(old, tmp_path / "phase", tmp_path, inputs=[repo])


def test_r3_7_control_a_missing_object_fails_closed(old, tmp_path):
    """Control (charter, section 3, R3-7): kept from v0.5.23; passes before and after."""
    sys.path.insert(0, str(OLD))
    sys.modules.pop("fetch", None)
    fetch = importlib.import_module("fetch")
    repo = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    objs = fetch.Objects(fetch.git_dir_of(repo))
    try:
        with pytest.raises(fetch.FetchError, match="missing_object"):
            objs.get("1" * 40, "commit")
    finally:
        objs.close()
        sys.modules.pop("fetch", None)
