"""Block CD, step 2: the Process diet 3 texts as adopted, with the resolutions P1 to P15.

The texts are not typed here. They are read from the adopted final text's committed blob
(``docs/plans/process-diet-3-final.md`` at ``ADOPTED_SHA``, its SHA-256 checked) and from the
stored adoption comment (``adoption-comment-7293536206.md``, its SHA-256 checked); this module only
applies the adoption comment's item 5 (P1 to P15) to them, each step citing its point.

``edits()`` returns, per file, a list of ``Edit`` records: where the text goes (an anchor that must
occur exactly once in the whole-file text normalized for whitespace), what it does there
(``insert_after``, ``insert_before`` or ``replace``), and the text.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ADOPTED_SHA = "905a839347ebb66b2c4c2487a7ab2b818bf925a4"
FINAL_PATH = "docs/plans/process-diet-3-final.md"
FINAL_SHA256 = "49650b8f9d223dc9e17176e766105b5eda82d41c6a33f041a3859b7791dbeb87"
ADOPTION = ROOT / "docs/plans/process-diet-3-impl/adoption-comment-7293536206.md"
ADOPTION_SHA256 = "7b67c0ec3a7bdcc831fea77652d59221c2b6f49714200a8fbb397b71ba026584"


def norm(text: str) -> str:
    """Whitespace normalization only (the same rule as round 2's fidelity_check.py)."""
    lines = [re.sub(r"^\s*> ?", "", line) for line in text.splitlines()]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def flat(text: str) -> str:
    """Whitespace normalization without blockquote stripping (for rule files)."""
    return re.sub(r"\s+", " ", text).strip()


@dataclass(frozen=True)
class Edit:
    key: str  # a short name, with the final text's or the adoption's item
    op: str  # insert_after | insert_before | replace
    anchor: str  # exact text in the old file (whitespace-normalized), unique
    text: str  # the inserted text, or the replacement of the anchor
    layout: str = "wrap"  # "wrap" (wrapped into the paragraph) or "lines" (as the block's lines)


def final_text() -> str:
    blob = subprocess.run(  # noqa: S603,S607
        ["git", "show", f"{ADOPTED_SHA}:{FINAL_PATH}"], cwd=ROOT, capture_output=True, check=True
    ).stdout
    if hashlib.sha256(blob).hexdigest() != FINAL_SHA256:
        raise SystemExit("the adopted final text's blob does not match its SHA-256")
    return blob.decode("utf-8")


def adoption_text() -> str:
    data = ADOPTION.read_bytes()
    if hashlib.sha256(data).hexdigest() != ADOPTION_SHA256:
        raise SystemExit("the stored adoption comment does not match its SHA-256")
    return data.decode("utf-8")


def text_blocks(final: str) -> list[str]:
    """The final text's ```text blocks, in order, each without its fence and common indent."""
    blocks = []
    for raw in re.findall(r"```text\n(.*?)```", final, flags=re.S):
        lines = raw.rstrip("\n").split("\n")
        indent = min(len(x) - len(x.lstrip(" ")) for x in lines if x.strip())
        blocks.append("\n".join(x[indent:] for x in lines))
    return blocks


def quoted_in_adoption(adoption: str, point: str) -> str:
    """The first double-quoted text of resolution <point> (for example "P4")."""
    line = next(x for x in adoption.splitlines() if x.strip().startswith(f"{point}:"))
    return re.search(r'"(.+?)"', line).group(1)


def edits() -> dict[str, list[Edit]]:
    final = final_text()
    adoption = adoption_text()
    b = text_blocks(final)
    if len(b) != 13:
        raise SystemExit(f"expected 13 text blocks in the final text, found {len(b)}")
    (
        two_lanes,
        row1,
        line52,
        s5,
        s1,
        pd2_item1,
        row5,
        wm_item1,
        row6,
        wm_item3,
        s2,
        s4,
        s7a,
    ) = b
    k6 = next(x[2:] for x in final.splitlines() if x.startswith("> All safeguards and examples in"))

    # P14: "public" in plain text.
    two_lanes = two_lanes.replace("or **public** targets", "or public targets")
    # P12: the S7-a text is the last paragraph of section 2.2, after the exact-SHA sentence.
    exact = "acceptances and dependency changes are unchanged."
    if two_lanes.count(exact) != 1:
        raise SystemExit("P12: the exact-SHA sentence is not there once")
    two_lanes = two_lanes.replace(exact, exact + "\n\n" + s7a)
    # P1: the K6 paragraph is the last paragraph, labelled "What never changes.".
    two_lanes = two_lanes + "\n\n**What never changes.** " + k6
    # P2: outside "## Two lanes", "Two lanes, section 2.2" (row 5).
    row5 = row5.replace("its review is section 2.2.", "its review is Two lanes, section 2.2.")
    # P7: with S7-a, row 3's first sentence.
    p7 = quoted_in_adoption(adoption, "P7")
    old_row3 = "The engineering lane uses a pull request and requires the evidence of section 2.2."
    if wm_item1.count(old_row3) != 1:
        raise SystemExit("P7: row 3's sentence is not there once")
    wm_item1 = wm_item1.replace(old_row3, p7)
    # P15: with S7-a, B7's merge sentence is removed.
    p15 = "The agent merges a `free` pull request itself once section 2.2 holds."
    if wm_item1.count(p15) != 1:
        raise SystemExit("P15: B7's sentence is not there once")
    wm_item1 = re.sub(r" ?" + re.escape(p15), "", wm_item1)
    # P4: the sentence added at the end of both Process diet 2 headers.
    p4 = quoted_in_adoption(adoption, "P4")
    # P5: inserted directly before " go as **direct commits to main**".
    p5 = quoted_in_adoption(adoption, "P5")
    # P6: one line directly below ROADMAP.md's closed-phases table.
    p6 = quoted_in_adoption(adoption, "P6")

    claude = [
        Edit("two-lanes (K1, P1, P11, P12, P13, P14)", "insert_before",
             "## Two modes, one engine", two_lanes, "lines"),
        Edit("row 1 (line 14)", "insert_after",
             "Never pull in work from future phases.", row1),
        Edit("line 52 (coherence)", "replace",
             "A blind review only for rule changes.", line52),
        Edit("S5 (lines 55-56)", "replace",
             "- Codex: one round by default, up to three for a lock, a verdict or a rule change. "
             "Each later round resumes the same conversation (`codex_affinity.ps1 -Thread <id>`).",
             s5),
        Edit("S1 (line 57)", "replace", "- A caps ledger only for runs above 5 CPU-h.", s1),
        Edit("P4 (CLAUDE.md, Process diet 2 header)", "insert_after",
             "relaxes no rule of CLAUDE.md or ROADMAP.md; in doubt, the existing rule applies.",
             p4),
        Edit("row 4, S3, S6 (Process diet 2, item 1)", "insert_after",
             "that states which results were known. Authorized work proceeds within that scope.",
             pd2_item1),
        Edit("row 5 (Process diet 2, item 2; P2)", "insert_after",
             "Obtain any Claude review authorization with purpose, number and cost.", row5),
        Edit("P5 (Working mode, item 1)", "insert_after",
             "Changes to code, tests, scripts, configuration and documentation", p5),
        Edit("row 3, B7, K5 (Working mode, item 1; P7, P15)", "insert_after",
             "CI on main runs by itself; if it turns red, fix forward and go on with the rest.",
             wm_item1),
        Edit("row 6 (Working mode, item 2)", "insert_after",
             "Decisions the maintainer already took are not reopened with Codex; it only checks "
             "their implementation.", row6),
        Edit("coherence bullet (Working mode, item 3)", "insert_after",
             "commands, in plain text, one line per command, with what to check.", wm_item3),
    ]  # fmt: skip
    roadmap = [
        Edit("row 2 (P3)", "insert_after",
             "Never plan or build work from a future phase.", row1),
        Edit("S2 (after line 17)", "insert_after",
             "never hidden by changing thresholds, targets or data.", s2),
        Edit("P4 (ROADMAP.md, Process diet 2 bullet)", "insert_after",
             "The numbers 1 to 7 are the same in both files.", p4),
        Edit("S4 (line 59)", "replace",
             "Rule changes receive a fresh blind review before adoption.", s4),
        Edit("P6 (closed-phases table)", "insert_before", "## Horizon", p6, "lines"),
    ]  # fmt: skip
    return {"CLAUDE.md": claude, "ROADMAP.md": roadmap}


def expected_flat(old: str, file_edits: list[Edit]) -> str:
    """The new file's whitespace-normalized text: the edits applied to the old one's."""
    text = flat(old)
    for e in file_edits:
        a = flat(e.anchor)
        if text.count(a) != 1:
            raise SystemExit(f"{e.key}: anchor occurs {text.count(a)} times")
        t = flat(e.text)
        if e.op == "insert_after":
            sep = "" if e.key.startswith("P5") else " "
            text = text.replace(a, a + sep + t)
        elif e.op == "insert_before":
            text = text.replace(a, t + " " + a)
        else:
            text = text.replace(a, t)
    return text
