"""v0.5.19 block DK (#218, #224; AMENDPREP-V0519): build and check the blind-review package of
pool rule amendment 1 and charter amendment 1 (``docs/plans/v0.5.19-amendment-review/``).

- ``sync``: copy the ``identical`` blocks of the authoritative amendment into its reviewer copy;
  write the SHA-256 of both into charter amendment 1; write the ROADMAP excerpt ("How phases
  work").
- ``check``: the identical blocks are byte-identical; every SHA-256 the texts cite next to a file
  name (or as ``rN`` of a Codex lock answer) equals that file's; every quoted segment of the
  decision extracts is a literal substring of its stored record's body (the body's SHA-256
  checked); the reviewer's files carry no deliberation marker (``DENY``); the prompt's export
  command lists exactly the manifest's files; with ``--head``, the manifest's entries equal the
  committed blobs of HEAD.
- ``manifest``: write ``MANIFEST.json`` from the working tree (sizes and SHA-256).

Nothing here reads scientific data. Labels: ``exploratory``, ``method_status: not_validated``.

    python amendment_package.py sync|check|manifest [--head]
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PKG = "docs/plans/v0.5.19-amendment-review"
AUTH = "docs/plans/v0.5.19-pool-rule-amendment-1.md"
BLIND = f"{PKG}/amendment-blind.md"
EXTRACTS = f"{PKG}/decision-extracts.md"
CHARTER_AM = "docs/plans/v0.5.19-charter-amendment-1.md"
PROMPT = f"{PKG}/prompt.md"
MANIFEST = f"{PKG}/MANIFEST.json"
ROADMAP_EXCERPT = f"{PKG}/roadmap-how-phases-work.md"
ROADMAP_FROM, ROADMAP_TO = "## How phases work\n", "## Cross-cutting principles\n"
SRC = "docs/validation/v0.5.19/lock/sources"
CODEX = "docs/validation/v0.5.19/codex-lock"
FILES = [  # what the reviewer receives, besides the prompt and the manifest
    BLIND,
    EXTRACTS,
    CHARTER_AM,
    "docs/plans/v0.5.17-pool-rule.md",
    "docs/plans/v0.5.19-charter.md",
    "CLAUDE.md",
    ROADMAP_EXCERPT,
    f"{SRC}/cutoff-evidence-2026-12-03.json",
    f"{SRC}/caom-zero-count-2026-12-03.json",
    f"{SRC}/caom-release-check-2026-12-03.json",
    f"{SRC}/caom-release-check-2-2026-12-03.json",
    f"{SRC}/caom-fields-2026-12-03.json",
    f"{SRC}/caom-rights-case-2026-12-03.json",
    f"{SRC}/drn-evidence-2026-12-04.json",
    f"{SRC}/tobs-evidence-2026-12-04.json",
]
SEARCH = [SRC, "docs/plans", PKG, CODEX]  # where a bare file name is looked up
DENY = [  # deliberation markers that must not reach the reviewer
    r"Codex lock round",
    r"(?<![-\w])lock round",
    r"codex-lock",
    r"answer-r\d",
    r"\bQ1",
    r"\bQ2",
    r"\bQ3",
    r"LOCKPREP",
    r"EVID-V0519",
    r"\bblock D[A-Z]\b",
    r"builder reports",
    r"NOT_APPROVABLE",
    r"\bAPPROVABLE\b",
    r"APPROVABLE_WITH",
    r"(?i)\bfindings?\b",
    r"(?i)\bblocking\b",
    r"(?i)\banswered\b",
]
PROMPT_ALLOWED = {
    r"NOT_APPROVABLE",
    r"\bAPPROVABLE\b",
    r"APPROVABLE_WITH",
    r"(?i)\bfindings?\b",
    r"(?i)\bblocking\b",
}  # fmt: skip  (its instructions)
BLOCK = re.compile(r"<!-- identical:begin (\w+) -->\n(.*?)<!-- identical:end \1 -->", re.S)
PAIR = re.compile(r"`([^`\s]+\.(?:json|md|py))`([^`]{0,80}?)`([0-9a-f]{64})`")
ROUND = re.compile(r"\br(\d+) `([0-9a-f]{64})`")
HEX = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
QUOTE_FROM = re.compile(r"^From `([\w.-]+\.json)`[^\n]*\n\n((?:> [^\n]*\n)+)", re.M)


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def write(rel: str, text: str) -> None:
    (ROOT / rel).write_text(text, encoding="utf-8", newline="\n")


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def blocks(text: str) -> dict[str, str]:
    got = {}
    for name, body in BLOCK.findall(text):
        if name in got:
            raise SystemExit(f"refused: block {name} twice")
        got[name] = body
    return got


def resolve(name: str) -> str:
    if "/" in name:
        return name
    hits = [f"{d}/{name}" for d in SEARCH if (ROOT / d / name).is_file()]
    if len(hits) != 1:
        raise SystemExit(f"refused: {name} resolves to {hits}")
    return hits[0]


def roadmap_excerpt() -> str:
    text = read("ROADMAP.md")
    a, b = text.index(ROADMAP_FROM), text.index(ROADMAP_TO)
    return text[a:b]


def sync() -> None:
    auth = blocks(read(AUTH))
    blind = read(BLIND)

    def fill(m: re.Match) -> str:
        name = m.group(1)
        return f"<!-- identical:begin {name} -->\n{auth[name]}<!-- identical:end {name} -->"

    write(BLIND, BLOCK.sub(fill, blind))
    am = read(CHARTER_AM)
    for rel in (AUTH, BLIND):
        pat = re.compile(r"(`" + re.escape(rel) + r"`, SHA-256\s+`)[0-9a-f]{64}(`)")
        am, n = pat.subn(lambda m, rel=rel: m.group(1) + sha(rel) + m.group(2), am)
        if n != 1:
            raise SystemExit(f"refused: {rel} is cited {n} times in {CHARTER_AM}")
    write(CHARTER_AM, am)
    write(ROADMAP_EXCERPT, roadmap_excerpt())
    print("synced", sha(AUTH), sha(BLIND), sha(CHARTER_AM))


def cited_hashes(rel: str) -> list[str]:
    """Problems with the SHA-256 values ``rel`` cites: each must follow a file name it equals, or
    be a Codex lock answer ``rN``."""
    text, bad, seen = read(rel), [], set()
    for name, _mid, hx in PAIR.findall(text):
        seen.add(hx)
        target = resolve(name)
        if sha(target) != hx:
            bad.append(f"{rel}: {name} is cited as {hx[:12]}, is {sha(target)[:12]}")
    for n, hx in ROUND.findall(text):
        seen.add(hx)
        if sha(f"{CODEX}/answer-r{n}.md") != hx:
            bad.append(f"{rel}: r{n} is cited as {hx[:12]}")
    bad += [f"{rel}: {hx[:12]} names no file" for hx in HEX.findall(text) if hx not in seen]
    return bad


def check(head: bool) -> int:
    bad = []
    a, b = blocks(read(AUTH)), blocks(read(BLIND))
    if set(a) != {"known", "change"} or a != b:
        bad.append("the identical blocks differ or are missing")
    for rel in (AUTH, BLIND, EXTRACTS, CHARTER_AM):
        bad += cited_hashes(rel)
    ex = read(EXTRACTS)
    quoted = QUOTE_FROM.findall(ex)
    if len(quoted) != ex.count("\nFrom `"):
        bad.append("an extract is not in the form 'From `record`' + quoted lines")
    for name, block in quoted:
        rec = json.loads(read(f"{SRC}/{name}"))
        body = rec["body"]
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != rec["body_sha256"]:
            bad.append(f"{name}: body differs from its SHA-256")
        if rec["author"] != "klucilla" or rec["created_at"] != rec["updated_at"]:
            bad.append(f"{name}: not the maintainer's unedited comment")
        text = "".join(ln[2:] for ln in block.splitlines(keepends=True)).strip()
        for seg in (s.strip() for s in text.split("[…]")):
            if seg and seg not in body:
                bad.append(f"{name}: not a literal substring: {seg[:60]}")
    for rel in (BLIND, EXTRACTS, CHARTER_AM, PROMPT, ROADMAP_EXCERPT):
        text = read(rel)
        for pat in DENY:
            if rel == PROMPT and pat in PROMPT_ALLOWED:
                continue
            for m in re.finditer(pat, text):
                bad.append(f"{rel}: deliberation marker {m.group(0)!r} at {m.start()}")
    if read(ROADMAP_EXCERPT) != roadmap_excerpt():
        bad.append("the ROADMAP excerpt differs from ROADMAP.md")
    man = json.loads(read(MANIFEST))
    if sorted(man["files"]) != sorted(FILES):
        bad.append("the manifest does not list exactly FILES")
    for rel, e in [*man["files"].items(), (PROMPT, man["prompt"])]:
        data = (ROOT / rel).read_bytes()
        if {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} != {
                "bytes": e["bytes"], "sha256": e["sha256"]}:  # fmt: skip
            bad.append(f"{rel}: differs from the manifest")
        if head:
            blob = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True,
                                  check=False).stdout  # fmt: skip
            if blob != data:
                bad.append(f"{rel}: the working tree differs from HEAD")
    cmd = re.search(r"```\n(git archive [^\n]+)\n```", read(PROMPT))
    want = [*FILES, PROMPT, MANIFEST]
    if not cmd or cmd.group(1).split()[6:] != want:  # git archive --format -o <zip> HEAD <paths>
        bad.append("the prompt's export command does not list exactly the package's files")
    for x in bad:
        print("PROBLEM", x)
    print("check:", "ok" if not bad else f"{len(bad)} problems")
    return 1 if bad else 0


def manifest() -> None:
    def entry(rel: str) -> dict:
        data = (ROOT / rel).read_bytes()
        return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    man = {
        "schema": "refute-v0519-amendment-review-manifest-2",
        "labels": ["exploratory", "method_status: not_validated"],
        "review": ("SOURCE-V0519 item 2 and AMENDPREP-V0519 item 4 (#218, comments 7398690642 "
                   "and 7409573501): one fresh read-only Fable blind review (claude-fable-5-2) "
                   "by the adviser of pool rule amendment 1, through its reviewer copy, and of "
                   "charter amendment 1; at most 400,000 tokens"),  # fmt: skip
        "roadmap_excerpt": {"of": "ROADMAP.md", "sha256": sha("ROADMAP.md"),
                            "from_line": ROADMAP_FROM.strip(), "to_before": ROADMAP_TO.strip()},
        "prompt": {"path": PROMPT, **entry(PROMPT)},
        "files": {rel: entry(rel) for rel in FILES},
    }  # fmt: skip
    write(MANIFEST, json.dumps(man, indent=1, ensure_ascii=False) + "\n")
    print("manifest", sha(MANIFEST), len(FILES), "files")
    for rel in [PROMPT, *FILES]:
        print(entry(rel)["bytes"], entry(rel)["sha256"], rel)


def main() -> int:
    op = sys.argv[1]
    if op == "sync":
        sync()
        return 0
    if op == "manifest":
        manifest()
        return 0
    if op == "check":
        return check("--head" in sys.argv[2:])
    raise SystemExit(f"unknown operation {op}")


if __name__ == "__main__":
    raise SystemExit(main())
