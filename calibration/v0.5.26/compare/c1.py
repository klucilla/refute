"""C1: the printed numbers against the published files (v0.5.25 conditions, C-09 and C-19).

Each manifest row holds an expression in a closed language: numeric literals, + - * / **,
unary minus, list literals, constant subscripts, and the calls listed in ``FUNCS``. Anything
else is refused before evaluation. The expression reads only the published files at the pinned
commit, through ``source``: a callable that returns a file's bytes, verified once and held in
memory (R3-2), so that the bytes evaluated are the bytes whose SHA-256 the provenance records.
``files_named`` lists, without evaluating anything, the files a manifest's expressions read.

What v0.5.25 changes from v0.5.24's ``c1.py``, each from a written rule and before any evaluation:
- ``rel:<tol>``: the author's own comparison, ``abs(found - paper) <= tol * abs(paper) + 1e-12``,
  for the rows that charter section 4.3, step 2, gives to the author's check;
- ``exact`` compares numbers by value, so ``5.0`` equals ``5``, as the author's check does; a
  Boolean is never a number;
- the scale is applied in decimal arithmetic, so that rounding sees the printed digits;
- a JSON object with a repeated key, a non-finite number, a CSV header with a repeated field and a
  CSV row of another length than its header are refused (an error, never a value).
"""

from __future__ import annotations

import ast
import csv
import io
import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path


class InputError(Exception):
    """A file that cannot be read as specified. ``args[0]`` is a fixed class token."""


JSON_NAME = re.compile(r"[a-z0-9_]{1,60}\.json\Z")
MAX_POW = 10.0


class EvalError(Exception):
    """An expression or predicate that cannot be evaluated. ``args[0]`` is a class token."""


ROWS_FILE = "candidates_final.csv"
JSON_DIR = "selection/out/"


def _no_constant(name):
    raise EvalError("not_finite")


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise EvalError("duplicate_field")
        out[key] = value
    return out


def parse_json(text: str):
    """``json.loads`` that refuses a repeated key, ``NaN`` and the infinities."""
    return json.loads(text, parse_constant=_no_constant, object_pairs_hook=_unique)


def parse_rows(text: str) -> list[dict[str, str]]:
    """``csv.DictReader`` over the text, refusing a repeated field and a row of another length."""
    reader = csv.reader(io.StringIO(text, newline=None))
    header = next(reader, None)
    if not header:
        raise EvalError("no_header")
    if len(set(header)) != len(header):
        raise EvalError("duplicate_field")
    rows = []
    for record in reader:
        if not record:  # csv.DictReader skips a blank line too
            continue
        if len(record) != len(header):
            raise EvalError("bad_row")
        rows.append(dict(zip(header, record, strict=True)))
    return rows


def _text(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("not_utf8") from None


class Context:
    def __init__(self, source):
        self.source = source
        self._json: dict[str, object] = {}
        self._rows: list[dict[str, str]] | None = None
        self.read: set[str] = set()

    def json_value(self, name, *path):
        if not isinstance(name, str) or not JSON_NAME.match(name):
            raise EvalError("bad_file_name")
        rel = JSON_DIR + name
        if rel not in self._json:
            self.read.add(rel)
            try:
                self._json[rel] = parse_json(_text(self.source(rel)))
            except json.JSONDecodeError:
                raise EvalError("input_bad_json") from None
            except InputError as exc:
                raise EvalError(f"input_{exc.args[0]}") from None
        value = self._json[rel]
        for key in path:
            try:
                if isinstance(key, str) and isinstance(value, dict):
                    value = value[key]
                elif isinstance(key, int) and not isinstance(key, bool) and isinstance(value, list):
                    value = value[key]
                else:
                    raise EvalError("bad_path")
            except (KeyError, IndexError):
                raise EvalError("missing_key") from None
        return value

    def rows(self):
        if self._rows is None:
            rel = ROWS_FILE
            self.read.add(rel)
            try:
                text = _text(self.source(rel))
            except InputError as exc:
                raise EvalError(f"input_{exc.args[0]}") from None
            self._rows = parse_rows(text)
        return self._rows


def _counts(d):
    return [d.get(k, 0) for k in ("4", "5", "6", "7")]


def _sum_key(items, key):
    return sum(item[key] for item in items)


def _sum_lt(d, limit):
    return sum(v for k, v in d.items() if int(k) < limit)


def _distinct(rows, col):
    return len({r[col] for r in rows})


def _distinct_ge(rows, col, numcol, threshold):
    return len({r[col] for r in rows if int(r[numcol]) >= threshold})


FUNCS = {
    "len": len,
    "int": int,
    "float": float,
    "sqrt": math.sqrt,
    "hypot": math.hypot,
    "counts": _counts,
    "sum_key": _sum_key,
    "sum_lt": _sum_lt,
    "distinct": _distinct,
    "distinct_ge": _distinct_ge,
}
BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
}


