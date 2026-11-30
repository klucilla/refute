"""Fidelity check of docs/plans/process-diet-3-final.md (block CC, item 8).

Checks, with whitespace normalization only (runs of whitespace become one space, and a leading
"> " blockquote marker is removed from each line):

A. every blockquoted line of the confirmation review's section 2 (K1 to K6) appears in the final
   text;
B. every inline replacement text of the review's sections 3 and 4 (listed below, each checked to
   appear in the review itself) appears in the final text;
C. every blockquoted rule text of the draft (sections 2, 3 and 5), and S6's inline text, appears in
   the final text after the review's replacements are applied (each replacement's old text is
   checked to appear in the draft, and its new text in the review);
D. the proposal's texts that the draft keeps (the table cells, section 2.2's heading and last
   bullet, the change texts of rows 1 to 6) appear in the final text;
E. the old texts the review replaces do not appear in the final text;
F. nothing added: every ```text block of the final text (the literal diff), once every source
   fragment above is removed, leaves only whitespace and punctuation;
G. nothing lost: every non-blank draft line is in the final text, or lies in a range that the
   final text's section 10 names as replaced;
H. the SHA-256 values of the draft and of both reviews, recomputed, appear in the final text.

Usage: fidelity_check.py <report-out.json>. Exit code 0 only if every check passes.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FINAL = ROOT / "docs/plans/process-diet-3-final.md"
REVIEW = ROOT / "docs/plans/process-diet-3-confirmation-review/answer.md"
DRAFT = ROOT / "docs/plans/process-diet-3-draft.md"
PROPOSAL = ROOT / "docs/plans/two-lanes-proposal.md"
FIRST_REVIEW = ROOT / "docs/plans/two-lanes-blind-review/answer.md"

# Draft line ranges (first, last, 1-based) that the final text's section 10 names as replaced.
REPLACED_DRAFT_RANGES: list[tuple[int, int]] = [
    (1, 16),
    (18, 21),
    (23, 26),
    (30, 32),
    (36, 37),
    (41, 42),
    (44, 44),
    (46, 46),
    (48, 48),
    (50, 50),
    (53, 54),
    (56, 56),
    (58, 59),
    (62, 62),
    (64, 66),
    (68, 68),
    (72, 85),
    (87, 87),
    (89, 89),
    (91, 91),
    (95, 96),
    (100, 100),
    (102, 102),
    (104, 104),
    (108, 110),
    (112, 120),
    (138, 138),
    (140, 140),
    (142, 142),
    (174, 185),
    (187, 193),
    (195, 210),
]


def norm(text: str) -> str:
    lines = [re.sub(r"^\s*> ?", "", line) for line in text.splitlines()]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def quoted(lines: list[str], first: int, last: int) -> list[str]:
    """Blockquoted lines in [first, last] (1-based, inclusive), markers removed."""
    out = []
    for line in lines[first - 1 : last]:
        if line.startswith("> "):
            out.append(norm(line))
    return out


# Inline replacement texts of the review (sections 3 and 4), copied from it; check B confirms
# that each appears in the review.
REVIEW_INLINE = [
    "its entry removed in that claim's results commit",
    "except a commit that carries `Open-Lock: <claim id>` for a listed claim; such a commit is "
    "confirmatory work under the lock rules, and a change inside the code hash still makes that "
    "claim `TAMPERED` and needs a recorded re-lock",
    "when that run has test jobs",
    "The exact-SHA `--level full` gates for locks, tags, releases, acceptances and dependency "
    "changes are unchanged.",
    "A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or "
    "`ROADMAP.md`, for a change to a safety, privacy, machine, deletion or dependency rule or to "
    "the gate-review protocol wherever it is written, and for a change of a rule or threshold that "
    "a lock, a calibration or a published result uses.",
    "That freeze review precedes the first lock that uses it.",
    "those launched to download or read scientific data or to emit a case value, including failed "
    "and abandoned attempts",
    "This removes no order proof, lock, hash, approval or provenance record.",
    "A breach of a stop, of rerun approval, of pre-registration order or of a hidden-data rule is "
    "never a slip: it is reported as a breach, and the result it touches is not evidence. Labels "
    "already adopted stay as written and are still carried.",
    "This limits what a charter adds; it removes nothing a standing rule requires: the stops of "
    "item 2, rerun approval, the first run of third-party code, a blind review of a rule change. A "
    "cap is raised before the work it covers.",
    "The round's final review (Working mode, item 2), the gate and any review a standing rule "
    "requires are outside the budget and are never skipped because it is reached. A fix that "
    "touches order, hidden-data access, coverage or evidence also goes back.",
    "What may still run is fixed in the charter before results are known. Assessment is not "
    "execution: a precondition that a charter or an earlier decision registered (#224 before "
    "Part B) stays.",
    "A `free` change is a direct commit under Working mode (v0.3), items 1 and 2, unchanged (ruff, "
    "the affected tests, one push per batch, the round's one Codex review), with the lane check in "
    "`scripts/commit_checked.py`. Section 2.2 and pull requests apply to `guarded` changes only; "
    "the labels of section 2.2's last bullet apply to every experimental feature.",
    "(as ROADMAP.md, item 6, defines them)",
    "a `guarded` change (Two lanes, section 2.3)",
    "for confirmatory-lane work and `free` changes",
    "amended by Process diet 3 (items 1 and 6; Process diet, lines on Codex and the caps ledger)",
    "or **public** targets already exposed",
]

# Texts of the review applied with a stated transform: none since Codex's round 2 (finding 1).
REVIEW_TRANSFORMED: list[tuple[str, str, str]] = []


def review_quote(review_lines: list[str], startswith: str) -> str:
    for line in review_lines:
        if line.startswith("> ") and norm(line).startswith(startswith):
            return norm(line)
    raise SystemExit(f"review quote not found: {startswith!r}")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    out_path = Path(sys.argv[1])
    final = norm(FINAL.read_text(encoding="utf-8"))
    review_lines = lines_of(REVIEW)
    review = norm(REVIEW.read_text(encoding="utf-8"))
    draft_lines = lines_of(DRAFT)
    draft = norm(DRAFT.read_text(encoding="utf-8"))
    proposal_lines = lines_of(PROPOSAL)
    results: dict[str, list[dict[str, object]]] = {k: [] for k in "ABCDE"}

    # A. The review's section 2 blockquotes (review lines 9 to 78).
    for text in quoted(review_lines, 9, 78):
        results["A"].append({"text": text[:90], "in_final": text in final})

    # B. Inline texts: in the review, and in the final text.
    for text in REVIEW_INLINE:
        t = norm(text)
        results["B"].append({"text": t[:90], "in_review": t in review, "in_final": t in final})
    for src, applied, point in REVIEW_TRANSFORMED:
        results["B"].append(
            {
                "text": src,
                "in_review": norm(src) in review,
                "in_final": norm(applied) in final,
                "applied_as": applied,
                "open_point": point,
            }
        )

    k2 = review_quote(review_lines, "A `guarded` change is engineering-lane work")
    k3 = review_quote(review_lines, "The class only orders the checks")
    k4a = review_quote(review_lines, "a `.py` file added or modified under `tests/`")
    k4c = review_quote(review_lines, "`tests/test_lane*.py`")
    k4d = review_quote(review_lines, "The `lane` job fails a change to")
    k5 = review_quote(review_lines, "Outside an open phase, a modified file")
    k6 = review_quote(review_lines, "A `free` change never changes the lane rule")
    s = {norm(t)[:30]: norm(t) for t in REVIEW_INLINE}

    def inline(prefix: str) -> str:
        return next(v for k, v in s.items() if k.startswith(prefix[:30]))

    # (old text in the draft, new text, source of the new text)
    replacements = [
        ("Any error gives `phase`.", "Any error gives `phase`. " + k3, "K3"),
        (
            "`tests/**` and `scripts/**` except those named below; `docs/cli.md`, "
            "`docs/testing/**`, `docs/maintenance/**`,",
            k4a,
            "K4",
        ),
        (
            "`tests/fixtures/**`,",
            "`tests/fixtures/**`, every other file under `tests/` that is not a `.py` file,",
            "K4",
        ),
        ("`tests/conftest.py`,", "`tests/conftest.py`, " + k4c, "K4"),
        ("emptied in the results commit", inline("its entry removed"), "S-B3"),
        ("except the locked round's own commits", inline("except a commit that carries"), "S-B3"),
        (
            "gives the change (`full` when it touches `src/**`; `fast` otherwise; none for a "
            "docs-only change),",
            "gives the change,",
            "S-B4",
        ),
        (
            "pass in that CI run.",
            "pass in that CI run when that run has test jobs.",
            "S-B4 (placement: P9)",
        ),
        ("or targets already exposed", "or **public** targets already exposed", "S-B5"),
        ("It never reads a new real target.", "It never reads a new real target. " + k4d, "K4"),
        (
            "A `guarded` change is engineering-lane work with one more condition: the maintainer "
            "approves the exact diff in the issue, citing the pull request's head SHA, and the "
            "commit message carries `Lane-Approval: <comment id>`.",
            k2,
            "K2",
        ),
        ("once section 2.2 holds.", "once section 2.2 holds. " + k5, "K5"),
        (
            "those that read scientific data or emit a case value",
            inline("those launched to download"),
            "S-S1",
        ),
        (
            "The machine rules still bind every process.",
            "The machine rules still bind every process. " + inline("This removes no order"),
            "S-S1",
        ),
        (
            "A limits label names failed scientific targets only.",
            "A limits label names failed scientific targets only. " + inline("A breach of a stop"),
            "S-S2",
        ),
        (
            "that is not an amendment.",
            "that is not an amendment. " + inline("This limits what a charter"),
            "S-S3",
        ),
        (
            "A fresh blind review before adoption is required for a rule change in `CLAUDE.md` or "
            "`ROADMAP.md`, and for a change of a rule or threshold that a lock, a calibration or a "
            "published result uses.",
            inline("A fresh blind review before"),
            "S-S4",
        ),
        (
            "when it is frozen for confirmatory use.",
            "when it is frozen for confirmatory use. " + inline("That freeze review"),
            "S-S4",
        ),
        (
            "(`codex_affinity.ps1 -Thread <id>`).",
            "(`codex_affinity.ps1 -Thread <id>`). " + inline("The round's final review"),
            "S-S5",
        ),
        (
            "A zero-tolerance target states its reason.",
            "A zero-tolerance target states its reason. " + inline("What may still run"),
            "S-S6",
        ),
        (
            "The engineering lane never merges a change to its own lane rule. A dependency change "
            "stays a confirmatory-lane step, planned before a lock.",
            k6,
            "K6",
        ),
    ]
    applied = []
    for old, new, src in replacements:
        o, n = norm(old), norm(new)
        # The text the replacement adds: the new text minus a kept prefix of the old one.
        added = n[len(o) :].strip() if n.startswith(o) else n
        if src.startswith("S-B5"):
            added = "public"
        if src.startswith("S-B4 (placement"):
            added = "when that run has test jobs"
        if src == "S-B4":
            added = ""  # a deletion: the parenthesis goes, nothing is added
        applied.append(
            {
                "source": src,
                "old_in_draft": o in draft,
                "added": added[:90],
                "added_in_review": added == "" or added in review,
            }
        )

    # C. The draft's rule texts after the replacements.
    draft_texts = (
        quoted(draft_lines, 28, 34)
        + quoted(draft_lines, 39, 39)
        + quoted(draft_lines, 44, 44)
        + quoted(draft_lines, 48, 51)
        + quoted(draft_lines, 56, 56)
        + quoted(draft_lines, 61, 62)
        + quoted(draft_lines, 70, 70)
        + quoted(draft_lines, 89, 89)
        + quoted(draft_lines, 93, 93)
        + quoted(draft_lines, 98, 98)
        + quoted(draft_lines, 102, 102)
        + quoted(draft_lines, 106, 106)
        + quoted(draft_lines, 126, 126)
        + quoted(draft_lines, 130, 136)
        + quoted(draft_lines, 140, 140)
        + [
            norm(
                "Each exit criterion is assessed on its own; the charter states what is recorded "
                "and what may still run when it fails. A zero-tolerance target states its reason."
            ),
            norm(
                "`scripts/lane.py` and its tests are a guarded change; a test compares its lists "
                "with the adopted text."
            ),
        ]
    )
    c_texts = []
    for text in draft_texts:
        t = text
        for old, new, _src in replacements:
            t = t.replace(norm(old), norm(new)).strip()
        t = re.sub(r"\s+", " ", t)
        c_texts.append(t)
        results["C"].append({"text": t[:90], "in_draft": text in draft, "in_final": t in final})

    # D. The proposal's kept texts.
    kept = [
        "### 2.2 What the engineering lane must show before a merge",
        "- **Experimental features:** labelled `experimental` in `--help` and in every output "
        "they write, with `method_status: not_validated` and the limits label of the battery they "
        "use.",
    ]
    for row in proposal_lines[25:31]:
        if row.startswith("| **"):
            kept.extend(c.strip() for c in row.strip("|").split("|")[1:] if c.strip())
    for row in proposal_lines[72:78]:
        kept.append(row.strip("|").split("|")[-1].strip())
    d_texts = []
    for text in kept:
        t = norm(text)
        if t.startswith("CLI, plots, documentation, data loaders"):
            # Replaced by B2's cell (checked in C): the old cell must be absent.
            results["D"].append({"text": t[:90], "replaced_by": "B2", "in_final": t not in final})
            continue
        d_texts.append(t)
        results["D"].append({"text": t[:90], "in_final": t in final})

    # F. Nothing added: every ```text block of the final text, once every known source fragment
    # is removed (longest first), leaves only whitespace and punctuation.
    claude_md = norm((ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
    current = ["A blind review only for rule changes"]  # CLAUDE.md:52, today's text
    k1_heading = "## Two lanes"  # named by K1
    table_syntax = [
        "| | Engineering lane | Confirmatory lane |",
        "**What**",
        "**How**",
        "**Charter, lock, blind review**",
        "**Outputs**",
    ]
    fragments = (
        quoted(review_lines, 9, 78)
        + [norm(t) for t in REVIEW_INLINE]
        + [norm(a) for _s, a, _p in REVIEW_TRANSFORMED]
        + c_texts
        + d_texts
        + current
        + [k1_heading]
        + table_syntax
    )
    fragments = sorted(set(fragments), key=len, reverse=True)
    blocks = re.findall(r"```text\n(.*?)```", FINAL.read_text(encoding="utf-8"), flags=re.S)
    results["F"] = []
    for block in blocks:
        residue = norm(block)
        for frag in fragments:
            residue = residue.replace(frag, " ")
        residue = re.sub(r"\s+", " ", residue).strip()
        results["F"].append(
            {
                "block": norm(block)[:90],
                "residue": residue,
                # Table pipes and rules, bullet markers, and the period CLAUDE.md:52 keeps.
                "nothing_added": re.fullmatch(r"[\s.|\-]*", residue) is not None,
            }
        )
    results["F"].append(
        {
            "block": "(today's CLAUDE.md text used as a fragment)",
            "residue": "",
            "nothing_added": all(c in claude_md for c in current),
        }
    )

    # G. Nothing of the draft lost: every non-blank draft line is in the final text, or lies in
    # a range that the final text's section 10 names as replaced.
    replaced_ranges = REPLACED_DRAFT_RANGES
    results["G"] = []
    for i, line in enumerate(draft_lines, start=1):
        n = norm(line)
        if not n or n in final:
            continue
        covered = [r for r in replaced_ranges if r[0] <= i <= r[1]]
        results["G"].append(
            {
                "draft_line": i,
                "text": n[:90],
                "named_in_section_10": bool(covered),
            }
        )

    # H. The header's SHA-256 values, recomputed.
    results["H"] = []
    for path in (DRAFT, REVIEW, FIRST_REVIEW):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        results["H"].append(
            {
                "file": str(path.relative_to(ROOT)).replace("\\", "/"),
                "sha256": digest,
                # In the header: the text before section 1.
                "in_final": digest
                in FINAL.read_text(encoding="utf-8").split("\n## 1.", maxsplit=1)[0],
            }
        )

    # E. Old texts the review replaces or deletes: absent from the final text.
    removed = [
        (replacements[1][0], "K4"),
        (replacements[4][0], "S-B3"),
        (replacements[5][0], "S-B3"),
        (replacements[6][0], "S-B4"),
        (replacements[10][0], "K2"),
        (replacements[12][0], "S-S1"),
        (replacements[16][0], "S-S4"),
        (replacements[20][0], "K6"),
    ]
    for old, src in removed:
        o = norm(old)
        results["E"].append({"old": o[:90], "source": src, "absent": o not in final})

    ok = (
        all(r["in_final"] for r in results["A"])
        and all(r["in_review"] and r["in_final"] for r in results["B"])
        and all(r["in_draft"] and r["in_final"] for r in results["C"])
        and all(r["in_final"] for r in results["D"])
        and all(r["absent"] for r in results["E"])
        and all(a["old_in_draft"] and a["added_in_review"] for a in applied)
        and all(r["nothing_added"] for r in results["F"])
        and all(r["named_in_section_10"] for r in results["G"])
        and all(r["in_final"] for r in results["H"])
    )
    report = {
        "final": str(FINAL.relative_to(ROOT)).replace("\\", "/"),
        "counts": {k: len(v) for k, v in results.items()},
        "replacements": applied,
        "results": results,
        "all_pass": ok,
    }
    out_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"counts": report["counts"], "all_pass": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
