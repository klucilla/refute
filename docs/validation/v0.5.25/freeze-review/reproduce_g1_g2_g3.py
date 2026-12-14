"""The three findings of the delta round, G1 to G3, reproduced at f47373c0 on synthetic data only.

Not a test of the suite: pytest does not collect this name, and CI does not run it. **Each case
passes when the defect is there.** It uses the synthetic author, lock and log of
``tests/test_v0525_run.py``. No real input is read, no row of the real manifest is evaluated and no
real lock is made. The command is in this folder's README.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests"))

import test_v0525_run as run
from test_v0525_run import FILES, LIST, ONE, m, made  # noqa: F401  (m and made are fixtures)

RIGHT, WRONG = run.sha(FILES[LIST]), "0" * 64
OTHER = f"{run.sha(FILES[ONE])}  {ONE}\n"


@pytest.mark.parametrize(
    "lines, verdict, pin_failures, unlisted",
    [
        # a list that contradicts itself is read as the author's defect
        ((f"{WRONG}  {LIST}", f"{RIGHT}  ./{LIST}"), "NOT_REPRODUCIBLE", 1, 0),
        # the same list with the digests exchanged: the contradiction is not seen at all
        ((f"{RIGHT}  {LIST}", f"{WRONG}  ./{LIST}"), "REPRODUCED", 0, 0),
        # the only line for the file is wrong: the file is said not to be listed
        ((f"{WRONG}  ./{LIST}",), "REPRODUCED", 0, 1),
    ],
    ids=["false_author_defect", "hidden_contradiction", "hidden_mismatch"],
)
def test_g1_two_spellings_of_one_path(m, tmp_path, lines, verdict, pin_failures, unlisted):  # noqa: F811
    sums = (OTHER + "".join(f"{line}\n" for line in lines)).encode()
    case = run.Case(m, tmp_path, sums=sums).run()
    assert case.record()["verdict"] == verdict
    assert case.record()["integrity"]["pin_failures"] == pin_failures
    assert case.record()["integrity"]["unlisted"] == unlisted
    assert case.errors() == {} and case.problems()[0] == []  # and the effective verifier agrees


def test_g2_a_log_from_before_the_run_gives_a_known_non_start(m, made, tmp_path):  # noqa: F811
    """The run happened, its outputs and its after-record are given, and only the log is the clone's
    own, older one."""
    top = made.clone(tmp_path.name)
    argv = run.recorded_run(m, made, top, tmp_path)
    (tmp_path / "log.jsonl").write_bytes(
        b'{"id": "E4", "kind": "before"}\n{"id": "E4", "kind": "after"}\n'
    )
    argv[argv.index("--out") + 1] = str(tmp_path / "effective.json")
    assert m.effective.main(argv, top) == 0  # no stop; 4 would be one
    record = json.loads((tmp_path / "effective.json").read_text(encoding="utf-8"))
    assert record["state"] == "not_run" and not record["stop"]
    assert (tmp_path / "run/results/c1.json").is_file() and (tmp_path / "after.json").is_file()


def interrupted(m, made, tmp_path, monkeypatch):  # noqa: F811
    """A run that stops right before its last act, the renaming of ``results.partial``: the four
    outputs are there, and the recorder's after-record has the digest of each."""

    def failing(*_):
        raise OSError("synthetic")

    top, partial = made.clone(tmp_path.name), tmp_path / "run" / "results.partial"
    with monkeypatch.context() as patch:
        patch.setattr(m.run_c1.os, "replace", failing)
        with pytest.raises(OSError, match="synthetic"):
            run.comparator(m, made, top, tmp_path / "run")
    assert sorted(p.name for p in partial.iterdir()) == run.OUTPUTS
    own = {"commit": made.commit, "lock_sha256": made.lock}
    hashes = {f"run/results.partial/{p.name}": run.sha(p.read_bytes()) for p in partial.iterdir()}
    after = run.after_record(exit_code=1, outputs_sha256=hashes, **own)
    (tmp_path / "log.jsonl").write_bytes(run.logged(after, **own))
    (tmp_path / "after.json").write_bytes(after)
    argv = ["--results", partial.with_name("results"), "--log", tmp_path / "log.jsonl"]
    argv += ["--after", tmp_path / "after.json", "--out", tmp_path / "dossier"]
    return top, partial, hashes, [str(x) for x in (*made.ids, *argv)]


@pytest.mark.parametrize("how", ["deleted", "changed", "provenance_substituted"])
def test_g3_a_partial_output_is_lost_or_changed(m, made, tmp_path, monkeypatch, how):  # noqa: F811
    top, partial, hashes, argv = interrupted(m, made, tmp_path, monkeypatch)
    name = "provenance.json" if how == "provenance_substituted" else "c1.json"
    assert f"run/results.partial/{name}" in hashes  # its digest is in the authenticated record
    if how == "deleted":
        (partial / name).unlink()
    elif how == "changed":
        (partial / name).write_bytes(b"{}\n")
    else:
        (partial / name).write_bytes(run.dumps({"files_read": {"invented.csv": "0" * 64}}))
    assert m.dossier.main(["build", *argv], top) == 0
    dossier = tmp_path / "dossier"
    kept = dossier / "partial" / name
    if how == "deleted":
        assert not kept.exists()
    else:
        assert run.sha(kept.read_bytes()) != hashes[f"run/results.partial/{name}"]
    if how == "provenance_substituted":  # what nobody read is listed as a verified input
        data = json.loads((dossier / "data/manifest.json").read_text(encoding="utf-8"))
        assert data["files"] == [{"name": "invented.csv", "sha256": "0" * 64}]
    assert run.refute("check-dossier", dossier).exit_code == 0  # and the dossier is certified
    verdict = json.loads((dossier / "verdict.json").read_text(encoding="utf-8"))
    assert verdict["verdict"] == "INCONCLUSIVE"
