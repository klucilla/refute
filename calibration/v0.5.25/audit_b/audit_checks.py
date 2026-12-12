"""E1b, the second audit of the author's checks (v0.5.25 charter, sections 4.2 and 4.3; C-09, C-34).

    python -I -B audit_b/audit_checks.py --pins pins.json --repo R \\
        --manifest c1_manifest.csv --out e1

It reads ``check_paper_numbers.py`` from the pinned commit of the cached repository, verifies its
blob and parses it with ``ast.parse``. The script is never imported, executed or evaluated, and
neither is a manifest expression: both sides are rewritten into one form and compared as text.

For each of the 54 ``check(...)`` calls it writes the author's expression, expected value and
comparison, the manifest row's, every transformation with its source, and what the rule of charter
section 4.3 gives:

1. a printed token with one reading gives the predicate (an integer that does not end in zeros is a
   count, ``exact``, where the author compares it exactly, and else a value rounded to the unit);
2. an integer that ends in zeros, or a printed relation, takes the author's literal and comparison;
3. anything else is ``unresolved``.

A construct whose meaning is not static here is ``unresolved``, never guessed, and so is a row whose
expression is not the author's. Where the rule gives another predicate, scale or value than the
manifest's, the row says so (``manifest_change``), and the exit code is 1.

It comes from ``audit/audit_checks.py``, the first attempt's, which stays as it ran. What changed
(``docs/backlog/v0.5.25-round-review-findings.md``):

- HL-1: the author compares two numbers within ``tol * abs(paper) + 1e-12``, so a zero tolerance is
  ``rel:0.0`` where the rule takes the author's comparison (step 2), and not ``exact``. Where the
  rule gives ``exact`` by step 1, the row records that the author allows 1e-12 more. Lists and
  strings the author compares with ``==``, whatever the tolerance.
- HL-2: a tuple is not a list; and an expression that is not the author's is ``unresolved`` instead
  of a correction, because nothing in the script explains it.
- A04 (``docs/backlog/audit-2026-12-12-findings.md``): the pins, the manifest and ``tokens.csv``
  are read once each, and the SHA-256 in ``summary.json`` is that of the bytes used.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "revalidation"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import grammar  # noqa: E402
import inputs  # noqa: E402

FIELDS = (
    "id,check_line,author_label,author_expression,author_expected,author_tol,author_comparison,"
    "refute_expression,refute_scale,refute_predicate,refute_printed_value,normal_form_author,"
    "normal_form_refute,expression_equal,printed_tokens,token_reading,rule_step,rule_expression,"
    "rule_scale,rule_predicate,rule_value,source_of_expression,source_of_predicate,transformations,"
    "author_check_differs,manifest_change,class,reason"
).split(",")

# The author's definitions this audit relies on, as it expects them. Each is compared with the
# pinned script's own tree; if one differs, every row is unresolved.
CHECK_DEF = """
def check(label, paper, found, tol=0.0):
    if isinstance(paper, (int, float)) and isinstance(found, (int, float)):
        ok = abs(found - paper) <= tol * abs(paper) + 1e-12
    else:
        ok = paper == found
    print("%s  %-62s paper %-22s found %s" % ("ok  " if ok else "FAIL", label, paper, found))
    if not ok:
        FAILS.append(label)
"""
LOAD_DEF = """
def load(name):
    with open("selection/out/" + name, encoding="utf-8") as f:
        return json.load(f)
"""
COUNTS_DEF = """
def counts(d):
    return [d.get(k, 0) for k in ("4", "5", "6", "7")]
