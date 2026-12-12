"""The grammar of a printed number, on a manifest excerpt and on the page (conditions, C-07).

Both sides become one sequence of atoms, so that they are read by the same rules:

- ``num``: one complete numeric token: sign, digits, decimals, exponent and a percent sign; -
``exp``: the superscript of a unit (the −1 of ``km s−1``); - ``chr``: any other character, one at a
time, lower case; white space and word hyphens are dropped.

On the page a character has a level (``base``, ``sup`` or ``sub``) and a gap before it (``tight``,
``thin``, ``space`` or ``line``), which the excerpt's plain text writes as ``^`` and blanks. A sign
counts only in a numeric position: nothing but a gap or an opening mark before it, and a digit
tight after it. A token that the layout leaves open carries ``doubt``, and a token in doubt never
matches: so a sign that stands tight before a number and was not read as its sign, and a full stop
with a digit after it, at a line end too.

One line end closes a number: a full stop after a complete exponent, when the layout shows that a
numbered title starts on the next line (``Char.title``, set by ``page_check.numbered_title``). A
full stop and a digit at the base level cannot go on with a superscript.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

MINUS = "−"
SIGNS = {MINUS: "-", "-": "-", "+": "+"}
EN_DASH = "–"
TIMES = "×"
UNKNOWN = "�"
SAME = {
    "°": "◦",
    "’": "'",
    "‘": "'",
    "“": '"',
    "”": '"',
    "‐": "-",
    "‑": "-",
}
SUPERSCRIPTS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789", strict=True))
SUPERSCRIPTS |= {"⁻": MINUS, "⁺": "+"}
DIGITS = "0123456789"


@dataclass(frozen=True)
class Char:
    c: str
    level: str = "base"
    gap: str = "tight"  # before the character: tight, thin, space or line
    line: int = 0
    title: bool = False  # the first character of a numbered title, by the layout


@dataclass(frozen=True)
class Atom:
    kind: str  # num, exp or chr
    text: str  # num: the canonical token; chr: the character; exp: the signed digits
    starts_word: bool = True
    ends_word: bool = True
    doubt: str = ""
    line: int = 0  # the line of the first character
    last: int = 0  # the line of the last one
    value: str = ""  # num: the number as JSON writes it
    decimals: int = 0
    figures: int = 0  # the digits of the mantissa, leading zeros left out
    exponent: bool = False
    percent: bool = False
    before_title: bool = False  # a full stop after it, then a numbered title


def plain(text: str) -> list[Char]:
    """The characters of an excerpt: ``^`` opens a superscript of signs and digits."""
    out: list[Char] = []
    gap, sup = "space", False
    for at, c in enumerate(text):  # ``line`` holds the place in the text, for the marks
        if c == "^":
            sup = True
            continue
        if c.isspace():
            gap, sup = "space", False
            continue
        if sup and not (c in DIGITS or c in SIGNS):
            sup = False
        for ch, level in fold(c):
            out.append(Char(ch, "sup" if sup or level == "sup" else "base", gap, at))
            gap = "tight"
    return group(out)


def fold(c: str) -> list[tuple[str, str]]:
    """A glyph's characters in one normal form; ``sup`` marks a Unicode superscript."""
    if c in SUPERSCRIPTS:
        return [(SUPERSCRIPTS[c], "sup")]
    out = []
    for ch in unicodedata.normalize("NFKC", c):
        out.append((SAME.get(ch, ch), "base"))
    return out


def group(chars: list[Char]) -> list[Char]:
    """In plain text a thousands separator is a blank: ``39 294`` is one number. Only a blank
    between one to three digits and groups of exactly three digits becomes ``thin``."""
    text = "".join((" " if ch.gap == "space" else "") + ch.c for ch in chars)
    at, index = 0, {}
    for i, ch in enumerate(chars):
        at += ch.gap == "space"
        index[at] = i
        at += 1
    out = list(chars)
    for m in re.finditer(r"(?<![0-9.,])[0-9]{1,3}(?: [0-9]{3})+(?![0-9])", text):
        for k in range(m.start(), m.end()):
            if text[k] == " ":
                i = index[k + 1]
                out[i] = Char(out[i].c, out[i].level, "thin", out[i].line)
    return out


