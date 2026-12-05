"""Refute: find signals, try to kill them, keep what survives."""

import os as _os
import sys as _sys

__version__ = "0.5.20"
__repository__ = "https://github.com/klucilla/refute"


def _runs_demo(args: list[str]) -> bool:
    """Whether the arguments after the program name are those of ``refute demo``."""
    return args[:1] == ["demo"] or args[:2] == ["--", "demo"]


def _disable_demo_bytecode() -> None:
    # `refute demo` writes only under --out (README, "Quick start"): no bytecode for any module
    # imported from here on, in this process or in its workers (which inherit the variable). This
    # runs before the CLI and its dependencies are imported (the v0.5.15 gate's finding, #59).
    _sys.dont_write_bytecode = True
    _os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def main() -> None:
    """The console command ``refute``: for ``refute demo``, bytecode writing is turned off before
    the CLI is imported; then the CLI runs."""
    if _runs_demo(_sys.argv[1:]):
        _disable_demo_bytecode()
    from refute.cli import main as cli_main

    cli_main()


# `python -m refute.cli demo`: while the module is being located, sys.argv[0] is "-m" and the
# package is imported first. Importing refute as a library never changes the setting.
if (
    _sys.argv[:1] == ["-m"]
    and _sys.orig_argv[-len(_sys.argv) - 1 :][:2] == ["-m", "refute.cli"]
    and _runs_demo(_sys.argv[1:])
):
    _disable_demo_bytecode()
