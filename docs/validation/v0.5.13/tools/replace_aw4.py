"""AW4 (#218): replace the draft diff ``docs/plans/v0.5.13-spec-correction-3-r4/diff-from-r3.patch``
(the diff Codex's round 1 saw) by the regenerated diff after round 1's fixes, without losing it.

    replace_aw4.py <new diff source> [<round>]

Checks, before anything is written (nothing is written if one fails):
- the destination is the literal path below, inside the project folder, and git does not track it;
- its bytes equal those of the preserved copy ``codex-r<round>-diff.patch`` (round 1 by default,
  1 to 3) in the same folder, which exists, so the replaced content is kept there;
- the source resolves inside ``.cache/v0513/runs/`` (a meter run's output).

Then it writes the source's bytes to the destination and prints the SHA-256 of the old content,
the new content and the destination after the write. Offline.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DST = "docs/plans/v0.5.13-spec-correction-3-r4/diff-from-r3.patch"
KEPT = "docs/plans/v0.5.13-spec-correction-3-r4/codex-r{}-diff.patch"
RUNS = ".cache/v0513/runs/"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    src = (ROOT / sys.argv[1]).resolve()
    dst = (ROOT / DST).resolve()
    rnd = sys.argv[2] if len(sys.argv) > 2 else "1"
    bad = [] if rnd in ("1", "2", "3") else ["the round is not 1, 2 or 3"]
    kept_rel = KEPT.format(rnd)
    if not src.is_relative_to((ROOT / RUNS).resolve()) or not src.is_file():
        bad.append("the source is not a meter run's file")
    if not dst.is_relative_to(ROOT.resolve()) or not dst.is_file():
        bad.append("the destination is not a file inside the project")
    tracked = subprocess.run(  # noqa: S603
        ["git", "ls-files", "--error-unmatch", DST],  # noqa: S607
        cwd=ROOT, capture_output=True, check=False,
    ).returncode == 0  # fmt: skip
    if tracked:
        bad.append("the destination is tracked")
    kept = ROOT / kept_rel
    if not bad and (not kept.is_file() or kept.read_bytes() != dst.read_bytes()):
        bad.append(f"the destination is not preserved byte for byte in {kept_rel}")
    if bad:
        print(json.dumps({"refused": bad, "written": False}))
        return 1
    old = dst.read_bytes()
    new = src.read_bytes()
    dst.write_bytes(new)
    print(json.dumps({"destination": DST, "old_sha256": sha(old), "kept_in": kept_rel,
                      "new_sha256": sha(new), "new_bytes": len(new),
                      "after_sha256": sha(dst.read_bytes())}))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
