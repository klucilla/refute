"""Faults that `refute lock` and `refute verify` must report, never hide (block HP, the review of
version 3 of the replicate pack's patch, findings B1 to B5). The rules are the core's, so they
hold for every pack. Offline and synthetic, except that the TESS cases read two claims of this
repository, which they never write."""

from __future__ import annotations

import glob
import os
from pathlib import Path

import pytest
import yaml

from refute.core.claim import ClaimError, load_claim, read_claim_file
from refute.core.codehash import CodeHashError, code_files, compute_code_hash, project_root
from refute.core.lock import LockError, VerifyStatus, code_only_note, create_lock, verify_claim

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "5c1808b2979a8e8eb5b6e98c7fa8295d675609e2"
PLAN = f"""\
test_plan:
  runner: local
  inputs: inputs.py
  comparator: run.py
  pins: pins.json
  author_commit: {COMMIT}
"""
CLAIM = f"""\
id: synthetic
kind: replicate
pack: replicate
title: t
hypothesis: h
created: 2026-12-13
authors: [refute]
attachments:
- {{path: run.py, role: comparator}}
- {{path: pins.json, role: pins}}
- {{path: inputs.py, role: inputs-check}}
- {{path: uv.lock, role: environment}}
{PLAN}targets:
- {{key: C1, statement: s}}
"""
CODE = ("src/refute/__init__.py", "src/refute/core/a.py", "src/refute/core/b.py", "pyproject.toml")


@pytest.fixture
def claim(tmp_path) -> Path:
    """A claim at the root of a small source tree; ``uv.lock`` is both attachment and code."""
    for name in (*CODE, "uv.lock", "run.py", "pins.json", "inputs.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    path = tmp_path / "claim.yaml"
    path.write_text(CLAIM, encoding="utf-8")
    return path


def _lock(path: Path) -> None:
    create_lock(path, code_root=path.parent)
    assert verify_claim(path, code_root=path.parent).status is VerifyStatus.PASS


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1
    path.write_text(text.replace(old, new), encoding="utf-8")


def _deny(monkeypatch, kind: str, name: str) -> None:
    """Every file called ``name`` cannot be examined (``stat``) or cannot be opened (``open``)."""
    for method in ("stat",) if kind == "stat" else ("open", "read_bytes", "read_text"):
        original = getattr(Path, method)

        def fake(self, *args, _original=original, **kwargs):
            if self.name == name:
                raise PermissionError(13, "Permission denied", str(self))
            return _original(self, *args, **kwargs)

        monkeypatch.setattr(Path, method, fake)


def _deny_listing(monkeypatch, directory: Path) -> None:
    """``directory`` cannot be listed, for ``os.scandir`` and for ``pathlib``, which keeps its own
    reference to it from Python 3.13 on."""
    original = os.scandir

    def fake(path="."):
        if not isinstance(path, int) and Path(path) == directory:
            raise PermissionError(13, "Permission denied", str(path))
        return original(path)

    monkeypatch.setattr(os, "scandir", fake)
    for owner in vars(glob).values():
        if getattr(owner, "scandir", None) is original and isinstance(owner, type):
            monkeypatch.setattr(owner, "scandir", staticmethod(fake))


# B1: a key written twice


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param(PLAN, "test_plan: {launcher: launch.py}\n" + PLAN, id="section"),
        pytest.param("  author_commit:", "  author_commit: bad\n  author_commit:", id="plan_field"),
        pytest.param("  pins: pins.json", "  pins: no.json\n  pins: pins.json", id="pins"),
        pytest.param("{key: C1,", "{key: C0, key: C1,", id="target_field"),
        pytest.param("title: t", "definitions: {café: a, café: b}\ntitle: t", id="nfc"),
        # YAML's ``value`` tag becomes a string only when the mapping is built
        pytest.param(
            "  author_commit:",
            "  !!value author_commit: bad\n  author_commit:",
            id="plan_value_tag",
        ),
        pytest.param("{key: C1,", "{!!value key: C0, key: C1,", id="target_value_tag"),
    ],
)
def test_a_key_written_twice_is_refused(claim, old, new):
    """YAML's loader keeps the last value and drops the first without a word, so the claim would
    say something that neither the pack nor the hash sees."""
    _lock(claim)
    _replace(claim, old, new)
    with pytest.raises(ClaimError, match="written twice"):
        load_claim(claim)
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.FAIL and result.tampered == []


