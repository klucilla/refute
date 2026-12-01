"""The deletion guard of scripts/cache_guard.py (#59, finding 1 of the v0.5.14 gate), and its use
by every deletion tool that is not a hashed record.

Every link or junction is made inside the test's own temporary folder, pointing to another folder
inside it; nothing is deleted anywhere. Each refusal also checks that the sentinel file behind the
link is still there.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = _load(ROOT / "scripts" / "cache_guard.py", "cache_guard_under_test")


@pytest.fixture
def world(tmp_path: Path) -> dict[str, Path]:
    """A fake project with ``.cache/v1/a.txt``, and an outside folder with a sentinel file."""
    project = tmp_path / "project"
    (project / ".cache" / "v1").mkdir(parents=True)
    (project / ".cache" / "v1" / "a.txt").write_text("a", "utf-8")
    (project / "src").mkdir()
    (project / "src" / "keep.py").write_text("x = 1\n", "utf-8")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "sentinel.txt").write_text("must survive", "utf-8")
    return {"project": project, "outside": outside, "sentinel": outside / "sentinel.txt"}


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


def _refused(world: dict[str, Path], target, **kwargs) -> str:
    with pytest.raises(guard.RefusedError) as info:
        guard.check(target, root=world["project"], **kwargs)
    assert world["sentinel"].read_text("utf-8") == "must survive"
    return str(info.value)


# --- allowed -------------------------------------------------------------------------------------


def test_plain_file_inside_cache_is_allowed(world):
    p = guard.check(".cache/v1/a.txt", root=world["project"])
    assert p == world["project"] / ".cache" / "v1" / "a.txt"
    absolute = world["project"] / ".cache" / "v1" / "a.txt"
    assert guard.check(absolute, root=world["project"]) == p
    assert guard.problem(".cache/v1/a.txt", root=world["project"]) is None


def test_missing_target_inside_cache_is_allowed(world):
    p = guard.check(".cache/v1/new/b.txt", root=world["project"], inside=".cache/v1")
    assert p == world["project"] / ".cache" / "v1" / "new" / "b.txt"


def test_base_itself_only_with_allow_base(world):
    assert _refused(world, ".cache/v1", inside=".cache/v1")
    assert guard.check(".cache/v1", root=world["project"], inside=".cache/v1", allow_base=True)


# --- refused: outside, malformed ------------------------------------------------------------------


@pytest.mark.parametrize(
    "target",
    [".cache", "src/keep.py", "README.md", ".cache/../src/keep.py", ".cache/v1/../../src", ""],
)
def test_not_strictly_inside_cache_is_refused(world, target):
    _refused(world, target)


def test_target_outside_the_root_is_refused(world):
    assert "not under the project root" in _refused(world, world["sentinel"])


def test_drive_or_stream_component_is_refused(world):
    _refused(world, ".cache/v1/a.txt:stream")
    if sys.platform == "win32":
        _refused(world, "C:.cache/v1/a.txt")


def test_other_folder_than_the_bases_is_refused(world):
    (world["project"] / ".cache" / "v2").mkdir()
    assert "allowed folders" in _refused(world, ".cache/v2/x", inside=".cache/v1")
    assert guard.check(".cache/v2/x", root=world["project"], inside=(".cache/v1", ".cache/v2"))


def test_case_variant_of_a_base_is_refused(world):
    # Codex's review of 881c6ea9: on a case-sensitive folder these are two folders
    assert "allowed folders" in _refused(world, ".cache/V1/a.txt", inside=".cache/v1")
    assert "strictly inside .cache" in _refused(world, ".Cache/v1/a.txt")


def test_case_variant_folder_on_disk_is_refused(world):
    # where the file system keeps two folders that differ only in case (Linux), the target in the
    # other one is refused even when the literal path names the allowed one's case elsewhere
    other = world["project"] / ".cache" / "V1"
    try:
        other.mkdir()
    except FileExistsError:
        pytest.skip("this file system does not distinguish case")
    (other / "b.txt").write_text("b", "utf-8")
    _refused(world, ".cache/V1/b.txt", inside=".cache/v1")
    assert guard.check(".cache/v1/a.txt", root=world["project"], inside=".cache/v1")


def test_existing_component_in_another_case_is_refused(world):
    # on a case-insensitive file system the literal ".cache/V1" reaches ".cache/v1": the resolved
    # path keeps the case on disk, so the literal case must match it
    if (world["project"] / ".cache" / "V1").exists() is False:
        pytest.skip("this file system distinguishes case")
    assert "literal place" in _refused(world, ".cache/V1/a.txt", inside=(".cache/V1",))


def test_root_reached_through_a_junction_is_refused(world, tmp_path):
    link = tmp_path / "project-link"
    _junction(link, world["project"])
    with pytest.raises(guard.RefusedError, match="through a link"):
        guard.check(".cache/v1/a.txt", root=link)
    assert (world["project"] / ".cache" / "v1" / "a.txt").exists()


def test_base_not_under_cache_is_refused(world):
    assert "not under .cache" in _refused(world, ".cache/v1/a.txt", inside="src")


# --- refused: links and junctions -----------------------------------------------------------------


def test_junction_inside_cache_pointing_outside_is_refused(world):
    link = world["project"] / ".cache" / "v1" / "j"
    _junction(link, world["outside"])
    assert "link" in _refused(world, ".cache/v1/j/sentinel.txt")
    assert "link" in _refused(world, ".cache/v1/j")
    assert "link" in _refused(world, ".cache/v1/j/missing/deeper.txt")


def test_symlink_inside_cache_pointing_outside_is_refused(world):
    link = world["project"] / ".cache" / "v1" / "s"
    _symlink(link, world["outside"])
    assert "link" in _refused(world, ".cache/v1/s/sentinel.txt")
    assert "link" in _refused(world, ".cache/v1/s")


def test_file_symlink_as_target_is_refused(world):
    link = world["project"] / ".cache" / "v1" / "f.txt"
    _symlink(link, world["sentinel"])
    assert "link" in _refused(world, ".cache/v1/f.txt")


def test_cache_that_is_a_junction_is_refused(world):
    project = world["project"]
    real = project / ".cache"
    (world["outside"] / "v1").mkdir()
    (world["outside"] / "v1" / "a.txt").write_text("a", "utf-8")
    real.rename(project / "old-cache")
    _junction(real, world["outside"])
    # the pattern of the old bz2_delete.py guard accepted this: the resolved .cache is outside
    assert "link" in _refused(world, ".cache/v1/a.txt")
    assert (world["outside"] / "v1" / "a.txt").exists()


def test_cache_that_is_a_symlink_is_refused(world):
    project = world["project"]
    real = project / ".cache"
    (world["outside"] / "v1").mkdir()
    real.rename(project / "old-cache")
    _symlink(real, world["outside"])
    assert "link" in _refused(world, ".cache/v1/x")


def test_missing_cache_is_refused(world):
    project = world["project"]
    (project / ".cache").rename(project / "old-cache")
    assert "resolve" in _refused(world, ".cache/v1/a.txt")


# --- the deletion tools use the guard -------------------------------------------------------------

# (tool, its guard function, the arguments of a call that must be refused)
TOOLS = [
    ("docs/validation/v0.5.14/tools/bz2_delete.py", None, None),
    ("docs/validation/v0.5.14/tools/ca_gate.py", "_guarded", ("README.md",)),
    ("docs/validation/v0.5.14/tools/cc_cleanup.py", "_problem", ("README.md", None)),
    ("docs/validation/v0.5.14/tools/cc_codex.py", "_guarded", ("README.md",)),
    ("docs/maintenance/cleanup-2026-11-24-v0511-charter/cleanup.py", "guarded",
     (ROOT / "README.md",)),
    ("docs/maintenance/cleanup-2026-11-26-v0512-rest/cleanup.py", "guarded",
     (ROOT / "README.md",)),
    ("docs/maintenance/cache-archive-2026-11-24/c/cleanup_v059.py", "guarded", ("README.md",)),
    ("docs/maintenance/cache-archive-2026-11-24/d/cleanup_d.py", "guarded", ("README.md",)),
    ("docs/validation/v0.5.10/cleanup/cleanup_r1124d.py", "guarded", (ROOT / "README.md",)),
    ("docs/validation/v0.5.10/cleanup/cleanup_scratch.py", "guarded", (ROOT / "README.md",)),
    ("docs/validation/v0.5.10/cleanup/cleanup_v0510.py", "guarded", ("README.md",)),
    ("docs/validation/v0.5.5/archive/archive_cache_2026_11_21.py", "guard",
     (ROOT / "README.md", ROOT / ".cache")),
    ("docs/validation/v0.5.2/archive/archive_v04_cache.py", "guard", (ROOT / "README.md",)),
    ("docs/validation/v0.5.2/stage2/dispose_t10k.py", "guarded", (ROOT / "README.md",)),
    ("docs/validation/v0.5.1/archive/archive_v051_cache.py", "guard", (ROOT / "README.md",)),
]  # fmt: skip


@pytest.mark.parametrize(("rel", "func", "args"), TOOLS, ids=[t[0] for t in TOOLS])
def test_tool_loads_the_guard_and_delegates_to_it(rel, func, args, monkeypatch):
    tool = _load(ROOT / rel, "tool_" + rel.replace("/", "_").replace(".", "_"))
    loaded = Path(tool.cache_guard.__file__).resolve()
    assert loaded == (ROOT / "scripts" / "cache_guard.py").resolve()
    if func is None:  # bz2_delete.py: _problem() takes no argument; its target is a literal
        monkeypatch.setattr(tool.cache_guard, "problem", lambda *a, **k: "probe: refused")
        assert tool._problem() == "probe: refused"
        return
    fn = getattr(tool, func)
    # a path outside .cache is refused by the real guard (nothing is deleted: only the check runs)
    if func == "_problem":
        assert fn(*args) is not None
    else:
        with pytest.raises(SystemExit, match="refused"):
            fn(*args)

    # and the refusal comes from the guard: with a probe in its place, the probe is reported
    def probe(*a, **k):
        raise tool.cache_guard.RefusedError("probe")

    monkeypatch.setattr(tool.cache_guard, "check", probe)
    monkeypatch.setattr(tool.cache_guard, "problem", lambda *a, **k: "probe")
    if func == "_problem":
        assert fn(*args) == "probe"
    else:
        with pytest.raises(SystemExit, match="probe"):
            fn(*args)
