"""The published description of Zenodo record 24697706 against metadata.json's (#218, block CC,
continuation). Read only.

    description_hashes.py <saved API answer.json>

Prints, for the published description and for the expected one (metadata.json's with the accepted
phrase change), the length and SHA-256 (UTF-8); the count and placement of the newlines in the
published one; and whether the two are equal once those newlines are removed.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OLD = "Proposed dataset license, pending the maintainer's approval:"
NEW = "Dataset license:"


def main() -> int:
    pub = json.loads((ROOT / sys.argv[1]).read_bytes())["metadata"]["description"]
    meta = ROOT / "docs/validation/v0.5.14/zenodo/metadata.json"
    exp = json.loads(meta.read_text(encoding="utf-8"))["description"].replace(OLD, NEW)
    nls = [i for i, ch in enumerate(pub) if ch == "\n"]
    out = {
        "published": {"chars": len(pub), "sha256": hashlib.sha256(pub.encode()).hexdigest()},
        "expected": {"chars": len(exp), "sha256": hashlib.sha256(exp.encode()).hexdigest()},
        "published_newlines": len(nls),
        "each_newline_between_p_tags": all(
            pub[i - 4 : i] == "</p>" and pub[i + 1 : i + 4] == "<p>" for i in nls
        ),
        "equal_after_phrase_change_and_newline_removal": pub.replace("\n", "") == exp,
    }
    print(json.dumps(out, indent=1))
    return 0 if out["equal_after_phrase_change_and_newline_removal"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
