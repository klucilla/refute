"""The deletion guard in the two tools in use (OPEN-V0515, item 3, #218; #59): ``check_in`` of
scripts/cache_guard.py, the TESS adapter's deletion of an incomplete cached file, and the worktree
removal of scripts/verify_locked_tags.py.

Every link or junction is made inside the test's own temporary folder, pointing to another folder
inside it; nothing outside that folder is touched, and each refusal checks that the file behind the
link is still there.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

from refute.packs.tess import adapter
from refute.packs.tess.adapter import DataError, discard_if_incomplete, download_checked

ROOT = Path(__file__).resolve().parents[1]


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = _load(ROOT / "scripts" / "cache_guard.py", "cache_guard_in_use")


def _junction(link: Path, target: Path) -> None:
    if sys.platform != "win32":
        pytest.skip("junctions exist on Windows only")
    import _winapi

    _winapi.CreateJunction(str(target), str(link))


def _symlink(link: Path, target: Path) -> None:
    try:
        os.symlink(target, link, target_is_directory=target.is_dir())
    except (OSError, NotImplementedError) as error:
        pytest.skip(f"symbolic links are not available here: {error}")


def _link(kind: str, link: Path, target: Path) -> None:
    (_junction if kind == "junction" else _symlink)(link, target)


def _case_insensitive(folder: Path) -> bool:
    probe = folder / "case-probe"
    probe.write_text("x", "utf-8")
    try:
        return (folder / "CASE-PROBE").exists()
    finally:
        probe.unlink()


@pytest.fixture
def world(tmp_path: Path) -> dict[str, Path]:
    """A cache folder with ``sub/a.txt``, and an outside folder with a sentinel file."""
    cache = tmp_path / "cache"
    (cache / "sub").mkdir(parents=True)
    (cache / "sub" / "a.txt").write_text("a", "utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "sentinel.txt").write_text("must survive", "utf-8")
    return {"tmp": tmp_path, "cache": cache, "outside": outside,
            "sentinel": outside / "sentinel.txt"}  # fmt: skip


def _refused_in(world: dict[str, Path], target, base=None) -> str:
    with pytest.raises(guard.RefusedError) as info:
        guard.check_in(target, world["cache"] if base is None else base)
    assert world["sentinel"].read_text("utf-8") == "must survive"
    return str(info.value)


# --- check_in ------------------------------------------------------------------------------------


def test_check_in_allows_a_plain_file_and_a_missing_one(world):
    cache = world["cache"]
    assert guard.check_in("sub/a.txt", cache) == cache / "sub" / "a.txt"
    assert guard.check_in(cache / "sub" / "a.txt", cache) == cache / "sub" / "a.txt"
    assert guard.check_in("sub/new/b.txt", cache) == cache / "sub" / "new" / "b.txt"
    assert guard.problem_in("sub/a.txt", cache) is None


@pytest.mark.parametrize("target", ["", ".", "sub/../sub/a.txt", "sub/a.txt:stream"])
def test_check_in_refuses_malformed_targets(world, target):
    _refused_in(world, target)


def test_check_in_refuses_the_base_itself_and_paths_outside_it(world):
    _refused_in(world, world["cache"])
    _refused_in(world, world["sentinel"])
    _refused_in(world, world["cache"] / ".." / "outside" / "sentinel.txt")


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_check_in_refuses_a_link_inside_the_base_pointing_outside(world, kind):
    _link(kind, world["cache"] / "sub" / "j", world["outside"])
    assert "link" in _refused_in(world, "sub/j/sentinel.txt")
    assert "link" in _refused_in(world, "sub/j")


def test_check_in_refuses_a_file_symlink(world):
    _symlink(world["cache"] / "sub" / "f.txt", world["sentinel"])
    assert "link" in _refused_in(world, "sub/f.txt")


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_check_in_refuses_a_base_that_is_a_link(world, kind):
    link = world["tmp"] / "cache-link"
    _link(kind, link, world["outside"])
    assert "base" in _refused_in(world, "sentinel.txt", base=link)


def test_check_in_refuses_a_missing_base(world):
    assert "does not exist" in _refused_in(world, "x.txt", base=world["tmp"] / "nowhere")


def test_check_in_follows_a_link_above_the_base_but_keeps_the_target_inside(world):
    # the folders above the base are the caller's choice: a base reached through a junction above
    # it is accepted, and the target is still the one inside the base
    link = world["tmp"] / "above"
    _junction(link, world["tmp"])
    p = guard.check_in("sub/a.txt", link / "cache")
    assert p == link / "cache" / "sub" / "a.txt"


def test_check_in_refuses_a_component_in_another_case(world):
    if not _case_insensitive(world["cache"]):
        pytest.skip("this file system distinguishes case")
    assert "literal place" in _refused_in(world, "SUB/a.txt")
    assert "literal place" in _refused_in(world, "sub/A.TXT")


# --- D1 (#218, block CL2): a path that differs from the real one only in case refuses ------------
# Codex's review of block CK, findings 1 and 2: the root was compared ignoring case, and an
# absolute target's root prefix was matched ignoring case and then rebuilt under the root.


def test_check_refuses_a_root_given_in_another_case(tmp_path):
    project = tmp_path / "project"
    (project / ".cache" / "v1").mkdir(parents=True)
    (project / ".cache" / "v1" / "a.txt").write_text("a", "utf-8")
    alias = tmp_path / "PROJECT"
    with pytest.raises(guard.RefusedError) as info:
        guard.check(".cache/v1/a.txt", root=alias)
    if _case_insensitive(tmp_path):
        assert "only in case" in str(info.value)
    assert (project / ".cache" / "v1" / "a.txt").exists()


def test_check_refuses_an_absolute_target_whose_root_differs_in_case(tmp_path):
    project = tmp_path / "project"
    (project / ".cache" / "v1").mkdir(parents=True)
    (project / ".cache" / "v1" / "a.txt").write_text("a", "utf-8")
    target = tmp_path / "PROJECT" / ".cache" / "v1" / "a.txt"
    with pytest.raises(guard.RefusedError) as info:
        guard.check(target, root=project)
    if _case_insensitive(tmp_path):
        assert "only in case" in str(info.value)


def test_check_in_refuses_a_target_under_a_case_variant_of_the_base(world):
    target = world["tmp"] / "CACHE" / "sub" / "a.txt"
    _refused_in(world, target)
    assert (world["cache"] / "sub" / "a.txt").exists()


def test_check_in_refuses_a_base_given_in_another_case(world):
    _refused_in(world, "sub/a.txt", base=world["tmp"] / "CACHE")


def _short_name(path: Path) -> str | None:
    """The 8.3 short name Windows gives ``path``, or None (not Windows, or none generated)."""
    if sys.platform != "win32":
        return None
    import ctypes

    buf = ctypes.create_unicode_buffer(1024)
    n = ctypes.windll.kernel32.GetShortPathNameW(str(path), buf, 1024)
    short = buf.value if n else ""
    return short if short and short != str(path) else None


# --- amendment 2 (#218, comment 7317080184): 8.3 short names and UTF-8 from git -----------------


@pytest.mark.parametrize("target", [".cache/V1~1/a.txt", ".cache/v1/ABCDEF~2.TXT"])
def test_check_refuses_a_component_that_looks_like_a_short_name(world, target):
    project = world["tmp"] / "project"
    (project / ".cache" / "v1").mkdir(parents=True)
    with pytest.raises(guard.RefusedError, match="8.3 short name"):
        guard.check(target, root=project)


def test_check_and_check_in_refuse_a_short_name_in_the_root_or_base(world):
    with pytest.raises(guard.RefusedError, match="8.3 short name"):
        guard.check(".cache/v1/a.txt", root=world["tmp"] / "PROJEC~1")
    with pytest.raises(guard.RefusedError, match="8.3 short name"):
        guard.check_in("sub/a.txt", world["tmp"] / "CACHE~1")
    with pytest.raises(guard.RefusedError, match="8.3 short name"):
        guard.check_in("SUB~1/a.txt", world["cache"])
    assert (world["cache"] / "sub" / "a.txt").exists()


def test_a_real_short_name_is_refused(world):
    # Codex's round D3, item 3: a short name in one component could hide a case difference
    long_dir = world["tmp"] / "a-long-folder-name"
    (long_dir / "sub").mkdir(parents=True)
    (long_dir / "sub" / "a.txt").write_text("a", "utf-8")
    short = _short_name(long_dir)
    if short is None:
        pytest.skip("no 8.3 short names here")
    with pytest.raises(guard.RefusedError, match="8.3 short name"):
        guard.check_in("sub/a.txt", short)
    assert (long_dir / "sub" / "a.txt").exists()


def test_git_worktree_paths_are_read_as_utf8():
    script = _load(ROOT / "scripts" / "verify_locked_tags.py", "verify_locked_tags_utf8")
    raw = "worktree C:/r/.cache/lock-compat/WT-TÉ\0HEAD abc\0detached\0\0".encode()
    assert script.worktree_paths(raw) == ["C:/r/.cache/lock-compat/WT-TÉ"]
    reason = script.worktree_paths(b"worktree C:/r/\xe9\0\0")  # CP1252, not UTF-8
    assert isinstance(reason, str) and "not UTF-8" in reason


def test_case_only_names_pairs_equal_ignoring_case():
    assert guard.case_only("a/Cache/x", "a/cache/x")
    assert not guard.case_only("a/cache/x", "a/cache/x")
    assert not guard.case_only("a/cache/x", "a/cache/y")


# --- the TESS adapter ----------------------------------------------------------------------------

FITS_BLOCK = 2880


def _truncated_fits(path: Path) -> Path:
    """A FITS file cut after its header block: its headers declare more than it holds."""
    import numpy as np
    from astropy.io import fits

    fits.HDUList([fits.PrimaryHDU(np.zeros((40, 40)))]).writeto(path)
    path.write_bytes(path.read_bytes()[:FITS_BLOCK])
    return path


def test_adapter_still_deletes_an_incomplete_plain_file(world):
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    assert discard_if_incomplete(f, world["cache"]) is True and not f.exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_adapter_refuses_to_delete_through_a_link_inside_the_cache(world, kind):
    # a link inside the cache to another folder of the cache: in scope and incomplete, but the
    # literal path crosses a link, so nothing is deleted and the file is not reported as complete
    inner = world["cache"] / "inner"
    inner.mkdir()
    f = _truncated_fits(inner / "x.fits")
    _link(kind, world["cache"] / "sub" / "j", inner)
    with pytest.raises(DataError, match="not deleted"):
        discard_if_incomplete(world["cache"] / "sub" / "j" / "x.fits", world["cache"])
    assert f.exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_adapter_leaves_a_link_pointing_outside_the_cache_alone(world, kind):
    outside_fits = _truncated_fits(world["outside"] / "x.fits")
    _link(kind, world["cache"] / "sub" / "j", world["outside"])
    assert discard_if_incomplete(world["cache"] / "sub" / "j" / "x.fits", world["cache"]) is False
    assert outside_fits.exists() and world["sentinel"].exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_adapter_refuses_a_cache_root_reached_through_a_link(world, kind):
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    link = world["tmp"] / "cache-link"
    _link(kind, link, world["cache"])
    with pytest.raises(DataError, match="not deleted"):
        discard_if_incomplete(link / "sub" / "x.fits", link)
    assert f.exists()


def test_adapter_refuses_a_path_in_another_case(world):
    if not _case_insensitive(world["cache"]):
        pytest.skip("this file system distinguishes case")
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    with pytest.raises(DataError, match="not deleted"):
        discard_if_incomplete(world["cache"] / "SUB" / "x.fits", world["cache"])
    assert f.exists()


def test_adapter_never_deletes_through_a_case_sibling_of_the_cache(world):
    # Codex's review of block CK, finding 3: a folder that differs from the cache only in case.
    # Where the file system ignores case it is an alias of the cache; where it keeps case it is
    # another folder. Either way nothing is deleted.
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    sibling = world["tmp"] / "CACHE"
    if _case_insensitive(world["tmp"]):
        with pytest.raises(DataError, match="not deleted"):
            discard_if_incomplete(sibling / "sub" / "x.fits", world["cache"])
        assert f.exists()
        return
    (sibling / "sub").mkdir(parents=True)
    other = _truncated_fits(sibling / "sub" / "x.fits")
    assert discard_if_incomplete(other, world["cache"]) is False
    assert f.exists() and other.exists()


def test_adapter_deletes_only_the_exact_file_it_inspected(world, monkeypatch):
    # D1: the file deleted must be the file inspected; a guard answer naming another path refuses
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    other = world["cache"] / "sub" / "other.fits"
    other.write_bytes(b"keep")

    class _Guard:
        RefusedError = guard.RefusedError

        @staticmethod
        def check_in(target, base):
            return other

    monkeypatch.setattr(adapter, "_cache_guard", lambda: _Guard)
    with pytest.raises(DataError, match="not the inspected"):
        discard_if_incomplete(f, world["cache"])
    assert f.exists() and other.read_bytes() == b"keep"


def test_adapter_fails_closed_without_the_guard(world, monkeypatch):
    monkeypatch.setattr(adapter, "CACHE_GUARD", world["tmp"] / "missing" / "cache_guard.py")
    f = _truncated_fits(world["cache"] / "sub" / "x.fits")
    with pytest.raises(DataError, match="not available"):
        discard_if_incomplete(f, world["cache"])
    assert f.exists()


def test_adapter_loads_the_project_guard():
    assert adapter.CACHE_GUARD == ROOT / "scripts" / "cache_guard.py"
    assert adapter._cache_guard().check_in.__name__ == "check_in"


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_download_checked_gives_the_guard_the_literal_path(world, kind):
    inner = world["cache"] / "inner"
    inner.mkdir()
    _link(kind, world["cache"] / "j", inner)

    class _Product:
        def download(self, download_dir: str, **_kwargs):
            path = _truncated_fits(inner / "x_lc.fits")

            class _Obj:
                meta = {"FILENAME": str(Path(download_dir) / "j" / path.name)}

            return _Obj()

    with pytest.raises(DataError, match="not deleted"):
        download_checked(_Product(), "x_lc.fits", world["cache"])
    assert (inner / "x_lc.fits").exists()


# --- scripts/verify_locked_tags.py: --remove-worktrees -------------------------------------------


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=Refute Test", "-c", "user.email=test@example.invalid", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    )  # fmt: skip
    return done.stdout.strip()


@pytest.fixture
def tags(tmp_path, monkeypatch):
    """The script with ROOT a fresh git repository under the test's folder and WORK its
    ``.cache/lock-compat``; an outside folder with a sentinel file."""
    script = _load(ROOT / "scripts" / "verify_locked_tags.py", "verify_locked_tags_guard")
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    (repo / "a.txt").write_text("a\n", "utf-8")
    _git(repo, "add", "a.txt")
    _git(repo, "commit", "-q", "-m", "a")
    (repo / ".cache" / "lock-compat").mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "sentinel.txt").write_text("must survive", "utf-8")
    monkeypatch.setattr(script, "ROOT", repo)
    monkeypatch.setattr(script, "WORK", repo / ".cache" / "lock-compat")
    return script, repo, outside


def test_remove_worktrees_removes_a_plain_worktree(tags):
    script, repo, _ = tags
    wt = repo / ".cache" / "lock-compat" / "wt-t1"
    _git(repo, "worktree", "add", "--detach", str(wt), "HEAD")
    lines = script.remove_worktrees(["t1", "t1", "absent"])
    assert lines == ["removed worktree .cache/lock-compat/wt-t1: exit 0"]
    assert not wt.exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_remove_worktrees_does_not_follow_a_link_inside_the_worktree(tags, kind):
    # git removes the worktree without following a link inside it (git 2.55.0.windows.3 leaves a
    # junction in place, block CK, step 3); the guard checks the worktree's own path
    script, repo, outside = tags
    wt = repo / ".cache" / "lock-compat" / "wt-t1"
    _git(repo, "worktree", "add", "--detach", str(wt), "HEAD")
    _link(kind, wt / "j", outside)
    lines = script.remove_worktrees(["t1"])
    assert lines == ["removed worktree .cache/lock-compat/wt-t1: exit 0"]
    assert (outside / "sentinel.txt").read_text("utf-8") == "must survive"


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_remove_worktrees_refuses_a_worktree_linked_to_another_inside_work(tags, kind):
    # Codex's review of block CK, item 5: a link whose target stays inside WORK
    script, repo, _ = tags
    real = repo / ".cache" / "lock-compat" / "wt-t2"
    _git(repo, "worktree", "add", "--detach", str(real), "HEAD")
    _link(kind, repo / ".cache" / "lock-compat" / "wt-t1", real)
    lines = script.remove_worktrees(["t1"])
    assert lines[0].startswith("refused") and "link" in lines[0]
    assert (real / "a.txt").exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_remove_worktrees_refuses_a_worktree_that_is_a_link(tags, kind):
    script, repo, outside = tags
    (outside / "wt-t1").mkdir()
    (outside / "wt-t1" / "keep.txt").write_text("keep", "utf-8")
    _link(kind, repo / ".cache" / "lock-compat" / "wt-t1", outside / "wt-t1")
    lines = script.remove_worktrees(["t1"])
    assert lines[0].startswith("refused to remove worktree .cache/lock-compat/wt-t1")
    assert (outside / "wt-t1" / "keep.txt").exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_remove_worktrees_refuses_a_lock_compat_that_is_a_link(tags, kind):
    script, repo, outside = tags
    (repo / ".cache" / "lock-compat").rmdir()  # empty, made by the fixture inside the test folder
    (outside / "wt-t1").mkdir()
    _link(kind, repo / ".cache" / "lock-compat", outside)
    lines = script.remove_worktrees(["t1"])
    assert lines[0].startswith("refused")
    assert (outside / "wt-t1").is_dir() and (outside / "sentinel.txt").exists()


@pytest.mark.parametrize("kind", ["junction", "symlink"])
def test_remove_worktrees_refuses_a_root_reached_through_a_link(tags, monkeypatch, tmp_path, kind):
    script, repo, _ = tags
    wt = repo / ".cache" / "lock-compat" / "wt-t1"
    _git(repo, "worktree", "add", "--detach", str(wt), "HEAD")
    link = tmp_path / "repo-link"
    _link(kind, link, repo)
    monkeypatch.setattr(script, "ROOT", link)
    monkeypatch.setattr(script, "WORK", link / ".cache" / "lock-compat")
    lines = script.remove_worktrees(["t1"])
    assert lines[0].startswith("refused") and "through a link" in lines[0]
    assert wt.is_dir()


def test_remove_worktrees_refuses_when_git_could_select_a_case_variant(tags):
    # Codex's review of block CK, finding 4: with core.ignoreCase, `git worktree remove` may select
    # a registered worktree whose path differs from the requested one only in case
    script, repo, _ = tags
    _git(repo, "config", "core.ignoreCase", "true")
    registered = repo / ".cache" / "lock-compat" / "WT-T1"
    _git(repo, "worktree", "add", "--detach", str(registered), "HEAD")
    requested = repo / ".cache" / "lock-compat" / "wt-t1"
    if not _case_insensitive(repo):
        requested.mkdir()  # a leftover plain folder: the guard alone would allow it
    lines = script.remove_worktrees(["t1"])
    assert lines[0].startswith("refused") and "only in case" in lines[0]
    assert registered.is_dir() and (registered / "a.txt").exists()


def test_remove_worktrees_sees_a_non_ascii_case_variant(tags):
    # Codex's round D3, item 4: git's UTF-8 output was decoded with the locale's code page
    script, repo, _ = tags
    _git(repo, "config", "core.ignoreCase", "true")
    registered = repo / ".cache" / "lock-compat" / "WT-TÉ"
    _git(repo, "worktree", "add", "--detach", str(registered), "HEAD")
    requested = repo / ".cache" / "lock-compat" / "wt-té"
    if not _case_insensitive(repo):
        requested.mkdir()
    lines = script.remove_worktrees(["té"])
    assert lines[0].startswith("refused") and "only in case" in lines[0]
    assert (registered / "a.txt").exists()


def test_remove_worktrees_ignores_case_variants_when_git_keeps_case(tags):
    script, repo, _ = tags
    _git(repo, "config", "core.ignoreCase", "false")
    wt = repo / ".cache" / "lock-compat" / "wt-t1"
    _git(repo, "worktree", "add", "--detach", str(wt), "HEAD")
    assert script.case_variant_worktrees(wt) == []


def test_remove_worktrees_refuses_a_work_folder_in_another_case(tags, monkeypatch):
    script, repo, _ = tags
    if not _case_insensitive(repo):
        pytest.skip("this file system distinguishes case")
    wt = repo / ".cache" / "lock-compat" / "wt-t1"
    _git(repo, "worktree", "add", "--detach", str(wt), "HEAD")
    monkeypatch.setattr(script, "WORK", repo / ".cache" / "LOCK-COMPAT")
    lines = script.remove_worktrees(["t1"])
    # refused by git's case variant (core.ignoreCase is set on such a file system) or by the guard
    assert lines[0].startswith("refused")
    assert "only in case" in lines[0] or "literal place" in lines[0]
    assert wt.is_dir()