"""
ROWS_WITH = """
with open("candidates_final.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
"""
MATH = {"sqrt", "hypot"}
OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "**"}
BUILTINS = {"abs", "float", "int", "len", "sum", "isinstance", "open", "list", "print"}
NAMED = {"check", "load", "counts", "rows", "csv", "json", "math"}


class NotStaticError(Exception):
    """A construct this audit does not read. ``args[0]`` says which."""


def body_of(func: ast.FunctionDef) -> list[ast.stmt]:
    first = func.body[0] if func.body else None
    doc = isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
    return func.body[1:] if doc and isinstance(first.value.value, str) else func.body


def same(node: ast.AST, text: str) -> bool:
    """The node is the statement in ``text``, a function's docstring apart."""
    want = ast.parse(text).body[0]
    if type(node) is not type(want):
        return False
    if isinstance(node, ast.FunctionDef):
        parts = [node.name, ast.dump(node.args), len(node.decorator_list)]
        goal = [want.name, ast.dump(want.args), 0]
        return parts == goal and [ast.dump(x) for x in body_of(node)] == [
            ast.dump(x) for x in body_of(want)
        ]
    return ast.dump(node) == ast.dump(want)


# ------------------------------------------------------------------ one form for both sides


def number(value) -> tuple:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise NotStaticError("constant")
    return ("num", repr(value))


def negative(x: tuple) -> bool:
    return x[0] == "num" and x[1].startswith("-")


def binary(op: str, a: tuple, b: tuple) -> tuple:
    if op == "-" and negative(b):  # a - (-c) and a + c are the same float operation
        return ("bin", "+", a, ("num", b[1][1:]))
    return ("bin", op, a, b)


def minus(x: tuple) -> tuple:
    if x[0] != "num":
        raise NotStaticError("minus of an expression")
    return ("num", x[1][1:] if negative(x) else "-" + x[1])


def render(x: tuple) -> str:
    """The form as an expression of the manifest's language (``compare/c1.py``)."""
    kind = x[0]
    if kind == "num":
        return x[1]
    if kind == "str":
        return repr(x[1])
    if kind == "list":
        return "[" + ", ".join(render(i) for i in x[1]) + "]"
    if kind == "tuple":
        return "(" + "".join(render(i) + ", " for i in x[1]).rstrip() + ")"
    if kind == "rows":
        return "ROWS()"
    if kind == "J":
        return f"J({x[1]!r})"
    if kind == "sub":
        path, base = [x[2]], x[1]
        while base[0] == "sub":
            path.insert(0, base[2])
            base = base[1]
        if base[0] == "J":
            return f"J({', '.join(map(repr, [base[1], *path]))})"
        return render(base) + "".join(f"[{p!r}]" for p in path)
    if kind == "call":
        return f"{x[1]}({', '.join(render(a) for a in x[2])})"
    if kind == "bin":
        return f"({render(x[2])} {x[1]} {render(x[3])})"
    raise NotStaticError(kind)


def key_of(elt: ast.expr, target: ast.expr) -> str | None:
    """``"k"`` when ``elt`` is ``target["k"]``."""
    if (
        isinstance(elt, ast.Subscript)
        and isinstance(elt.value, ast.Name)
        and isinstance(target, ast.Name)
        and elt.value.id == target.id
        and isinstance(elt.slice, ast.Constant)
        and isinstance(elt.slice.value, str)
    ):
        return elt.slice.value
    return None


def comprehension_names(stmt: ast.AST) -> set[int]:
    kinds = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
    return {
        id(inner)
        for c in ast.walk(stmt)
        if isinstance(c, kinds)
        for g in c.generators
        for inner in ast.walk(g.target)
    }


class Author:
    """The author's module, read statement by statement; each name keeps the form it stands for."""

    def __init__(self, source: str):
        self.source = source
        self.tree = ast.parse(source)
        self.names: dict[str, tuple] = {}
        self.functions: dict[str, ast.FunctionDef] = {}
        self.checks: list[ast.Call] = []
        self.forms: list[tuple | NotStaticError] = []
        self.problems: list[str] = []
        self.constants: dict[str, str] = {}
        self.twice: set[str] = set()
        self._bindings()
        for stmt in self.tree.body:
            self._statement(stmt)
        uses = [n for n in ast.walk(self.tree) if isinstance(n, ast.Name) and n.id == "check"]
        if len(uses) != len(self.checks):
            self.problems.append("a check that is not a plain statement of the module")
        for name, text in (("check", CHECK_DEF), ("load", LOAD_DEF), ("counts", COUNTS_DEF)):
            if name not in self.functions or not same(self.functions[name], text):
                self.problems.append(f"the definition of {name} is not the one read")

    def _bindings(self) -> None:
        bound: dict[str, int] = {}

        def add(name: str) -> None:
            bound[name] = bound.get(name, 0) + 1

        modules = set()
        for stmt in self.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                add(stmt.name)
            elif isinstance(stmt, ast.Import) and not any(a.asname for a in stmt.names):
                for a in stmt.names:
                    add(a.name)
                    modules.add(a.name)
            elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
                self.problems.append("an import under another name")
            else:
                inner = comprehension_names(stmt)
                for node in ast.walk(stmt):
                    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                        if id(node) not in inner:
                            add(node.id)
        if any(
            isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr)) for n in ast.walk(self.tree)
        ):
            self.problems.append("a global statement or an assignment expression")
        if not {"csv", "json", "math"} <= modules:
            self.problems.append("a module is not imported")
        self.twice = {n for n, k in bound.items() if k > 1}
        if clash := sorted((NAMED & self.twice) | (BUILTINS & set(bound))):
            self.problems.append("a name is bound again: " + ", ".join(clash))

    def _statement(self, stmt: ast.stmt) -> None:
        if isinstance(stmt, ast.FunctionDef):
            self.functions[stmt.name] = stmt
        elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            self._assign(stmt.targets[0], stmt.value)
        elif isinstance(stmt, ast.With) and same(stmt, ROWS_WITH):
            self.names["rows"] = ("rows",)
        elif isinstance(stmt, ast.Expr):
            call = stmt.value
            named = isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
            if named and call.func.id == "check":
                self.checks.append(call)
                try:
                    self.forms.append(self._found(call))
                except NotStaticError as exc:
                    self.forms.append(exc)
            elif not self._only_prints(call):
                self.problems.append(f"a statement at line {stmt.lineno}")
        elif not isinstance(stmt, (ast.Import, ast.ImportFrom)):
            self.problems.append(f"a {type(stmt).__name__} statement at line {stmt.lineno}")

    @staticmethod
    def _only_prints(value: ast.expr) -> bool:
        """A docstring, or a ``print`` or ``sys.exit`` that calls nothing but ``len``."""
        if isinstance(value, ast.Constant):
            return True
        if not isinstance(value, ast.Call) or ast.unparse(value.func) not in ("print", "sys.exit"):
            return False
        return all(
            isinstance(n.func, ast.Name) and n.func.id == "len"
            for n in ast.walk(value)
            if isinstance(n, ast.Call) and n is not value
        )

    def _assign(self, target: ast.expr, value: ast.expr) -> None:
        if isinstance(target, ast.Name):
            self._bind(target.id, value)
            return
        names = []
        if isinstance(target, ast.Tuple) and all(isinstance(t, ast.Name) for t in target.elts):
            names = [t.id for t in target.elts]
        if names and isinstance(value, ast.Tuple) and len(value.elts) == len(names):
            for name, item in zip(names, value.elts, strict=True):
                self._bind(name, item)
            return
        if names and isinstance(value, ast.GeneratorExp) and len(value.generators) == 1:
            g = value.generators[0]
            simple = isinstance(g.target, ast.Name) and isinstance(g.iter, ast.Tuple) and not g.ifs
            if simple and len(g.iter.elts) == len(names):
                for name, item in zip(names, g.iter.elts, strict=True):
                    self._bind(name, value.elt, (g.target.id, item))
                return
        self.problems.append(f"an assignment at line {target.lineno}")

    def _bind(self, name: str, value: ast.expr, loop: tuple | None = None) -> None:
        if isinstance(value, ast.Constant):
            self.constants[name] = ast.get_source_segment(self.source, value) or ""
        try:
            scope = {loop[0]: self.form(loop[1], {})} if loop else {}
            self.names[name] = self.form(value, scope)
        except NotStaticError as exc:
            self.problems.append(f"the value of {name} is not static here: {exc.args[0]}")

    def _found(self, call: ast.Call) -> tuple:
        if call.keywords or not 3 <= len(call.args) <= 4:
            raise NotStaticError("the arguments of check")
        return self.form(call.args[2], {})

    def form(self, node: ast.expr, scope: dict) -> tuple:
        if isinstance(node, ast.Constant):
            return ("str", node.value) if isinstance(node.value, str) else number(node.value)
        if isinstance(node, ast.Name):
            return self._name(node.id, scope)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return minus(self.form(node.operand, scope))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
            return self._format(node, scope)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = self.form(node.left, scope), self.form(node.right, scope)
            return binary(OPS[type(node.op)], left, right)
        if isinstance(node, (ast.Tuple, ast.List)):
            kind = "list" if isinstance(node, ast.List) else "tuple"  # Python finds them unequal
            return (kind, tuple(self.form(x, scope) for x in node.elts))
        if isinstance(node, ast.Subscript) and isinstance(node.slice, (ast.Constant, ast.Name)):
            return self._subscript(node, scope)
        if isinstance(node, ast.ListComp):
            return self._list(node, scope)
        if isinstance(node, ast.Compare):
            if len(node.ops) == 2 and all(isinstance(o, ast.LtE) for o in node.ops):
                low, mid, high = (self.form(x, scope) for x in (node.left, *node.comparators))
                return ("between", low, mid, high)
            raise NotStaticError("comparison")
        if isinstance(node, ast.Call) and not node.keywords:
            return self._call(node, scope)
        raise NotStaticError(type(node).__name__)

    def _name(self, name: str, scope: dict) -> tuple:
        if name in scope:
            return scope[name]
        if name in self.twice or name not in self.names:
            raise NotStaticError(f"the name {name}")
        return self.names[name]

    def _subscript(self, node: ast.Subscript, scope: dict) -> tuple:
        key, base = self.form(node.slice, scope), self.form(node.value, scope)
        if key[0] == "str":
            at: int | str = key[1]
        elif key[0] == "num" and key[1].isdigit():
            at = int(key[1])
        else:
            raise NotStaticError("subscript")
        if base[0] in ("list", "tuple"):
            if not isinstance(at, int) or at >= len(base[1]):
                raise NotStaticError("subscript")
            return base[1][at]
        return ("sub", base, at)

    def _format(self, node: ast.BinOp, scope: dict) -> tuple:
        text, value = self.form(node.left, scope), self.form(node.right, scope)
        if text[0] != "str" or text[1].count("%") != 1 or "%d" not in text[1]:
            raise NotStaticError("string format")
        if value[0] != "num" or not value[1].isdigit():
            raise NotStaticError("string format")
        return ("str", text[1].replace("%d", value[1]))

    def _list(self, node: ast.ListComp, scope: dict) -> tuple:
        g = node.generators[0]
        if len(node.generators) != 1 or g.ifs or not isinstance(g.target, ast.Name):
            raise NotStaticError("list comprehension")
        items = self.form(g.iter, scope)
        if items[0] not in ("list", "tuple"):
            raise NotStaticError("list comprehension")
        return ("list", tuple(self.form(node.elt, {**scope, g.target.id: x}) for x in items[1]))

    def _call(self, node: ast.Call, scope: dict) -> tuple:
        f = node.func
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "math":
            if f.attr not in MATH:
                raise NotStaticError(f"math.{f.attr}")
            return ("call", f.attr, tuple(self.form(a, scope) for a in node.args))
        if not isinstance(f, ast.Name) or f.id in scope:
            raise NotStaticError("call")
        if f.id in ("sum", "len") and len(node.args) == 1:
            if isinstance(node.args[0], (ast.GeneratorExp, ast.SetComp)):
                return self._reduced(f.id, node.args[0], scope)
        if f.id in ("len", "int", "float", "counts"):
            if len(node.args) != 1:
                raise NotStaticError("call")
            return ("call", f.id, (self.form(node.args[0], scope),))
        if f.id == "load" and len(node.args) == 1:
            name = self.form(node.args[0], scope)
            if name[0] != "str":
                raise NotStaticError("file name")
            return ("J", name[1])
        return self._inline(f.id, node, scope)

    def _inline(self, name: str, node: ast.Call, scope: dict) -> tuple:
        """A function of one ``return``: its expression, with the arguments in their places."""
        func = self.functions.get(name)
        if func is None or name in self.twice or func.decorator_list:
            raise NotStaticError(f"the function {name}")
        body, a = body_of(func), func.args
        if a.defaults or a.kwonlyargs or a.vararg or a.kwarg or a.posonlyargs:
            raise NotStaticError(f"the function {name}")
        if len(body) != 1 or not isinstance(body[0], ast.Return) or body[0].value is None:
            raise NotStaticError(f"the function {name}")
        if len(a.args) != len(node.args):
            raise NotStaticError("call")
        inner = {p.arg: self.form(x, scope) for p, x in zip(a.args, node.args, strict=True)}
        return self.form(body[0].value, inner)

    def _reduced(self, name: str, arg: ast.GeneratorExp | ast.SetComp, scope: dict) -> tuple:
        """The script's four aggregations, each the manifest function of the same meaning."""
        g = arg.generators[0]
        if len(arg.generators) != 1 or len(g.ifs) > 1:
            raise NotStaticError("aggregation")
        test = g.ifs[0] if g.ifs else None
        single = isinstance(test, ast.Compare) and len(test.ops) == 1
        key = key_of(arg.elt, g.target)
        if name == "sum" and isinstance(arg, ast.GeneratorExp):
            if key is not None and test is None:
                return ("call", "sum_key", (self.form(g.iter, scope), ("str", key)))
            if (
                single
                and isinstance(test.ops[0], ast.Lt)
                and ast.unparse(test.left) == "int(k)"
                and ast.unparse(g.target) == "(k, v)"
                and ast.unparse(arg.elt) == "v"
                and isinstance(g.iter, ast.Call)
                and isinstance(g.iter.func, ast.Attribute)
                and g.iter.func.attr == "items"
                and not g.iter.args
            ):
                limit = self.form(test.comparators[0], scope)
                return ("call", "sum_lt", (self.form(g.iter.func.value, scope), limit))
        if name == "len" and isinstance(arg, ast.SetComp) and key is not None:
            rows = self.form(g.iter, scope)
            if test is None:
                return ("call", "distinct", (rows, ("str", key)))
            left = test.left if single else None
            if (
                single
                and isinstance(test.ops[0], ast.GtE)
                and isinstance(left, ast.Call)
                and ast.unparse(left.func) == "int"
                and len(left.args) == 1
                and (other := key_of(left.args[0], g.target)) is not None
            ):
                limit = self.form(test.comparators[0], scope)
                return ("call", "distinct_ge", (rows, ("str", key), ("str", other), limit))
        raise NotStaticError("aggregation")


