"""The page check of v0.5.25 on synthetic PDFs (conditions, C-07): complete printed tokens only.

Every page here is made by this file: no text layout, glyph or file of the preprint is used. A page
is a list of lines in a small notation: ``^{...}`` is a superscript (a smaller font, raised),
``/{...}`` another typeface, ``~`` a thin gap, a blank a word space. Each line is its own baseline,
12 points below the one before; ``At(text, drop, x)`` puts a line at another distance or place.

The controls ``test_hl*`` are those of the round review's findings HL-1 to HL-6
(``docs/backlog/v0.5.25-round-review-findings.md``). Some failed before the corrections, and the
others show what had to stay (``docs/validation/v0.5.25/tools-hm/``). The page of HL-6 has the
proportions of the page around C1-33, and none of its text. The controls ``test_a04*`` are those of
the external audit of 2026-12-12 (``docs/validation/v0.5.25/tools-hn/``).
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import re
import sys
import zlib
from pathlib import Path

import pytest

BUNDLE = Path(__file__).resolve().parents[1] / "calibration" / "v0.5.25"


@pytest.fixture
def mods(monkeypatch):
    names = ("grammar", "pdf_pages", "page_check")
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "path", [str(BUNDLE / "revalidation"), *sys.path])
    for name in names:
        monkeypatch.delitem(sys.modules, name, raising=False)
    yield {name: importlib.import_module(name) for name in names}
    for name in names:
        sys.modules.pop(name, None)


# ------------------------------------------------------------------------------ synthetic PDFs

SIZE, SMALL, WIDTH = 10.0, 7.0, 0.5
LEFT, STEP = 72.0, 12.0


class At(str):
    """A line of the notation that does not stand 12 points under the last one, at the left."""

    def __new__(cls, text, drop=STEP, x=LEFT):
        line = super().__new__(cls, text)
        line.drop, line.x = drop, x
        return line


class Font:
    """Codes handed out in order of use, one byte each, with a ToUnicode map and equal widths."""

    def __init__(self, unknown=""):
        self.codes: dict[str, int] = {}
        self.unknown = unknown

    def code(self, c: str) -> int:
        return self.codes.setdefault(c, 33 + len(self.codes))

    def objects(self, n: int, name: str = "Synthetic") -> list[bytes]:
        rows = "".join(
            f"<{code:02X}> <{c.encode('utf-16-be').hex()}>\n"
            for c, code in self.codes.items()
            if c not in self.unknown
        )
        cmap = f"1 beginbfchar\n{rows}endbfchar\n".encode()
        font = (
            f"<< /Type /Font /Subtype /Type1 /BaseFont /{name} /FirstChar 33 /LastChar 255 "
            f"/Widths [{' '.join(['500'] * 223)}] /ToUnicode {n + 1} 0 R "
            f"/FontDescriptor << /Type /FontDescriptor /Flags 4 >> >>"
        )
        return [font.encode(), stream(cmap)]


def stream(data: bytes) -> bytes:
    packed = zlib.compress(data)
    head = f"<< /Length {len(packed)} /Filter /FlateDecode >>\nstream\n".encode()
    return head + packed + b"\nendstream"


def runs(line: str) -> list[tuple[str, str]]:
    """The line's parts as ``(text, mark)``; the mark is ``^``, ``/`` or nothing."""
    out = []
    for part in re.split(r"([\^/]\{[^}]*\})", line):
        if part:
            marked = part[:2] in ("^{", "/{")
            out.append((part[2:-1], part[0]) if marked else (part, ""))
    return out


def content(lines: list[str], font: Font, order=None) -> bytes:
    ops, heights = [], [720.0]
    for line in lines[1:]:
        heights.append(heights[-1] - getattr(line, "drop", STEP))
    for k in order or range(len(lines)):
        ops.append(f"BT 1 0 0 1 {getattr(lines[k], 'x', LEFT)} {heights[k]} Tm")
        for text, mark in runs(lines[k]):
            size = SMALL if mark == "^" else SIZE
            ops.append(f"/F{2 if mark == '/' else 1} {size} Tf {4 if mark == '^' else 0} Ts [")
            for c in text:
                if c in " ~":
                    ops.append(str(-330 if c == " " else -120))
                else:
                    ops.append(f"<{font.code(c):02X}>")
            ops.append("] TJ")
        ops.append("ET")
    return "\n".join(ops).encode()


