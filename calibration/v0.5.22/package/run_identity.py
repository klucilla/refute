"""The out-of-band identity check of the run repository (lock-spec, section 7, "Identity").

    python3 -I -B run_identity.py RUN_REPO_CLONE HEAD_SHA WORKFLOW_FILE

``RUN_REPO_CLONE`` is a fresh clone of ``klucilla/refute-replications`` made on the maintainer's
machine (never inside a run), ``HEAD_SHA`` the commit to check (the default branch's head before a
dispatch; a run's ``head_sha`` after it) and ``WORKFLOW_FILE`` the locked bundle's
``workflow/replicate.yml``. It passes only if, at ``HEAD_SHA``, the repository's tree holds exactly
one file, ``.github/workflows/replicate.yml``, whose git blob id is the blob id of the locked file
with LF line endings. This check, run outside the workflow, is the anchor of the workflow's
identity; the workflow's own check of its blob is defence in depth only, since it runs inside the
code being checked.

It prints one line, ``run-identity: pass <blob>`` or ``run-identity: fail <reason>``, and exits 0
or 3. It runs ``git`` read-only and nothing else.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

WORKFLOW_PATH = ".github/workflows/replicate.yml"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")


def git_blob_id(data: bytes) -> str:
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree_entries(clone: Path, head: str) -> list[tuple[str, str, str]]:
    """``(mode, blob, path)`` of every entry of ``head``'s tree, recursively."""
    out = subprocess.run(
        ["git", "-C", str(clone), "ls-tree", "-r", "-z", "--full-tree", head],
        check=True,
        capture_output=True,
        timeout=120,
    ).stdout
    entries = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, kind, obj = meta.decode("ascii").split()
        entries.append((mode if kind == "blob" else kind, obj, path.decode("utf-8")))
    return entries


def check(clone: Path, head: str, workflow_file: Path) -> tuple[str | None, str]:
    want = git_blob_id(Path(workflow_file).read_bytes())
    if not HEX40.match(head):
        return "head", want
    try:
        entries = tree_entries(clone, head)
    except (OSError, subprocess.SubprocessError, ValueError):
        return "git", want
    if [(m, p) for m, _, p in entries] != [("100644", WORKFLOW_PATH)]:
        return "tree", want
    if entries[0][1] != want:
        return "blob", want
    return None, want


def main(argv: list[str]) -> int:
    try:
        reason, blob = check(Path(argv[0]), argv[1], Path(argv[2]))
    except (IndexError, OSError):
        reason, blob = "input", ""
    print(f"run-identity: pass {blob}" if reason is None else f"run-identity: fail {reason}")
    return 0 if reason is None else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