def manifest_form(text: str) -> tuple:
    """A manifest expression in the same form; never evaluated."""

    def go(n: ast.expr) -> tuple:
        if isinstance(n, ast.Constant):
            return ("str", n.value) if isinstance(n.value, str) else number(n.value)
        if isinstance(n, ast.List):
            return ("list", tuple(go(x) for x in n.elts))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return minus(go(n.operand))
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return binary(OPS[type(n.op)], go(n.left), go(n.right))
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant):
            return ("sub", go(n.value), n.slice.value)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            if n.func.id == "ROWS" and not n.args:
                return ("rows",)
            args = [go(a) for a in n.args]
            if n.func.id == "J":
                if not args or any(a[0] not in ("str", "num") for a in args):
                    raise NotStaticError("J")
                out: tuple = ("J", args[0][1])
                for a in args[1:]:
                    out = ("sub", out, int(a[1]) if a[0] == "num" else a[1])
                return out
            return ("call", n.func.id, tuple(args))
        raise NotStaticError(type(n).__name__)

    try:
        return go(ast.parse(text, mode="eval").body)
    except SyntaxError:
        raise NotStaticError("syntax") from None


# ------------------------------------------------------------------ the rule of section 4.3


def reading(atom: grammar.Atom) -> str:
    """``round:n``, ``sig:n`` or ``unit`` for a number with one reading; ``several`` otherwise."""
    if atom.exponent:
        return f"sig:{atom.figures}"
    if atom.decimals:
        return f"round:{atom.decimals}"
    digits = atom.value.lstrip("+-")
    return "several" if digits.endswith("0") and digits.strip("0") else "unit"


