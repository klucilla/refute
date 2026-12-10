"""The C4 seed patch (lock-spec, section 9), applied by the trusted host to a copy.

    python3 -I c4_patch.py SELECTION_COPY SEED PINNED_SELECTION

Exactly one line changes in each of ``s6_inject.py`` (line 21) and ``s7_tyc_field.py``
(line 54): the literal seed of ``np.random.default_rng(...)``. The base of the patch is the
pinned script of the reference tree (``PINNED_SELECTION``), never the author's scratch copy; the
patched text is checked to differ from the pinned one in that line only, and it replaces the
copy's script as a new regular file. Anything else is a refusal (exit 3).
"""

from __future__ import annotations

import os
import re
import stat
import sys
from pathlib import Path

TARGETS = {"s6_inject.py": (21, 20261204), "s7_tyc_field.py": (54, 7188)}
LINE = re.compile(r"^rng = np\.random\.default_rng\(([0-9]+)\)(\r?)$")


def patch_text(text: str, line_no: int, old_seed: int, seed: int) -> str:
    lines = text.split("\n")
    m = LINE.match(lines[line_no - 1])
    if not m or int(m.group(1)) != old_seed:
        raise ValueError("pinned line not found")
    if sum(1 for line in lines if LINE.match(line)) != 1:
        raise ValueError("more than one seed line")
    new = list(lines)
    new[line_no - 1] = f"rng = np.random.default_rng({seed}){m.group(2)}"
    changed = [i for i, (a, b) in enumerate(zip(lines, new, strict=True)) if a != b]
    if changed != [line_no - 1]:
        raise ValueError("diff is not one line")
    return "\n".join(new)


NOFOLLOW = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)


def _read_regular(path: Path) -> bytes:
    fd = os.open(path, os.O_RDONLY | NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("not a regular file")
        return f.read()


def apply(selection: Path, seed: int, pinned: Path) -> None:
    """Write into ``selection`` (a host-made copy) the two scripts of ``pinned`` (the reference
    tree's ``selection``), each patched in its seed line only. The pinned file and the copy's
    file are opened without following a link and must be regular files; the copy's file is
    removed and written again with ``O_EXCL``. Anything else is a refusal."""
    if not 0 <= seed < 2**32 or seed in (7188, 20261204):
        raise ValueError("seed")
    for name, (line_no, old_seed) in TARGETS.items():
        text = _read_regular(Path(pinned) / name).decode("utf-8")
        new = patch_text(text, line_no, old_seed, seed).encode("utf-8")
        path = Path(selection) / name
        _read_regular(path)  # the copy's script must be a regular file before it is replaced
        os.unlink(path)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(new)


def main(argv: list[str]) -> int:
    try:
        apply(Path(argv[0]), int(argv[1]), Path(argv[2]))
    except (IndexError, ValueError, OSError):
        sys.stderr.write("c4_patch: refused\n")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
