"""The deletion guard for the tools that delete inside the project's ``.cache`` (#59, finding 1 of
the v0.5.14 gate).

    import importlib.util  # a tool run with ``-I`` loads it by path:
    spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
    cache_guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cache_guard)
    path = cache_guard.check(".cache/v0514/x.md", inside=".cache/v0514")

``check(target, inside=..., root=None, allow_base=False)`` returns the target's absolute path, or
raises ``RefusedError``. ``problem(...)`` returns the reason as a string instead (``None`` if
allowed). ``check_in(target, base)`` and ``problem_in`` apply the same walk to a folder of the
caller's choosing (a download cache outside the project); see ``check_in``.
A target is allowed only if all of these hold:

1. It is given relative to the project root, or absolute and lexically under it; no component is
   ``..``, ``.`` or empty, and none holds ``:`` (a drive or an NTFS stream).
2. It is strictly inside ``.cache`` (never ``.cache`` itself), and strictly inside one of the bases
   ``inside`` names (each a path under ``.cache``), or equal to one if ``allow_base``.
3. **Every component from the root down**, ``.cache`` itself and each folder up to and including
   the target, is checked with ``os.lstat`` before anything is resolved: a symbolic link, a
   junction or any reparse point refuses. A component that does not exist yet ends the walk (the
   rest does not exist either); any other ``lstat`` error refuses.
4. The root resolves to itself (it is not reached through a link); the resolved ``.cache`` is a
   direct child of the resolved root; and the resolved target is exactly the resolved root joined
   with the target's components, **case included** (the resolved path keeps each existing
   component's case on disk, so on a case-sensitive folder ``.cache/V1`` never passes for
   ``.cache/v1``; the bases are compared exactly too). A case or short-name variant refuses.
5. **One rule for case** (D1, the maintainer's decision of 2026-12-01, #218, block CL2): where the
   requested path and the real one differ only in case, in any component, the root included, the
   deletion is refused. An absolute target's root prefix is compared exactly, and so is the
   resolved root with the given one (``case_only`` names such a pair).
6. **No 8.3 short names** (amendment 2 of v0.5.15, #218, comment 7317080184): a component of the
   root, of a base or of the target that looks like one (``PROGRA~1``) refuses, since a short name
   in one component can hide a case difference in another.

Limits (Codex's review of the first version, 2026-12-01): ``os.lstat`` reports name-surrogate
reparse points (links and junctions); other kinds are resolved by the system and are caught, if at
all, by check 4. A tool that removes a whole tree (``shutil.rmtree``, ``git worktree remove``)
checks its root here and inspects the descendants itself.

Why both 3 and 4: ``os.path.realpath`` (``Path.resolve``) resolves symbolic links and junctions on
Windows since Python 3.8, but "the resulting path may be missing or inaccessible, may still
contain links or loops" when a component cannot be evaluated; and ``os.lstat`` "opens reparse
points that represent another path (name surrogates), including symbolic links and directory
junctions" (https://docs.python.org/3.13/library/os.path.html#os.path.realpath and
https://docs.python.org/3.13/library/os.html#os.lstat, read on 2026-12-01). So the walk refuses a
link wherever it is, and the resolved comparison is a second, independent check.

The root defaults to this file's project (``scripts/..``, resolved, as the tools compute their
``ROOT``); tests pass their own. Races between the
check and the deletion are outside the guard (the threat it covers is the agent's own mistake);
call ``check`` again right before each deletion. Standard library only.
"""

from __future__ import annotations

import os
import re
import stat
from collections.abc import Iterable
from pathlib import Path, PurePath

FILE_ATTRIBUTE_REPARSE_POINT = 0x400
DEFAULT_ROOT = Path(__file__).resolve().parents[1]
CACHE = ".cache"


class RefusedError(Exception):
    """The target is not a path the guard allows to delete."""


def is_link(p: Path) -> bool | None:
    """True for a symbolic link, a junction or any reparse point; False for a plain entry; None if
    it does not exist. Any other ``lstat`` error raises ``RefusedError``."""
    try:
        st = os.lstat(p)
    except FileNotFoundError:
        return None
    except OSError as error:
        raise RefusedError(f"cannot inspect {p}: {error}") from error
    if stat.S_ISLNK(st.st_mode):
        return True
    if getattr(st, "st_file_attributes", 0) & FILE_ATTRIBUTE_REPARSE_POINT:
        return True
    return bool(getattr(os.path, "isjunction", lambda _: False)(p))