def evaluate(expr: str, ctx: Context):
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise EvalError("syntax") from None
    try:
        return _ev(tree.body, ctx)
    except EvalError:
        raise
    except (
        TypeError,
        ValueError,
        ZeroDivisionError,
        OverflowError,
        RecursionError,
        KeyError,
        IndexError,
        AttributeError,
    ):
        raise EvalError("evaluation") from None


def _ev(node, ctx):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float, str)) and not isinstance(node.value, bool):
            return node.value
        raise EvalError("bad_constant")
    if isinstance(node, ast.List):
        return [_ev(e, ctx) for e in node.elts]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _ev(node.operand, ctx)
        _number(v)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a, b = _ev(node.left, ctx), _ev(node.right, ctx)
        _number(a)
        _number(b)
        if isinstance(node.op, ast.Pow):
            if abs(b) > MAX_POW:
                raise EvalError("exponent")
            return a**b
        op = BINOPS.get(type(node.op))
        if op is None:
            raise EvalError("operator")
        return op(a, b)
    if isinstance(node, ast.Subscript):
        value = _ev(node.value, ctx)
        if not isinstance(node.slice, ast.Constant):
            raise EvalError("subscript")
        key = node.slice.value
        if isinstance(value, list) and isinstance(key, int) and not isinstance(key, bool):
            return value[key]
        if isinstance(value, dict) and isinstance(key, str):
            return value[key]
        raise EvalError("subscript")
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.keywords:
            raise EvalError("call")
        args = [_ev(a, ctx) for a in node.args]
        if node.func.id == "J":
            return ctx.json_value(*args)
        if node.func.id == "ROWS":
            if args:
                raise EvalError("call")
            return ctx.rows()
        fn = FUNCS.get(node.func.id)
        if fn is None:
            raise EvalError("function")
        return fn(*args)
    raise EvalError("node")


def check_syntax(expr: str) -> None:
    """Refuse, without evaluating anything, an expression outside the closed language."""
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise EvalError("syntax") from None
    allowed = (
        ast.Expression,
        ast.Constant,
        ast.List,
        ast.UnaryOp,
        ast.USub,
        ast.UAdd,
        ast.BinOp,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.Pow,
        ast.Subscript,
        ast.Call,
        ast.Name,
        ast.Load,
    )
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise EvalError("node")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.keywords:
                raise EvalError("call")
            if node.func.id not in FUNCS and node.func.id not in ("J", "ROWS"):
                raise EvalError("function")
        if isinstance(node, ast.Name) and node.id not in FUNCS and node.id not in ("J", "ROWS"):
            raise EvalError("name")
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Constant):
            raise EvalError("subscript")


