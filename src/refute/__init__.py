"""Refute: find signals, try to kill them, keep what survives."""

import os as _os
import sys as _sys

__version__ = "0.5.20"
__repository__ = "https://github.com/klucilla/refute"


def _runs_demo(argv: list[str]) -> bool:
    """Whether the command line is ``refute demo``: its first argument that is not an option."""
    words = [a for a in argv[1:] if not a.startswith("-")]
    return bool(words) and words[0] == "demo"


if _runs_demo(_sys.argv):
    # `refute demo` writes only under --out (README, "Quick start"): no bytecode for any module
    # imported from here on, in this process or in its workers (which inherit the variable). This
    # runs before the CLI and its dependencies are imported; only this file is compiled before it
    # (the v0.5.15 gate's finding, #59).
    _sys.dont_write_bytecode = True
    _os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