def _parts(path: PurePath, what: str) -> tuple[str, ...]:
    parts = path.parts
    for part in parts:
        if part in ("", ".", "..") or ":" in part:
            raise RefusedError(f"{what}: the component {part!r} is not allowed")
    no_short_names(parts, what)
    return parts


# An 8.3 short name as Windows makes it: a stem, "~" and a number (PROGRA~1, ABCDEF~12.TXT)
SHORT_NAME = re.compile(r"~[0-9]+(\.[^.]*)?$")


def no_short_names(parts: Iterable[str], what: str) -> None:
    """Refuse any component that looks like an 8.3 short name (amendment 2 of v0.5.15, #218,
    comment 7317080184): a short name of one component can hide a case difference in another,
    which the exact comparisons would not see. A long name with that shape is refused too
    (fail-closed)."""
    for part in parts:
        if SHORT_NAME.search(part):
            raise RefusedError(f"{what}: the component {part!r} looks like an 8.3 short name")


def case_only(a: PurePath | str, b: PurePath | str) -> bool:
    """True when two paths are spelled differently but equal ignoring case (D1 of #218, block
    CL2: such a pair is refused wherever the guard meets it, the root included)."""
    a, b = str(a), str(b)
    return a != b and a.casefold() == b.casefold()


def _relative(target: str | os.PathLike, root: Path) -> tuple[str, ...]:
    given = Path(target)
    if given.is_absolute():
        if ".." in given.parts:
            raise RefusedError(f"{target}: the component '..' is not allowed")
        # exact, case included: a prefix equal only ignoring case names another folder on a
        # case-sensitive file system, and the target would be rebuilt under the root
        n_root, n_target = os.path.normpath(str(root)), os.path.normpath(str(given))
        prefix = n_root.rstrip(os.sep) + os.sep
        if not n_target.startswith(prefix):
            if case_only(n_target[: len(prefix)], prefix):
                raise RefusedError(f"{target}: its root differs from {root} only in case")
            raise RefusedError(f"{target} is not under the project root")
        rel = PurePath(n_target[len(prefix) :])
    else:
        if given.drive or given.root:
            raise RefusedError(f"{target}: not a plain relative path")
        rel = PurePath(given)
    return _parts(rel, str(target))


def _bases(inside: str | Iterable[str]) -> list[tuple[str, ...]]:
    items = [inside] if isinstance(inside, (str, os.PathLike)) else list(inside)
    if not items:
        raise RefusedError("no base given")
    out = []
    for base in items:
        b = Path(base)
        if b.is_absolute() or b.drive:
            raise RefusedError(f"the base {base} must be relative to the project root")
        parts = _parts(PurePath(b), f"the base {base}")
        if not parts or parts[0] != CACHE:
            raise RefusedError(f"the base {base} is not under .cache")
        out.append(parts)
    return out


def _under(parts: tuple[str, ...], base: tuple[str, ...], allow_equal: bool) -> bool:
    if len(parts) < len(base) or (len(parts) == len(base) and not allow_equal):
        return False
    # exact, case included: on a case-sensitive folder ".cache/V1" is not ".cache/v1"
    return all(a == b for a, b in zip(parts, base, strict=False))


