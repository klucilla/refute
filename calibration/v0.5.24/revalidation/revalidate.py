"""The named rerun of the revalidation (charter, section 5; OPEN-V0524, item 2; lock-spec,
section 3). Standard library and the ``git`` program only.

    python -I -B revalidate.py --pins PINS --repo GITDIR --pdf FILE --manifest CSV
                               [--pages-sha256 HEX]

Started only by ``launch.py`` (step ``revalidation``), in its own working folder. In order:
1. the preprint ``FILE`` must match its pins (size, MD5, SHA-256) and the manifest ``CSV`` its
   SHA-256;
2. the author's ``check_paper_numbers.py`` is read from the pinned commit's objects in ``GITDIR``
   (its SHA-1 recomputed, its blob equal to the pinned one) and written to the working folder;
3. ``pdf_pages.py``, in its own process, writes the preprint's text page by page to ``pages.txt``;
   with ``--pages-sha256`` (check-3, DECIDE-V0524-R1, item 2: the same pinned page text), a
   ``pages.txt`` with another SHA-256 stops it before any comparison;
4. ``check_rows.py`` compares every manifest row with that text and that script, writing
   ``revalidation.csv``. No manifest expression is parsed or evaluated.
``revalidate.json`` records the SHA-256 of every file read and written and the count of rows by
outcome. The exit code is ``check_rows``'s (0: all unchanged; 1: any unresolved), or 2 when an
input does not verify (nothing compared). The preprint's text stays in the working folder under
``.cache/`` and never enters git.
"""

from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import check_rows  # noqa: E402
import inputs  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def script_blob(pins: dict, repo: Path) -> bytes:
    objs = inputs.Objects(inputs.git_dir_of(repo))
    try:
        entries, problems = inputs.scan_tree(objs, pins["author_commit"])
        want = pins["check_script"]
        found = [(m, o) for m, rel, o in entries if rel == want["path"]]
        if problems or len(found) != 1 or found[0][1] != want["blob"]:
            raise inputs.InputError("check_script")
        return objs.get(want["blob"], "blob")
    finally:
        objs.close()


def revalidate(
    pins: dict, repo: Path, pdf: Path, manifest: Path, work: Path, pages_sha256: str | None = None
) -> dict:
    record: dict = {"inputs_ok": False}
    if not (pdf.is_file() and inputs.matches(pdf.read_bytes(), pins["preprint"])):
        record["error"] = "pdf"
        return record
    if not (manifest.is_file() and sha(manifest) == pins["c1_manifest"]["sha256"]):
        record["error"] = "manifest"
        return record
    try:
        data = script_blob(pins, repo)
    except (inputs.InputError, OSError, ValueError, IndexError) as exc:
        record["error"] = exc.args[0] if isinstance(exc, inputs.InputError) else type(exc).__name__
        return record
    script = work / "check_paper_numbers.py"
    script.write_bytes(data)
    record["inputs_ok"] = True
    pages = work / "pages.txt"
    out = work / "revalidation.csv"
    # its own process (in the same job), so that its output file is closed before it is read
    done = subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "pdf_pages.py"), str(pdf), str(pages)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=240,
    )
    record["pdf_pages_exit"] = done.returncode
    if done.returncode != 0 or not pages.is_file():
        record["error"] = "pdf_pages"
        return record
    if pages_sha256 is not None and sha(pages) != pages_sha256:
        record["error"] = "pages_not_pinned"
        record["inputs_ok"] = False
        return record
    record["check_rows_exit"] = check_rows.main([str(pages), str(manifest), str(script), str(out)])
    with open(out, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    record["rows"] = len(rows)
    record["outcomes"] = {
        k: sum(r["outcome"] == k for r in rows) for k in ("unchanged", "unresolved")
    }
    record["sha256"] = {
        "preprint": sha(pdf),
        "manifest": sha(manifest),
        "check_paper_numbers.py": sha(script),
        "pages.txt": sha(pages),
        "revalidation.csv": sha(out),
        "pdf_pages.py": sha(HERE / "pdf_pages.py"),
        "check_rows.py": sha(HERE / "check_rows.py"),
    }
    return record


def main(argv=None) -> int:
    opts = inputs.options(
        list(sys.argv[1:] if argv is None else argv),
        ("--pins", "--repo", "--pdf", "--manifest"),
        ("--pages-sha256",),
    )
    if opts is None:
        print("usage: revalidate.py --pins PINS --repo GITDIR --pdf FILE --manifest CSV")
        return 2
    pins = json.loads(Path(opts["--pins"]).read_text(encoding="utf-8"))
    work = Path.cwd()
    record = revalidate(
        pins,
        Path(opts["--repo"]),
        Path(opts["--pdf"]),
        Path(opts["--manifest"]),
        work,
        opts.get("--pages-sha256"),
    )
    (work / "revalidate.json").write_text(
        json.dumps(record, sort_keys=True, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    if not record["inputs_ok"]:
        print("revalidation: inputs do not verify, nothing compared")
        return 2
    print(f"revalidation: {record['outcomes']} of {record['rows']} rows")
    return record["check_rows_exit"]


if __name__ == "__main__":
    sys.exit(main())