def pdf(pages: list[list[str]], order=None, unknown="") -> bytes:
    font = Font(unknown)
    bodies = [content(lines, font, order) for lines in pages]
    first = 7
    kids = " ".join(f"{first + 2 * k} 0 R" for k in range(len(pages)))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
        *font.objects(3),
        *font.objects(5, "SyntheticItalic"),
    ]
    for k, body in enumerate(bodies):
        page = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font "
            f"<< /F1 3 0 R /F2 5 0 R >> >> /Contents {first + 2 * k + 1} 0 R >>"
        )
        objects += [page.encode(), stream(body)]
    out = b"%PDF-1.5\n"
    for n, body in enumerate(objects, 1):
        out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
    return out + b"trailer << /Root 1 0 R >>\n%%EOF\n"


def evidence(
    mods, lines, marked, value, predicate, *, scale="1", kind="value", word="", before="", **how
):
    """One row against one synthetic page, through the PDF bytes: the row of ``rows.csv``."""
    tool = mods["page_check"]
    data = pdf([lines], **how)
    text, _ = tool.transcribe(data, [1])
    plain, _ = mods["grammar"].template(marked)
    row = {
        "id": "X",
        "page": "1",
        "printed_form": plain,
        "printed_value": value,
        "predicate": predicate,
        "scale": scale,
    }
    spec = {"id": "X", "kind": kind, "word": word, "before": before, "marked": marked, "basis": ""}
    (got,) = tool.match_rows([row], {"X": spec}, tool.read_transcription(text), {1: 792.0})
    return got


def check(mods, *case, **how):
    """``(outcome, reason)`` of one row against one synthetic page."""
    got = evidence(mods, *case, **how)
    return got["outcome"], got["reason"]


def good(result) -> bool:
    return result == ("matched", "")


# -------------------------------------------------------------------------------- C1-33, C1-43

C33 = ("The number within 114′′ of A is [8 × 10^−5]", "8e-05", "sig:1")
IS = "The number within 114′′ of A is "


@pytest.mark.parametrize(
    "lines",
    [
        [IS + "8 × 10^{−5}"],
        [IS + "8 × 10^{−5}. The next"],
        [IS + "8 × 10^{−}", "^{5} and the next"],
        [IS + "8 × 10^{−5}", "7 stars are near it"],
        [IS + "8 × 10^{−5} 7 stars are near it"],
        [IS + "8 ×", "10^{−5} and"],
        ["The number with-", "in 114′′ of A is 8 × 10^{−5}"],
    ],
)
def test_c1_33_matches(mods, lines):
    assert good(check(mods, lines, *C33))


@pytest.mark.parametrize(
    "lines",
    [
        [IS + "8 × 10^{5}"],
        [IS + "8 × 10^{+5}"],
        [IS + "−8 × 10^{−5}"],
        [IS + "- 8 × 10^{−5}"],
        [IS + "8 × 10^{−50}"],
        [IS + "8 × 10^{−5}", "^{0} and the next"],
        [IS + "8 × 10^{−5}", "^{−0} and the next"],
        [IS + "18 × 10^{−5}"],
        [IS + "1~8 × 10^{−5}"],
        [IS + "1", "8 × 10^{−5}"],
        [IS + "8.5 × 10^{−5}"],
        [IS + ".8 × 10^{−5}"],
        [IS + "8 × 10^{−5.5}"],
        [IS + "8 × 10^{− 5}"],
        [IS + "8 × 10^{−}"],
        [IS + "8 × 10^{−}", "5 and the next"],
        [IS + "8 × 10−5"],
        [IS + "8 × 10^{−5}%"],
        [IS + "8 × 10^{−6}"],
        [IS + "8 × 100^{−5}"],
        [IS + "8 × 10^{−5}5"],
        [IS + "8 × 10^{−5}~5"],
        ["The number within 114′′ of B is 8 × 10^{−5}"],
        [IS + "about 8 × 10^{−5}"],
    ],
)
def test_c1_33_altered_is_unresolved(mods, lines):
    outcome, reason = check(mods, lines, *C33)
    assert outcome == "unresolved" and reason


C43 = ("the quantity is about [5×10^35] J", "5e+35", "sig:1")


@pytest.mark.parametrize(
    "line, ok",
    [
        ("5 × 10^{35} J", True),
        ("5×10^{35}~J", True),
        ("5 × 10^{−35} J", False),
        ("5 × 10^{3} J", False),
        ("5 × 10^{350} J", False),
        ("−5 × 10^{35} J", False),
        ("5.0 × 10^{35} J", False),
        ("50 × 10^{35} J", False),
        ("5 × 10^{36} J", False),
        ("5 × 1035 J", False),
    ],
)
def test_c1_43(mods, line, ok):
    assert good(check(mods, ["the quantity is about " + line], *C43)) is ok