def literal(text: str):
    """A number, string or list written as a literal, with exact decimals; ``None`` if it is not."""
    try:
        return json.loads(text.replace("'", '"'), parse_float=Decimal, parse_int=Decimal)
    except ValueError:
        return None


def rule(spec: dict, expected: ast.expr, tol: str, form: tuple, others: dict) -> dict:
    """What section 4.3 gives for a row: step, predicate, value and scale, or the reason if none."""
    _, items = grammar.template(spec["marked"], spec["before"])
    slots = [x for x in items if isinstance(x, grammar.Slot)]
    kind, _, arg = spec["kind"].partition(":")
    paper = ast.unparse(expected)
    zero = float(tol) == 0
    value = literal(paper)
    own = "exact" if isinstance(value, list) else f"rel:{tol}"  # two lists: ==, with no tolerance
    out = {
        "tokens": " | ".join(s.atom.text if s.kind == "num" else s.word for s in slots),
        "reading": " | ".join(reading(s.atom) if s.kind == "num" else "word" for s in slots),
        "scale": "1",
        "notes": [],
        "reason": "",
    }
    if kind == "range":
        bounds = [s.atom.value for s in slots if s.kind == "num"]
        inside = form[0] == "between" and [render(form[1]), render(form[3])] == bounds
        if paper != "True" or not zero or len(bounds) != 2 or not inside:
            return out | {"reason": "the author's range is not the two printed bounds"}
        out["notes"].append("the author's True is the range itself, both ends included")
        out["notes"].append(
            "Python counts True and False as numbers, 0 or 1 apart, so the author's comparison of "
            "them is equality"
        )
        out["notes"].append(spec["basis"])
        return out | {"step": "1", "predicate": f"range:{bounds[0]}:{bounds[1]}", "value": bounds}
    if form[0] == "between":
        return out | {"reason": "a range for a row that is not one"}
    if kind == "word":
        good = isinstance(expected, ast.Constant) and expected.value == arg and zero
        if not good or len(slots) != 1 or slots[0].word != spec["word"]:
            return out | {"reason": "the word is not the author's value"}
        out["notes"].append(spec["basis"])
        return out | {"step": "1", "predicate": "exact", "value": arg}
    if value is None or isinstance(value, str):
        return out | {"reason": "the author's expected value is not a number"}
    words = [s.word for s in slots if s.kind == "word"]
    if any(w not in grammar.NUMERALS for w in words):
        return out | {"reason": "a word with no recorded value"}
    if words:
        out["notes"].append("written as a word: " + ", ".join(words))
    printed = [
        Decimal(s.atom.value) if s.kind == "num" else Decimal(grammar.NUMERALS[s.word])
        for s in slots
    ]
    if kind == "relation":
        if others.get(arg) is None or others[arg] + printed[0] != value:
            return out | {"reason": "the printed relation does not give the author's value"}
        out["notes"].append(spec["basis"])
        return out | {"step": "2", "predicate": own, "value": value}
    wanted = value if isinstance(value, list) else [value]
    if slots[0].kind == "num" and slots[0].atom.percent:
        out["scale"] = "100"
        wanted = [v * 100 for v in wanted]
        out["notes"].append("the printed percentage is the author's fraction times 100")
    if printed != wanted:
        return out | {"reason": "the printed tokens are not the author's expected value"}
    shown = printed if isinstance(value, list) else printed[0]
    if "several" in out["reading"].split(" | "):
        if out["scale"] != "1":
            return out | {"reason": "a scaled token with several readings"}
        return out | {"step": "2", "predicate": own, "value": shown}
    if isinstance(value, list) or slots[0].kind == "word":
        return out | {"step": "1", "predicate": "exact", "value": shown}
    figures, read = slots[0].atom.figures, reading(slots[0].atom)
    return out | {
        "step": "1",
        "predicate": read if read != "unit" else "exact" if zero else "round:0",
        "value": shown,
        "figures": figures,
    }


