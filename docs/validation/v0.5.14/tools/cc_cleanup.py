"""Block CC (#218), items 5 and 6, and its continuation: delete leftovers in ``.cache/v0514`` by
literal path with a prefix guard.

    cc_cleanup.py part2 | pd3

``part2`` deletes the gate's events copy, the upload copy of the manifest (and its folder), the
copies of the Zenodo API answer and comparison report, and the description diagnostic script.
``pd3`` deletes the source of the Process diet 3 confirmation review (and its folder). A target that
has a committed copy is deleted only if it is byte-equal to that copy at ``HEAD``. Guards: inside
``.cache/v0514`` (resolved), not a link or junction, not tracked by git, a file. Each deleted path
is listed. Prints one JSON object.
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
TARGETS = {
    "part2": (
        (".cache/v0514/gate-events-copy.jsonl", None),
        (".cache/v0514/zenodo-upload/MANIFEST-sha256.json",
         "docs/validation/v0.5.14/zenodo/MANIFEST-sha256-r2.json"),
        (".cache/v0514/zenodo-api-24697706.json",
         "docs/validation/v0.5.14/zenodo/published-record-2026-11-30-api.json"),
        (".cache/v0514/zenodo-check-24697706.json",
         "docs/validation/v0.5.14/zenodo/published-record-2026-11-30-check.json"),
        (".cache/v0514/desc_ws_check.py", None),
        (".cache/v0514/fidelity-draft.json", None),
    ),
    "pd3": (
        (".cache/v0514/pd3-confirmation-review/answer.md",
         "docs/plans/process-diet-3-confirmation-review/answer.md"),
    ),
}  # fmt: skip


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603,S607


def _linkish(p: Path) -> bool:
    if not os.path.lexists(p):
        return False
    st = os.lstat(p)
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def _problem(rel: str, committed: str | None) -> str | None:
    p = ROOT / rel
    chain = [p, *p.parents]
    if any(_linkish(q) for q in chain if ROOT in q.parents or q == ROOT):
        return "a link or junction on the path"
    if BASE not in p.resolve().parents:
        return "outside .cache/v0514"
    if _git("ls-files", "--", rel).stdout.strip():
        return "tracked by git"
    if not p.is_file():
        return "not a file"
    if committed is not None:
        blob = _git("show", f"HEAD:{committed}")
        if blob.returncode != 0 or blob.stdout != p.read_bytes():
            return f"not byte-equal to {committed} at HEAD"
    return None


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in TARGETS:
        print(json.dumps({"ok": False, "error": "usage: cc_cleanup.py part2|pd3"}))
        return 2
    rows = []
    for rel, committed in TARGETS[mode]:
        why = _problem(rel, committed)
        row = {"path": rel, "reason_kept": why, "deleted": False}
        if why is None:
            p = ROOT / rel
            row["bytes"] = p.stat().st_size
            p.unlink()
            row["deleted"] = not p.exists()
            folder = p.parent
            if folder.resolve() != BASE and BASE in folder.resolve().parents:
                if not any(folder.iterdir()):
                    folder.rmdir()
                    row["folder_removed"] = folder.relative_to(ROOT).as_posix()
        rows.append(row)
    ok = all(r["deleted"] for r in rows)
    print(json.dumps({"ok": ok, "mode": mode, "targets": rows}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
