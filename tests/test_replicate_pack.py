"""The replicate pack (v0.5.25): it resolves and validates a claim; it never runs anything."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
import yaml

from refute.core.claim import ClaimError, load_claim
from refute.core.pack import DomainPack
from refute.packs.replicate import PACK, TEST_PLAN_FIELDS

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "5c1808b2979a8e8eb5b6e98c7fa8295d675609e2"
FILES = {
    "compare/run_c1.py": "comparator",
    "pins.json": "pins",
    "inputs.py": "inputs-check",
    "README.md": "readme",
}


def _plan(**over) -> dict:
    plan = {
        "runner": "local",
        "inputs": "inputs.py",
        "comparator": "compare/run_c1.py",
        "pins": "pins.json",
        "author_commit": COMMIT,
    }
    plan.update(over)
    return plan


def _claim(tmp_path: Path, **over) -> Path:
    """A valid claim with the complete test plan; ``over`` replaces top-level fields."""
    (tmp_path / "compare").mkdir(exist_ok=True)
    for name in FILES:
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    raw = {
        "id": "v0.5.25-test",
        "kind": "replicate",
        "pack": "replicate",
        "title": "t",
        "hypothesis": "h",
        "created": "2026-12-13",
        "authors": ["refute"],
        "attachments": [{"path": p, "role": r} for p, r in FILES.items()],
        "test_plan": _plan(),
        "targets": [{"key": "C1", "statement": "s", "units": 54}],
    }
    raw.update(over)
    path = tmp_path / "claim.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


def _without(field: str) -> dict:
    plan = _plan()
    del plan[field]
    return plan


def test_pack_is_registered_in_pyproject():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    eps = data["project"]["entry-points"]["refute.packs"]
    assert eps["replicate"] == "refute.packs.replicate:PACK"
    assert isinstance(PACK, DomainPack) and PACK.name == "replicate"


def test_valid_claim_loads(tmp_path):
    loaded = load_claim(_claim(tmp_path), pack=PACK)
    assert loaded.claim.test_plan == _plan()
    assert loaded.claim.targets[0]["verdicts"] == [
        "REPRODUCED",
        "FRAGILE",
        "NOT_REPRODUCED",
        "NOT_REPRODUCIBLE",
        "INCONCLUSIVE",
    ]
    assert PACK.schema.target_key(loaded.claim.targets[0]) == "C1"


@pytest.mark.parametrize("field", sorted(TEST_PLAN_FIELDS))
def test_every_test_plan_field_is_required(tmp_path, field):
    """Codex B1 (block IE): a plan without the inputs check, the comparator, the pins,
    the author commit or the runner is refused, never completed by a default."""
    with pytest.raises(ClaimError, match=f"test_plan.{field}"):
        load_claim(_claim(tmp_path, test_plan=_without(field)), pack=PACK)


@pytest.mark.parametrize(
    "over",
    [
        pytest.param({"author_commit": COMMIT + "\n"}, id="commit_newline"),
        pytest.param({"author_commit": "5c1808b"}, id="commit_short"),
        pytest.param({"author_commit": COMMIT.upper()}, id="commit_upper"),
    ],
)
def test_the_author_commit_is_exactly_40_hex(tmp_path, over):
    """Codex B2 (block IE): a commit with a trailing newline is not a commit."""
    with pytest.raises(ClaimError, match="author_commit"):
        load_claim(_claim(tmp_path, test_plan=_plan(**over)), pack=PACK)


def test_a_target_key_with_a_trailing_newline_is_refused(tmp_path):
    """Codex B2 (block IE)."""
    with pytest.raises(ClaimError, match="key"):
        load_claim(_claim(tmp_path, targets=[{"key": "C1\n", "statement": "s"}]), pack=PACK)


@pytest.mark.parametrize(
    "field",
    ["launcher", "lock_spec", "fetch", "workflow", "rows"],
    ids=["v0524_launcher", "v0524_lock_spec", "v0523_fetch", "v0522_workflow", "rows"],
)
def test_a_field_outside_the_plan_is_refused_as_unknown(tmp_path, field):
    """Codex N1 (block IE): each case starts from a valid plan, its value an existing
    attachment, so only the unknown field can refuse it."""
    with pytest.raises(ClaimError, match="unknown fields"):
        load_claim(_claim(tmp_path, test_plan=_plan(**{field: "pins.json"})), pack=PACK)


@pytest.mark.parametrize(
    "over",
    [
        {"kind": "discover"},
        {"test_plan": {}},
        {"test_plan": _plan(comparator="absent.py")},
        {"test_plan": _plan(runner="github")},
        {"test_plan": _plan(runner=[])},
        {"test_plan": _plan(inputs="absent.py")},
        {"test_plan": _plan(pins="absent.json")},
        {"test_plan": _plan(comparator=["compare/run_c1.py"])},
        {"test_plan": _plan(pins=3)},
        {"test_plan": _plan(inputs="  ")},
        {"targets": []},
        {"targets": [{"key": "C1", "statement": "s", "row": [83.1, -71.2]}]},
        {"targets": [{"key": "C 1", "statement": "s"}]},
        {"targets": [{"key": "C1", "statement": "s", "verdicts": ["TRUE"]}]},
        {"targets": [{"key": "C1", "statement": "s"}, {"key": "c1", "statement": "t"}]},
        # the verdict rules are the comparator's, never the claim's
        {"pass_criteria": {"threshold": 0.5}},
        # every target field is typed
        {"targets": [{"key": "C1", "statement": ["s"]}]},
        {"targets": [{"key": "C1", "statement": "s", "source": 7}]},
        {"targets": [{"key": "C1", "statement": "s", "units": "54"}]},
        {"targets": [{"key": "C1", "statement": "s", "units": 0}]},
        {"targets": [{"key": "C1", "statement": "s", "verdicts": "REPRODUCED"}]},
        {"targets": [{"key": "C1", "statement": "s", "verdicts": []}]},
        {"targets": [{"key": "C1", "statement": "s", "verdicts": [1]}]},
    ],
)
def test_invalid_claims_are_refused(tmp_path, over):
    with pytest.raises(ClaimError):
        load_claim(_claim(tmp_path, **over), pack=PACK)


def test_an_attachment_without_a_role_is_refused(tmp_path):
    """Codex N1 (block HP): the claim is valid but for one role, so only that can refuse it."""
    attachments = [{"path": p, "role": r} for p, r in FILES.items()]
    del attachments[1]["role"]
    with pytest.raises(ClaimError, match=f"{attachments[1]['path']}: a role is required"):
        load_claim(_claim(tmp_path, attachments=attachments), pack=PACK)


def test_the_v0524_claim_is_refused_by_name():
    """v0.5.25 has no launcher and no lock-spec (its charter, section 5): the v0.5.24 claim, never
    locked, is refused for exactly these two fields."""
    with pytest.raises(ClaimError, match=r"unknown fields \['launcher', 'lock_spec'\]"):
        load_claim(ROOT / "calibration" / "v0.5.24" / "claim.yaml", pack=PACK)


METHODS = {
    "adapter": ("fetch", "load"),
    "search": ("run",),
    "gauntlet": ("run",),
    "holdout": ("run",),
    "exporter": ("export",),
    "analyzer": ("analyze", "run", "error_result", "report"),
    "calibrator": ("evaluate", "summary_markdown", "run"),
}


@pytest.mark.parametrize(("component", "method"), [(c, m) for c, ms in METHODS.items() for m in ms])
def test_no_run_component_runs(component, method):
    """Codex N2 (block IE): each component's own method refuses, not only a shared alias."""
    with pytest.raises(RuntimeError, match="no in-process run"):
        getattr(getattr(PACK, component), method)()