@pytest.mark.parametrize(
    "keys",
    [
        "{1: a, 0x1: b}",
        "{true: a, yes: b}",
        "{1: a, 1.0: b}",
        "{!!binary eA==: a, x: b}",
        "{null: a}",
        "{[x]: a}",
    ],
)
def test_a_key_that_is_not_a_string_is_refused(claim, keys):
    """The first three are one key for Python, written in two ways: the second value would win."""
    _lock(claim)
    _replace(claim, "title: t", f"definitions: {keys}\ntitle: t")
    with pytest.raises(ClaimError, match="a key is not a string"):
        load_claim(claim)
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.FAIL and result.tampered == []


def test_a_merged_key_may_be_overridden(tmp_path):
    """YAML's merge is not a repetition: the mapping's own value replaces the merged one."""
    path = tmp_path / "claim.yaml"
    path.write_text("a: &a {x: 1, y: 2}\nb: &b {<<: *a, x: 3}\nc: {<<: *b, y: 4}\n", "utf-8")
    assert read_claim_file(path) == {
        "a": {"x": 1, "y": 2},
        "b": {"x": 3, "y": 2},
        "c": {"x": 3, "y": 4},
    }


def test_every_claim_of_the_repository_reads_as_before():
    paths = sorted((ROOT / "calibration").rglob("*claim*.yaml"))
    assert len(paths) >= 15
    for path in paths:
        assert read_claim_file(path) == yaml.safe_load(path.read_text(encoding="utf-8"))


# B2: a claim that the YAML constructor or the canonical form refuses

INVALID = [
    pytest.param("created: 2026-12-13", "created: 2026-02-30", id="impossible_date"),
    pytest.param("created: 2026-12-13", "created: !!timestamp x", id="timestamp_tag"),
    pytest.param("title: t", "title: !!bool x", id="bool_tag"),
    pytest.param("title: t", "title: " + "[" * 5000 + "]" * 5000, id="deep_nesting"),
    pytest.param("statement: s", 'statement: "\\ud83d\\ude00"', id="surrogates"),
]


@pytest.mark.parametrize(("old", "new"), INVALID)
def test_an_invalid_claim_never_hides_a_changed_attachment(claim, old, new):
    _lock(claim)
    _replace(claim, old, new)
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.FAIL and len(result.failures) == 1
    (claim.parent / "inputs.py").write_text("changed\n", encoding="utf-8")
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.TAMPERED
    assert result.tampered == ["attachment:inputs.py"]
    assert result.current_claim_sha256 is None


@pytest.mark.parametrize(("old", "new"), INVALID)
def test_an_invalid_claim_is_never_locked(claim, old, new):
    _replace(claim, old, new)
    with pytest.raises(LockError):
        create_lock(claim, code_root=claim.parent)
    assert not (claim.parent / "claim.lock.json").exists()


# B3: an attachment that the pack itself reads while it validates the claim

TESS = ["calibration/self_claim.yaml", "calibration/v0.4/claim.yaml"]


@pytest.mark.parametrize("fault", ["stat", "open", "malformed"])
@pytest.mark.parametrize("name", TESS, ids=["calibration", "discover"])
def test_targets_that_the_pack_cannot_read_are_reported(claim, monkeypatch, name, fault):
    """Both claims are locked in this repository, with other code: the failure is named and the
    changed code is still reported. `refute lock` refuses them before it writes anything."""
    if fault == "malformed":
        original = Path.open

        def fake(self, mode="r", *args, **kwargs):
            path = claim.parent / "bad.yaml" if self.name == "targets.yaml" else self
            return original(path if "b" not in mode else self, mode, *args, **kwargs)

        (claim.parent / "bad.yaml").write_text("targets: [\n", encoding="utf-8")
        monkeypatch.setattr(Path, "open", fake)
    else:
        _deny(monkeypatch, fault, "targets.yaml")
    with pytest.raises(LockError, match="invalid claim: "):
        create_lock(ROOT / name, code_root=claim.parent)
    result = verify_claim(ROOT / name, code_root=claim.parent)
    assert result.status is VerifyStatus.TAMPERED
    assert "code" in result.tampered and result.current_claim_sha256 is None
    assert any(m.startswith("invalid claim: ") for m in result.failures)
    assert code_only_note(result) is None


# B4: a source directory that cannot be listed