def test_c1_43_over_a_line_end(mods):
    start = "the quantity is about "
    assert good(check(mods, [start + "5 × 10^{3}", "^{5} J"], *C43))
    assert not good(check(mods, [start + "5 × 10^{35}", "^{0} J"], *C43))
    assert not good(check(mods, [start + "5 × 10^{3}", "5 J"], *C43))


# ------------------------------------------------------------------- the same pairs, other forms


@pytest.mark.parametrize(
    "lines, ok",
    [
        (["keep 99.6% of these"], True),
        (["keep 99.6", "% of these"], False),
        (["keep 99.6 of these"], False),
        (["keep 99.6", "5% of these"], False),
        (["keep 99.65% of these"], False),
        (["keep 99", ".6% of these"], False),
        (["keep 9 9.6% of these"], False),
        (["keep −99.6% of these"], False),
        (["keep 99.6%", "of these"], True),
        (["keep 99,6% of these"], False),
    ],
)
def test_percentages(mods, lines, ok):
    got = check(mods, lines, "keep [99.6%] of these", "99.6", "round:1", scale="100")
    assert good(got) is ok


def test_a_percentage_needs_its_scale(mods):
    got = check(mods, ["keep 99.6% of these"], "keep [99.6%] of these", "99.6", "round:1")
    assert got == ("unresolved", "the percent sign and the scale do not agree")


@pytest.mark.parametrize(
    "lines, ok",
    [
        (["(−0.04 to 0.39 over"], True),
        (["(−0.04 to", "0.39 over"], True),
        (["(0.04 to 0.39 over"], False),
        (["(+0.04 to 0.39 over"], False),
        (["(− 0.04 to 0.39 over"], False),
        (["(−", "0.04 to 0.39 over"], False),
        (["(−0.04 to −0.39 over"], False),
        (["(−0.04 to 0.3", "9 over"], False),
        (["(−0.04 to 0.390 over"], False),
        (["(0.39 to −0.04 over"], False),
    ],
)
def test_signed_range_bounds(mods, lines, ok):
    marked = "([−0.04] to [0.39] over"
    got = check(mods, lines, marked, "[-0.04, 0.39]", "range:-0.04:0.39", kind="range")
    assert good(got) is ok


@pytest.mark.parametrize(
    "lines, ok",
    [
        (["gives 111~626 sources"], True),
        (["gives 111626 sources"], True),
        (["gives 111 626 sources"], False),
        (["gives 111", "626 sources"], False),
        (["gives 111~626~1 sources"], False),
        (["gives 1~111~626 sources"], False),
        (["gives 111~62 sources"], False),
        (["gives 111,626 sources"], False),
        (["gives 111~626.5 sources"], False),
        (["gives 2 111~626 sources"], False),
        (["gives 111~627 sources"], False),
    ],
)
def test_grouped_integers(mods, lines, ok):
    assert good(check(mods, lines, "gives [111 626] sources", "111626", "exact")) is ok


LIST = "[209] with four, [33] with five, [one] with six and [one] with seven"


@pytest.mark.parametrize(
    "lines, ok",
    [
        (["209 with four, 33 with five, one with six and one with seven"], True),
        (["209 with four, 33 with", "five, one with six and one", "with seven"], True),
        (["209 with four, 33 with five, one with six"], False),
        (["209 with four, 33 with five, one with six and with seven"], False),
        (["209 with four, 33 with five, one with six and two with seven"], False),
        (["209 with four, 33 with five, one with six and someone with seven"], False),
        (["209 with four, 33 with five, one with six and one with seventy"], False),
        (["33 with four, 209 with five, one with six and one with seven"], False),
        (["209 with four, 33 with five, 1 with six and one with seven"], False),
    ],
)
def test_c1_09_and_c1_10_repeated_words(mods, lines, ok):
    assert good(check(mods, lines, LIST, "[209, 33, 1, 1]", "exact", kind="list")) is ok


@pytest.mark.parametrize(
    "lines, ok",
    [
        (["the seven-star case of TYC 7188-1606-1 has 5 stars"], True),
        (["the seven-", "star case of TYC 7188-1606-1 has 5 stars"], True),
        (["the sev-", "en-star case of TYC 7188-1606-1 has 5 stars"], True),
        (["the seven-star case of TYC 7188-1606-1 has -5 stars"], False),
        (["the seven-star case of TYC 7188-1606-1 has 5-6 stars"], False),
        (["the seven-star case of TYC 7188-1606-2 has 5 stars"], False),
    ],
)
def test_unrelated_hyphens(mods, lines, ok):
    marked = "the seven-star case of TYC 7188-1606-1 has [5] stars"
    assert good(check(mods, lines, marked, "5", "exact")) is ok


