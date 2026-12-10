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
import time
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "calibration" / "v0.5.23"
SYNTH = BUNDLE / "synthetic"
NAMES = (
    "budget",
    "fetch",
    "common",
    "c1",
    "verdict",
    "run_c1",
    "effective",
    "build_repo",
    "check_rows",
    "check_bundle",
)


@pytest.fixture
def mods(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)  # the bundle must hold no bytecode
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE / "synthetic"))
    monkeypatch.syspath_prepend(str(BUNDLE / "revalidation"))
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


def test_a_commit_absent_from_the_cache_is_inconclusive(tmp_path, mods):
    """There is no network path for the tree: a cache without the pinned commit leaves the tree
    unverified, and C1 INCONCLUSIVE."""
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
    assert not rec["tree_ok"] and rec["tree_error"] == "missing_object"
    assert not hasattr(mods["fetch"], "fetch_commit")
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


def test_the_check_fails_when_a_blob_is_missing(tmp_path, mods):
    """Every blob of the pinned tree must be in the cache before (b2)."""
    repo = tmp_path / "repo"
    env = {**os.environ, **mods_env()}
    run = dict(cwd=repo, env=env, check=True, capture_output=True)
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], **run)
    sums = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=b"x", **run)
    lines = f"100644 blob {sums.stdout.decode().strip()}\tSHA256SUMS\n"
    lines += "100644 blob " + "3" * 40 + "\tdata.csv\n"  # an object the cache does not hold
    tree = subprocess.run(["git", "mktree", "--missing"], input=lines.encode(), **run)
    commit = (
        subprocess.run(["git", "commit-tree", tree.stdout.decode().strip(), "-m", "x"], **run)
        .stdout.decode()
        .strip()
    )
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert not mods["fetch"].check(pins, repo, SYNTH / "preprint.pdf")


def test_the_check_never_fetches_a_missing_blob_lazily(tmp_path, mods):
    """A cache configured as a partial clone whose promisor remote holds the missing blob: a
    plain ``git cat-file`` fetches it (the control), the check fails instead."""
    env = {**os.environ, **mods_env()}

    def git(cwd, *args, data=None):
        return subprocess.run(["git", *args], cwd=cwd, env=env, input=data, check=True,
                              capture_output=True).stdout.decode().strip()  # fmt: skip

    src = tmp_path / "src"
    src.mkdir()
    git(src, "init", "-q")
    blob = git(src, "hash-object", "-w", "--stdin", data=b"data\n")
    tree = git(src, "mktree", data=f"100644 blob {blob}\tdata.csv\n".encode())
    git(src, "update-ref", "refs/heads/main", git(src, "commit-tree", tree, "-m", "s"))
    git(src, "config", "uploadpack.allowFilter", "true")
    git(src, "config", "uploadpack.allowAnySHA1InWant", "true")

    def cache(name):
        repo = tmp_path / name
        repo.mkdir()
        git(repo, "init", "-q")
        sums = git(repo, "hash-object", "-w", "--stdin", data=b"x")
        lines = f"100644 blob {sums}\tSHA256SUMS\n100644 blob {blob}\tdata.csv\n"
        commit = git(repo, "commit-tree", git(repo, "mktree", "--missing", data=lines.encode()),
                     "-m", "x")  # fmt: skip
        git(repo, "config", "core.repositoryformatversion", "1")
        git(repo, "config", "extensions.partialclone", "origin")
        git(repo, "config", "remote.origin.url", src.resolve().as_uri())
        git(repo, "config", "remote.origin.promisor", "true")
        git(repo, "config", "protocol.file.allow", "always")
        return repo, commit

    control, _ = cache("control")
    try:
        fetched = git(control, "cat-file", "-p", blob)
    except subprocess.CalledProcessError:
        pytest.skip("this git cannot fetch lazily from a local promisor; the control fails")
    assert fetched == "data"  # lazy fetch works here
    repo, commit = cache("repo")
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert not mods["fetch"].check(pins, repo, SYNTH / "preprint.pdf")
    probe = subprocess.run(
        ["git", "cat-file", "-e", blob], cwd=repo, env={**env, "GIT_NO_LAZY_FETCH": "1"}
    )
    assert probe.returncode != 0  # nothing was fetched into the cache


