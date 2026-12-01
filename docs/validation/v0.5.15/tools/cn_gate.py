"""Block CN, step 3 (#218; END-V0515, item 3): the v0.5.15 gate's checkout, prompt and cleanup.

    cn_gate.py checkout   # git worktree add --detach of the reviewed commit; checks HEAD and clean
    cn_gate.py prompt     # writes .cache/v0515/gate-prompt.md; prints both SHA-256
    cn_gate.py remove     # removes the worktree and the temporary answer and events files

The reviewed commit is the one END-V0515 names (#218 comment 7320700446, item 3):
5406a6461d378713d75112e8ad79ab52328e2037. ``prompt`` reads ``.claude/commands/gate-review.md``
from its committed blob at that commit and replaces ``$ARGUMENTS`` with the phase's name, and
nothing else; the output must not exist. ``remove`` deletes only literal paths inside
``.cache/v0515`` through ``scripts/cache_guard.py`` (no link, junction or reparse point on any
component, exact case, no 8.3 name): ``git worktree remove --force`` on the checkout, then the
temporary files in ``TEMP`` if present. Prints one JSON object.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REVIEWED = "5406a6461d378713d75112e8ad79ab52328e2037"
PROTOCOL = ".claude/commands/gate-review.md"
PHASE = "v0.5.15 (`refute demo` and the v0.5.6 showcase)"
BASE = ".cache/v0515"
PROMPT = ".cache/v0515/gate-prompt.md"
CHECKOUT = ".cache/v0515/gate-checkout"
# Temporary files already stored: the answer and the prompt (byte for byte in docs/gates/), the
# events (thread and usage in the gate's record; the copy made to read them), and the texts already
# posted on GitHub or used as a commit message.
TEMP = (
    ".cache/v0515/gate-answer.md",
    ".cache/v0515/gate-prompt.md",
    ".cache/v0515/gate-events.jsonl",
    ".cache/v0515/gate-events-copy.jsonl",
    ".cache/v0515/cn-record.md",
    ".cache/v0515/c59-gate.md",
    ".cache/v0515/msg-cn2.txt",
)


def _load_cache_guard():
    spec = importlib.util.spec_from_file_location("cache_guard", ROOT / "scripts/cache_guard.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cache_guard = _load_cache_guard()


def _git(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False)  # noqa: S603,S607


def _guarded(rel: str) -> Path:
    try:
        return cache_guard.check(rel, inside=BASE)
    except cache_guard.RefusedError as error:
        raise SystemExit(json.dumps({"ok": False, "error": f"refused: {error}"})) from None


def checkout() -> int:
    co = _guarded(CHECKOUT)
    if co.exists():
        print(json.dumps({"ok": False, "error": "the checkout exists already"}))
        return 1
    added = _git("worktree", "add", "--detach", CHECKOUT, REVIEWED)
    head = _git("rev-parse", "HEAD", cwd=co).stdout.decode().strip()
    status = _git("status", "--porcelain", "--untracked-files=all", cwd=co).stdout.decode()
    ok = added.returncode == 0 and head == REVIEWED and status == ""
    print(json.dumps({"ok": ok, "checkout": CHECKOUT, "head": head, "clean": status == ""}))
    return 0 if ok else 1


def prompt() -> int:
    blob = _git("show", f"{REVIEWED}:{PROTOCOL}")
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
    print(
        json.dumps(
            {
                "ok": True,
                "protocol_sha256": hashlib.sha256(blob.stdout).hexdigest(),
                "prompt_sha256": hashlib.sha256(data).hexdigest(),
                "prompt_bytes": len(data),
            }
        )
    )
    return 0


def remove() -> int:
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


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    actions = {"checkout": checkout, "prompt": prompt, "remove": remove}
    if mode not in actions:
        print(json.dumps({"ok": False, "error": "usage: cn_gate.py checkout|prompt|remove"}))
        return 2
    return actions[mode]()


if __name__ == "__main__":
    raise SystemExit(main())