# ------------------------------------------------------------------- places, order, precision


def test_an_excerpt_must_stand_at_one_place(mods):
    line = "there are 12 stars"
    marked = "there are [12] stars"
    assert good(check(mods, [line], marked, "12", "exact"))
    got = check(mods, [line, "and " + line], marked, "12", "exact")
    assert got == ("unresolved", "the context is at several places")
    got = check(mods, [line, "and there are 13 stars"], marked, "12", "exact")
    assert got == ("unresolved", "the context is at several places")
    got = check(mods, ["there were 12 stars"], marked, "12", "exact")
    assert got == ("unresolved", "the context is at no place")


def test_the_text_before_tells_two_places_apart(mods):
    lines = ["if an acceleration is not counted, the numbers become 214 and 1", "in all."]
    lines += ["if the flagged are removed, the numbers become 194 and 1"]
    case = ("the numbers become [194] and [1]", "[194, 1]", "exact")
    assert check(mods, lines, *case, kind="list")[1] == "the context is at several places"
    assert good(check(mods, lines, *case, kind="list", before="are removed, "))
    assert not good(check(mods, lines, *case, kind="list", before="not counted, "))


def test_lines_out_of_reading_order_are_unresolved(mods):
    lines = ["there are", "12 stars"]
    assert good(check(mods, lines, "there are [12] stars", "12", "exact"))
    swapped = check(mods, lines[::-1], "there are [12] stars", "12", "exact", order=[1, 0])
    assert swapped == ("unresolved", "the lines do not follow each other on the page")
    apart = ["there are", "", "", "", "12 stars"]
    far = check(mods, apart, "there are [12] stars", "12", "exact")
    assert far == ("unresolved", "the lines do not follow each other on the page")


def test_an_unknown_glyph_is_unresolved(mods):
    marked = "there are [12] stars"
    assert good(check(mods, ["there are 12 stars ¤"], marked, "12", "exact", unknown="¤"))
    for line in ("there are 12¤ stars", "there are ¤12 stars", "there a¤e 12 stars"):
        assert not good(check(mods, [line], marked, "12", "exact", unknown="¤"))
    assert not good(check(mods, ["there are 12 stars"], marked, "12", "exact", unknown="2"))


@pytest.mark.parametrize(
    "token, value, predicate, ok",
    [
        ("3.9", "3.9", "round:1", True),
        ("3.9", "3.9", "round:2", False),
        ("3.9", "3.9", "exact", False),
        ("3.9", "3.90", "round:1", True),
        ("3.9", "3.8", "round:1", False),
        ("135", "135", "sig:3", True),
        ("135", "135", "sig:2", False),
        ("780", "780", "sig:2", False),  # an integer that ends in zeros has no one reading
        ("780", "780", "rel:0.05", True),
        ("780", "780", "exact", True),
    ],
)
def test_the_predicate_must_have_the_tokens_precision(mods, token, value, predicate, ok):
    got = check(mods, [f"it is {token} long"], f"it is [{token}] long", value, predicate)
    assert good(got) is ok


def test_a_relation_takes_the_other_rows_matched_value(mods):
    tool = mods["page_check"]
    pages = [["it leaves 252 pairs", "it kept one more pair"]]
    text, _ = tool.transcribe(pdf(pages), [1])
    base = {"page": "1", "predicate": "exact", "scale": "1"}
    rows = [
        {"id": "B", "printed_form": "kept one more", "printed_value": "253", **base},
        {"id": "A", "printed_form": "leaves 252 pairs", "printed_value": "252", **base},
    ]
    specs = {
        "B": {
            "kind": "relation:A",
            "word": "",
            "before": "",
            "marked": "kept [one] more",
            "basis": "A + 1",
        },
        "A": {
            "kind": "value",
            "word": "",
            "before": "",
            "marked": "leaves [252] pairs",
            "basis": "",
        },
    }
    lines = tool.read_transcription(text)
    assert [r["outcome"] for r in tool.match_rows(rows, specs, lines, {})] == ["matched"] * 2
    rows[0]["predicate"] = "round:1"  # a word has no decimals
    assert tool.match_rows(rows, specs, lines, {})[0]["outcome"] == "unresolved"
    rows[0]["predicate"] = "exact"
    rows[1]["printed_value"] = "251"
    got = tool.match_rows(rows, specs, lines, {})
    assert [r["outcome"] for r in got] == ["unresolved"] * 2
    assert got[0]["reason"] == "the printed value of A is not matched"