def test_fetch_records_its_measurements(tmp_path, mods):
    _work, _config, record = _case(tmp_path, mods)
    assert record["python_cpu_seconds"] >= 0 and record["git_cpu_seconds"] >= 0
    assert record.get("git_cpu_unmeasured", 0) == 0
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
def test_an_unsafe_tree_stops_the_export_and_fails_the_check(tmp_path, mods, names):
    fetch = mods["fetch"]
    commit = _plumbing_repo(tmp_path / "repo", names)
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert not fetch.check(pins, tmp_path / "repo", SYNTH / "preprint.pdf")
    with pytest.raises(fetch.FetchError, match="unsafe_tree"):
        fetch.export_tree(tmp_path / "repo" / ".git", commit, tmp_path / "out")
    assert not (tmp_path / "out").exists()
    rec = fetch.fetch(pins, tmp_path / "work", tmp_path / "repo", None, urlopen=_no_network)
    assert not rec["tree_ok"] and rec["tree_error"] == "unsafe_tree"
    assert not (tmp_path / "work" / "reference").exists()


def test_a_safe_plumbing_tree_passes_the_check(tmp_path, mods):
    commit = _plumbing_repo(tmp_path / "repo", ["SHA256SUMS", "Data.csv", "notes (v1).txt"])
    pins = json.loads((SYNTH / "reproduced" / "pins.json").read_text(encoding="utf-8"))
    pins["author_commit"] = commit
    assert mods["fetch"].check(pins, tmp_path / "repo", SYNTH / "preprint.pdf")


def test_the_comparator_never_overwrites_results(tmp_path, mods):
    work, config, _ = _case(tmp_path, mods)
    _compare(mods, config, work)
    before = {p.name: p.read_bytes() for p in (work / "results").iterdir()}
    assert mods["run_c1"].main(["--config", str(config), "--work", str(work)]) == 3
    assert {p.name: p.read_bytes() for p in (work / "results").iterdir()} == before


def test_a_malformed_sha256sums_is_inconclusive(tmp_path, mods):
    tree = tmp_path / "tree"
    shutil.copytree(SYNTH / "tree", tree)
    with open(tree / "SHA256SUMS", "ab") as f:
        f.write(b"not-a-digest  other.csv\n")
    work, config, _ = _case(tmp_path, mods, tree=tree)
    out = _compare(mods, config, work)[0]
    assert out["verdicts"]["C1"]["verdict"] == "INCONCLUSIVE"
    assert out["comparator_errors"] == {"integrity": "sums_malformed"}


def test_author_sums_counts_malformed_and_duplicate_lines(mods):
    d, e = "a" * 64, "b" * 64
    text = f"{e}  x.csv\n{d}  x.csv\n{d}  y.csv\nzz  y\nonly\n\n"
    sums, bad, dup = mods["run_c1"].author_sums(text)
    assert sums == {"y.csv": d} and bad == 2 and dup == {"x.csv"}


def test_a_path_listed_twice_is_never_a_pin_failure(tmp_path, mods):
    """The first line disagrees with the pinned file, the second agrees: no defect, INCONCLUSIVE."""
    tree = tmp_path / "tree"
    shutil.copytree(SYNTH / "tree", tree)
    with open(tree / "SHA256SUMS", "ab") as f:
        f.write(b"0" * 64 + b"  candidates_final.csv\n")
    work, config, _ = _case(tmp_path, mods, tree=tree)
    out = _compare(mods, config, work)[0]
    v = out["verdicts"]["C1"]
    assert v["verdict"] == "INCONCLUSIVE" and v["pin_failures"] == 0 and v["not_compared"] == 1
    assert out["comparator_errors"] == {"integrity": "sums_malformed"}


def test_checksum_bytes_must_be_the_pinned_ones(tmp_path, mods):
    ref = tmp_path / "ref"
    ref.mkdir()
    (ref / "SHA256SUMS").write_bytes(b"x")
    good = {"SHA256SUMS": hashlib.sha256(b"x").hexdigest()}
    assert mods["run_c1"].read_sums(ref, good) == ("x", None)
    assert mods["run_c1"].read_sums(ref, {"SHA256SUMS": "0" * 64}) == ("", "sums_changed")
    assert mods["run_c1"].read_sums(tmp_path, good) == ("", "sums_unreadable")