def agrees(row: dict, ruled: dict) -> bool:
    """The manifest's predicate says what the rule's does. An integer rounded to the unit is said by
    ``round:0`` and by ``sig`` with all its digits."""
    given, want = row["predicate"], ruled["predicate"]
    if Decimal(row["scale"]) != Decimal(ruled["scale"]):
        return False
    if want == "round:0":
        return given in ("round:0", f"sig:{ruled['figures']}")
    if given.startswith("range:") and want.startswith("range:"):
        a, b = ([Decimal(x) for x in p.split(":")[1:]] for p in (given, want))
        return a == b
    return given == want


def value_text(value) -> str:
    if isinstance(value, list):
        return "[" + ", ".join(str(v) for v in value) + "]"
    if isinstance(value, Decimal):
        return repr(float(value)) if "E" in str(value).upper() else str(value)
    return json.dumps(value)


def structure_of(author: Author, manifest: list[dict], specs: list[dict]) -> list[str]:
    out = list(author.problems)
    cited = [int(r["check_line"]) for r in manifest]
    lines = [c.lineno for c in author.checks]
    if sorted(cited) != sorted(lines) or len(set(cited)) != len(cited):
        out.append("the rows and the checks are not one to one")
    elif cited != sorted(cited):
        out.append("the rows are not in the script's order")
    if [s["id"] for s in specs] != [r["id"] for r in manifest]:
        out.append("the marked forms are not the manifest's rows")
    return out