def _locks_and_verifies(path: Path) -> None:
    from refute.core.lock import VerifyStatus, create_lock, verify_claim

    record = create_lock(path, code_root=ROOT)
    assert len(record["claim_sha256"]) == 64
    result = verify_claim(path, code_root=ROOT)
    assert result.status == VerifyStatus.PASS, result.messages


def _self_attached(tmp_path: Path) -> Path:
    path = _claim(tmp_path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["attachments"].append({"path": "claim.yaml", "role": "claim"})
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


def test_a_replicate_claim_locks_and_verifies_through_the_registered_pack(tmp_path):
    """No pack is passed: the core finds the replicate pack through its entry point. The claim
    has the complete plan and lists itself as an attachment."""
    from refute.core.pack import available_packs

    assert available_packs()["replicate"] == "refute.packs.replicate:PACK"
    _locks_and_verifies(_self_attached(tmp_path))


def _codes() -> tuple:
    from refute.core.lock import LockError, VerifyStatus, create_lock, verify_claim

    return LockError, VerifyStatus, create_lock, verify_claim


def _stat_fails(monkeypatch, name: str) -> None:
    original = Path.stat

    def fake(self, *args, **kwargs):
        if self.name == name:
            raise PermissionError(13, "Permission denied", str(self))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", fake)


def _fault(monkeypatch, kind: str, name: str) -> None:
    """The file ``name`` cannot be examined (``stat``), or can be but not read (``open``)."""
    if kind == "stat":
        _stat_fails(monkeypatch, name)
        return
    for method in ("read_bytes", "read_text"):
        original = getattr(Path, method)

        def fake(self, *args, _original=original, **kwargs):
            if self.name == name:
                raise PermissionError(13, "Permission denied", str(self))
            return _original(self, *args, **kwargs)

        monkeypatch.setattr(Path, method, fake)


def test_an_attachment_that_cannot_be_examined_is_fail_with_the_reason(tmp_path, monkeypatch):
    """Codex B3 (block IE): a permission error on an attachment does not escape from loading;
    `refute verify` reports FAIL and names the file."""
    _, status, create_lock, verify_claim = _codes()
    path = _self_attached(tmp_path)
    create_lock(path, code_root=ROOT)
    _stat_fails(monkeypatch, "pins.json")
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.FAIL and result.tampered == []
    assert any(m.startswith("cannot read attachment pins.json: ") for m in result.failures)


def test_a_claim_that_attaches_itself_and_cannot_be_examined_is_fail(tmp_path, monkeypatch):
    """Codex B3 (block HP): the claim is its own attachment; a permission error on it is FAIL."""
    _, status, create_lock, verify_claim = _codes()
    path = _self_attached(tmp_path)
    create_lock(path, code_root=ROOT)
    _stat_fails(monkeypatch, "claim.yaml")
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.FAIL and result.tampered == []
    assert any(m.startswith("cannot read claim file ") for m in result.messages)


@pytest.mark.parametrize("fault", ["stat", "open"])
def test_an_unreadable_attachment_is_never_locked(tmp_path, monkeypatch, fault):
    """Codex B2 (block HP): the lock is refused with the reason, and nothing is written."""
    lock_error, _, create_lock, _ = _codes()
    path = _claim(tmp_path)
    _fault(monkeypatch, fault, "pins.json")
    with pytest.raises(lock_error, match="cannot read attachment pins.json: "):
        create_lock(path, code_root=ROOT)
    assert not (tmp_path / "claim.lock.json").exists()
    assert not (tmp_path / "LOCK_HISTORY.md").exists()


def test_another_spelling_of_an_attachment_never_passes(tmp_path):
    """Codex B1 (block HP): the claim hash is taken after Unicode NFC, so the two spellings of
    "café" hash alike. A claim that names the decomposed one, a file that is not there, is
    refused, not verified against the file that was locked."""
    _, status, create_lock, verify_claim = _codes()
    path = _claim(tmp_path)
    composed, decomposed = "caf\u00e9.json", "cafe\u0301.json"
    (tmp_path / composed).write_text("x\n", encoding="utf-8")

    def rename(old: str, new: str) -> None:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        raw["test_plan"]["pins"] = new
        for attachment in raw["attachments"]:
            if attachment["path"] == old:
                attachment["path"] = new
        path.write_text(yaml.safe_dump(raw), encoding="utf-8")

    rename("pins.json", composed)
    create_lock(path, code_root=ROOT)
    assert verify_claim(path, code_root=ROOT).status is status.PASS
    rename(composed, decomposed)
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.FAIL
    assert any("not in Unicode NFC" in m for m in result.messages)


def test_a_missing_attachment_is_never_locked(tmp_path):
    lock_error, _, create_lock, _ = _codes()
    path = _claim(tmp_path)
    (tmp_path / "pins.json").unlink()
    with pytest.raises(lock_error, match="attachment not found: pins.json"):
        create_lock(path, code_root=ROOT)
    assert not (tmp_path / "claim.lock.json").exists()


def test_an_attachment_missing_after_the_lock_is_fail(tmp_path):
    _, status, create_lock, verify_claim = _codes()
    path = _claim(tmp_path)
    create_lock(path, code_root=ROOT)
    (tmp_path / "pins.json").unlink()
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.FAIL
    assert "attachment missing: pins.json" in result.failures


def test_a_missing_attachment_does_not_hide_a_changed_one(tmp_path):
    """TAMPERED keeps its precedence: one attachment is gone, another was changed after the lock."""
    _, status, create_lock, verify_claim = _codes()
    path = _claim(tmp_path)
    create_lock(path, code_root=ROOT)
    (tmp_path / "pins.json").unlink()
    (tmp_path / "inputs.py").write_text("changed\n", encoding="utf-8")
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.TAMPERED
    assert result.tampered == ["attachment:inputs.py"]
    assert "attachment missing: pins.json" in result.failures


@pytest.mark.parametrize("fault", ["stat", "open"])
def test_an_unreadable_claim_does_not_hide_a_changed_attachment(tmp_path, monkeypatch, fault):
    """Round review B1 (block HP): the claim cannot be read and an attachment was changed after
    the lock: TAMPERED, with both problems named."""
    _, status, create_lock, verify_claim = _codes()
    path = _self_attached(tmp_path)
    create_lock(path, code_root=ROOT)
    (tmp_path / "inputs.py").write_text("changed\n", encoding="utf-8")
    _fault(monkeypatch, fault, "claim.yaml")
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.TAMPERED
    assert result.tampered == ["attachment:inputs.py"]
    assert any(m.startswith("cannot read claim file ") for m in result.failures)


def test_an_invalid_claim_does_not_hide_a_changed_attachment(tmp_path):
    """The same for a claim that no longer loads."""
    _, status, create_lock, verify_claim = _codes()
    path = _claim(tmp_path)
    create_lock(path, code_root=ROOT)
    (tmp_path / "inputs.py").write_text("changed\n", encoding="utf-8")
    path.write_text("id: [\n", encoding="utf-8")
    result = verify_claim(path, code_root=ROOT)
    assert result.status is status.TAMPERED
    assert result.tampered == ["attachment:inputs.py"]


def _root_claim(tmp_path: Path) -> Path:
    """A claim at the root of a small source tree, which attaches that tree's ``uv.lock``."""
    (tmp_path / "src" / "refute").mkdir(parents=True)
    for name in ("src/refute/__init__.py", "pyproject.toml", "uv.lock"):
        (tmp_path / name).write_text("", encoding="utf-8")
    path = _claim(tmp_path)
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["attachments"].append({"path": "uv.lock", "role": "environment"})
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


@pytest.mark.parametrize("fault", ["stat", "open"])
def test_an_unreadable_attachment_of_the_code_hash_is_fail(tmp_path, monkeypatch, fault):
    """Round review B2 (block HP): the code hash reads the same file again, and its error is FAIL
    with the reason too, also when the file is not an attachment."""
    _, status, create_lock, verify_claim = _codes()
    path = _root_claim(tmp_path)
    create_lock(path, code_root=tmp_path)
    assert verify_claim(path, code_root=tmp_path).status is status.PASS
    _fault(monkeypatch, fault, "uv.lock")
    result = verify_claim(path, code_root=tmp_path)
    assert result.status is status.FAIL and result.tampered == []
    assert any(m.startswith("cannot read attachment uv.lock: ") for m in result.failures)
    assert any(m.startswith("cannot read the code: ") for m in result.failures)


@pytest.mark.parametrize("fault", ["stat", "open"])
def test_unreadable_code_is_never_locked(tmp_path, monkeypatch, fault):
    """Round review B2 (block HP): the same when locking; nothing is written."""
    lock_error, _, create_lock, _ = _codes()
    path = _root_claim(tmp_path)
    _fault(monkeypatch, fault, "pyproject.toml")
    with pytest.raises(lock_error, match="cannot read the code: "):
        create_lock(path, code_root=tmp_path)
    assert not (tmp_path / "claim.lock.json").exists()
    assert not (tmp_path / "LOCK_HISTORY.md").exists()