def test_a_mark_must_hold_one_token(mods):
    template = mods["grammar"].template
    for marked in ("a [1 and 2] b", "a [] b", "no mark", "a [1", "x[ab]y", "1[2]3", "[8 × 10]^−5"):
        with pytest.raises(ValueError):
            template(marked)


# ---------------------------------------------------- the round review's findings, HL-1 to HL-6


def test_hl1_a_relation_under_the_authors_comparison_matches(mods):
    """C1-08: the token is a word, and its predicate the author's, ``rel:0.0``."""
    tool = mods["page_check"]
    text, _ = tool.transcribe(pdf([["it leaves 252 pairs", "it kept one more pair"]]), [1])
    common = {"page": "1", "scale": "1"}
    rows = [
        {"id": "A", "printed_form": "leaves 252 pairs", "printed_value": "252", **common},
        {"id": "B", "printed_form": "kept one more", "printed_value": "253", **common},
    ]
    rows[0]["predicate"], rows[1]["predicate"] = "exact", "rel:0.0"
    spec = {"word": "", "before": "", "basis": ""}
    specs = {
        "A": {"kind": "value", "marked": "leaves [252] pairs", **spec},
        "B": {"kind": "relation:A", "marked": "kept [one] more", **spec},
    }
    got = tool.match_rows(rows, specs, tool.read_transcription(text), {})
    assert [(r["outcome"], r["reason"]) for r in got] == [("matched", "")] * 2


C47 = ("[135] yr for D around C", "135", "sig:3")


@pytest.mark.parametrize("mark", list(",;:.)") + ["′′", "◦"])
@pytest.mark.parametrize("sign", "−-+")
def test_hl3_a_sign_tight_between_a_mark_and_the_number_is_unresolved(mods, mark, sign):
    outcome, reason = check(mods, [f"around A{mark}{sign}135 yr for D around C"], *C47)
    assert outcome == "unresolved" and "before it" in reason
    assert good(check(mods, [f"around A{mark} 135 yr for D around C"], *C47))


@pytest.mark.parametrize(
    "line, ok",
    [
        ("A,135 yr for D around C", True),
        ("A, 135 yr for D around C", True),
        ("A, −135 yr for D around C", False),
        ("A (−135 yr for D around C", False),
        ("5−135 yr for D around C", False),
        ("A–135 yr for D around C", False),
        ("A,–135 yr for D around C", False),
        ("from 13–135 yr for D around C", True),  # a range: the token is whole
        ("A,−", False),
    ],
)
def test_hl3_the_place_before_an_excerpt_that_starts_at_its_number(mods, line, ok):
    lines = [line] if line != "A,−" else [line, "135 yr for D around C"]
    assert good(check(mods, lines, *C47)) is ok


@pytest.mark.parametrize("sign, ok", [("", True), ("−", False), ("-", False), ("+", False)])
def test_hl3_the_rows_whose_excerpt_starts_at_the_number(mods, sign, ok):
    line = f"stars:{sign}209 with four, 33 with five, one with six and one with seven"
    assert good(check(mods, [line], LIST, "[209, 33, 1, 1]", "exact", kind="list")) is ok
    line = f"companions,{sign}39~294 fall within 10~000 au"
    marked = "[39 294] fall within 10 000 au"
    assert good(check(mods, [line], marked, "39294", "exact")) is ok


APART = ("unresolved", "the lines do not follow each other on the page")


def test_hl4_an_exponent_that_goes_on_in_a_distant_line_is_unresolved(mods):
    start = IS + "8 × 10^{−}"
    assert good(check(mods, [start, "^{5} and the next"], *C33))
    assert check(mods, [start, At("^{5} and the next", drop=48)], *C33) == APART
    assert check(mods, [start, At("^{5}", drop=48)], *C33) == APART
    # on the next line, but in another column
    assert check(mods, [start, At("^{5} and the next", x=420)], *C33) == APART
    # higher on the page
    assert check(mods, ["here", "and", start, At("^{5} and the next", drop=-24)], *C33) == APART
    marked = "is about [5×10^35]"
    lines = ["it is about 5 × 10^{3}", At("^{5} J", drop=48)]
    assert check(mods, lines, marked, "5e+35", "sig:1") == APART
    lines = ["it is 0.89 km s^{−}", At("^{1} and", drop=48)]
    assert check(mods, lines, "is [0.89] km s−1", "0.89", "round:2") == APART