def atoms(chars: list[Char]) -> list[Atom]:
    out: list[Atom] = []
    i = 0
    while i < len(chars):
        ch = chars[i]
        if ch.c in DIGITS and ch.level == "base" and not _in_word(chars, i):
            atom, i = _number(chars, i, i)
        elif ch.c in SIGNS and _is_sign(chars, i):
            atom, i = _number(chars, i, i + 1)
        elif ch.level == "sup" and (ch.c in DIGITS or ch.c in SIGNS):
            j = i
            while (
                j < len(chars) and chars[j].level == "sup" and chars[j].c in (*DIGITS, *SIGNS, ".")
            ):
                j += 1
            text = "".join(SIGNS.get(x.c, x.c) for x in chars[i:j])
            good = re.fullmatch(r"[-+]?[0-9]+", text) and ch.gap != "line"
            doubt = "" if good else "superscript"
            atom = Atom("exp", text, doubt=doubt, line=ch.line, last=chars[j - 1].line)
            i = j
        elif _unit_power(chars, i):  # the plain text of a unit's power: s−1
            j = i + 1
            while j < len(chars) and chars[j].c in DIGITS and chars[j].gap == "tight":
                j += 1
            text = "-" + "".join(x.c for x in chars[i + 1 : j])
            atom = Atom("exp", text, line=ch.line, last=chars[j - 1].line)
            i = j
        elif ch.c == "-" and not _in_identifier(chars, i):
            i += 1  # a word hyphen, at a line end or inside a line
            continue
        else:
            atom = Atom(
                "chr",
                ch.c.lower(),
                not _joined(chars, i - 1, i),
                not _joined(chars, i, i + 1),
                "unknown glyph" if ch.c == UNKNOWN else "",
                ch.line,
                ch.line,
            )
            i += 1
        out.append(atom)
    return out


def _at(chars, i) -> Char | None:
    return chars[i] if 0 <= i < len(chars) else None


def _wordy(ch: Char | None) -> bool:
    return ch is not None and (ch.c.isalnum() or ch.c == "_")


def _joined(chars, i, j) -> bool:
    """The neighbours ``i`` and ``j`` are in one word. A hyphen at a line end joins its word."""
    a, b = _at(chars, i), _at(chars, j)
    if a is None or b is None:
        return False
    if a.c == "-":
        return _wordy(_at(chars, i - 1)) and _wordy(b) and b.gap in ("tight", "line")
    if b.c == "-":
        after = _at(chars, j + 1)
        return _wordy(a) and b.gap == "tight" and _wordy(after) and after.gap in ("tight", "line")
    return _wordy(a) and _wordy(b) and b.gap == "tight"


def _in_word(chars, i) -> bool:
    """A digit that belongs to a name: tight after a letter (DR4, Aa1) or inside 7188-1606-1."""
    j = i
    while (
        j > 0
        and chars[j].gap == "tight"
        and chars[j - 1].c in DIGITS
        and chars[j - 1].level == "base"
    ):
        j -= 1
    before = _at(chars, j - 1)
    if before is not None and chars[j].gap == "tight" and (before.c.isalpha() or before.c == "_"):
        return True
    return _in_identifier(chars, i)


def _in_identifier(chars, i) -> bool:
    """Digits joined by tight hyphens (not minus signs), as in 7188-1606-1."""
    a = b = i
    while a > 0 and chars[a].gap == "tight" and chars[a - 1].c in (*DIGITS, "-"):
        a -= 1
    while b + 1 < len(chars) and chars[b + 1].gap == "tight" and chars[b + 1].c in (*DIGITS, "-"):
        b += 1
    text = "".join(x.c for x in chars[a : b + 1])
    return re.fullmatch(r"[0-9]+(-[0-9]+)+", text) is not None


def _is_sign(chars, i) -> bool:
    ch, before, after = chars[i], _at(chars, i - 1), _at(chars, i + 1)
    if ch.level != "base" or after is None or after.c not in DIGITS or after.level != "base":
        return False
    if after.gap != "tight":
        return False
    return before is None or ch.gap != "tight" or before.c in "([{=<>~" or before.c == TIMES


def _unit_power(chars, i) -> bool:
    ch, before, after = chars[i], _at(chars, i - 1), _at(chars, i + 1)
    return (
        ch.c == MINUS
        and ch.level == "base"
        and ch.gap == "tight"
        and before is not None
        and before.c.isalpha()
        and after is not None
        and after.c in DIGITS
        and after.gap == "tight"
    )


def _run(chars, i) -> int:
    """The end of the tight base digits that start at ``i``."""
    j = i
    while (c := _at(chars, j)) is not None and c.c in DIGITS and c.level == "base":
        if j > i and c.gap != "tight":
            break
        j += 1
    return j


def _whole(chars, i) -> tuple[str, int]:
    """Tight digits, with groups of exactly three after a thin gap when one to three came first."""
    j = _run(chars, i)
    text = "".join(c.c for c in chars[i:j])
    if len(text) <= 3:
        while (c := _at(chars, j)) is not None and c.gap == "thin" and _run(chars, j) - j == 3:
            text += "".join(c.c for c in chars[j : j + 3])
            j += 3
    return text, j


