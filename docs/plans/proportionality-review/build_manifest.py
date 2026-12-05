"""Block DT (STRATEGY-2026-12-05, item 4; #218): the blind-review package of the proportionality
rule draft. ``build`` cuts ROADMAP.md's "How phases work" section into
``roadmap-how-phases-work.md`` and writes ``MANIFEST.json`` with the size and SHA-256 of every file
the reviewer receives; ``check`` recomputes them from the working tree, or from a commit with
``--ref <sha>``, and exits 1 on any difference. No data is read. Labels: ``exploratory``,
``method_status: not_validated``.

    build_manifest.py build
    build_manifest.py check [--ref <sha>]
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "docs" / "plans" / "proportionality-review"
EXCERPT = "docs/plans/proportionality-review/roadmap-how-phases-work.md"
FILES = (
    "docs/plans/proportionality-rule-draft.md",
    "CLAUDE.md",
    EXCERPT,
    "docs/data-publication.md",
)
PROMPT = "docs/plans/proportionality-review/prompt.md"
START, END = "## How phases work\n", "## Cross-cutting principles\n"


def read(rel: str, ref: str | None) -> bytes:
    if ref is None:
        return (ROOT / rel).read_bytes()
    return subprocess.run(
        ["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, check=True
    ).stdout


def entry(data: bytes) -> dict:
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def excerpt(roadmap: bytes) -> bytes:
    text = roadmap.decode("utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise SystemExit("refused: the ROADMAP markers are not unique")
    return text[text.index(START) : text.index(END)].encode("utf-8")


def manifest(ref: str | None) -> dict:
    roadmap = read("ROADMAP.md", ref)
    return {
        "schema": "refute-proportionality-review-manifest-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "review": (
            "STRATEGY-2026-12-05 item 4 (#218, comment 7442130282): one fresh read-only Fable"
            " blind review (claude-fable-5-2) by the adviser of the one-page proportionality rule"
            " draft; at most 400,000 tokens"
        ),
        "roadmap_excerpt": {
            "of": "ROADMAP.md",
            "sha256": hashlib.sha256(roadmap).hexdigest(),
            "from_line": START.strip(),
            "to_before": END.strip(),
        },
        "prompt": {"path": PROMPT, **entry(read(PROMPT, ref))},
        "files": {rel: entry(read(rel, ref)) for rel in FILES},
    }


def main() -> int:
    if sys.argv[1] == "build":
        (ROOT / EXCERPT).write_bytes(excerpt((ROOT / "ROADMAP.md").read_bytes()))
        text = json.dumps(manifest(None), indent=1) + "\n"
        (HERE / "MANIFEST.json").write_text(text, "utf-8", newline="\n")
        print(text)
        return 0
    ref = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--ref" else None
    if excerpt(read("ROADMAP.md", ref)) != read(EXCERPT, ref):
        print("excerpt differs from ROADMAP.md")
        return 1
    stored = json.loads(read("docs/plans/proportionality-review/MANIFEST.json", ref))
    ok = stored == manifest(ref)
    print("manifest holds" if ok else "manifest differs")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