def _number(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise EvalError("not_a_number")
    if isinstance(v, float) and not math.isfinite(v):
        raise EvalError("not_finite")


def _dec(v) -> Decimal:
    return Decimal(repr(v)) if isinstance(v, float) else Decimal(v)  # a Decimal stays itself


def round_to(value, digits: int) -> Decimal:
    return _dec(value).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def round_sig(value, sig: int) -> Decimal:
    d = _dec(value)
    if d == 0:
        return d
    exp = d.adjusted() - sig + 1
    q = d.quantize(Decimal(1).scaleb(exp), rounding=ROUND_HALF_UP)
    if q.adjusted() > d.adjusted():  # 9.96 -> 10.0: one digit more, round again
        q = q.quantize(Decimal(1).scaleb(exp + 1), rounding=ROUND_HALF_UP)
    return q


def check_predicate(value, predicate: str, printed: str, scale: str) -> bool:
    try:
        printed_value = parse_json(printed)
        factor = Decimal(scale)
    except (json.JSONDecodeError, InvalidOperation):
        raise EvalError("printed_value") from None
    if predicate == "exact":
        if factor != 1:
            raise EvalError("predicate")
        return _exact(value, printed_value)
    kind, _, arg = predicate.partition(":")
    _number(value)
    if kind == "rel":  # the author's comparison, in the author's arithmetic
        if factor != 1:
            raise EvalError("predicate")
        _number(printed_value)
        return abs(value - printed_value) <= float(arg) * abs(printed_value) + 1e-12
    scaled = _dec(value) * factor
    if kind == "round":
        return round_to(scaled, int(arg)).compare(_dec(printed_value)) == 0
    if kind == "sig":
        return round_sig(scaled, int(arg)).compare(_dec(printed_value)) == 0
    if kind == "range":
        lo, hi = (Decimal(x) for x in arg.split(":"))
        return lo <= scaled <= hi
    raise EvalError("predicate")


def _exact(value, printed) -> bool:
    if isinstance(printed, list):
        return (
            isinstance(value, list)
            and len(value) == len(printed)
            and all(_exact(v, p) for v, p in zip(value, printed, strict=False))
        )
    if isinstance(printed, bool) or isinstance(value, bool):
        return False
    if isinstance(printed, (int, float)) and isinstance(value, (int, float)):
        _number(value)
        return _dec(value) == _dec(printed)
    if isinstance(printed, str):
        return isinstance(value, str) and value == printed
    return False


def _public_value(value):
    """The value as the evidence may hold it: a number, a list of integers, true/false text."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value
    if (
        isinstance(value, list)
        and len(value) <= 4
        and all(isinstance(v, int) and not isinstance(v, bool) for v in value)
    ):
        return value
    if value in ("true", "false"):
        return value
    return None


def files_named(manifest: bytes) -> list[str]:
    """The files the manifest's expressions read, from their syntax alone (nothing evaluated); the
    bytes are the caller's, so that it can hash what is read here.
    ``J("name", ...)`` reads ``selection/out/name``, ``ROWS()`` reads ``candidates_final.csv``.
    A ``J`` whose first argument is not a constant file name is refused."""
    names: set[str] = set()
    with io.StringIO(manifest.decode("utf-8"), newline="") as f:
        for row in csv.DictReader(f):
            check_syntax(row["expr"])
            for node in ast.walk(ast.parse(row["expr"], mode="eval")):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id == "ROWS":
                        names.add(ROWS_FILE)
                    elif node.func.id == "J":
                        first = node.args[0] if node.args else None
                        if not (
                            isinstance(first, ast.Constant)
                            and isinstance(first.value, str)
                            and JSON_NAME.match(first.value)
                        ):
                            raise EvalError("bad_file_name")
                        names.add(JSON_DIR + first.value)
    return sorted(names)


def run(manifest: Path, source) -> dict:
    ctx = Context(source)
    rows = []
    with open(manifest, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            item = {"id": row["id"], "predicate": row["predicate"]}
            try:
                value = evaluate(row["expr"], ctx)
                ok = check_predicate(
                    value,
                    row["predicate"],
                    row["printed_value"],
                    row["scale"],
                )
                item["value"] = _public_value(value)
                item["status"] = "pass" if ok else "fail"
            except EvalError as exc:
                item["value"] = None
                item["status"] = "error"
                item["error_class"] = exc.args[0]
            rows.append(item)
    return {"claim": "C1", "rows": rows, "files_read": sorted(ctx.read)}
