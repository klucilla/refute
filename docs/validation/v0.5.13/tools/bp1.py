"""BP1 (#218, block BP): the storage of the blind review of specification correction 4 and
amendment 10 revision 2. Read only, except ``delete``.

    bp1.py check <gh2 run folder of 7263790474> <… of 7264151266> <… of 7264162968>
    bp1.py stored
    bp1.py delete

- ``check``: before any copy. The SHA-256 and size of the three files in the adviser's folder
  ``.cache/v0513/blind-review-c4/`` against the maintainer's values in block BP; then each comment
  body, as ``gh api repos/klucilla/refute/issues/comments/<id> --jq .body`` printed it (the metered
  gh2 run's ``stdout.txt``, bound to the journal by its SHA-256), against the value and size the
  package's MANIFEST.md lists for ``decisions/comment-<id>.md``.
- ``stored``: after the copies are committed. Each stored file's blob at HEAD has the same SHA-256
  as its source.
- ``delete``: deletes the three files of ``.cache/v0513/blind-review-c4/`` and then that folder,
  by literal path with a prefix guard (inside ``.cache/v0513/``). Only if every stored copy is
  committed at HEAD, equal to the working tree, and has the SHA-256 of its source now. The folder
  must hold exactly those three files.

Prints one JSON line. Offline except for git. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ".cache/v0513/blind-review-c4"
DEST = "docs/plans/v0.5.13-spec-correction-4-blind-review"
JOURNAL = "docs/validation/v0.5.13/log.jsonl"
# the maintainer's values, block BP (#218), item 1
EXPECTED = {
    "answer.md": (20095, "4387a7f6f97ee768db8728369985c31ca3652df7d4c11120b281e028ce10ffe1"),
    "PROMPT.md": (6926, "15611181d40567b3065c2224fe4225364affcb030709c7c894f6c07965139dfd"),
    "MANIFEST.md": (7901, "4d5a2cd5987219879fc9f07c1e9e95c925a6e46763049b4fd67b475390d3bf8a"),
}
COMMENTS = ("7263790474", "7264151266", "7264162968")
# each source and the path its copy takes in the repository
COPIES = {
    f"{SRC}/answer.md": f"{DEST}/result/answer.md",
    f"{SRC}/PROMPT.md": f"{DEST}/PROMPT.md",
    f"{SRC}/MANIFEST.md": f"{DEST}/MANIFEST.md",
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)  # noqa: S603, S607


def manifest_entries(text: str) -> dict[str, tuple[int, str]]:
    """``{file: (bytes, sha256)}`` from the package MANIFEST.md's table."""
    out = {}
    for m in re.finditer(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \|", text, flags=re.M):
        out[m.group(1)] = (int(m.group(2)), m.group(3))
    return out


def journal_stdout_ok(run_dir: Path) -> bool:
    """The run folder's stdout is the one a successful gh2 launch recorded in the journal."""
    data = (run_dir / "stdout.txt").read_bytes()
    want = sha(data)
    for line in (ROOT / JOURNAL).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if (
            e.get("event") == "after"
            and e.get("unit") == "gh2"
            and e.get("exit_code") == 0
            and e.get("stdout_sha256") == want
            and str(e.get("attempt_id", ""))[:12] == run_dir.name.split("__")[-1]
        ):
            return True
    return False


def check(run_dirs: list[str]) -> int:
    files = {}
    for name, (size, want) in EXPECTED.items():
        data = (ROOT / SRC / name).read_bytes()
        equal = len(data) == size and sha(data) == want
        files[name] = {"bytes": len(data), "sha256": sha(data), "expected_bytes": size,
                       "expected_sha256": want, "equal": equal}  # fmt: skip
    entries = manifest_entries((ROOT / SRC / "MANIFEST.md").read_text(encoding="utf-8"))
    comments = {}
    for cid, run in zip(COMMENTS, run_dirs, strict=True):
        d = ROOT / run
        data = (d / "stdout.txt").read_bytes()
        size, want = entries.get(f"decisions/comment-{cid}.md", (None, None))
        comments[cid] = {"run": run, "bytes": len(data), "sha256": sha(data),
                         "manifest_bytes": size, "manifest_sha256": want,
                         "journal_bound": journal_stdout_ok(d),
                         "equal": len(data) == size and sha(data) == want}  # fmt: skip
    ok = all(v["equal"] for v in files.values()) and all(
        v["equal"] and v["journal_bound"] for v in comments.values()
    )
    print(json.dumps({"files": files, "comments": comments, "ok": ok}))
    return 0


def stored_pairs() -> dict[str, str]:
    pairs = dict(COPIES)
    for cid in COMMENTS:
        pairs[f"comment {cid}"] = f"{DEST}/decisions/comment-{cid}.md"
    return pairs


def stored() -> int:
    rows = {}
    for src, dst in stored_pairs().items():
        blob = _git("show", f"HEAD:{dst}")
        rows[dst] = {"source": src, "committed": blob.returncode == 0,
                     "blob_sha256": sha(blob.stdout) if blob.returncode == 0 else None}  # fmt: skip
        if src in COPIES:
            want = EXPECTED[Path(src).name][1]
        else:
            entries = manifest_entries((ROOT / SRC / "MANIFEST.md").read_text(encoding="utf-8"))
            want = entries[f"decisions/comment-{src.split()[-1]}.md"][1]
        rows[dst]["expected_sha256"] = want
        rows[dst]["equal"] = rows[dst]["blob_sha256"] == want
    print(json.dumps({"stored": rows, "ok": all(r["equal"] for r in rows.values())}))
    return 0


def delete_problems() -> list[str]:
    bad = []
    base = (ROOT / ".cache" / "v0513").resolve()
    folder = (ROOT / SRC).resolve()
    if not folder.is_relative_to(base) or folder == base:
        bad.append("the folder is not inside .cache/v0513 (prefix guard)")
        return bad
    names = sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []
    if names != sorted(EXPECTED):
        bad.append(f"the folder does not hold exactly the three files: {names}")
    for src, dst in COPIES.items():
        blob = _git("show", f"HEAD:{dst}")
        tree = (ROOT / dst).read_bytes() if (ROOT / dst).is_file() else None
        data = (ROOT / src).read_bytes() if (ROOT / src).is_file() else None
        if blob.returncode != 0 or tree != blob.stdout or data is None or sha(data) != sha(tree):
            bad.append(f"{dst} is not committed equal to its source")
    return bad


def delete() -> int:
    bad = delete_problems()
    if bad:
        print(json.dumps({"refused": bad, "deleted": []}))
        return 1
    deleted = []
    for name in sorted(EXPECTED):
        p = (ROOT / SRC / name).resolve()
        data = p.read_bytes()
        p.unlink()
        deleted.append({"path": f"{SRC}/{name}", "sha256": sha(data), "exists_after": p.exists()})
    folder = (ROOT / SRC).resolve()
    folder.rmdir()
    deleted.append({"path": SRC, "folder": True, "exists_after": folder.exists()})
    print(json.dumps({"deleted": deleted}))
    return 0 if not any(d["exists_after"] for d in deleted) else 1


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check" and len(sys.argv) == 5:
        return check(sys.argv[2:])
    if mode == "stored" and len(sys.argv) == 2:
        return stored()
    if mode == "delete" and len(sys.argv) == 2:
        return delete()
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
