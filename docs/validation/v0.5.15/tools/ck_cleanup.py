"""Block CM, step 6: delete .cache/ck after its records were stored in the repository.

Dry run by default; ``--run`` deletes. Every path goes through scripts/cache_guard.py
(inside=".cache/ck"). The three git worktrees are removed with ``git worktree remove --force``
first. Then each remaining top-level entry is deleted by its literal path: a file with unlink; a
folder after a walk of its descendants (os.lstat, no following) in which the only link allowed is
the known junction .cache/ck/exp-wt/repo/.cache/lock-compat/wt-x/j, whose target must resolve
inside .cache/ck: it is removed as a link (os.rmdir removes a junction, not its target) before
shutil.rmtree. Any other link refuses that folder. Prints one JSON line per path.
"""

import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
BASE = ".cache/ck"
WORKTREES = (".cache/ck/guard-checkout", ".cache/ck/demo-checkout", ".cache/ck/text-checkout")
KNOWN_LINK = ".cache/ck/exp-wt/repo/.cache/lock-compat/wt-x/j"
RUN = "--run" in sys.argv


def emit(**kw):
    print(json.dumps(kw), flush=True)


def writable_then_retry(root: Path):
    """rmtree's error handler: git marks its object files read-only on Windows; clear that
    attribute and retry, only for a path inside ``root`` that is not a link."""

    def handler(func, path, exc):
        p = Path(path)
        if not p.is_relative_to(root) or guard.is_link(p) or not isinstance(exc, PermissionError):
            raise exc
        os.chmod(p, stat.S_IWRITE)
        func(path)

    return handler


def links_under(folder: Path) -> list[Path]:
    found, stack = [], [folder]
    while stack:
        current = stack.pop()
        with os.scandir(current) as it:
            for entry in it:
                p = Path(entry.path)
                if guard.is_link(p):
                    found.append(p)
                elif stat.S_ISDIR(os.lstat(p).st_mode):
                    stack.append(p)
    return found


for rel in WORKTREES:
    p = guard.check(rel, inside=BASE)
    if not p.is_dir():
        emit(path=rel, action="absent")
        continue
    if RUN:
        r = subprocess.run(
            ["git", "worktree", "remove", "--force", str(p)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        emit(path=rel, action="git worktree remove", exit=r.returncode, gone=not p.exists())
    else:
        emit(path=rel, action="would git worktree remove")

ck = ROOT / ".cache" / "ck"
for entry in sorted(ck.iterdir(), key=lambda q: q.name):
    rel = f"{BASE}/{entry.name}"
    p = guard.check(rel, inside=BASE)
    if p.is_file() and not guard.is_link(p):
        if RUN:
            p.unlink()
        emit(path=rel, action="unlink" if RUN else "would unlink", gone=not p.exists())
        continue
    links = links_under(p)
    known = ROOT / KNOWN_LINK
    others = [q for q in links if q != known]
    if others:
        emit(path=rel, action="refused", links=[str(q) for q in others])
        continue
    if known in links:
        target = known.resolve()
        if not target.is_relative_to(ck.resolve()):
            emit(path=rel, action="refused", reason=f"the junction points to {target}")
            continue
        if RUN:
            os.rmdir(known)  # removes the junction itself
        emit(
            path=KNOWN_LINK, action="rmdir link" if RUN else "would rmdir link", target=str(target)
        )
    if RUN:
        shutil.rmtree(p, onexc=writable_then_retry(p))
    emit(path=rel, action="rmtree" if RUN else "would rmtree", gone=not p.exists())
