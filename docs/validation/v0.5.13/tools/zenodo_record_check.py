"""D2 (#218, recorded at comment 7240923686): read Zenodo's public API for record 23905113, read
only, and check that its description contains the dated note of block Y.

    zenodo_record_check.py 23905113 <note file>

It sends one GET to ``https://zenodo.org/api/records/23905113``, with no token and no credentials,
and follows no redirect. The raw body goes to ``$REFUTE_RUN_OUT/record.json`` (it stays in
``.cache/``). The note file is fixed: ``.cache/v0513/x2/corrected-zenodo-note.md``, the approved
text in Markdown, read once; its ``**`` markers are removed. The description's visible text is
extracted with ``html.parser``: script, style, template and hidden elements are skipped, inline
tags join their text with no space, block tags separate it, entities are decoded, and whitespace
is collapsed on both sides before the comparison. The meter records the note file's SHA-256
(``extra_files_sha256``) and this script prints it.

The result goes to ``$REFUTE_RUN_OUT/zenodo-check.json`` and to stdout: the HTTP status, the
body's size and SHA-256, the time of the read, the record's id, DOI, version, times and files, and
five checks: the record id is the one asked for; the whole note is in the description; "34 files"
is in it; "b68ec4ff" is in it; the record has exactly one file. ``problems`` lists every failed
check; the exit code is 1 if there is any. A network failure is recorded by its exception type
only (no message, which could carry proxy details), with exit code 2. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[4]
NOTE = ".cache/v0513/x2/corrected-zenodo-note.md"
RECORD_ID = "23905113"
URL = f"https://zenodo.org/api/records/{RECORD_ID}"
UA = {"User-Agent": "refute-zenodo-check", "Accept": "application/json"}
BLOCK = {"p", "br", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "td",
         "blockquote", "pre", "hr", "table"}  # fmt: skip


SKIP = {"script", "style", "template"}
VOID = {"br", "hr", "img", "input", "meta", "link", "wbr", "col", "area", "base", "source"}


class Text(HTMLParser):
    """The visible text: script, style, template and elements with a hidden attribute are
    skipped with their subtrees."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[bool] = []

    def hidden(self) -> bool:
        return any(self.stack)

    def handle_starttag(self, tag, attrs):
        if tag in BLOCK:
            self.parts.append(" ")
        if tag not in VOID:
            self.stack.append(tag in SKIP or any(k == "hidden" for k, _ in attrs))

    def handle_endtag(self, tag):
        if tag not in VOID and self.stack:
            self.stack.pop()
        if tag in BLOCK:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden():
            self.parts.append(data)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def write(out: Path, result: dict) -> None:
    text = json.dumps(result, indent=1, ensure_ascii=False)
    (out / "zenodo-check.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def main() -> int:
    if sys.argv[1] != RECORD_ID:
        print(f"refused: only record {RECORD_ID} is approved", file=sys.stderr)
        return 2
    if Path(sys.argv[2]).as_posix() != NOTE:
        print(f"refused: the note file must be {NOTE}", file=sys.stderr)
        return 2
    note_bytes = (PROJECT / NOTE).read_bytes()
    note = norm(note_bytes.decode("utf-8").replace("**", ""))
    if len(note) < 200:
        print("refused: the note is empty or too short", file=sys.stderr)
        return 2
    out = Path(os.environ["REFUTE_RUN_OUT"])
    result: dict = {
        "url": URL,
        "read_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "note_file": NOTE,
        "note_sha256": hashlib.sha256(note_bytes).hexdigest(),
        "note_chars": len(note),
    }
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(urllib.request.Request(URL, headers=UA), timeout=120) as r:
            status, body = r.status, r.read()
    except urllib.error.HTTPError as exc:
        result.update({"fetched": False, "error_type": "HTTPError", "http_status": exc.code})
        write(out, result)
        return 2
    except (urllib.error.URLError, OSError) as exc:
        result.update({"fetched": False, "error_type": type(exc).__name__})
        write(out, result)
        return 2
    (out / "record.json").write_bytes(body)
    rec = json.loads(body)
    meta = rec.get("metadata", {})
    files = rec.get("files", [])
    if isinstance(files, dict):
        entries = files.get("entries", {})
        keys = sorted(entries) if isinstance(entries, dict) else [e.get("key") for e in entries]
    else:
        keys = [f.get("key") for f in files]
    parser = Text()
    parser.feed(meta.get("description", ""))
    parser.close()
    desc = norm("".join(parser.parts))
    checks = {
        "record_id": str(rec.get("id")) == RECORD_ID,
        "note_in_description": note in desc,
        "has_34_files": "34 files" in desc,
        "has_b68ec4ff": "b68ec4ff" in desc,
        "one_file": len(keys) == 1,
    }
    result.update({
        "fetched": True, "http_status": status,
        "body_bytes": len(body), "body_sha256": hashlib.sha256(body).hexdigest(),
        "record": {
            "id": rec.get("id"), "doi": rec.get("doi") or meta.get("doi"),
            "version": meta.get("version"), "title": meta.get("title"),
            "created": rec.get("created"), "updated": rec.get("updated"),
            "modified": rec.get("modified"), "file_count": len(keys), "file_keys": keys,
        },
        "checks": checks,
        "problems": [k for k, v in checks.items() if not v],
    })  # fmt: skip
    write(out, result)
    return 1 if result["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