def test_integrity_counts_every_comparison(mods):
    d, e = "a" * 64, "b" * 64
    out = mods["run_c1"].integrity_of(
        ["x", "y", "z", "w"],
        {"x": d, "y": d, "z": d},
        {
            "x": d,
            "y": e,
            "w": d,
        },
    )
    assert out == {"checked": 2, "total": 4, "pin_failures": 1, "unlisted": 1, "not_compared": 1}


def test_an_interrupted_comparator_leaves_no_results_folder(tmp_path, mods, monkeypatch):
    work, config, _ = _case(tmp_path, mods)
    real = mods["run_c1"].write

    def disk_full(folder, name, data):
        if name == "provenance.json":
            raise OSError("synthetic disk full")
        real(folder, name, data)

    monkeypatch.setattr(mods["run_c1"], "write", disk_full)
    with pytest.raises(OSError):
        mods["run_c1"].main(["--config", str(config), "--work", str(work)])
    assert not (work / "results").exists() and (work / "results.partial").is_dir()
    eff = mods["effective"].effective(work, "disk_full")
    assert eff["outcome"] == "INCONCLUSIVE" and eff["output_emitted"]
    assert not eff["files_final"] and not eff["criterion_3_met"]
    assert not eff["rerun_eligible"]  # output was emitted: no rerun
    assert eff["disclosure"] == mods["verdict"].DISCLOSURE


def test_the_effective_outcome(tmp_path, mods):
    eff = mods["effective"]
    # nothing emitted: the rerun is eligible only for a Refute-side terminal cause
    empty = tmp_path / "empty"
    empty.mkdir()
    assert eff.effective(empty, "process_killed")["rerun_eligible"]
    assert eff.effective(empty, "machine_restarted")["rerun_eligible"]
    for cause in ("other", "none", "cap_reached"):
        assert not eff.effective(empty, cause)["rerun_eligible"]
    with pytest.raises(ValueError):
        eff.effective(empty, "anything")
    # a work folder never created: the record is still written, through the command line
    out = tmp_path / "sealed" / "run-1-effective.json"
    never = str(tmp_path / "never")
    assert eff.main(["--work", never, "--cause", "process_killed", "--out", str(out)]) == 0
    rec = json.loads(out.read_text(encoding="utf-8"))
    assert rec["rerun_eligible"] and not rec["work_folder_exists"]
    assert rec["outcome"] == "INCONCLUSIVE" and rec["disclosure"] == mods["verdict"].DISCLOSURE
    with pytest.raises(FileExistsError):
        eff.main(["--work", never, "--cause", "none", "--out", str(out)])
    # complete: the comparator's verdict, criterion 3 met
    work, config, _ = _case(tmp_path, mods)
    _compare(mods, config, work)
    rec = eff.effective(work, "none")
    assert rec["outcome"] == "REPRODUCED" and rec["files_final"] and rec["criterion_3_met"]
    prov_path = work / "results" / "provenance.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8"))
    assert prov["reference_files_read"]
    first = sorted(prov["reference_files_read"])[0]
    prov["reference_files_read"][first] = None  # a file read whose digest is missing
    original = prov_path.read_bytes()
    prov_path.write_text(json.dumps(prov), encoding="utf-8")
    rec = eff.effective(work, "none")
    assert rec["files_final"] and not rec["criterion_3_met"]
    prov_path.write_bytes(original)
    # an output changed after provenance: not final
    target = work / "results" / "integrity.json"
    target.write_bytes(target.read_bytes() + b" ")
    assert eff.effective(work, "none")["outcome"] == "INCONCLUSIVE"


def test_final_files_without_the_rows_do_not_meet_criterion_3(tmp_path, mods):
    """The tree vanished after the checks: the files are final, the outcome INCONCLUSIVE, and
    criterion 3 is not met (no row records, an unreadable input)."""
    work, config, _ = _case(tmp_path, mods)
    reference = work / "reference"
    for dirpath, _dirs, names in os.walk(reference):
        os.chmod(dirpath, stat.S_IREAD | stat.S_IWRITE | stat.S_IEXEC)
        for name in names:
            os.chmod(Path(dirpath) / name, stat.S_IREAD | stat.S_IWRITE)
    shutil.rmtree(reference)
    _compare(mods, config, work)
    rec = mods["effective"].effective(work, "none")
    assert rec["files_final"] and rec["outcome"] == "INCONCLUSIVE"
    assert not rec["criterion_3_met"]