def audit_row(out: dict, row: dict, spec: dict, call: ast.Call, form, values: dict) -> None:
    tol_node = call.args[3] if len(call.args) == 4 else None
    if isinstance(form, NotStaticError):
        out["reason"] = f"the author's expression is not static here: {form.args[0]}"
        return
    if tol_node is not None and not (
        isinstance(tol_node, ast.Constant) and isinstance(tol_node.value, float)
    ):
        out["reason"] = "the tolerance is not a literal"
        return
    tol = repr(tol_node.value) if tol_node is not None else "0.0"
    if grammar.template(spec["marked"], spec["before"])[0] != row["printed_form"]:
        out["reason"] = "the marked form is not the manifest's printed form"
        return
    ours, theirs = manifest_form(row["expr"]), form[2] if form[0] == "between" else form
    ruled = rule(spec, call.args[1], tol, form, values)
    out["printed_tokens"], out["token_reading"] = ruled["tokens"], ruled["reading"]
    paper = ast.unparse(call.args[1])  # True and False pass the author's test for a number
    of_numbers = paper in ("True", "False") or isinstance(literal(paper), Decimal)
    out["author_comparison"] = (
        f"abs(found - paper) <= {tol} * abs(paper) + 1e-12"
        if of_numbers
        else "equality (paper == found)"
    )
    out["normal_form_author"], out["normal_form_refute"] = render(theirs), render(ours)
    out["expression_equal"] = "yes" if theirs == ours else "no"
    if theirs != ours:
        out["reason"] = "the manifest's expression is not the author's, and nothing explains it"
        return
    if ruled["reason"]:
        out["reason"] = ruled["reason"]
        return
    if spec["kind"] == "value" and isinstance(ruled["value"], Decimal):
        values[row["id"]] = ruled["value"]
    keep = agrees(row, ruled)
    predicate = row["predicate"] if keep else ruled["predicate"]
    want = value_text(ruled["value"])
    equal_value = literal(row["printed_value"]) == literal(want)
    script = f"the author's script, line {row['check_line']}"
    out |= {
        "rule_step": ruled["step"],
        "rule_expression": row["expr"],
        "rule_scale": ruled["scale"],
        "rule_predicate": predicate,
        "rule_value": row["printed_value"] if equal_value else want,
        "source_of_expression": script,
        "source_of_predicate": "the printed token" if ruled["step"] == "1" else script,
    }
    pairs = (
        ("scale", row["scale"], out["rule_scale"]),
        ("predicate", row["predicate"], out["rule_predicate"]),
        ("printed_value", row["printed_value"], out["rule_value"]),
    )
    out["manifest_change"] = ", ".join(name for name, a, b in pairs if a != b)
    notes = list(ruled["notes"])
    differs = ruled["step"] == "1" and float(tol) != 0
    if differs:
        notes.append(
            f"the printed token's precision ({predicate}) in place of the author's relative "
            f"tolerance {tol}"
        )
    small = predicate == "exact" and of_numbers
    if small:
        notes.append(
            f"exact allows no difference; the author allows 1e-12: {out['author_comparison']}"
        )
    out["class"] = "justified translation" if notes else "equivalent"
    if "".join(out["author_expression"].split()) != "".join(out["rule_expression"].split()):
        notes.append("the author's names and aggregations written out from the script's own lines")
    out["author_check_differs"] = "precision" if differs else "1e-12" if small else "no"
    out["transformations"] = "; ".join(notes)