def check(
    target: str | os.PathLike,
    *,
    inside: str | Iterable[str] = CACHE,
    root: str | os.PathLike | None = None,
    allow_base: bool = False,
) -> Path:
    """The target's absolute path, if the guard allows deleting it; else raises ``RefusedError``."""
    root_lex = Path(os.path.abspath(root if root is not None else DEFAULT_ROOT))
    no_short_names(root_lex.parts[1:], f"the root {root_lex}")
    parts = _relative(target, root_lex)
    if len(parts) < 2 or parts[0] != CACHE:
        raise RefusedError(f"{target} is not strictly inside .cache")
    if not any(_under(parts, b, allow_base) for b in _bases(inside)):
        raise RefusedError(f"{target} is not inside the allowed folders")
    # 3. every component from the root down, before anything is resolved
    current = root_lex
    for part in parts:
        current = current / part
        state = is_link(current)
        if state is None:
            break
        if state:
            raise RefusedError(f"{current} is a link, a junction or a reparse point")
    # 4. the resolved .cache and target stay where the literal path says
    try:
        root_real = root_lex.resolve(strict=True)
        cache_real = (root_lex / CACHE).resolve(strict=True)
    except OSError as error:
        raise RefusedError(f"cannot resolve the root or its .cache: {error}") from error
    # exact, case included (D1): a root spelled in another case than on disk refuses too
    if str(root_real) != str(root_lex):
        if case_only(root_real, root_lex):
            raise RefusedError(f"the root {root_lex} differs from {root_real} only in case")
        raise RefusedError(f"the root {root_lex} resolves to {root_real}: reached through a link")
    if cache_real.parent != root_real or cache_real.name != CACHE:
        raise RefusedError(
            f"the resolved .cache ({cache_real}) is not inside the root ({root_real})"
        )
    # exact, case included: the resolved path keeps the case on disk of every existing component,
    # so a component whose case differs from the literal one (another folder on a case-sensitive
    # folder) refuses
    target_real = (root_lex.joinpath(*parts)).resolve()
    if str(target_real) != str(root_real.joinpath(*parts)):
        raise RefusedError(f"{target} resolves to {target_real}, not its literal place")
    return root_lex.joinpath(*parts)


def problem(
    target: str | os.PathLike,
    *,
    inside: str | Iterable[str] = CACHE,
    root: str | os.PathLike | None = None,
    allow_base: bool = False,
) -> str | None:
    """``None`` if ``check`` allows the target; else the reason it refuses."""
    try:
        check(target, inside=inside, root=root, allow_base=allow_base)
    except RefusedError as error:
        return str(error)
    return None


def check_in(target: str | os.PathLike, base: str | os.PathLike) -> Path:
    """The target's absolute path, if it may be deleted inside ``base``; else ``RefusedError``.

    For a tool whose cache is a folder of its own choosing, not the project's ``.cache`` (the TESS
    adapter's download cache, OPEN-V0515 item 3, #218). ``base`` is that folder; it must exist. The
    same rules as ``check``, with ``base`` in place of the root and its ``.cache``:

    1. The target is relative to ``base``, or absolute and lexically under it; no component is
       ``..``, ``.`` or empty, and none holds ``:``. It is strictly inside ``base``.
    2. ``base`` itself and every component below it, up to and including the target, is checked
       with ``os.lstat`` before anything is resolved: a link, a junction or any reparse point
       refuses (a missing component ends the walk).
    3. The resolved target is exactly the resolved ``base`` joined with the target's components,
       case included.

    The folders above ``base`` are the caller's choice and are not walked: ``base`` may be reached
    through a link (for example a cache folder on another disk), and check 3 keeps the target
    inside wherever ``base`` resolves to.
    """
    base_lex = Path(os.path.abspath(base))
    no_short_names(base_lex.parts[1:], f"the base {base_lex}")
    parts = _relative(target, base_lex)
    if not parts:
        raise RefusedError(f"{target} is not strictly inside {base_lex}")
    state = is_link(base_lex)
    if state is None:
        raise RefusedError(f"the base {base_lex} does not exist")
    if state:
        raise RefusedError(f"the base {base_lex} is a link, a junction or a reparse point")
    current = base_lex
    for part in parts:
        current = current / part
        state = is_link(current)
        if state is None:
            break
        if state:
            raise RefusedError(f"{current} is a link, a junction or a reparse point")
    try:
        base_real = base_lex.resolve(strict=True)
    except OSError as error:
        raise RefusedError(f"cannot resolve the base {base_lex}: {error}") from error
    if case_only(base_real, base_lex):
        raise RefusedError(f"the base {base_lex} differs from {base_real} only in case")
    target_real = base_lex.joinpath(*parts).resolve()
    if str(target_real) != str(base_real.joinpath(*parts)):
        raise RefusedError(f"{target} resolves to {target_real}, not its literal place")
    return base_lex.joinpath(*parts)


def problem_in(target: str | os.PathLike, base: str | os.PathLike) -> str | None:
    """``None`` if ``check_in`` allows the target; else the reason it refuses."""
    try:
        check_in(target, base)
    except RefusedError as error:
        return str(error)
    return None