def _ledger(phase: Path, *entries) -> None:
    phase.mkdir(parents=True, exist_ok=True)
    with open(phase / "ledger.jsonl", "a", encoding="utf-8") as f:
        for e in entries:
            f.write((e if isinstance(e, str) else json.dumps(e)) + "\n")


def test_the_launcher_refuses_at_a_cap_and_runs_nothing(tmp_path, mods):
    budget = mods["budget"]
    phase = tmp_path / "phase"
    end = {"kind": "end", "attempt": "a", "exit_code": 0, "disk_peak": 0, "bytes_received": 0}
    start = {"kind": "start", "attempt": "a", "reserve_bytes": 0}
    _ledger(phase, start, {**end, "cpu_seconds": 2900})
    assert budget.refusal(phase) == "cap_cpu_seconds"
    marker = tmp_path / "ran"
    cmd = [sys.executable, "-c", f"open({str(marker)!r}, 'w').close()"]
    args = ["--phase", str(phase), "--step", "x", "--work", str(tmp_path / "w"), "--", *cmd]
    assert budget.main(args) == 3 and not marker.exists()


def test_the_launcher_refuses_a_third_execution(tmp_path, mods):
    budget = mods["budget"]
    phase = tmp_path / "phase"
    start = {"kind": "start", "step": "fetch", "reserve_bytes": 0}
    _ledger(phase, {**start, "attempt": "a"})
    assert budget.refusal(phase, step="fetch") is None
    _ledger(phase, {**start, "attempt": "b"})
    assert budget.refusal(phase, step="fetch") == "cap_executions"


def test_the_launcher_counts_reservations_and_unended_attempts(tmp_path, mods):
    budget = mods["budget"]
    phase = tmp_path / "phase"
    assert budget.refusal(phase, reserve_bytes=160_000_000) == "cap_bytes_received"
    # a start with no end (a machine restart): its last progress plus one interval on every CPU
    _ledger(
        phase,
        {"kind": "start", "attempt": "a", "reserve_bytes": 156395},
        {"kind": "progress", "attempt": "a", "cpu_seconds": 10.0, "disk_peak": 123},
        '{"kind": "progress", "attem',  # a line cut by the restart
    )
    used = budget.usage(phase)
    assert used["cpu_seconds"] == 10.0 + 2 * budget.PROGRESS_EVERY * budget.cpus_allowed()
    assert used["bytes_received"] == 156395 and used["disk_bytes"] >= 123


def test_the_launcher_measures_a_step_from_outside(tmp_path, mods):
    budget = mods["budget"]
    phase = tmp_path / "phase"
    work = phase / "run-1"
    code = f"import os; os.makedirs({str(work)!r}); sum(range(10**6))"
    args = ["--phase", str(phase), "--step", "s", "--work", str(work), "--reserve-bytes", "7"]
    assert budget.main([*args, "--", sys.executable, "-c", code]) == 0
    lines = [json.loads(x) for x in (phase / "ledger.jsonl").read_text().splitlines()]
    assert [x["kind"] for x in lines] == ["start", "end"]
    end = lines[-1]
    assert end["exit_code"] == 0 and not end["stopped"] and end["cpu_seconds"] > 0
    assert end["bytes_received"] == 7  # no fetch.json: the reserved bound counts


def _alive(pid: int) -> bool:
    import ctypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = ctypes.c_void_p
    handle = k32.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    if not handle:
        return False
    try:
        return k32.WaitForSingleObject(ctypes.c_void_p(handle), 0) != 0
    finally:
        k32.CloseHandle(ctypes.c_void_p(handle))