def audit(source: str, manifest: list[dict], specs: list[dict]) -> tuple[list[dict], dict]:
    author = Author(source)
    structure = structure_of(author, manifest, specs)
    spec_of = {s["id"]: s for s in specs}
    rows, values = [], {}
    for row in manifest:
        out = dict.fromkeys(FIELDS, "")
        out |= {"id": row["id"], "check_line": row["check_line"], "class": "unresolved"}
        out |= {
            "refute_expression": row["expr"],
            "refute_scale": row["scale"],
            "refute_predicate": row["predicate"],
            "refute_printed_value": row["printed_value"],
        }
        rows.append(out)
        at = [k for k, c in enumerate(author.checks) if c.lineno == int(row["check_line"])]
        if len(at) != 1 or row["id"] not in spec_of:
            out["reason"] = "no single check at this line"
            continue
        call = author.checks[at[0]]
        segments = [ast.get_source_segment(source, a) or "" for a in call.args]
        segments += [""] * (4 - len(segments))
        out["author_label"] = segments[0].strip("\"'")
        out["author_expected"] = segments[1]
        out["author_expression"] = " ".join(segments[2].split())
        out["author_tol"] = segments[3] or "0.0 (the default)"
        if structure:
            out["reason"] = "the script's structure: " + "; ".join(structure)
            continue
        try:
            audit_row(out, row, spec_of[row["id"]], call, author.forms[at[0]], values)
        except (NotStaticError, ValueError, InvalidOperation) as exc:
            out["class"] = "unresolved"
            out["reason"] = str(exc.args[0]) if exc.args else type(exc).__name__
    info = {
        "checks": len(author.checks),
        "structure_problems": structure,
        "constants": author.constants,
        "definitions": {
            name: ast.get_source_segment(source, node) for name, node in author.functions.items()
        },
    }
    return rows, info


