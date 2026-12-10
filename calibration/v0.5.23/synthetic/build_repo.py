"""Builds the synthetic author repository of the v0.5.23 tests: a git repository whose single
commit holds ``synthetic/tree/``, with fixed author, committer and dates, so its commit SHA is the
one the synthetic ``pins.json`` files name.

    python -I -B build_repo.py DEST

``DEST`` must not exist. Only ``git`` runs; nothing reads the network.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = {
    "GIT_AUTHOR_NAME": "synthetic",
    "GIT_AUTHOR_EMAIL": "synthetic@example.invalid",
    "GIT_AUTHOR_DATE": "2026-12-10T00:00:00+0000",
    "GIT_COMMITTER_NAME": "synthetic",
    "GIT_COMMITTER_EMAIL": "synthetic@example.invalid",
    "GIT_COMMITTER_DATE": "2026-12-10T00:00:00+0000",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_TERMINAL_PROMPT": "0",
}
GIT = [
    "git",
    "-c",
    "core.autocrlf=false",
    "-c",
    "commit.gpgsign=false",
    "-c",
    "core.hooksPath=" + os.devnull,
]


def build(dest: Path, tree: Path | None = None) -> str:
    shutil.copytree(tree or HERE / "tree", dest)
    env = {**os.environ, **ENV}
    run = dict(cwd=dest, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([*GIT, "init", "-q"], **run)
    subprocess.run([*GIT, "add", "-A"], **run)
    subprocess.run([*GIT, "commit", "-q", "-m", "synthetic"], **run)
    out = subprocess.run(
        [*GIT, "rev-parse", "HEAD"], cwd=dest, env=env, check=True, capture_output=True
    )
    return out.stdout.decode().strip()


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