@pytest.mark.skipif(os.name != "nt", reason="kill-on-close is a Windows Job Object limit")
def test_a_killed_launcher_takes_its_step_with_it(tmp_path, mods):
    phase = tmp_path / "phase"
    pidfile = tmp_path / "child.pid"
    child = f"import os, time; open({str(pidfile)!r}, 'w').write(str(os.getpid())); time.sleep(60)"
    launch = (
        f"import sys; sys.path.insert(0, {str(BUNDLE)!r}); import budget; "
        f"sys.exit(budget.main(['--phase', {str(phase)!r}, '--step', 's', '--work', "
        f"{str(phase / 'w')!r}, '--', {sys.executable!r}, '-c', {child!r}]))"
    )
    launcher = subprocess.Popen([sys.executable, "-I", "-B", "-c", launch])
    try:
        for _ in range(200):
            if pidfile.exists() and pidfile.read_text():
                break
            time.sleep(0.05)
        pid = int(pidfile.read_text())
        assert _alive(pid)
    finally:
        launcher.kill()  # this test's own launcher, by its handle
        launcher.wait()
    for _ in range(100):
        if not _alive(pid):
            break
        time.sleep(0.05)
    assert not _alive(pid)
    kinds = [json.loads(x)["kind"] for x in (phase / "ledger.jsonl").read_text().splitlines()]
    assert kinds[0] == "start" and "end" not in kinds  # counted by its bound


@pytest.mark.skipif(os.name != "nt", reason="the stop during a step uses a Windows Job Object")
def test_the_launcher_stops_a_step_at_the_cpu_allowance(tmp_path, mods, monkeypatch):
    budget = mods["budget"]
    monkeypatch.setattr(budget, "CAPS", {**budget.CAPS, "cpu_seconds": 1.0})
    phase = tmp_path / "phase"
    cmd = [sys.executable, "-c", "while True: pass"]
    args = ["--phase", str(phase), "--step", "s", "--work", str(phase / "w"), "--", *cmd]
    assert budget.main(args) == 97
    end = [json.loads(x) for x in (phase / "ledger.jsonl").read_text().splitlines()][-1]
    assert end["stopped"] and end["cpu_seconds"] >= 0.8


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
    files = [BUNDLE / "compare" / n for n in ("c1.py", "common.py", "verdict.py", "run_c1.py")]
    files += [BUNDLE / "compare" / "effective.py"]
    for path in files:
        name = path.name
        text = path.read_text(encoding="utf-8")
        assert not re.search(
            r"^\s*(import|from)\s+(socket|urllib|http|subprocess|ssl)\b", text, re.M
        ), name
    # the launcher starts the step's process and nothing on a network
    text = (BUNDLE / "budget.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+(socket|urllib|http|ssl)\b", text, re.M)


def test_the_disclosure_is_open_v0523_s_text(mods):
    body = (ROOT / "docs" / "validation" / "v0.5.23" / "open-v0523-body.md").read_text(
        encoding="utf-8"
    )
    assert f'the disclosure "{mods["verdict"].DISCLOSURE}"' in body


def test_every_v0523_report_carries_the_disclosure(mods):
    """OPEN-V0523, item 0, branch (a): the report and any limits report carry the disclosure."""
    reports = [
        p
        for p in (ROOT / "docs").rglob("*.md")
        if "v0.5.23" in p.relative_to(ROOT).as_posix()
        and re.search(r"report|limits|close|gate", p.name)
    ]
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
    regenerated, recorded = (copy / "claim.yaml").read_bytes(), (BUNDLE / "claim.yaml").read_bytes()
    if os.name == "nt":
        assert regenerated == recorded
    # gen_claim.py orders each folder's files by ``Path``, which is case-insensitive on Windows,
    # where the recorded claim was written, and case-sensitive elsewhere (README.md sorts first on
    # Linux): elsewhere, the same claim with the same attachments, in any order (block IE)
    new, old = yaml.safe_load(regenerated), yaml.safe_load(recorded)
    key = lambda a: (a["path"], a["role"])  # noqa: E731
    assert sorted(new.pop("attachments"), key=key) == sorted(old.pop("attachments"), key=key)
    assert new == old


def test_bundle_holds_no_bytecode():
    assert not [p for p in BUNDLE.rglob("*") if p.suffix == ".pyc" or p.name == "__pycache__"]


# ------------------------------------------------------------------ the revalidation's conditions

