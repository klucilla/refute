"""Write an excerpt of a CI job log: chosen lines, numbered, with the full log's SHA-256 and size.

    log_excerpt.py <log> <out.md> <job-url> <first>-<last> [<first>-<last> ...]

The full logs cannot be committed: they hold the ids of the privacy check's own tests (a user path
and the application-data folder as test inputs), which ``scripts/commit_checked.py`` refuses. The
excerpt keeps each chosen line byte for byte (decoded as UTF-8), prefixed by its 1-based number in
the log; the header gives the log's size and SHA-256, so a copy fetched again from GitHub
(``gh api --allow-escape-sequences repos/klucilla/refute/actions/jobs/<id>/logs``, while GitHub
keeps it) can be checked against it. The output must not exist.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    log, out, url = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if out.exists():
        raise SystemExit(f"refused: {out} exists already")
    data = log.read_bytes()
    lines = data.decode("utf-8-sig").split("\n")
    sha = hashlib.sha256(data).hexdigest()
    body = [
        f"# CI job log excerpt: {log.name}",
        "",
        f"- Job: <{url}>",
        f"- Full log: {len(data):,} bytes, SHA-256 `{sha}` (fetched with",
        "  `gh api --allow-escape-sequences .../actions/jobs/<id>/logs` on 2026-12-01; it",
        "  begins with a UTF-8 BOM, and the line numbers below count from 1 after it).",
        "- Written by `docs/validation/v0.5.15/tools/log_excerpt.py`; each line is copied as",
        "  it is.",
        "",
        "```text",
    ]
    for span in sys.argv[4:]:
        first, last = (int(x) for x in span.split("-"))
        for n in range(first, last + 1):
            body.append(f"{n:5d}: {lines[n - 1]}")
        body.append("  ...")
    body += ["```", ""]
    out.write_text("\n".join(body), encoding="utf-8", newline="\n")
    print(out, len(data), hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
