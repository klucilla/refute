"""The page check of v0.5.25 on synthetic PDFs (conditions, C-07): complete printed tokens only.

Every page here is made by this file: no text layout, glyph or file of the preprint is used. A page
is a list of lines in a small notation: ``^{...}`` is a superscript (a smaller font, raised), ``~``
a thin gap, a blank a word space. Each line is its own baseline, 12 points below the one before.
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


class Font:
    """Codes handed out in order of use, one byte each, with a ToUnicode map and equal widths."""

    def __init__(self, unknown=""):
        self.codes: dict[str, int] = {}
        self.unknown = unknown

    def code(self, c: str) -> int:
        return self.codes.setdefault(c, 33 + len(self.codes))

    def objects(self, n: int) -> list[bytes]:
        rows = "".join(
            f"<{code:02X}> <{c.encode('utf-16-be').hex()}>\n"
            for c, code in self.codes.items()
            if c not in self.unknown
        )
        cmap = f"1 beginbfchar\n{rows}endbfchar\n".encode()
        font = (
            f"<< /Type /Font /Subtype /Type1 /BaseFont /Synthetic /FirstChar 33 /LastChar 255 "
            f"/Widths [{' '.join(['500'] * 223)}] /ToUnicode {n + 1} 0 R "
            f"/FontDescriptor << /Type /FontDescriptor /Flags 4 >> >>"
        )
        return [font.encode(), stream(cmap)]


def stream(data: bytes) -> bytes:
    packed = zlib.compress(data)
    head = f"<< /Length {len(packed)} /Filter /FlateDecode >>\nstream\n".encode()
    return head + packed + b"\nendstream"


def runs(line: str) -> list[tuple[str, bool]]:
    out = []
    for part in re.split(r"(\^\{[^}]*\})", line):
        if part:
            sup = part.startswith("^{")
            out.append((part[2:-1] if sup else part, sup))
    return out


def content(lines: list[str], font: Font, order=None) -> bytes:
    ops = []
    for k in order or range(len(lines)):
        ops.append(f"BT 1 0 0 1 72 {720 - 12 * k} Tm")
        for text, sup in runs(lines[k]):
            size = SMALL if sup else SIZE
            ops.append(f"/F1 {size} Tf {4 if sup else 0} Ts [")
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
    first = 5
    kids = " ".join(f"{first + 2 * k} 0 R" for k in range(len(pages)))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
        *font.objects(3),
    ]
    for k, body in enumerate(bodies):
        page = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font "
            f"<< /F1 3 0 R >> >> /Contents {first + 2 * k + 1} 0 R >>"
        )
        objects += [page.encode(), stream(body)]
    out = b"%PDF-1.5\n"
    for n, body in enumerate(objects, 1):
        out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
    return out + b"trailer << /Root 1 0 R >>\n%%EOF\n"


def check(
    mods, lines, marked, value, predicate, *, scale="1", kind="value", word="", before="", **how
):
    """One row against one synthetic page, through the PDF bytes; ``(outcome, reason)``."""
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
    rows[1]["printed_value"] = "251"
    got = tool.match_rows(rows, specs, lines, {})
    assert [r["outcome"] for r in got] == ["unresolved"] * 2
    assert got[0]["reason"] == "the printed value of A is not matched"


def test_a_mark_must_hold_one_token(mods):
    template = mods["grammar"].template
    for marked in ("a [1 and 2] b", "a [] b", "no mark", "a [1", "x[ab]y", "1[2]3", "[8 × 10]^−5"):
        with pytest.raises(ValueError):
            template(marked)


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
        assert not [x for x in items if getattr(x, "doubt", "")], row["id"]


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
    """Pages made from the manifest's own excerpts, each written once, and the program's run."""
    rows, specs = manifest_rows()
    for row in rows:  # what the rule of charter section 4.3 gives these rows, before and after E1
        ruled = {
            "C1-08": {"predicate": "exact", "printed_value": "253"},
            "C1-39": {"predicate": "rel:0.001"},
            "C1-46": {"predicate": "rel:0.05"},
            "C1-48": {"predicate": "rel:0.05"},
        }
        row.update(ruled.get(row["id"], {}))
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