PAGES = (
    "===== PAGE 1 =====\nand the rules keep 99.6% of these, with five neighbours, differ by "
    "0.17 (0.04 to 0.39 over the range\n"
)
HEADER = "id,check_line,page,printed_form,expr,scale,predicate,printed_value,note\n"
ROWS = {
    "C1-23": "1,1,and the rules keep 99.6% of these,NEVER_READ,100,round:1,99.6,",
    "C1-12": "2,1,with five neighbours,NEVER_READ,1,exact,5,",
    "C1-49": '3,1,(0.04 to 0.39 over,NEVER_READ,1,range:0.04:0.39,"[0.04, 0.39]",',
}
SCRIPT = 'check("keep", 0.996, x)\ncheck("n", 5, y)\ncheck("v", True, z)\n'


def _revalidate(tmp_path, mods, rows=None, script=SCRIPT) -> int:
    (tmp_path / "pages.txt").write_text(PAGES, encoding="utf-8")
    body = "".join(f"{k},{v}\n" for k, v in (rows or ROWS).items())
    (tmp_path / "m.csv").write_text(HEADER + body, encoding="utf-8")
    (tmp_path / "s.py").write_text(script, encoding="utf-8")
    args = [str(tmp_path / n) for n in ("pages.txt", "m.csv", "s.py", "out.csv")]
    return mods["check_rows"].main(args)


def test_the_revalidation_accepts_the_scaled_literal_and_the_word(tmp_path, mods):
    assert _revalidate(tmp_path, mods) == 0


@pytest.mark.parametrize(
    "rows, script",
    [
        ({**ROWS, "C1-23": ROWS["C1-23"].replace(",100,", ",1,")}, SCRIPT),  # wrong scale
        (ROWS, SCRIPT.replace("5, y", "6, y")),  # wrong literal
        ({**ROWS, "C1-12": ROWS["C1-12"].replace("2,1,", "2,2,", 1)}, SCRIPT),  # wrong page
        ({**ROWS, "C1-12": ROWS["C1-12"].replace("five", "four")}, SCRIPT),  # word not there
        ({**ROWS, "C1-49": ROWS["C1-49"].replace(",1,range", ",100,range")}, SCRIPT),  # scale
        ({**ROWS, "C1-49": ROWS["C1-49"].replace("range:0.04", "range:-0.04")}, SCRIPT),  # sign
        (
            {**ROWS, "C1-23": ROWS["C1-23"].replace(",99.6,", ",-99.6,")},
            SCRIPT.replace("0.996", "-0.996"),
        ),  # a negative value whose minus is not written
    ],
)
def test_the_revalidation_leaves_a_mutated_row_unresolved(tmp_path, mods, rows, script):
    assert _revalidate(tmp_path, mods, rows, script) == 1


# ------------------------------------------------------------------ the bundle check (section 8)


def test_the_bundle_check(tmp_path, mods):
    root = tmp_path / "repo"
    folder = root / "calibration" / "v0.5.23"
    folder.mkdir(parents=True)
    (folder / "a.txt").write_bytes(b"one\ntwo\n")
    (folder / "claim.yaml").write_text(
        "attachments:\n- {path: a.txt, role: x}\n- {path: claim.yaml, role: claim}\n",
        encoding="utf-8",
        newline="\n",
    )
    env = {**os.environ, **mods_env()}
    run = dict(cwd=root, env=env, check=True, capture_output=True)
    subprocess.run(["git", "init", "-q"], **run)
    subprocess.run(["git", "-c", "core.autocrlf=false", "add", "-A"], **run)
    subprocess.run(["git", "commit", "-q", "-m", "x"], **run)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], **run).stdout.decode().strip()
    check = mods["check_bundle"]
    assert check.problems(root, commit) == []
    (folder / "LOCK_HISTORY.md").write_text("x", encoding="utf-8")  # written by the lock
    (folder / "claim.lock.json").write_text("{}", encoding="utf-8")
    assert check.problems(root, commit) == []
    (folder / "a.txt").write_bytes(b"one\r\ntwo\r\n")  # a line-ending change
    assert check.problems(root, commit) == ["bytes:a.txt"]
    (folder / "a.txt").write_bytes(b"one\ntwo\n")
    (folder / "b.txt").write_bytes(b"new")  # a file left out of the claim
    assert check.problems(root, commit) == ["disk_vs_attachments"]
