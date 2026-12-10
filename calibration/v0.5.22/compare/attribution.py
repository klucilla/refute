"""Attribution of a failed author command (lock-spec, section 6, "Attribution").

An error counts against the artifact only if its traceback ends in a file of the pinned tree
and it is not the sandbox's: a network error, or a missing system tool the author does not
list. Anything else is Refute's side (``INCONCLUSIVE``). Only fixed tokens leave this module.

A command that timed out, was killed for memory (Docker's ``OOMKilled``), or whose exit the host
could not record, is Refute's side before any log is read: its traceback, if any, is never
parsed. A full disk (``ENOSPC``) is the sandbox's. The search's per-step log is read from the
copy the host took when the search exited (``meta/search_logs``), never from the scratch.
"""

from __future__ import annotations

import builtins
import re
from pathlib import Path

from common import InputError, read_text, under

FRAME = re.compile(r'^\s*File "([^"]+)", line \d+')
FINAL = re.compile(r"^([A-Za-z_][A-Za-z0-9_.]*)(?::|$)")
SEARCH_ERROR = re.compile(r"^error in (s\d[a-z0-9_]*), see out/log_\1\.txt$", re.M)
# network failures, and the author's wrapper of them (selection/gtap.py, lines 33 to 48)
NETWORK = {
    "URLError",
    "HTTPError",
    "ConnectionError",
    "ConnectionRefusedError",
    "ConnectionResetError",
    "gaierror",
    "timeout",
    "TimeoutError",
    "TapError",
    "RemoteDisconnected",
    "IncompleteRead",
}
BUILTIN_EXC = {
    n
    for n in dir(builtins)
    if isinstance(getattr(builtins, n), type) and issubclass(getattr(builtins, n), BaseException)
}
TOOL_MISSING = re.compile(r"(command not found|No such file or directory: '(bash|nice|shasum)')")
NO_SPACE = re.compile(r"No space left on device|\[Errno 28\]")


def exception_token(name: str) -> str:
    short = name.rsplit(".", 1)[-1]
    if short in BUILTIN_EXC or short in NETWORK:
        return short
    return "other"


def classify_traceback(text: str, scratch_root: str, pinned: set[str]) -> dict:
    lines = text.splitlines()
    if TOOL_MISSING.search(text):
        return {"attribution": "sandbox", "exception": "tool_missing"}
    if NO_SPACE.search(text):
        return {"attribution": "sandbox", "exception": "OSError"}
    frames = [m.group(1) for line in lines if (m := FRAME.match(line))]
    final = None
    for line in reversed(lines):
        m = FINAL.match(line.strip())
        if m and line.strip() and not line.startswith(" "):
            final = m.group(1)
            break
    if not frames or final is None:
        return {"attribution": "unknown", "exception": "none"}
    exc = exception_token(final)
    if final.rsplit(".", 1)[-1] in NETWORK:
        return {"attribution": "sandbox", "exception": exc}
    last = frames[-1]
    prefix = scratch_root.rstrip("/") + "/"
    rel = last[len(prefix) :] if last.startswith(prefix) else None
    if rel is not None and rel in pinned:
        return {"attribution": "author", "exception": exc}
    return {"attribution": "unknown", "exception": exc}


def classify_command(
    cmd: dict, meta: Path, scratch: Path, scratch_root: str, pinned: set[str]
) -> dict:
    """``cmd`` is one record of commands.json; stdout and stderr files live in ``meta``."""
    if cmd.get("skipped"):
        return {"attribution": "not_run", "exception": "none"}
    code = cmd.get("exit_code")
    if (
        cmd.get("timed_out")
        or cmd.get("oom")
        or not isinstance(code, int)
        or isinstance(code, bool)
        or code < 0
    ):
        # a timeout (the host's limit), a kill for memory, or an exit the host could not
        # record: Refute's side, decided before the exit code and before any log is read
        return {"attribution": "unknown", "exception": "none"}
    if code == 0:
        return {"attribution": "none", "exception": "none"}
    try:
        err = read_text(meta / cmd["stderr_file"])
        if cmd.get("cwd") == "selection" and cmd.get("label") == "bash run_all.sh":
            out = read_text(meta / cmd["stdout_file"])
            m = SEARCH_ERROR.search(out)
            if m:
                # the host's copy of the log, taken when the search exited
                err = read_text(under(meta, f"search_logs/selection/out/log_{m.group(1)}.txt"))
    except InputError:
        return {"attribution": "unknown", "exception": "none"}
    return classify_traceback(err, scratch_root, pinned)