def test_hl4_the_evidence_shows_every_line_of_the_number(mods):
    got = evidence(mods, [IS + "8 × 10^{−}", "^{5} and the next"], *C33)
    assert got["outcome"] == "matched"
    assert got["glyphs_on_page"].endswith("8 × 10^{−} / ^{5} and the next")
    got = evidence(mods, [IS + "8 ×", "10^{−5} and the next"], *C33)
    assert got["outcome"] == "matched" and got["glyphs_on_page"].endswith(" / 10^{−5} and the next")


# HL-6: the page around C1-33, with its proportions: a short last line, a centred title under it
ABOVE = ["of the moving group, and stars of other kinds", "being bound, so its members are a case."]
ABOVE += ["that of A move on the sky like A, and the nearest is away."]
BELOW = [
    "R. A. Writer and S. J. Other, in the form given",
    "by a third, gives the limit for the case",
]
TITLE = "3.3. /{Is the group stable?}"


def page_with(last, title=TITLE, drop=23.0, x=230.0, above=ABOVE, below=BELOW):
    return [
        *above,
        last,
        At(title, drop, x),
        At("A system of many stars lasts only if", 16),
        *below,
    ]


def test_hl6_a_numbered_title_after_the_full_stop(mods):
    got = evidence(mods, page_with(IS + "8 × 10^{−5}."), *C33)
    assert (got["outcome"], got["reason"]) == ("matched", "")
    shown = json.loads(got["title_after"])
    assert (
        shown["drop"] == 23.0 and shown["usual_step"] == 12.0 and shown["title"].startswith("3.3")
    )
    assert shown["words_before"][0] != shown["words_after"][0]
    assert good(check(mods, page_with(IS + "8 × 10^{−5}.", title="4. /{Discussion}"), *C33))
    # the same end of a sentence with nothing that could go on
    got = evidence(mods, page_with(IS + "8 × 10^{−5}.", title="/{Is the group stable?}"), *C33)
    assert got["outcome"] == "matched" and got["title_after"] == ""


AFTER_POINT = ("unresolved", "a token in doubt: a decimal point and a digit after it")


@pytest.mark.parametrize(
    "how",
    [
        {"title": "3.3. Is the group stable?"},  # a larger gap alone
        {"drop": 12.0},  # another typeface alone
        {"drop": 18.0},  # 1.5 times the usual step: not more than it
        {"drop": -23.0},  # higher on the page: another column
        {"title": "3.3 /{Is the group stable?}"},  # no full stop after the number
        {"title": "3.3. /{is the group stable?}"},
        {"title": "333. /{Is the group stable?}"},
        {"title": "3./{Is the group stable?}"},
        {"title": "3 and /{the group}"},
        {"title": "3.3."},  # no word
        {"title": "3.3. /{Is}it"},  # as many letters of each typeface
        {"above": ABOVE[:2], "below": []},  # four steps: too few to know the usual one
    ],
)
def test_hl6_an_ambiguous_gap_stays_unresolved(mods, how):
    assert check(mods, page_with(IS + "8 × 10^{−5}.", **how), *C33) == AFTER_POINT


def test_hl6_only_a_complete_exponent_is_closed_by_the_title(mods):
    """With no exponent, the point and the digit can be one decimal whatever the layout shows."""
    case = ("the measured value was [12]", "12", "exact")
    title = "5. /{Further observations follow.}"
    start = "the measured value was "
    assert check(mods, page_with(start + "12.", title=title), *case) == AFTER_POINT
    case = ("the measured value was [6 × 10^−4]", "0.0006", "sig:1")
    assert good(check(mods, page_with(start + "6 × 10^{−4}.", title=title), *case))
    for last in ("6 × 10^{−4.}", "6 × 10^{−}", "6.5 × 10^{−4}."):
        assert not good(check(mods, page_with(start + last, title=title), *case)), last


def test_hl6_the_other_doubts_at_a_line_end_stay(mods):
    for last in ("8 × 10^{−5}.3", "8 × 10^{−5},3", "−8 × 10^{−5}."):
        assert not good(check(mods, page_with(IS + last), *C33)), last
    raised = At("^{0}. /{Is the group stable?}", 23, 230)
    assert not good(check(mods, [*ABOVE, IS + "8 × 10^{−5}", raised, *BELOW], *C33))


# --------------------------------------------------------------------------- the whole program


