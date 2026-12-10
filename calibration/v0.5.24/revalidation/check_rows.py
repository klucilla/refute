"""The revalidation of the 54 C1 rows (v0.5.24 charter, sections 3 and 5; lock-spec, section 3).

    python -I -B check_rows.py PAGES.txt MANIFEST.csv SCRIPT.py OUT.csv

String and literal comparisons only: no manifest expression is parsed or evaluated (the ``expr``
column is never read). A row is ``unchanged`` only if all four hold, else ``unresolved``:

1. the excerpt is on the cited page of the preprint's text (``pdf_pages.py``);
2. each printed value is written in the excerpt as a whole number, or, for the rows of ``WORDS``,
   as the recorded word; a negative value only with its minus sign written before it, and an
   unsigned value never as the digits after a minus sign;
3. the predicate's digits or range match the written value;
4. the cited line of ``check_paper_numbers.py`` is a ``check(...)`` call whose expected literal,
   multiplied by the row's scale, equals the printed value; for a ``range`` row the literal is
   ``True`` (the script checks the range) and for C1-08 the literal is the recorded one of
   ``TRANSLATED``, both with scale 1; a range's bounds are compared as signed decimals.

The exceptions are positive conditions, each replacing exactly one check; ``NOTES`` only explain.

Signs (v0.5.24, finding G-1/R3-6 of v0.5.23): ``norm`` keeps every minus sign. A dash (``-``,
``\u2212``, or ``\u207b`` through NFKC) followed, after optional white space, by a digit becomes
the sign ``~``; every other hyphen and all white space are dropped on both sides, as before, so a
word hyphenated at a line end still matches. So the excerpt ``8 × 10^−5`` is ``8x10~5`` and a page
reading ``8 × 10⁵`` (``8x105``) does not hold it.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from decimal import Decimal, InvalidOperation

# (2) values written as words in the printed text: {row: {printed token: the word}}
WORDS = {
    "C1-08": {"1": "one more pair"},
    "C1-09": {"1": "one with six"},
    "C1-10": {"1": "one with six"},
    "C1-12": {"5": "five"},
    "C1-20": {"false": "fails"},
    "C1-27": {"0": "none"},
    "C1-30": {"0": "none"},
    "C1-31": {"2": "two"},
    "C1-36": {"7": "seven"},
}
# (4) block GA's recorded translation: the script checks the first pass's 253 pairs, the manifest
# the difference 1 printed as "one more pair" than the 252
TRANSLATED = {"C1-08": "253"}
NOTES = {
    "C1-08": "printed as 'one more pair' than the 252; the script line checks the first pass's "
    "253 pairs, the manifest the difference 1 (block GA's translation)",
    "C1-09": "'one with six and one with seven': the two 1 are written as words",
    "C1-10": "'one with six and one with seven': the two 1 are written as words",
    "C1-12": "'five neighbours': written as a word",
    "C1-20": "printed as 'fails'; the script compares with the string false",
    "C1-23": "printed 99.6%; the script's literal 0.996 times the scale 100",
    "C1-27": "printed as 'none'",
    "C1-30": "printed as 'none' (the 0 of '10 000 au' is another number)",
    "C1-31": "printed as 'two'",
    "C1-36": "printed as 'seven stars' (the 7 of 'TYC 7188' is another number)",
    "C1-33": "the exponent is a superscript (8 x 10^-5)",
    "C1-43": "the exponent is a superscript (5 x 10^35)",
    "C1-39": "6450 read as 3 significant digits (the trailing zero is not significant)",
    "C1-46": "780 read as 2 significant digits",
    "C1-48": "300 000 read as 1 significant digit",
    "C1-49": "the script checks only that the value is inside the printed range 0.04 to 0.39",
}


NORM_PAIRS = (
    ("−", "-"),
    ("′", "'"),
    ("◦", "o"),
    ("°", "o"),
    ("’", "'"),
    ("‘", "'"),
    ("“", '"'),
    ("”", '"'),
    ("×", "x"),
    ("^", ""),
)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for a, b in NORM_PAIRS:
        s = s.replace(a, b)
    s = re.sub(r"-\s*(?=[0-9])", "~", s)  # a minus sign: kept, before any other hyphen is dropped
    return re.sub(r"[\s\-]", "", s).lower()


SEP = "\x00"


def norm_spaced(s: str) -> str:
    """``norm`` with each run of white space kept as one ``SEP``: removing ``SEP`` gives ``norm``.
    It tells a number that continues on the page from another number after a space or a line."""
    s = unicodedata.normalize("NFKC", s)
    for a, b in NORM_PAIRS:
        s = s.replace(a, b)
    s = re.sub(r"-\s*(?=[0-9])", "~", s)
    return re.sub(r"\s+", SEP, s.replace("-", "")).lower()


def _continues(text: str, at: int, step: int) -> bool:
    """A number continues at ``text[at]`` (``step`` -1: before a match, +1: after it): a digit, or
    a decimal point next to a digit on the far side."""
    if not 0 <= at < len(text):
        return False
    if text[at].isdigit():
        return True
    far = at + step
    return text[at] == "." and 0 <= far < len(text) and text[far].isdigit()


def on_page(excerpt: str, page: str) -> bool:
    """B8 (DECIDE-V0524-R1, item 2): the excerpt is on the page, its characters in order with only
    white space between them, and a number does not continue past an end of the excerpt that is a
    digit: neither a digit nor a decimal point and a digit directly before or after it."""
    if not excerpt:
        return False
    pattern = re.compile("(?=(" + (re.escape(SEP) + "*").join(map(re.escape, excerpt)) + "))")
    for m in pattern.finditer(page):
        start, end = m.start(1), m.end(1)
        if excerpt[0].isdigit() and _continues(page, start - 1, -1):
            continue
        if excerpt[-1].isdigit() and _continues(page, end, 1):
            continue
        return True
    return False


def tokens(printed_value: str) -> list[str]:
    v = json.loads(printed_value)
    return [str(x) for x in v] if isinstance(v, list) else [str(v)]


def written(tok: str) -> list[str]:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)e([+-]?\d+)", tok)
    if m:
        return [norm(m.group(1) + "x10" + str(int(m.group(2))))]
    return [norm(tok)]


def written_in(excerpt: str, tok: str) -> bool:
    """The token written in the excerpt as a whole number: no digit, decimal point or minus sign
    before it, no digit after it, so that 2 is not found inside 2000 and 5 not inside −5."""
    return any(
        re.search(r"(?<![0-9.~])" + re.escape(w) + r"(?![0-9])", excerpt) for w in written(tok)
    )


def digits_ok(pred: str, toks: list[str]) -> bool:
    if pred == "exact":
        return True
    kind, _, arg = pred.partition(":")
    if kind == "round":
        t = toks[0]
        return (len(t.split(".")[1]) if "." in t else 0) == int(arg)
    if kind == "sig":
        t = toks[0].split("e")[0].replace(".", "").lstrip("0")
        return len(t.rstrip("0") or "0") <= int(arg) <= len(t)
    if kind == "range":  # signed decimals: the bounds are compared with their signs
        try:
            return [Decimal(x) for x in toks] == [Decimal(x) for x in arg.split(":")]
        except InvalidOperation:
            return False
    return False


def script_literal(lines: list[str], n: int) -> str:
    text = " ".join(x.strip() for x in lines[n - 1 : n + 2])
    m = re.match(r'check\("[^"]*",\s*(\[[^\]]*\]|"[^"]*"|[^,]+),', text)
    return m.group(1).strip() if m else ""


def literal_ok(row: dict, lit: str) -> bool:
    if not lit:
        return False
    if row["id"] in TRANSLATED:
        return row["scale"] == "1" and lit == TRANSLATED[row["id"]]
    if row["predicate"].startswith("range:"):
        return row["scale"] == "1" and lit == "True"
    try:
        a, b = json.loads(lit.replace("'", '"')), json.loads(row["printed_value"])
    except ValueError:
        return False
    if isinstance(a, list) or isinstance(b, list) or isinstance(a, str) or isinstance(b, str):
        return row["scale"] == "1" and a == b
    try:
        return Decimal(str(a)) * Decimal(row["scale"]) == Decimal(str(b))
    except InvalidOperation:
        return False


def signed_ok(raw: str, tok: str) -> bool:
    """A negative value (``norm`` drops minus signs) needs its minus written before it."""
    if not tok.startswith("-"):
        return True
    digits = re.escape(tok[1:].split("e")[0])
    return re.search(r"[-\u2212]\s*" + digits + r"(?![0-9])", raw) is not None


def value_ok(row: dict, excerpt: str, toks: list[str]) -> bool:
    words = WORDS.get(row["id"], {})
    raw = unicodedata.normalize("NFKC", row["printed_form"])
    return all(
        ((norm(words[t]) in excerpt) if t in words else written_in(excerpt, t))
        and signed_ok(raw, t)
        for t in toks
    )


def main(argv: list[str]) -> int:
    pages, cur = {}, None
    for line in open(argv[0], encoding="utf-8"):
        m = re.match(r"===== PAGE (\d+) =====", line)
        if m:
            cur = int(m.group(1))
            pages[cur] = []
        elif cur is not None:
            pages[cur].append(line.rstrip("\n"))
    text = {p: norm_spaced("\n".join(v)) for p, v in pages.items()}
    script = open(argv[2], encoding="utf-8").read().split("\n")
    out = csv.writer(open(argv[3], "w", encoding="utf-8", newline=""), lineterminator="\n")
    out.writerow(
        [
            "id",
            "page",
            "check_line",
            "scale",
            "predicate",
            "excerpt_on_page",
            "value_written",
            "digits_ok",
            "script_literal",
            "literal_equal",
            "outcome",
            "reason",
        ]
    )
    unresolved = 0
    for r in csv.DictReader(open(argv[1], encoding="utf-8")):
        exc = norm(r["printed_form"])
        toks = tokens(r["printed_value"])
        found = on_page(exc, text.get(int(r["page"]), ""))
        val = value_ok(r, exc, toks)
        dig = digits_ok(r["predicate"], toks)
        lit = script_literal(script, int(r["check_line"]))
        eq = literal_ok(r, lit)
        outcome = "unchanged" if (found and val and dig and eq) else "unresolved"
        unresolved += outcome == "unresolved"
        out.writerow(
            [
                r["id"],
                r["page"],
                r["check_line"],
                r["scale"],
                r["predicate"],
                found,
                val,
                dig,
                lit,
                eq,
                outcome,
                NOTES.get(r["id"], ""),
            ]
        )
    return 1 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
