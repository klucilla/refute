"""CC (#218, block CC, item 8): removal of Codex's fidelity round's clean checkout and temp files.

    cc_codex.py remove   # removes the worktree and the temporary answer and events files

``remove`` deletes only literal paths inside ``.cache/v0514`` (a prefix guard; no link or
junction anywhere on the path): it runs ``git worktree remove --force`` on the checkout, and
deletes the temporary answer only if it is byte-equal to its stored copy at ``HEAD``, and the
events file only if the stored record at ``HEAD`` names the thread id the events file holds.
Prints one JSON object.
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = (ROOT / ".cache/v0514").resolve()
CHECKOUT = ".cache/v0514/pd3-fid-checkout"
ANSWER = ".cache/v0514/pd3-fid-answer.md"
EVENTS = ".cache/v0514/pd3-fid-events.jsonl"
STORED_ANSWER = "docs/plans/process-diet-3-codex/round-2/answer.md"
STORED_RECORD = "docs/plans/process-diet-3-codex/round-2/RECORD.md"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _is_link(p: Path) -> bool:
    st = os.lstat(p)
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def _guarded(rel: str) -> Path:
    p = ROOT / rel
    chain = [p, *p.parents]
    for q in chain:
        if q == ROOT.parent:
            break
        if os.path.lexists(q) and _is_link(q):
            raise SystemExit(json.dumps({"ok": False, "error": f"{q} is a link or junction"}))
    if BASE not in p.resolve().parents:
        raise SystemExit(json.dumps({"ok": False, "error": f"{rel} is outside .cache/v0514"}))
    return p


def _thread_id(events: Path) -> str:
    for line in events.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("thread_id"):
            return str(obj["thread_id"])
    return ""


def main() -> int:
    if sys.argv[1:] != ["remove"]:
        print(json.dumps({"ok": False, "error": "usage: cc_codex.py remove"}))
        return 2
    done: dict[str, object] = {}
    co = _guarded(CHECKOUT)
    if co.exists():
        r = _git("worktree", "remove", "--force", CHECKOUT)
        done[CHECKOUT] = r.returncode == 0 and not co.exists()
    ans = _guarded(ANSWER)
    if ans.is_file():
        blob = _git("show", f"HEAD:{STORED_ANSWER}")
        if blob.returncode == 0 and blob.stdout == ans.read_bytes():
            ans.unlink()
            done[ANSWER] = not ans.exists()
        else:
            done[ANSWER] = "kept: not byte-equal to its stored copy at HEAD"
    ev = _guarded(EVENTS)
    if ev.is_file():
        record = _git("show", f"HEAD:{STORED_RECORD}")
        tid = _thread_id(ev)
        if record.returncode == 0 and tid and tid in record.stdout.decode("utf-8"):
            ev.unlink()
            done[EVENTS] = not ev.exists()
        else:
            done[EVENTS] = "kept: the stored record at HEAD does not name its thread id"
    ok = all(v is True for v in done.values())
    print(json.dumps({"ok": ok, "removed": done}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