def _number(chars, first, i) -> tuple[Atom, int]:
    sign = SIGNS[chars[first].c] if i > first else ""
    doubts = []
    whole, i = _whole(chars, i)
    frac = ""
    if (
        (p := _at(chars, i)) is not None
        and p.c == "."
        and p.level == "base"
        and p.gap == "tight"
        and (d := _at(chars, i + 1)) is not None
        and d.c in DIGITS
        and d.level == "base"
        and d.gap == "tight"
    ):
        start, i = i + 1, _run(chars, i + 1)
        frac = "".join(c.c for c in chars[start:i])
    exponent = ""
    if _starts_power(chars, i):
        i += 3  # the multiplication sign and the two digits of 10
        exponent, i, problem = _exponent(chars, i)
        if problem:
            doubts.append(problem)
    elif (s := _at(chars, i)) is not None and s.level == "sup" and s.c in (*DIGITS, *SIGNS):
        doubts.append("a superscript after a number")
    percent = False
    if (p := _at(chars, i)) is not None and p.c == "%" and p.gap in ("tight", "thin"):
        percent, i = True, i + 1
    titled = exponent != "" and not percent and _before_title(chars, i)
    doubts += _neighbours(chars, first, i, exponent != "", percent, titled)
    text = sign + whole + ("." + frac if frac else "")
    if exponent:
        text += "e" + exponent
    figures = len((whole + frac).lstrip("0")) or 1
    atom = Atom(
        "num",
        text + ("%" if percent else ""),
        doubt="; ".join(doubts),
        line=chars[first].line,
        last=chars[i - 1].line,
        value=text,
        decimals=len(frac),
        figures=figures,
        exponent=exponent != "",
        percent=percent,
        before_title=titled,
    )
    return atom, i


def _before_title(chars, end) -> bool:
    """A full stop tight after the token, at the base level, and then a numbered title."""
    stop, more = _at(chars, end), _at(chars, end + 1)
    return (
        stop is not None
        and (stop.c, stop.level, stop.gap) == (".", "base", "tight")
        and more is not None
        and more.title
        and (more.level, more.gap) == ("base", "line")
    )


def _starts_power(chars, i) -> bool:
    t, one, zero, up = (_at(chars, i + k) for k in range(4))
    return (
        t is not None
        and t.c in (TIMES, "x")
        and one is not None
        and one.c == "1"
        and zero is not None
        and zero.c == "0"
        and zero.gap == "tight"
        and up is not None
        and up.level == "sup"
        and up.gap != "line"
        and all(x.level == "base" for x in (t, one, zero))
    )


def _exponent(chars, i) -> tuple[str, int, str]:
    """The superscript run after 10. It goes on at the start of the next line only if the first
    character there is a superscript too; a base character there is another token."""
    start = i
    while i < len(chars) and chars[i].level == "sup" and chars[i].c in (*DIGITS, *SIGNS, "."):
        if i > start and chars[i].gap in ("thin", "space"):
            return "0", i, "a gap inside the exponent"
        i += 1
    text = "".join(SIGNS.get(x.c, x.c) for x in chars[start:i])
    if not re.fullmatch(r"[-+]?[0-9]+", text):
        return "0", i, "an exponent that is not a whole number"
    return str(int(text)), i, ""


def _neighbours(chars, first, end, power: bool, percent: bool, titled: bool) -> list[str]:
    """What stands at both ends of a token and may belong to it. ``titled``: the full stop after a
    complete exponent is followed by a numbered title, so that it is the end of a sentence."""
    out = []
    before, ch, after = _at(chars, first - 1), chars[first], _at(chars, end)
    last_line = after is not None and after.gap == "line"
    if after is not None and not percent:
        more = _at(chars, end + 1)
        if (
            after.level == "base"
            and after.c in DIGITS
            and (not power or after.gap in ("tight", "thin"))
        ):
            out.append("digits after a line end" if last_line else "digits after a gap")
        if after.c == "," and more is not None and more.c in DIGITS and more.gap == "tight":
            out.append("a comma and a digit after it")
        if after.c == "." and more is not None and more.c in DIGITS and more.level == after.level:
            if not titled and (last_line or more.gap in ("tight", "line")):
                out.append("a decimal point and a digit after it")
        if after.level == "sup" and after.gap == "line" and after.c in (*DIGITS, *SIGNS):
            out.append("a superscript after a line end")
        if after.c == UNKNOWN and after.gap == "tight":
            out.append("an unknown glyph after it")
    if before is not None:
        if before.c in DIGITS and before.level == "base":
            out.append("digits before it")
        if before.c == "," and ch.gap == "tight" and (b2 := _at(chars, first - 2)) is not None:
            if b2.c in DIGITS and before.gap == "tight":
                out.append("a comma before it")
        if before.c == "." and ch.gap in ("tight", "line"):
            if (
                (b2 := _at(chars, first - 2)) is not None
                and b2.c in DIGITS
                and before.gap == "tight"
            ):
                if b2.level == "base":
                    out.append("a decimal point before it")
            elif ch.gap == "tight":
                out.append("a decimal point before it")
        if before.c in SIGNS and ch.gap == "tight":  # a sign that ``_is_sign`` did not take
            out.append("a sign tight before it")
        if before.c == EN_DASH and ch.gap == "tight":
            b2 = _at(chars, first - 2)
            if b2 is None or b2.c not in DIGITS:  # after a digit it is a range
                out.append("a dash tight before it")
        if before.c in SIGNS and before.level == "base" and ch.gap != "tight":
            b2 = _at(chars, first - 2)  # an operator after a number, a hyphen tight after a word
            operator = b2 is not None and (b2.c in DIGITS or b2.c in ")]%")
            hyphen = b2 is not None and before.gap == "tight" and b2.c.isalpha()
            if not operator and not hyphen:
                out.append("a sign before a gap")
        if before.c == UNKNOWN and ch.gap == "tight":
            out.append("an unknown glyph before it")
    return out


