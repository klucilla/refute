"""CA2 (#218, block CA, item 2): the v0.5.14 gate's prompt, and the removal of its clean checkout.

    ca_gate.py prompt   # writes .cache/v0514/gate-prompt.md; prints both SHA-256
    ca_gate.py remove   # removes the worktree and the temporary answer and events files

``prompt`` reads ``.claude/commands/gate-review.md`` from its committed blob at ``HEAD`` and
replaces ``$ARGUMENTS`` with ``v0.5.14 (The F1 real-noise finding)``, and nothing else; the output
must not exist. ``remove`` deletes only literal paths inside ``.cache/v0514`` (a prefix guard;
never a link): it runs ``git worktree remove --force`` on the checkout and deletes the temporary
answer and events files if present. Prints one JSON object.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = (ROOT / ".cache/v0514").resolve()
PROTOCOL = ".claude/commands/gate-review.md"
PHASE = "v0.5.14 (The F1 real-noise finding)"
PROMPT = ".cache/v0514/gate-prompt.md"
CHECKOUT = ".cache/v0514/gate-checkout"
TEMP = (".cache/v0514/gate-answer.md", ".cache/v0514/gate-events.jsonl")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _guarded(rel: str) -> Path:
    p = ROOT / rel
    st = os.lstat(p) if os.path.lexists(p) else None
    if st and (stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400):
        raise SystemExit(json.dumps({"ok": False, "error": f"{rel} is a link"}))
    if BASE not in p.resolve().parents:
        raise SystemExit(json.dumps({"ok": False, "error": f"{rel} is outside .cache/v0514"}))
    return p


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "prompt":
        blob = _git("show", f"HEAD:{PROTOCOL}")
        out = _guarded(PROMPT)
        if blob.returncode != 0 or out.exists():
            print(json.dumps({"ok": False, "error": "no protocol blob, or the prompt exists"}))
            return 1
        text = blob.stdout.decode("utf-8")
        if text.count("$ARGUMENTS") != 1:
            print(json.dumps({"ok": False, "error": "$ARGUMENTS is not there exactly once"}))
            return 1
        data = text.replace("$ARGUMENTS", PHASE).encode("utf-8")
        out.write_bytes(data)
        print(json.dumps({"ok": True, "protocol_sha256": hashlib.sha256(blob.stdout).hexdigest(),
                          "prompt_sha256": hashlib.sha256(data).hexdigest(),
                          "prompt_bytes": len(data)}))  # fmt: skip
        return 0
    if mode == "remove":
        done = {}
        co = _guarded(CHECKOUT)
        if co.exists():
            r = _git("worktree", "remove", "--force", CHECKOUT)
            done[CHECKOUT] = r.returncode == 0 and not co.exists()
        for rel in TEMP:
            p = _guarded(rel)
            if p.is_file():
                p.unlink()
                done[rel] = not p.exists()
        print(json.dumps({"ok": all(done.values()), "removed": done}))
        return 0 if all(done.values()) else 1
    print(json.dumps({"ok": False, "error": "usage: ca_gate.py prompt|remove"}))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
