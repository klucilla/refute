"""v0.5.23 C1 bundle: the fetch (N1), the tree export, the comparator and the verdict.

Synthetic data only: nothing reads a real author file or the network. Git runs only on
temporary repositories built from the synthetic tree.
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "calibration" / "v0.5.23"
SYNTH = BUNDLE / "synthetic"
NAMES = ("fetch", "common", "c1", "verdict", "run_c1", "build_repo")


@pytest.fixture
def mods(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)  # the bundle must hold no bytecode
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE / "synthetic"))
    monkeypatch.syspath_prepend(str(BUNDLE / "compare"))
    monkeypatch.syspath_prepend(str(BUNDLE))
    loaded = {name: importlib.import_module(name) for name in NAMES}
    yield loaded
    for name in NAMES:
        sys.modules.pop(name, None)


def _entry(name: str, data: bytes) -> dict:
    return {
        "name": name,
        "url": f"https://example.invalid/{name}",
        "bytes": len(data),
        "md5": hashlib.md5(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


# ------------------------------------------------------------------ N1


def test_n1_a_later_failure_keeps_the_verified_file_and_its_record(tmp_path, mods):
    """v0.5.22 finding N1: the first file downloads and verifies, the next download fails. The
    verified file and its size, MD5 and SHA-256 must stay on disk and in the record."""
    fetch = mods["fetch"]
    first = b"%PDF-1.5 synthetic first file\n"
    entries = [_entry("first.pdf", first), _entry("second.bin", b"x" * 64)]
    calls = []

    def opener(url, timeout):
        calls.append(url)
        if url.endswith("first.pdf"):
            return contextlib.closing(io.BytesIO(first))
        raise OSError("synthetic network failure")

    dest, record_path = tmp_path / "dl", tmp_path / "fetch.json"
    try:
        fetch.download_files(entries, dest, record_path, urlopen=opener)
    except OSError:
        pass  # the BEFORE behaviour; the record must exist all the same
    assert (dest / "first.pdf").read_bytes() == first
    saved = json.loads(record_path.read_text(encoding="utf-8"))
    files = {f["name"]: f for f in saved["files"]}
    assert files["first.pdf"]["status"] == "verified"
    assert files["first.pdf"]["bytes"] == len(first)
    assert files["first.pdf"]["md5"] == hashlib.md5(first).hexdigest()
    assert files["first.pdf"]["sha256"] == hashlib.sha256(first).hexdigest()
    assert files["second.bin"]["status"] == "failed"
    assert not (dest / "second.bin").exists()
    # a second attempt keeps the verified file and downloads only the missing one
    calls.clear()
    fetch.download_files(entries, dest, record_path, urlopen=opener)
    assert calls == ["https://example.invalid/second.bin"]
    files = {f["name"]: f for f in json.loads(record_path.read_text(encoding="utf-8"))["files"]}
    assert files["first.pdf"]["status"] == "cached_verified"
    assert (dest / "first.pdf").read_bytes() == first


# ------------------------------------------------------------------ synthetic end to end


def _no_network(url, timeout):
    raise AssertionError("the tests never reach the network")


def _case(tmp_path, mods, case="reproduced", tree=None, pins=None):
    """Builds the synthetic repository, fetches from it (no network) and runs the comparator.
    Returns (work, verdict, results folder)."""
    repo = tmp_path / "repo"
    commit = mods["build_repo"].build(repo, tree)
    config = SYNTH / case
    if pins is not None or tree is not None:
        data = json.loads((config / "pins.json").read_text(encoding="utf-8"))
        data["author_commit"] = commit
        data.update(pins or {})
        config = tmp_path / "config"
        config.mkdir()
        shutil.copyfile(SYNTH / case / "c1_manifest.csv", config / "c1_manifest.csv")
        (config / "pins.json").write_text(json.dumps(data), encoding="utf-8")
    pins_data = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    assert pins_data["author_commit"] == commit
    work = tmp_path / "work"
    record = mods["fetch"].fetch(pins_data, work, repo, SYNTH / "preprint.pdf", urlopen=_no_network)
    return work, config, record


def _compare(mods, config, work):
    assert mods["run_c1"].main(["--config", str(config), "--work", str(work)]) == 0
    results = work / "results"
    return json.loads((results / "verdicts.json").read_text(encoding="utf-8")), results


def test_synthetic_commit_is_the_pinned_one(tmp_path, mods):
    for case in ("reproduced", "not-reproduced"):
        pins = json.loads((SYNTH / case / "pins.json").read_text(encoding="utf-8"))
        assert mods["build_repo"].build(tmp_path / case) == pins["author_commit"]


def test_synthetic_reproduced(tmp_path, mods):
    work, config, record = _case(tmp_path, mods)
    assert record["tree_ok"] and record["downloads_ok"] and record["tree_source"] == "cached_repo"
    assert {f["status"] for f in record["files"]} == {"cached_verified"}
    pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    assert mods["fetch"].verify(pins, work)
    out, results = _compare(mods, config, work)
    v = out["verdicts"]["C1"]
    assert v["verdict"] == "REPRODUCED"
    assert (v["expected"], v["completed"], v["failed"]) == (7, 7, 0)
    # s1 and candidates_final.csv are listed in SHA256SUMS; s9 is not
    assert (v["integrity_checked"], v["integrity_total"], v["unlisted"], v["pin_failures"]) == (
        2,
        3,
        1,
        0,
    )
    assert v["disclosure"] == mods["verdict"].DISCLOSURE
    prov = json.loads((results / "provenance.json").read_text(encoding="utf-8"))
    for name in ("c1.json", "integrity.json", "verdicts.json"):
        assert prov["outputs"][name] == hashlib.sha256((results / name).read_bytes()).hexdigest()
    assert set(prov["reference_files_read"]) == {
        "candidates_final.csv",
        "selection/out/s1_summary.json",
        "selection/out/s9_summary.json",
    }
    assert prov["disclosure"] == mods["verdict"].DISCLOSURE


def test_synthetic_not_reproduced(tmp_path, mods):
    work, config, _ = _case(tmp_path, mods, "not-reproduced")
    v = _compare(mods, config, work)[0]["verdicts"]["C1"]
    assert v["verdict"] == "NOT_REPRODUCED"
    assert (v["completed"], v["failed"]) == (7, 1)


def test_a_pin_failure_is_not_reproducible(tmp_path, mods):
    tree = tmp_path / "tree"
    shutil.copytree(SYNTH / "tree", tree)
    (tree / "candidates_final.csv").write_bytes(
        b"system,n_bodies\nS1,7\nS1,7\nS2,5\nS3,4\nS4,4\nS6,4\n"
    )
    work, config, _ = _case(tmp_path, mods, tree=tree)
    v = _compare(mods, config, work)[0]["verdicts"]["C1"]
    assert v["verdict"] == "NOT_REPRODUCIBLE" and v["pin_failures"] == 1


def test_a_reference_changed_after_the_fetch_is_inconclusive(tmp_path, mods):
    work, config, _ = _case(tmp_path, mods)
    target = work / "reference" / "selection" / "out" / "s9_summary.json"
    os.chmod(target, stat.S_IREAD | stat.S_IWRITE)
    target.write_bytes(target.read_bytes() + b" ")
    out, _ = _compare(mods, config, work)
    assert out["verdicts"]["C1"]["verdict"] == "INCONCLUSIVE"
    assert out["comparator_errors"] == {"fetch": "reference_changed"}


def test_a_commit_absent_from_the_cache_and_a_failed_fetch_are_inconclusive(
    tmp_path, mods, monkeypatch
):
    def failed_fetch(url, commit, git_dir):
        raise OSError("no network in tests")

    monkeypatch.setattr(mods["fetch"], "fetch_commit", failed_fetch)
    mods["build_repo"].build(tmp_path / "repo")
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = "1" * 40
    config = tmp_path / "config"
    config.mkdir()
    shutil.copyfile(SYNTH / "reproduced" / "c1_manifest.csv", config / "c1_manifest.csv")
    (config / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    work = tmp_path / "work"
    rec = mods["fetch"].fetch(
        pins, work, tmp_path / "repo", SYNTH / "preprint.pdf", urlopen=_no_network
    )
    assert not rec["tree_ok"] and rec["cached_repo_error"] == "missing_object"
    assert rec["tree_error"] == "OSError"
    assert not (work / "reference").exists()
    out = _compare(mods, config, work)[0]
    v = out["verdicts"]["C1"]
    assert v["verdict"] == "INCONCLUSIVE" and v["completed"] == 0
    assert out["comparator_errors"] == {"fetch": "tree_not_verified"}


def test_verify_fails_on_a_changed_preprint(tmp_path, mods):
    work, config, _ = _case(tmp_path, mods)
    pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    pdf = work / "pdf" / "preprint.pdf"
    pdf.write_bytes(pdf.read_bytes() + b"x")
    assert not mods["fetch"].verify(pins, work)


def test_the_hash_only_check(tmp_path, mods):
    fetch = mods["fetch"]
    mods["build_repo"].build(tmp_path / "repo")
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    assert fetch.check(pins, tmp_path / "repo", SYNTH / "preprint.pdf")
    bad_pdf = tmp_path / "bad.pdf"
    bad_pdf.write_bytes((SYNTH / "preprint.pdf").read_bytes() + b"x")
    assert not fetch.check(pins, tmp_path / "repo", bad_pdf)
    assert not fetch.check(
        {**pins, "author_commit": "2" * 40}, tmp_path / "repo", SYNTH / "preprint.pdf"
    )


def test_fetch_records_its_measurements(tmp_path, mods):
    _work, _config, record = _case(tmp_path, mods)
    assert record["python_cpu_seconds"] >= 0 and record["git_wall_seconds"] > 0
    assert record["work_bytes"] > 0 and record["bytes_received"] == 0


def _plumbing_repo(path: Path, names: list[str]) -> str:
    """A repository whose one commit holds ``names`` (built with plumbing, so that names a
    Windows working tree cannot hold, such as a case collision, can still be committed)."""
    env = {**os.environ, **mods_env()}
    run = dict(cwd=path, env=env, check=True, capture_output=True)
    path.mkdir()
    subprocess.run(["git", "init", "-q"], **run)
    lines = []
    for name in names:
        oid = (
            subprocess.run(["git", "hash-object", "-w", "--stdin"], input=name.encode(), **run)
            .stdout.decode()
            .strip()
        )
        lines.append(f"100644 blob {oid}\t{name}\n")
    tree = subprocess.run(["git", "mktree"], input="".join(lines).encode(), **run)
    tree_oid = tree.stdout.decode().strip()
    out = subprocess.run(["git", "commit-tree", tree_oid, "-m", "x"], **run)
    return out.stdout.decode().strip()


def mods_env() -> dict:
    return {
        "GIT_AUTHOR_NAME": "synthetic",
        "GIT_AUTHOR_EMAIL": "synthetic@example.invalid",
        "GIT_AUTHOR_DATE": "2026-12-10T00:00:00+0000",
        "GIT_COMMITTER_NAME": "synthetic",
        "GIT_COMMITTER_EMAIL": "synthetic@example.invalid",
        "GIT_COMMITTER_DATE": "2026-12-10T00:00:00+0000",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
    }


@pytest.mark.parametrize(
    "names",
    [
        ["SHA256SUMS", "Data.csv", "data.csv"],  # equal up to case
        ["SHA256SUMS", "aux.txt"],  # a Windows device name
        ["SHA256SUMS", "trailing."],  # a trailing dot
    ],
)
def test_an_unsafe_tree_stops_the_export_and_fails_the_check(tmp_path, mods, monkeypatch, names):
    fetch = mods["fetch"]
    commit = _plumbing_repo(tmp_path / "repo", names)
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert not fetch.check(pins, tmp_path / "repo", SYNTH / "preprint.pdf")
    with pytest.raises(fetch.FetchError, match="unsafe_tree"):
        fetch.export_tree(tmp_path / "repo" / ".git", commit, tmp_path / "out")
    assert not (tmp_path / "out").exists()

    def failed_fetch(url, commit, git_dir):
        raise OSError("no network in tests")

    monkeypatch.setattr(fetch, "fetch_commit", failed_fetch)
    rec = fetch.fetch(pins, tmp_path / "work", tmp_path / "repo", None, urlopen=_no_network)
    assert not rec["tree_ok"] and rec["cached_repo_error"] == "unsafe_tree"
    assert not (tmp_path / "work" / "reference").exists()


def test_a_safe_plumbing_tree_passes_the_check(tmp_path, mods):
    commit = _plumbing_repo(tmp_path / "repo", ["SHA256SUMS", "Data.csv", "notes (v1).txt"])
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert mods["fetch"].check(pins, tmp_path / "repo", SYNTH / "preprint.pdf")


def test_the_comparator_never_overwrites_results(tmp_path, mods):
    work, config, _ = _case(tmp_path, mods)
    _compare(mods, config, work)
    with pytest.raises(FileExistsError):
        mods["run_c1"].main(["--config", str(config), "--work", str(work)])


# ------------------------------------------------------------------ the frozen bundle


def test_manifest_is_the_revalidated_block_ga_manifest():
    data = (BUNDLE / "c1_manifest.csv").read_bytes()
    assert hashlib.sha256(data).hexdigest() == (
        "c3b4a925793d7160de15ce38707ad049acae32c442ba46138633434cf5e7a9be"
    )
    import csv

    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    assert [r["id"] for r in rows] == [f"C1-{i:02d}" for i in range(1, 55)]
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert pins["c1_expected_rows"] == 54


def test_revalidation_record_covers_every_row_unchanged():
    import csv

    rec = list(csv.DictReader(open(BUNDLE / "revalidation" / "revalidation.csv", encoding="utf-8")))
    assert [r["id"] for r in rec] == [f"C1-{i:02d}" for i in range(1, 55)]
    assert {r["outcome"] for r in rec} == {"unchanged"}


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_reused_comparator_files_are_the_580e7ca4_blobs():
    assert _blob_id((BUNDLE / "compare" / "c1.py").read_bytes()) == (
        "2db61b98218ac084bfa5d659d841575e7dade5ad"
    )
    assert _blob_id((BUNDLE / "compare" / "common.py").read_bytes()) == (
        "038da7d448b24c6a3e887e7479f498c0c4d8c18a"
    )


def test_the_comparator_imports_no_network_or_process_module():
    for name in ("c1.py", "common.py", "verdict.py", "run_c1.py"):
        text = (BUNDLE / "compare" / name).read_text(encoding="utf-8")
        assert not re.search(
            r"^\s*(import|from)\s+(socket|urllib|http|subprocess|ssl)\b", text, re.M
        ), name


def test_the_disclosure_is_open_v0523_s_text(mods):
    body = (ROOT / "docs" / "validation" / "v0.5.23" / "open-v0523-body.md").read_text(
        encoding="utf-8"
    )
    assert f'the disclosure "{mods["verdict"].DISCLOSURE}"' in body


def test_every_v0523_report_carries_the_disclosure(mods):
    """OPEN-V0523, item 0, branch (a): the report and any limits report carry the disclosure."""
    reports = list((ROOT / "docs" / "reports").glob("v0.5.23*.md"))
    reports += list((ROOT / "docs" / "validation" / "v0.5.23").glob("*report*.md"))
    for path in reports:
        assert mods["verdict"].DISCLOSURE in path.read_text(encoding="utf-8"), path.name
    plan = (ROOT / "docs" / "plans" / "v0.5.23-lock-spec.md").read_text(encoding="utf-8")
    assert "the author's files were read before the lock" in plan


def test_revalidation_readme_states_its_inputs():
    text = (BUNDLE / "revalidation" / "README.md").read_text(encoding="utf-8")
    manifest = hashlib.sha256((BUNDLE / "c1_manifest.csv").read_bytes()).hexdigest()
    assert manifest in text
    assert "be6b4e87209f729b81c9a9a545186ff70fc70268" in text  # check_paper_numbers.py at the pin
    assert "54 rows, all `unchanged`" in text


def test_lock_spec_copy_is_the_plan():
    assert (BUNDLE / "lock-spec.md").read_bytes() == (
        ROOT / "docs" / "plans" / "v0.5.23-lock-spec.md"
    ).read_bytes()


def test_claim_is_generated_from_the_bundle(tmp_path):
    copy = tmp_path / "bundle"
    shutil.copytree(BUNDLE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    (copy / "claim.yaml").unlink()
    subprocess.run(
        [sys.executable, "-I", "-B", str(copy / "gen_claim.py"), str(copy)],
        check=True,
        capture_output=True,
    )
    assert (copy / "claim.yaml").read_bytes() == (BUNDLE / "claim.yaml").read_bytes()


def test_bundle_holds_no_bytecode():
    assert not [p for p in BUNDLE.rglob("*") if p.suffix == ".pyc" or p.name == "__pycache__"]