def test_a_source_directory_that_cannot_be_listed_is_never_locked(claim, monkeypatch):
    """The files under it would be missing from the code hash, and the lock would verify."""
    assert len(code_files(claim.parent)) == 5
    _deny_listing(monkeypatch, claim.parent / "src" / "refute" / "core")
    with pytest.raises(LockError, match="cannot read the code: "):
        create_lock(claim, code_root=claim.parent)
    assert not (claim.parent / "claim.lock.json").exists()


def test_files_of_a_directory_that_cannot_be_listed_are_not_called_removed(claim, monkeypatch):
    _lock(claim)
    _deny_listing(monkeypatch, claim.parent / "src" / "refute" / "core")
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.FAIL
    assert result.tampered == [] and result.changed_files == []
    assert any("src/refute/core" in m for m in result.failures)
    with pytest.raises(CodeHashError):
        compute_code_hash(claim.parent)


def test_the_code_files_are_those_of_a_plain_traversal(tmp_path):
    """The documented list: every regular file under src/ but the excluded ones."""
    kept = ["src/a.py", "src/.hidden", "src/p/b.txt", "src/p/q/c.py", "src/x.egg-info"]
    dropped = ["src/__pycache__/a.py", "src/p/d.pyc", "src/x.dist-info/R", "src/p/.DS_Store"]
    for name in (*kept, *dropped, "pyproject.toml", "other.txt"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x", encoding="utf-8")
    found = [p.relative_to(tmp_path).as_posix() for p in code_files(tmp_path)]
    assert found == sorted([*kept, "pyproject.toml"])


# B5: code that can be read in part


@pytest.mark.parametrize("fault", ["stat", "open"])
def test_an_unreadable_code_file_does_not_hide_changed_code(claim, monkeypatch, fault):
    """What the readable files show is reported; what cannot be read is a failure, and no code
    hash is given."""
    _lock(claim)
    (claim.parent / "pyproject.toml").write_text("changed\n", encoding="utf-8")
    (claim.parent / "src/refute/core/a.py").unlink()
    (claim.parent / "src/refute/new.py").write_text("x\n", encoding="utf-8")
    _deny(monkeypatch, fault, "uv.lock")
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.TAMPERED and result.tampered == ["code"]
    assert result.changed_files == [
        "modified: pyproject.toml",
        "removed: src/refute/core/a.py",
        "added: src/refute/new.py",
    ]
    assert result.current_code_sha256 is None
    assert any(m.startswith("cannot read the code: ") for m in result.failures)
    assert code_only_note(result) is None


def test_an_unlisted_directory_does_not_hide_changed_code(claim, monkeypatch):
    _lock(claim)
    (claim.parent / "pyproject.toml").write_text("changed\n", encoding="utf-8")
    _deny_listing(monkeypatch, claim.parent / "src" / "refute" / "core")
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.TAMPERED
    assert result.changed_files == ["modified: pyproject.toml"]


def test_a_source_root_that_cannot_be_examined_does_not_hide_changed_code(claim, monkeypatch):
    """``src/`` itself gives an error: the two files at the root are still compared."""
    _lock(claim)
    (claim.parent / "pyproject.toml").write_text("changed\n", encoding="utf-8")
    source = claim.parent / "src"
    _deny_listing(monkeypatch, source)
    for method in ("stat", "is_dir"):  # on some versions ``is_dir`` does not go through ``stat``
        original = getattr(Path, method)

        def fake(self, *args, _original=original, **kwargs):
            if self == source:
                raise PermissionError(13, "Permission denied", str(self))
            return _original(self, *args, **kwargs)

        monkeypatch.setattr(Path, method, fake)
    result = verify_claim(claim, code_root=claim.parent)
    assert result.status is VerifyStatus.TAMPERED and result.tampered == ["code"]
    assert result.changed_files == ["modified: pyproject.toml"]
    assert result.current_code_sha256 is None
    assert any(m.startswith("cannot read the code: src: ") for m in result.failures)
    assert code_only_note(result) is None
    with pytest.raises(LockError, match="cannot read the code: "):
        create_lock(claim, code_root=claim.parent, force=True, reason="x")


def test_the_root_of_the_running_code_is_found_when_src_cannot_be_examined(monkeypatch):
    original = Path.stat

    def fake(self, *args, **kwargs):
        if self == ROOT / "src" / "refute":
            raise PermissionError(13, "Permission denied", str(self))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", fake)
    monkeypatch.setattr(Path, "is_dir", lambda self: self.stat() is not None)
    assert project_root() == ROOT
