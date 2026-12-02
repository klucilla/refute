"""Block CY, step 3 (AMEND-V0518-1, item 1): the blind review's exact texts and the proof.

    cy_texts.py prove <out.json>   # the proof that the revision is exactly the mandated changes

The reviewer's texts are read from the stored answer
(``docs/plans/v0.5.18-blind-review/answer.md``, its committed SHA-256 checked), never retyped:
B1's sentence (the specification), B1's two oracle replacements and its test, and B2's §9. The
other changes AMEND-V0518-1 mandates (the revision's date, §10's clause, non-blocking items 1 and
2) are the literal strings of ``MANDATED`` below.

The proof diffs each file's revised text against its blob at ``BASE`` (the reviewed commit). After
line wrapping is normalized (runs of whitespace collapsed), each hunk's removed and added text,
less their common leading and trailing words, must belong to one expected (old, new) pair (a hunk
with no word changed is counted as wrapping only), every expected pair must have a hunk, each
expected new text must be present whole, and replaying the expected changes on the old text must
give the new text: nothing else may differ. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = "60edeb47c4d7b9b633a07a51cb25fd24bb441b93"
ANSWER = "docs/plans/v0.5.18-blind-review/answer.md"
ANSWER_SHA256 = "4c13a54d14de9893248cdbb3a2b2801a05b94a1849b40d52bfcebf974bdaf7c2"  # AMEND-V0518-1
SPEC = "docs/plans/v0.5.18-f1-correction-5.md"
ORACLE = "docs/validation/v0.5.18/tools/f1c5.py"
TESTS = "tests/test_v0518_f1c5.py"
LABELS = ["exploratory", "method_status: not_validated"]

# the changes the amendment mandates beyond the reviewer's texts (old, new), in the agent's words
MANDATED = {
    "revision": (
        "slow variability in Σ̂.",
        "slow variability in Σ̂. **Revised on 2026-12-02** in block CY (AMEND-V0518-1, item 1, "
        "#218): the blind review's blocking items B1 and B2 applied verbatim, its non-blocking "
        "items 1 and 2 adopted ([record](v0.5.18-blind-review/RECORD.md)).",
    ),
    "item 2 (tolerances in §7)": (
        "F1's contrast or weights not reproduced (checked right after F1),",
        "F1's contrast or weights not reproduced (checked right after F1; the contrast to relative "
        "1e-9 and absolute 1e-13, each parity's weight sum to relative 1e-12),",
    ),
    "item 1 (V / true Var(c))": (
        "`baseline_state`, `baseline_oe_box`, `mode`.",
        "`baseline_state`, `baseline_oe_box`, `mode`. In the synthetic cells (charter §4) the "
        "harness also reports, per case, V / Var(c), Var(c) the contrast's true variance under the "
        "generating covariance (the blind review's non-blocking item 1): with its per-star spread, "
        "this is how D1 reports Σ̂'s uncertainty there.",
    ),
    "§10 clause (B1)": (
        "K below the first cross-epoch lag); and these",
        "K below the first cross-epoch lag); the pseudo-inverse self-check on a quiet curve at a "
        "short period; and these",
    ),
}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def answer_text() -> str:
    data = (ROOT / ANSWER).read_bytes()
    if _sha(data) != ANSWER_SHA256:
        raise SystemExit("the stored answer's SHA-256 differs")
    return data.decode("utf-8")


def _after(text: str, marker: str) -> str:
    i = text.index(marker)
    return text[i + len(marker) :]


def _fence(text: str, marker: str) -> str:
    """The first ```python block after the marker, without its fences."""
    rest = _after(text, marker)
    m = re.search(r"```python\n(.*?)```", rest, flags=re.S)
    return m.group(1)


def _quote(text: str, marker: str) -> str:
    """The first blockquote after the marker, '> ' (or '>') stripped from each line."""
    rest = _after(text, marker).split("\n")
    start = next(i for i, line in enumerate(rest) if line.startswith(">"))
    lines = []
    for line in rest[start:]:
        if line.startswith("> "):
            lines.append(line[2:])
        elif line == ">":
            lines.append("")
        else:
            break
    return "\n".join(lines)


def reviewer_texts() -> dict[str, str]:
    a = answer_text()
    return {
        "b1_spec": _quote(a, "**Replacement, specification lines 73 to 74**"),
        "b1_oracle_38": _fence(a, "**Replacement, oracle line 38:**"),
        "b1_oracle_407": _fence(a, "**Replacement, oracle line 407:**"),
        "b1_test": _fence(a, "**Test to add to `tests/test_v0518_f1c5.py`**"),
        "b2_section_9": _quote(a, "**Replacement for lines 145 to 165:**"),
    }


def _norm(text: str) -> str:
    return " ".join(text.split())


def _base(rel: str) -> str:
    out = subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, capture_output=True,
                         check=True)  # fmt: skip
    return out.stdout.decode("utf-8")


def expected_pairs() -> dict[str, list[tuple[str, str, str]]]:
    """Per file: (name, old text, new text), each normalized."""
    r = reviewer_texts()
    spec_old = _base(SPEC)
    oracle_old = _base(ORACLE)
    old_b1 = ("The oracle checks only knots used by in-transit cadences, with relative tolerance "
              "1e-9 and absolute tolerance 1e-15, for P_k F_k reproducing each fitted "
              "coefficient.")  # fmt: skip
    s9_start = spec_old.index("## 9. Declared limits")
    s9_end = spec_old.index("## 10. The oracle and its tests")
    old_38 = next(ln for ln in oracle_old.split("\n") if ln.startswith("PINV_RTOL = "))
    old_407 = next(ln for ln in oracle_old.split("\n") if "rtol=PINV_RTOL, atol=1e-15" in ln)
    spec = [
        ("B1 (specification)", old_b1, r["b1_spec"]),
        ("B2 (§9)", spec_old[s9_start:s9_end], r["b2_section_9"]),
        *[(name, old, new) for name, (old, new) in MANDATED.items()],
    ]
    oracle = [("B1 (oracle line 38)", old_38, r["b1_oracle_38"]),
              ("B1 (oracle line 407)", old_407, r["b1_oracle_407"])]  # fmt: skip
    tests = [("B1 (test)", "", r["b1_test"])]
    return {SPEC: [(n, _norm(o), _norm(w)) for n, o, w in spec],
            ORACLE: [(n, _norm(o), _norm(w)) for n, o, w in oracle],
            TESTS: [(n, _norm(o), _norm(w)) for n, o, w in tests]}  # fmt: skip


def _strip_common(old: list[str], new: list[str]) -> tuple[str, str]:
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]:
        i += 1
    j = 0
    while j < min(len(old), len(new)) - i and old[-1 - j] == new[-1 - j]:
        j += 1
    return " ".join(old[i : len(old) - j]), " ".join(new[i : len(new) - j])


def hunks(old: str, new: str) -> list[tuple[str, str]]:
    a, b = old.split("\n"), new.split("\n")
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        out.append(_strip_common(" ".join(a[i1:i2]).split(), " ".join(b[j1:j2]).split()))
    return out


def _contains(hunk: tuple[str, str], pair: tuple[str, str, str]) -> bool:
    """The hunk belongs to the pair's change: its removed text within the pair's old text and its
    added text within the pair's new text. That the hunks add up to exactly the expected changes is
    the replay check's job (the old text with every expected change equals the new text)."""
    _, old, new = pair
    h_old, h_new = hunk
    return (h_old in old) and (h_new in new) and (h_old or h_new)


def exact_python() -> dict[str, bool]:
    """Codex round 3, item 3: normalizing whitespace hides Python indentation. For the oracle and
    the tests, replaying the reviewer's texts on the old bytes, unnormalized, must give the new
    bytes exactly (each replaced line with its line ending; the test appended after one blank
    line, as the file's other tests are separated)."""
    r = reviewer_texts()
    oracle_old = _base(ORACLE)
    old_38 = next(ln for ln in oracle_old.split("\n") if ln.startswith("PINV_RTOL = ")) + "\n"
    old_407 = next(ln for ln in oracle_old.split("\n") if "atol=1e-15" in ln) + "\n"
    oracle_ok = oracle_old.count(old_38) == 1 and oracle_old.count(old_407) == 1
    oracle_new = oracle_old.replace(old_38, r["b1_oracle_38"], 1)
    oracle_new = oracle_new.replace(old_407, r["b1_oracle_407"], 1)
    tests_new = _base(TESTS) + "\n\n" + r["b1_test"].rstrip("\n") + "\n"
    return {
        ORACLE: oracle_ok and oracle_new == (ROOT / ORACLE).read_text(encoding="utf-8"),
        TESTS: tests_new == (ROOT / TESTS).read_text(encoding="utf-8"),
    }


def prove() -> dict:
    report = {"labels": LABELS, "base": BASE, "answer": ANSWER, "answer_sha256": ANSWER_SHA256,
              "files": {}, "ok": True}  # fmt: skip
    exact = exact_python()
    for rel, pairs in expected_pairs().items():
        old, new = _base(rel), (ROOT / rel).read_text(encoding="utf-8")
        # every expected new text is present, whole, in the revised file (wrapping normalized)
        present = {name: (w in _norm(new)) for name, _, w in pairs}
        absent_old = {name: (o == "" or o not in _norm(new) or o in w) for name, o, w in pairs}
        got = hunks(old, new)
        classified, unclassified, wrapping = [], [], 0
        for h in got:
            if h == ("", ""):  # the same words, wrapped differently: no change after normalizing
                wrapping += 1
                continue
            names = [p[0] for p in pairs if _contains(h, p)]
            (classified if len(names) == 1 else unclassified).append(
                {"removed": h[0], "added": h[1], "as": names}
            )
        uses = {name: sum(1 for c in classified if c["as"] == [name]) for name, _, _ in pairs}
        # replaying the expected changes on the old text (normalized) gives the new text
        replay = _norm(old)
        for _, o, w in pairs:
            replay = replay.replace(o, w, 1) if o else replay + " " + w
        ok = (all(present.values()) and all(absent_old.values()) and not unclassified
              and all(v >= 1 for v in uses.values()) and _norm(replay) == _norm(new))  # fmt: skip
        ok = ok and exact.get(rel, True)
        # Codex round 3, item 3, verbatim: the bytes equal the independently verified revision
        ok = ok and (ROOT / rel).read_bytes() == subprocess.check_output(["git", "cat-file", "blob", f"e2a37129dce64daa789d7e17014a4d4fcdf76fbd:{rel}"], cwd=ROOT)  # noqa: E501  # fmt: skip
        report["files"][rel] = {
            "old_sha256": _sha(old.encode("utf-8")), "new_sha256": _sha(new.encode("utf-8")),
            "expected_new_present": present, "old_text_gone": absent_old,
            "hunks": len(got), "wrapping_only_hunks": wrapping, "classified": classified,
            "unclassified": unclassified, "exact_python_replay": exact.get(rel),
            "hunks_per_change": uses, "replay_equals_new": _norm(replay) == _norm(new), "ok": ok,
        }  # fmt: skip
        report["ok"] = report["ok"] and ok
    return report


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "prove":
        rep = prove()
        Path(sys.argv[2]).write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n",
                                     encoding="utf-8", newline="\n")  # fmt: skip
        print(json.dumps({"ok": rep["ok"]}))
        return 0 if rep["ok"] else 1
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
