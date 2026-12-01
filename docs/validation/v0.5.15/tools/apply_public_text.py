"""Apply the approved public text of v0.5.15 (END-V0515, item 1) and prove nothing else differs.

    apply_public_text.py apply <base-commit>   # writes the three files from their blobs at <base>
    apply_public_text.py check <base-commit>   # compares the working tree with <base>; exit 0 if OK

The maintainer approved, in #218 comment 7320700446 (END-V0515), the page
``docs/showcase/v0.5.6.md`` and the README text in ``docs/showcase/readme-section-draft.md`` at
commit 5406a6461d378713d75112e8ad79ab52328e2037, with the placement the draft proposes: the
**first** block as the first lines of "Quick start", the **second** as a new section after "The
problem it works on today". The agent applies the README text verbatim to the root ``README.md``
and changes only the DRAFT banners of both files to an approval note citing that comment.

``apply`` builds the three files from their blobs at ``<base>``. ``check`` is independent of
``apply``'s construction: it diffs each working file against its blob at ``<base>`` line by line
and requires (1) ``README.md``: insertions only, exactly two, whose lines are the draft's two
blocks verbatim (each followed by one blank line), the second block right before the line
"## Quick start" and the first right after that heading and its blank line; (2) each of the two
showcase files: one replaced run of lines, the old run being exactly its DRAFT banner (the first
blockquote that starts with "> **DRAFT, not approved") and the new run a blockquote that cites the
comment; (3) ``git status`` lists no other changed or untracked path than these three files,
``README-pypi.md`` (generated from ``README.md``, and only if ``scripts/make_pypi_readme.py
--check`` passes) and this script (and its output record). It prints one JSON object.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
COMMENT_ID = "7320700446"
COMMENT_URL = f"https://github.com/klucilla/refute/issues/218#issuecomment-{COMMENT_ID}"
README = "README.md"
README_PYPI = "README-pypi.md"
PAGE = "docs/showcase/v0.5.6.md"
DRAFT = "docs/showcase/readme-section-draft.md"
SELF = "docs/validation/v0.5.15/tools/apply_public_text.py"
RECORD = "docs/validation/v0.5.15/public-text-check.json"
LABEL_1 = "**Quick start, first lines (proposed):**"
LABEL_2 = "**New section (proposed):**"
QUICK_START = "## Quick start"
SECTION_BEFORE = "## The problem it works on today"
BANNER_START = "> **DRAFT, not approved"


def blob(base: str, path: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{base}:{path}"], cwd=ROOT, capture_output=True, check=True
    ).stdout


def lines_of(data: bytes) -> list[str]:
    text = data.decode("utf-8")
    if "\r" in text:
        raise SystemExit(f"CR in a file: not expected ({text[:40]!r})")
    return text.split("\n")


def banner_span(lines: list[str]) -> tuple[int, int]:
    start = next(i for i, line in enumerate(lines) if line.startswith(BANNER_START))
    end = start
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    return start, end


def strip_blank(block: list[str]) -> list[str]:
    while block and not block[0].strip():
        block = block[1:]
    while block and not block[-1].strip():
        block = block[:-1]
    return block


def draft_blocks(draft: list[str]) -> tuple[list[str], list[str]]:
    rules = [i for i, line in enumerate(draft) if line == "---"]
    if len(rules) != 2:
        raise SystemExit(f"the draft has {len(rules)} rules, not 2")
    inner = draft[rules[0] + 1 : rules[1]]
    i1, i2 = inner.index(LABEL_1), inner.index(LABEL_2)
    if not i1 < i2 or inner.count(LABEL_1) != 1 or inner.count(LABEL_2) != 1:
        raise SystemExit("the draft's labels are not as expected")
    if any(line.strip() for line in inner[:i1]):
        raise SystemExit("text before the first label")
    return strip_blank(inner[i1 + 1 : i2]), strip_blank(inner[i2 + 1 :])


def note(kind: str, base: str, sha: str) -> list[str]:
    head = (
        f"> **Approved public text** (phase v0.5.15): the maintainer approved this {kind} in "
        f"[#218, comment {COMMENT_ID}]({COMMENT_URL}) (END-V0515, item 1), as the blob of commit "
        f"`{base}` with SHA-256 `{sha}`."
    )
    if kind == "page":
        return [head, "> Since then only this note has changed."]
    return [
        head,
        '> Placement, as proposed and approved: the first block as the first lines of "Quick',
        '> start", the second as a new section after "The problem it works on today". It is',
        "> applied verbatim to the root `README.md`; since then only this note has changed.",
    ]


def built(base: str) -> dict[str, str]:
    full = subprocess.run(
        ["git", "rev-parse", "--verify", f"{base}^{{commit}}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    out: dict[str, str] = {}
    draft_raw = blob(full, DRAFT)
    draft = lines_of(draft_raw)
    block_1, block_2 = draft_blocks(draft)
    readme = lines_of(blob(full, README))
    if readme.count(QUICK_START) != 1 or readme.count(SECTION_BEFORE) != 1:
        raise SystemExit("README headings are not as expected")
    q = readme.index(QUICK_START)
    if readme[q + 1] != "" or readme[q - 1] != "":
        raise SystemExit("README: no blank line around the Quick start heading")
    new = readme[:q] + block_2 + [""] + [QUICK_START, ""] + block_1 + [""] + readme[q + 2 :]
    out[README] = "\n".join(new)
    for path, kind in ((PAGE, "page"), (DRAFT, "README text")):
        raw = blob(full, path)
        lines = lines_of(raw)
        s, e = banner_span(lines)
        lines = lines[:s] + note(kind, full, hashlib.sha256(raw).hexdigest()) + lines[e:]
        out[path] = "\n".join(lines)
    return out


def apply(base: str) -> dict[str, object]:
    for path, text in built(base).items():
        (ROOT / path).write_bytes(text.encode("utf-8"))
    return {"mode": "apply", "written": [README, PAGE, DRAFT]}


def check(base: str) -> dict[str, object]:
    full = subprocess.run(
        ["git", "rev-parse", "--verify", f"{base}^{{commit}}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    report: dict[str, object] = {"mode": "check", "base": full}
    problems: list[str] = []
    block_1, block_2 = draft_blocks(lines_of(blob(full, DRAFT)))

    old = lines_of(blob(full, README))
    cur = lines_of((ROOT / README).read_bytes())
    ops = [
        op
        for op in difflib.SequenceMatcher(a=old, b=cur, autojunk=False).get_opcodes()
        if op[0] != "equal"
    ]
    inserted = [cur[j1:j2] for tag, _i1, _i2, j1, j2 in ops if tag == "insert"]
    if any(op[0] != "insert" for op in ops):
        problems.append("README: a change other than an insertion")
    # The two inserted runs, whatever way difflib aligns the blank lines, must be the blocks.
    expected_readme = built(full)[README].split("\n")
    if cur != expected_readme:
        problems.append("README: not the base with the two blocks at the approved places")
    joined = [line for run in inserted for line in run]
    if Counter(joined) != Counter(block_1 + block_2 + ["", ""]):
        problems.append("README: the inserted lines are not the two blocks plus one blank each")
    q_old, q_cur = old.index(QUICK_START), cur.index(QUICK_START)
    if cur[q_old : q_old + len(block_2)] != block_2:
        problems.append("README: the second block is not right before the Quick start heading")
    if cur[q_cur + 2 : q_cur + 2 + len(block_1)] != block_1:
        problems.append("README: the first block is not the first lines of Quick start")
    report["readme"] = {
        "insertions": len(inserted),
        "inserted_lines": len(joined),
        "block_1_lines": len(block_1),
        "block_2_lines": len(block_2),
        "removed_or_replaced": sum(1 for op in ops if op[0] != "insert"),
    }

    for path in (PAGE, DRAFT):
        old = lines_of(blob(full, path))
        cur = lines_of((ROOT / path).read_bytes())
        ops = [
            op
            for op in difflib.SequenceMatcher(a=old, b=cur, autojunk=False).get_opcodes()
            if op[0] != "equal"
        ]
        s, e = banner_span(old)
        entry: dict[str, object] = {"changed_runs": len(ops)}
        if len(ops) != 1 or ops[0][0] != "replace":
            problems.append(f"{path}: not exactly one replaced run")
        else:
            _tag, i1, i2, j1, j2 = ops[0]
            new_run = cur[j1:j2]
            entry.update(
                {"old_lines": [i1 + 1, i2], "banner_lines": [s + 1, e], "new_lines": [j1 + 1, j2]}
            )
            # difflib may keep a shared line; the old run must lie inside the banner, and the
            # whole banner must be gone.
            if not (s <= i1 and i2 <= e) or any(line in cur for line in old[s:e]):
                problems.append(f"{path}: the replaced run is not the DRAFT banner")
            if not all(line.startswith(">") for line in new_run) or COMMENT_URL not in "".join(
                new_run
            ):
                problems.append(f"{path}: the new run is not a note citing the comment")
        report[path] = entry

    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    paths = sorted(line[3:] for line in status)
    allowed = {README, PAGE, DRAFT, SELF, RECORD}
    # README-pypi.md is generated from README.md (scripts/make_pypi_readme.py, checked by
    # tests/test_pypi_readme.py); it may differ only as that script's --check accepts.
    generated = subprocess.run(
        [sys.executable, "scripts/make_pypi_readme.py", "--check"], cwd=ROOT, capture_output=True
    )
    report["readme_pypi_generated_check_exit"] = generated.returncode
    if generated.returncode == 0:
        allowed.add(README_PYPI)
    else:
        problems.append("README-pypi.md is not what scripts/make_pypi_readme.py writes")
    report["git_status_paths"] = paths
    if not set(paths) <= allowed:
        problems.append(f"other paths changed: {sorted(set(paths) - allowed)}")
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    report["head"] = head
    if head != full:
        problems.append("HEAD is not the base commit")
    report["problems"] = problems
    report["ok"] = not problems
    return report


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("apply", "check"):
        print(__doc__)
        return 2
    report = apply(sys.argv[2]) if sys.argv[1] == "apply" else check(sys.argv[2])
    print(json.dumps(report, indent=1))
    return 0 if report.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