def read_script(pins: dict, repo: Path) -> bytes:
    objects = inputs.Objects(inputs.git_dir_of(repo))
    try:
        entries, _ = inputs.scan_tree(objects, pins["author_commit"])
        found = [oid for _, rel, oid in entries if rel == pins["check_script"]["path"]]
        if found != [pins["check_script"]["blob"]]:
            raise inputs.InputError("check_script")
        return objects.get(found[0], "blob")
    finally:
        objects.close()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_csv(data: bytes) -> list[dict]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))


def run(pins: dict, repo: Path, manifest_path: Path, specs_path: Path, out: Path) -> dict:
    manifest_bytes, specs_bytes = manifest_path.read_bytes(), specs_path.read_bytes()
    if sha(manifest_bytes) != pins["c1_manifest"]["sha256"]:
        raise inputs.InputError("manifest_not_pinned")
    manifest = read_csv(manifest_bytes)
    if [r["id"] for r in manifest] != pins["c1_expected_ids"]:
        raise inputs.InputError("row_ids")
    script = read_script(pins, repo)
    rows, info = audit(script.decode("utf-8"), manifest, read_csv(specs_bytes))
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    table = text.getvalue().encode("utf-8")
    (out / "table.csv").write_bytes(table)
    classes: dict[str, int] = {}
    for r in rows:
        classes[r["class"]] = classes.get(r["class"], 0) + 1
    full = len(rows) == len(pins["c1_expected_ids"]) == info["checks"]
    return {
        "complete": full and not info["structure_problems"],
        "error": None,
        "rows": len(rows),
        "classes": dict(sorted(classes.items())),
        "unresolved": [r["id"] for r in rows if r["class"] == "unresolved"],
        "manifest_changes": {r["id"]: r["manifest_change"] for r in rows if r["manifest_change"]},
        "author_check_differs": {
            how: [r["id"] for r in rows if r["author_check_differs"] == how]
            for how in ("precision", "1e-12")
        },
        "script_sha256": sha(script),
        "script_blob": pins["check_script"]["blob"],
        "manifest_sha256": sha(manifest_bytes),
        "tokens_sha256": sha(specs_bytes),
        "table_sha256": sha(table),
        **info,
    }


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = dict(zip(argv[::2], argv[1::2], strict=False))
    if len(argv) != 8 or set(opts) != {"--pins", "--repo", "--manifest", "--out"}:
        print("usage: audit_checks.py --pins PINS --repo GITDIR --manifest CSV --out FOLDER")
        return 2
    out = Path(opts["--out"])
    out.mkdir()  # a fresh folder: an earlier result is never overwritten
    pins_bytes = Path(opts["--pins"]).read_bytes()
    pins = json.loads(pins_bytes)
    specs = ROOT / "revalidation" / "tokens.csv"
    try:
        summary = run(pins, Path(opts["--repo"]), Path(opts["--manifest"]), specs, out)
    except (inputs.InputError, OSError, ValueError, SyntaxError) as exc:
        token = exc.args[0] if isinstance(exc, inputs.InputError) else type(exc).__name__
        summary = {"complete": False, "error": str(token)}
    summary["pins_sha256"] = sha(pins_bytes)
    text = json.dumps(summary, sort_keys=True, indent=1, ensure_ascii=False) + "\n"
    (out / "summary.json").write_bytes(text.encode("utf-8"))
    bad, changes = (len(summary.get(k, [])) for k in ("unresolved", "manifest_changes"))
    print(
        f"audit: complete={summary['complete']} unresolved={bad} manifest_changes={changes} "
        f"error={summary['error']}"
    )
    return 0 if summary["complete"] and not bad and not changes else 1


if __name__ == "__main__":
    sys.exit(main())
