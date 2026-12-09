"""The C4 seed patch (lock-spec, section 9), applied by the trusted host to a copy.

    python3 -I c4_patch.py SELECTION_COPY SEED

Exactly one line changes in each of ``s6_inject.py`` (line 21) and ``s7_tyc_field.py``
(line 54): the literal seed of ``np.random.default_rng(...)``. The patched file is checked to
differ from the pinned one in that line only; anything else is a refusal (exit 3).
"""

from __future__ import annotations

import re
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


def apply(selection: Path, seed: int) -> None:
    if not 0 <= seed < 2**32 or seed in (7188, 20261204):
        raise ValueError("seed")
    for name, (line_no, old_seed) in TARGETS.items():
        path = Path(selection) / name
        text = path.read_bytes().decode("utf-8")
        path.write_bytes(patch_text(text, line_no, old_seed, seed).encode("utf-8"))


def main(argv: list[str]) -> int:
    try:
        apply(Path(argv[0]), int(argv[1]))
    except (IndexError, ValueError, OSError):
        sys.stderr.write("c4_patch: refused\n")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
