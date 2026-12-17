"""G1 to G3, the three findings that stopped the lock of v0.5.25, as assertions of the right
behaviour (charter of v0.5.26, section 5.6).

The seven cases are those of ``docs/validation/v0.5.25/freeze-review/reproduce_g1_g2_g3.py``, each
on both bundles, with one body and the same assertions. On ``calibration/v0.5.25/``, which is never
edited, the assertion fails: that is the finding, and ``xfail`` is strict, so a case that passed
there would fail the suite. With ``--runxfail`` the JUnit file shows the seven failures themselves.

Synthetic data only, as in the two files this one takes its worlds from.
"""

from __future__ import annotations

import json
import sys

import pytest

import test_v0525_run
import test_v0526_run
from conftest import cache_test_dir
from test_v0526_run import FILES, LIST, ONE, OUTPUTS, dumps, sha

RIGHT, WRONG = sha(FILES[LIST]), "0" * 64
BEFORE = pytest.mark.xfail(strict=True, raises=AssertionError, reason="the finding itself")


@pytest.fixture(
    scope="module",
    params=[
        pytest.param(test_v0525_run, id="v0.5.25", marks=BEFORE),
        pytest.param(test_v0526_run, id="v0.5.26"),
    ],
)
def run(request):
    """The test file of one bundle: its modules, its synthetic author, its synthetic lock."""
    return request.param


@pytest.fixture(scope="module")
def world(run, request):
    """Inside the project, in a ``.cache/test-*`` folder (B1 of v0.5.26): the world of v0.5.26
    refuses to delete under any other root, pytest's temporary folder included."""
    return run.World(cache_test_dir("v0526-regressions", request))


@pytest.fixture
def m(run, monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "path", [*map(str, run.FOLDERS), *sys.path])
    for name in run.NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    yield run.Modules(run.NAMES)
    for name in run.NAMES:
        sys.modules.pop(name, None)


@pytest.mark.parametrize(
    "lines, verdict",
    [
        ((f"{WRONG}  {LIST}", f"{RIGHT}  ./{LIST}"), "INCONCLUSIVE"),
        ((f"{RIGHT}  {LIST}", f"{WRONG}  ./{LIST}"), "INCONCLUSIVE"),
        ((f"{WRONG}  ./{LIST}",), "NOT_REPRODUCIBLE"),
    ],
    ids=["false_author_defect", "hidden_contradiction", "hidden_mismatch"],
)
def test_g1_two_spellings_of_one_path(run, m, tmp_path, lines, verdict):
    """One file has one name: two lines for it are no evidence of the author's, and one line that
    differs is, however its name is written."""
    listed = [f"{sha(FILES[ONE])}  {ONE}", *lines]
    case = run.Case(m, tmp_path, sums="".join(f"{x}\n" for x in listed).encode()).run()
    record = case.record()
    assert record["verdict"] == verdict
    assert record["integrity"]["pin_failures"] == (verdict == "NOT_REPRODUCIBLE")


def records(run, world, top, tmp_path, **changes) -> list[str]:
    """The records of the run that is in its folder, and the options that name them, if any."""
    if run is test_v0526_run:
        after = world.records.after(**changes)
        world.put(world.after, after)
        world.log.write_bytes(world.records.logged(after))
        return list(world.ids)
    own = {"commit": world.commit, "lock_sha256": world.lock}
    after = run.after_record(**own | changes)
    places = {"--results": tmp_path / "run/results", "--log": tmp_path / "log.jsonl"}
    places["--after"] = tmp_path / "after.json"
    places["--log"].write_bytes(run.logged(after, **own))
    places["--after"].write_bytes(after)
    return [*world.ids, *(str(x) for pair in places.items() for x in pair)]


def started(run, world, tmp_path):
    """A clone, and the folder that the run writes to."""
    if run is test_v0526_run:
        top = world.fresh()
        return top, top / "run"
    return world.clone(tmp_path.name), tmp_path / "run"


def digests(folder, name: str) -> dict[str, str]:
    return {f"run/{name}/{n}": sha((folder / name / n).read_bytes()) for n in OUTPUTS}


def test_g2_a_log_from_before_the_run(run, world, m, tmp_path):
    """The run happened, and its outputs and its after-record are there. Only the log is older: that
    is never evidence that nothing ran."""
    top, folder = started(run, world, tmp_path)
    assert run.comparator(m, world, top, folder) == 0
    argv = records(run, world, top, tmp_path, outputs_sha256=digests(folder, "results"))
    log = world.log if run is test_v0526_run else tmp_path / "log.jsonl"
    log.write_bytes(b'{"id": "E4", "kind": "before"}\n{"id": "E4", "kind": "after"}\n')
    out = tmp_path / "effective.json"
    code = m.effective.main([*argv, "--out", str(out)], top)
    record = json.loads(out.read_text(encoding="utf-8"))
    assert (record["state"], code) == ("unresolved", 4) and record["stop"]


@pytest.mark.parametrize("how", ["deleted", "changed", "provenance_substituted"])
def test_g3_a_partial_output_is_lost_or_changed(run, world, m, tmp_path, monkeypatch, how):
    """The run stops right before its last act, and one of its outputs is then lost or changed. No
    dossier is made, so none can be certified."""

    def failing(*_):
        raise OSError("synthetic")

    top, folder = started(run, world, tmp_path)
    with monkeypatch.context() as patch:
        patch.setattr(m.run_c1.os, "replace", failing)
        with pytest.raises(OSError, match="synthetic"):
            run.comparator(m, world, top, folder)
    left = digests(folder, "results.partial")
    argv = records(run, world, top, tmp_path, exit_code=1, outputs_sha256=left)
    if how == "deleted":
        (folder / "results.partial/c1.json").unlink()
    elif how == "changed":
        (folder / "results.partial/c1.json").write_bytes(b"{}\n")
    else:
        invented = {"files_read": {"invented.csv": "0" * 64}}
        (folder / "results.partial/provenance.json").write_bytes(dumps(invented))
    if run is test_v0526_run:
        dossier = world.dossier
    else:
        dossier = tmp_path / "dossier"
        argv += ["--out", str(dossier)]
    code = m.dossier.main(["build", *argv], top)
    assert not dossier.exists() and code == 4
