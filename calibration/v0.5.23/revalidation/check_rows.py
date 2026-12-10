"""The revalidation of the 54 C1 rows (v0.5.23 charter, section 3; lock-spec, section 3).

    python -I -B check_rows.py PAGES.txt MANIFEST.csv SCRIPT.py OUT.csv

String comparisons only: no manifest expression is parsed or evaluated. For each row it checks
(1) the excerpt is on the cited page of the preprint's text (``pdf_pages.py``); (2) the printed
value is written in the excerpt; (3) the predicate's digits or range match the written value;
(4) the cited line of ``check_paper_numbers.py`` is a ``check(...)`` call whose expected literal
equals the printed value. A row that fails a check is ``unchanged`` only if ``EXPLAINED`` gives the
reason (a word for a number, a superscript, a recorded translation of the check); otherwise
``unresolved``. A row would be ``changed`` only to match the text and the script line.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata

# rows whose written form differs from the bare digits, with the reason (block HB, 2026-12-10)
EXPLAINED = {
    "C1-08": "printed as 'one more pair' than the 252; the script line checks the first pass's 253 "
    "pairs, the manifest the difference 1 (the recorded translation of block GA)",
    "C1-09": "'one with six and one with seven': the 1 and 1 are written as words",
    "C1-10": "'one with six and one with seven': the 1 and 1 are written as words",
    "C1-12": "'five neighbours': written as a word",
    "C1-20": "printed as 'fails'; the script compares with the string false",
    "C1-23": "printed 99.6%; the script's literal is the fraction 0.996; the manifest's scale is "
    "100",
    "C1-27": "printed as 'none'",
    "C1-30": "printed as 'none' (the 0 of '10 000 au' is another number)",
    "C1-31": "printed as 'two'",
    "C1-36": "printed as 'seven stars' (the 7 of 'TYC 7188' is another number)",
    "C1-33": "the exponent is a superscript (8 x 10^-5); the excerpt writes it with ^",
    "C1-43": "the exponent is a superscript (5 x 10^35); the excerpt writes it with ^",
    "C1-49": "the script checks only that the value is inside the printed range 0.04 to 0.39",
}
# rows whose significant digits are read from a written integer with trailing zeros
SIG_READING = {
    "C1-39": "6450 read as 3 significant digits (the trailing zero is not significant)",
    "C1-46": "780 read as 2 significant digits",
    "C1-48": "300 000 read as 1 significant digit",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for a, b in (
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
    ):
        s = s.replace(a, b)
    return re.sub(r"[\s\-]", "", s).lower()


def tokens(printed_value: str) -> list[str]:
    v = json.loads(printed_value)
    return [str(x) for x in v] if isinstance(v, list) else [str(v)]


def written(tok: str) -> list[str]:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)e([+-]?\d+)", tok)
    if m:
        return [norm(m.group(1) + "x10" + str(int(m.group(2))))]
    return [norm(tok)]


def written_in(excerpt: str, tok: str) -> bool:
    """The token written in the excerpt as a whole number: no digit (or decimal point) before
    it, no digit after it, so that 2 is not found inside 2000."""
    return any(
        re.search(r"(?<![0-9.])" + re.escape(w) + r"(?![0-9])", excerpt) for w in written(tok)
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
    if kind == "range":
        return [norm(x) for x in toks] == [norm(x) for x in arg.split(":")]
    return False


def script_literal(lines: list[str], n: int) -> str:
    text = " ".join(x.strip() for x in lines[n - 1 : n + 2])
    m = re.match(r'check\("[^"]*",\s*(\[[^\]]*\]|"[^"]*"|[^,]+),', text)
    return m.group(1).strip() if m else ""


def same_literal(lit: str, printed: str) -> bool:
    try:
        return json.loads(lit.replace("'", '"')) == json.loads(printed)
    except ValueError:
        return False


def main(argv: list[str]) -> int:
    pages, cur = {}, None
    for line in open(argv[0], encoding="utf-8"):
        m = re.match(r"===== PAGE (\d+) =====", line)
        if m:
            cur = int(m.group(1))
            pages[cur] = []
        elif cur is not None:
            pages[cur].append(line.rstrip("\n"))
    text = {p: norm(" ".join(v)) for p, v in pages.items()}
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
        on_page = exc in text.get(int(r["page"]), "")
        val = all(written_in(exc, t) for t in toks)
        dig = digits_ok(r["predicate"], toks)
        lit = script_literal(script, int(r["check_line"]))
        eq = same_literal(lit, r["printed_value"])
        reasons = []
        clean = on_page and val and dig and bool(lit) and eq
        if r["id"] in EXPLAINED:
            reasons.append(EXPLAINED[r["id"]])
        if r["id"] in SIG_READING:
            reasons.append(SIG_READING[r["id"]])
        superscript = r["id"] in ("C1-33", "C1-43")
        ok = clean or (r["id"] in EXPLAINED and bool(lit) and (on_page or superscript) and dig)
        outcome = "unchanged" if ok else "unresolved"
        unresolved += outcome == "unresolved"
        out.writerow(
            [
                r["id"],
                r["page"],
                r["check_line"],
                r["scale"],
                r["predicate"],
                on_page,
                val,
                dig,
                lit,
                eq,
                outcome,
                "; ".join(reasons),
            ]
        )
    return 1 if unresolved else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