NUMERALS = dict(
    zip("none one two three four five six seven eight nine ten".split(), range(11), strict=True)
)


@dataclass(frozen=True)
class Slot:
    """A marked token of an excerpt: a number, or a word."""

    kind: str  # num or word
    atom: Atom | None
    word: str = ""


def template(marked: str, before: str = "") -> tuple[str, list[Atom | Slot]]:
    """An excerpt whose value tokens stand in square brackets: its plain text and its items, each
    marked token as one ``Slot``. A mark must hold exactly one complete token. ``before`` is text
    printed just before the excerpt: context to tell its place from another, with no token of it."""
    text, items = _template(before + marked)
    return text[len(before) :], items


def _template(marked: str) -> tuple[str, list[Atom | Slot]]:
    text, spans, start = "", [], None
    for c in marked:
        if c == "[" and start is None:
            start = len(text)
        elif c == "]" and start is not None:
            spans.append((start, len(text)))
            start = None
        elif c in "[]":
            raise ValueError("bad marks")
        else:
            text += c
    if start is not None or not spans:
        raise ValueError("bad marks")
    items: list[Atom | Slot] = []
    seen = list(atoms(plain(text)))
    k = 0
    while k < len(seen):
        span = next(((a, b) for a, b in spans if a <= seen[k].line < b), None)
        if span is None:
            items.append(seen[k])
            k += 1
            continue
        inside = []
        while k < len(seen) and span[0] <= seen[k].line < span[1]:
            inside.append(seen[k])
            k += 1
        alone = atoms(plain(text[slice(*span)]))
        if (
            len(inside) == 1
            and inside[0].kind == "num"
            and [a.text for a in alone] == [inside[0].text]
        ):
            items.append(Slot("num", inside[0]))
        elif all(a.kind == "chr" and a.text.isalpha() for a in inside) and _one_word(inside):
            items.append(Slot("word", None, "".join(a.text for a in inside)))
        else:
            raise ValueError("a mark does not hold one token")
    if sum(isinstance(x, Slot) for x in items) != len(spans):
        raise ValueError("a mark does not hold one token")
    return text, items


def _one_word(inside: list[Atom]) -> bool:
    return (
        inside[0].starts_word and inside[-1].ends_word and not any(a.ends_word for a in inside[:-1])
    )


def find(items: list[Atom | Slot], page: list[Atom]) -> list[list[tuple[int, int]]]:
    """Every place of the page whose context is the excerpt's: for each, the page atoms of each slot
    as ``(first, end)``. A slot takes whatever complete token stands there, whatever its value."""
    places = []
    for start in range(len(page)):
        at, slots = start, []
        for k, item in enumerate(items):
            if at >= len(page):
                break
            got = page[at]
            if isinstance(item, Slot) and item.kind == "num":
                if got.kind != "num":
                    break
                slots.append((at, at + 1))
                at += 1
            elif isinstance(item, Slot):
                if got.kind != "chr" or not got.text.isalpha() or not got.starts_word:
                    break
                end = at + 1
                while end < len(page) and page[end].kind == "chr" and not page[end - 1].ends_word:
                    end += 1
                slots.append((at, end))
                at = end
            else:
                if got.kind != item.kind or got.text != item.text or got.doubt:
                    break
                if k == 0 and item.kind == "chr" and item.starts_word and not got.starts_word:
                    break
                if (
                    k == len(items) - 1
                    and item.kind == "chr"
                    and item.ends_word
                    and not got.ends_word
                ):
                    break
                at += 1
        else:
            places.append([*slots, (start, at)])
    return places