def manifest_rows():
    with open(BUNDLE / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(BUNDLE / "revalidation" / "tokens.csv", encoding="utf-8", newline="") as f:
        return rows, list(csv.DictReader(f))


def test_the_marked_forms_are_the_manifests_printed_forms(mods):
    rows, specs = manifest_rows()
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert [r["id"] for r in rows] == [s["id"] for s in specs] == pins["c1_expected_ids"]
    for row, spec in zip(rows, specs, strict=True):
        text, items = mods["grammar"].template(spec["marked"], spec["before"])
        assert text == row["printed_form"], row["id"]
        atoms = [getattr(x, "atom", x) for x in items]
        assert not [a for a in atoms if a is not None and a.doubt], row["id"]


def wrap(words: list[str], width: int) -> list[str]:
    lines = [""]
    for w in words:
        if lines[-1] and len(lines[-1]) + len(w) >= width:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + w
    return lines


def typeset(excerpt: str, number: int) -> list[str]:
    """An excerpt in this file's notation, between two words that only it has."""
    text = re.sub(r"\^([−0-9]+)", r"^{\1}", excerpt)
    text = re.sub(r"(?<=\d) (?=\d{3}\b)", "~", text).replace(" × ", "~×~")
    text = re.sub(
        r"(?<=s)(−1)\b|(′+|◦)", r"^{\1\2}", text
    )  # raised on the page, plain in the excerpt
    name = chr(97 + number // 26) + chr(97 + number % 26)
    return f"q{name}q {text} z{name}z.".split(" ")


def the_54_rows(tmp_path, mods, width):
    """Pages made from the excerpts of the bundle's own manifest, each written once, and the
    program's run."""
    rows, specs = manifest_rows()
    pages = []
    for n in range(1, 8):
        near = {s["id"]: s["before"] for s in specs}
        forms = sorted({near[r["id"]] + r["printed_form"] for r in rows if int(r["page"]) == n})
        forms = [f for f in forms if not any(f != g and f in g for g in forms)]
        words = [w for k, f in enumerate(forms) for w in typeset(f, k)]
        pages.append(wrap(words or ["empty"], width))
    data = pdf(pages)
    manifest = tmp_path / "m.csv"
    with open(manifest, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    pins = {
        "preprint": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()},
        "c1_manifest": {"sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()},
        "c1_expected_ids": [r["id"] for r in rows],
    }
    (tmp_path / "p.pdf").write_bytes(data)
    (tmp_path / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    argv = ["--pins", str(tmp_path / "pins.json"), "--pdf", str(tmp_path / "p.pdf")]
    argv += ["--manifest", str(manifest), "--out", str(tmp_path / "e3")]
    return argv, mods["page_check"].main(argv)


@pytest.mark.parametrize("width", [38, 47, 61, 83])
def test_the_54_rows_on_synthetic_pages(tmp_path, mods, width):
    argv, code = the_54_rows(tmp_path, mods, width)
    summary = json.loads((tmp_path / "e3" / "summary.json").read_text(encoding="utf-8"))
    with open(tmp_path / "e3" / "rows.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [(r["id"], r["reason"]) for r in rows if r["outcome"] != "matched"] == []
    assert code == 0 and summary["complete"] and summary["matched"] == len(rows) == 54
    with pytest.raises(FileExistsError):  # an earlier result is never overwritten
        mods["page_check"].main(argv)


def test_the_transcription_is_fixed_before_the_matching(tmp_path, mods):
    the_54_rows(tmp_path, mods, 61)
    out = tmp_path / "e3"
    events = [json.loads(x) for x in (out / "events.jsonl").read_text("utf-8").splitlines()]
    names = [e["event"] for e in events]
    assert names == [
        "inputs_verified",
        "transcription_fixed",
        "matching_started",
        "matching_finished",
    ]
    digest = hashlib.sha256((out / "transcription.jsonl").read_bytes()).hexdigest()
    assert events[1]["sha256"] == events[2]["transcription_sha256"] == digest
    pages = {json.loads(x)["page"] for x in (out / "transcription.jsonl").open(encoding="utf-8")}
    assert pages == {1, 2, 3, 6, 7}


def test_another_pdf_or_manifest_stops_the_check(tmp_path, mods):
    the_54_rows(tmp_path, mods, 61)
    pins = json.loads((tmp_path / "pins.json").read_text(encoding="utf-8"))
    run = mods["page_check"].run
    data = (tmp_path / "p.pdf").read_bytes()
    specs = BUNDLE / "revalidation" / "tokens.csv"
    out = tmp_path / "second"
    out.mkdir()
    got = run(pins, data + b"\n", tmp_path / "m.csv", specs, out)
    assert got["error"] == "preprint_not_pinned" and not got["complete"]
    other = {**pins, "c1_manifest": {"sha256": "0" * 64}}
    assert run(other, data, tmp_path / "m.csv", specs, out)["error"] == "manifest_not_pinned"
    assert not list(out.iterdir())


class Swapped(type(Path())):
    """A path whose file is another one after its first whole reading."""

    def read_bytes(self):
        data = Path(self).read_bytes()
        Path(self).write_bytes(self.later)
        return data


def test_a04_the_matching_uses_the_manifest_it_hashed(tmp_path, mods):
    the_54_rows(tmp_path, mods, 61)
    pins = json.loads((tmp_path / "pins.json").read_text(encoding="utf-8"))
    pinned = (tmp_path / "m.csv").read_bytes()
    given = Swapped(tmp_path / "m.csv")
    lines = pinned.decode("utf-8").split("\n")
    rows = list(csv.DictReader(lines))
    for row in rows:
        row["printed_value"] = "987654321"
    with open(tmp_path / "other.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    given.later = (tmp_path / "other.csv").read_bytes()
    out, specs = tmp_path / "second", BUNDLE / "revalidation" / "tokens.csv"
    out.mkdir()
    got = mods["page_check"].run(pins, (tmp_path / "p.pdf").read_bytes(), given, specs, out)
    assert (tmp_path / "m.csv").read_bytes() == given.later  # it changed after the first reading
    assert got["complete"] and got["matched"] == 54 and got["unresolved"] == []


def test_a04_the_page_check_records_every_input_it_read(tmp_path, mods):
    the_54_rows(tmp_path, mods, 61)
    out, specs = tmp_path / "e3", BUNDLE / "revalidation" / "tokens.csv"
    events = [json.loads(x) for x in (out / "events.jsonl").read_text("utf-8").splitlines()]
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert events[0].get("tokens_sha256") == hashlib.sha256(specs.read_bytes()).hexdigest()
    digest = hashlib.sha256((tmp_path / "pins.json").read_bytes()).hexdigest()
    assert summary.get("pins_sha256") == digest
    rows = hashlib.sha256((out / "rows.csv").read_bytes()).hexdigest()
    assert summary["rows_csv_sha256"] == rows


# ----------------------------------------------------------------------------- the page reader


def transcribed(mods, body: bytes, fonts: bytes, extra: list[bytes]) -> str:
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 /Resources << /Font << " + fonts + b" >> >> >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>",
        stream(body),
        *extra,
    ]
    data = b"".join(f"{n} 0 obj\n".encode() + b + b"\nendobj\n" for n, b in enumerate(objects, 1))
    (lines,), _ = (list(x.values()) for x in mods["pdf_pages"].pages(data, [1]))
    return " / ".join(mods["page_check"].shown(x.glyphs) for x in lines)


def test_encoding_differences_and_two_byte_fonts(mods):
    simple = (
        b"<< /Type /Font /Subtype /Type1 /FirstChar 1 /Widths [500 500 500 500] /Encoding "
        b"<< /Differences [1 /three /minus /period /nosuchglyph] >> "
        b"/FontDescriptor << /Flags 4 >> >>"
    )
    wide = (
        b"<< /Type /Font /Subtype /Type0 /Encoding /Identity-H /DescendantFonts [7 0 R] "
        b"/ToUnicode 8 0 R >>"
    )
    child = b"<< /Type /Font /Subtype /CIDFontType0 /DW 500 /W [1 [250] 2 3 400] >>"
    cmap = stream(b"1 beginbfrange\n<0001> <0003> <0041>\nendbfrange")
    body = (
        b"q 2 0 0 2 0 0 cm BT /A 10 Tf 10 300 Td (\\002\\001\\003\\001) Tj ET Q "
        b"BT /B 10 Tf 10 500 Td <000100020003> Tj 0 -12 TD (\\000\\001) ' /A 10 Tf T* (\\004) Tj ET"
    )
    got = transcribed(mods, body, b"/A 5 0 R /B 6 0 R", [simple, wide, child, cmap])
    assert got == "−3.3 / ABC / A / \ufffd"


def test_structure_it_does_not_follow_is_an_error(mods):
    reader = mods["pdf_pages"]
    data = pdf([["there are 12 stars"]])
    with pytest.raises(reader.PdfError):
        reader.pages(data, [2])
    with pytest.raises(reader.PdfError):
        reader.pages(data.replace(b"/FlateDecode", b"/LZWDecodeXX"), [1])
    with pytest.raises(reader.PdfError):
        transcribed(mods, b"BT (x) Tj ET", b"", [])
    with pytest.raises(reader.PdfError):
        transcribed(mods, b"BT 10 Td ET", b"", [])
