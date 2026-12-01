"""No module outside src/refute/experimental/ imports from it (CLAUDE.md, Two lanes, section 2.1;
Process diet 3, #218 comments 7293536206 and 7296319123). Every tracked Python module of the
repository is read (``git ls-files``), docs/ included, and relative imports are resolved against
the module's package. The folder does not exist yet."""

from __future__ import annotations

import ast
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTAL = "src/refute/experimental/"
NAME = "refute.experimental"


def package_of(path: str) -> str | None:
    """The dotted package a module under src/ belongs to (None outside src/)."""
    parts = path.split("/")
    if parts[0] != "src" or len(parts) < 2:
        return None
    pkg = parts[1:-1]
    return ".".join(pkg)


def resolve(module: str | None, level: int, package: str | None) -> str | None:
    if level == 0:
        return module
    if package is None:
        return None
    base = package.split(".") if package else []
    if level - 1 > len(base):
        return None
    base = base[: len(base) - (level - 1)]
    return ".".join([*base, module] if module else base)


def is_experimental(name: str | None) -> bool:
    return bool(name) and (name == NAME or name.startswith(NAME + "."))


def importer_names(tree: ast.AST) -> set[str]:
    """The local names bound to ``importlib.import_module`` (``from importlib import
    import_module [as x]``), plus ``__import__``."""
    names = {"__import__"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "importlib" and node.level == 0:
            names |= {a.asname or a.name for a in node.names if a.name == "import_module"}
    return names


def _literal(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _argument(call: ast.Call, position: int, keyword: str) -> ast.AST | None:
    if len(call.args) > position:
        return call.args[position]
    return next((k.value for k in call.keywords if k.arg == keyword), None)


def dynamic_target(call: ast.Call, dunder: bool, package: str | None) -> str | None:
    """The module an ``import_module(name, package=...)`` or ``__import__(name, ...,
    level=...)`` call with literal arguments names, relative names resolved; None when the name
    is not a literal (PD3-FIX-3, item 2). A relative ``import_module`` name is resolved only
    against a literal ``package`` argument: without one, Python refuses the call, so no package is
    inferred (PD3-FIX-4, item 1)."""
    name = _literal(_argument(call, 0, "name"))
    if name is None:
        return None
    if dunder:
        level_node = _argument(call, 4, "level")
        level = level_node.value if isinstance(level_node, ast.Constant) else 0
        if not isinstance(level, int) or level <= 0:
            return name
        return resolve(name or None, level, package)
    if not name.startswith("."):
        return name
    anchor = _literal(_argument(call, 1, "package"))
    if anchor is None:
        return None
    level = len(name) - len(name.lstrip("."))
    rest = name[level:] or None
    return resolve(rest, level, anchor)


def imports_experimental(tree: ast.AST, package: str | None = None) -> list[int]:
    """Static imports of refute.experimental. A computed module name is outside what this sees
    (docs/plans/process-diet-3-impl/limits.md)."""
    importers = importer_names(tree)
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            is_named = isinstance(func, ast.Name) and func.id in importers
            is_attr = isinstance(func, ast.Attribute) and func.attr == "import_module"
            if is_named or is_attr:
                dunder = isinstance(func, ast.Name) and func.id == "__import__"
                if is_experimental(dynamic_target(node, dunder, package)):
                    lines.append(node.lineno)
            continue
        if isinstance(node, ast.Import):
            if any(is_experimental(a.name) for a in node.names):
                lines.append(node.lineno)
        elif isinstance(node, ast.ImportFrom):
            target = resolve(node.module, node.level, package)
            if is_experimental(target) or (
                target and any(is_experimental(f"{target}.{a.name}") for a in node.names)
            ):
                lines.append(node.lineno)
    return lines


def tracked_python() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.py"], cwd=ROOT, capture_output=True, check=True
    )
    return [p for p in out.stdout.decode("utf-8").split("\0") if p]


def scan(files: list[str], read) -> list[str]:
    """Every import of refute.experimental in ``files`` (paths), outside the package itself."""
    found = []
    for path in files:
        if path.startswith(EXPERIMENTAL):
            continue
        source = read(path)
        try:
            tree = ast.parse(source, filename=path)
        except SyntaxError:
            # a record that is not valid Python today: look for the name in its text
            if NAME in source or "experimental import" in source:
                found.append(f"{path}: unparsable and names {NAME}")
            continue
        found += [f"{path}:{n}" for n in imports_experimental(tree, package_of(path))]
    return found


def test_nothing_outside_experimental_imports_it() -> None:
    files = tracked_python()
    assert any(f.startswith("docs/") for f in files)  # docs/ modules are read too
    assert scan(files, lambda p: (ROOT / p).read_text(encoding="utf-8", errors="replace")) == []


def test_the_scanner_reports_docs_and_relative_imports() -> None:
    # regression: the scanner itself (not only the AST helper) reports a docs/ module and a
    # relative import in src/refute/cli.py
    sources = {
        "docs/validation/v0.5.14/tools/x.py": "from refute.experimental import x\n",
        "src/refute/cli.py": "from .experimental import example\n",
        "src/refute/experimental/inner.py": "from . import other\n",
        "docs/broken.py": "def (:\n  refute.experimental\n",
        "src/refute/core/ok.py": "from ..core import verdict\n",
    }
    found = scan(list(sources), sources.__getitem__)
    assert found == [
        "docs/validation/v0.5.14/tools/x.py:1",
        "src/refute/cli.py:1",
        "docs/broken.py: unparsable and names refute.experimental",
    ]


def test_the_detector_finds_each_form() -> None:
    for source, package in (
        ("import refute.experimental", None),
        ("import refute.experimental.thing as t", None),
        ("from refute.experimental import thing", None),
        ("from refute.experimental.thing import x", None),
        ("from refute import experimental", None),
        ("importlib.import_module('refute.experimental.thing')", None),
        # regression: relative imports, as in src/refute/cli.py
        ("from .experimental import example", "refute"),
        ("from . import experimental", "refute"),
        ("from ..experimental.thing import x", "refute.packs"),
    ):
        assert imports_experimental(ast.parse(source), package) == [1], source
    # regression (PD3-FIX-2 review): import_module imported by name, with or without an alias
    for source in (
        "from importlib import import_module\nimport_module('refute.experimental.probe')",
        "from importlib import import_module as im\nim('refute.experimental')",
        "__import__('refute.experimental.probe')",
    ):
        lines = imports_experimental(ast.parse(source))
        assert lines and lines[-1] == source.count("\n") + 1, source
    # regression (PD3-FIX-2 review, round 2): keyword arguments and literal relative names
    for source, package in (
        ("import importlib\nimportlib.import_module(name='refute.experimental.probe')", None),
        ("from importlib import import_module\nimport_module(name='refute.experimental')", None),
        ("import importlib\nimportlib.import_module('.experimental', 'refute')", None),
        ("import importlib\nimportlib.import_module('.experimental', package='refute')", None),
        (
            "import importlib\nimportlib.import_module(package='refute', name='.experimental.x')",
            None,
        ),
        ("import importlib\nimportlib.import_module('..experimental', 'refute.packs')", None),
        ("__import__('experimental', globals(), None, (), 1)", "refute"),
        ("__import__(name='experimental', level=1)", "refute"),
    ):
        lines = imports_experimental(ast.parse(source), package)
        assert lines == [source.count("\n") + 1], (source, lines)
    for source, package in (
        ("import importlib\nimportlib.import_module('.experimental', 'refute.packs')", None),
        ("import importlib\nimportlib.import_module(name='refute.core')", None),
        ("__import__('experimental')", "refute"),  # absolute: a top-level 'experimental'
        # regression (PD3-FIX-4): no package is inferred without a 'package' argument (Python
        # refuses such a call), so this is not reported
        ("import importlib\nimportlib.import_module('.experimental')", "refute"),
        ("from importlib import import_module\nimport_module(name='.experimental')", "refute"),
    ):
        assert imports_experimental(ast.parse(source), package) == [], source
    for source, package in (
        ("import refute.core\nfrom refute import cli", None),
        ("from .core import verdict", "refute"),
        ("from .experimental import x", "refute.packs"),  # refute.packs.experimental
    ):
        assert imports_experimental(ast.parse(source), package) == [], source


def test_package_of_modules() -> None:
    assert package_of("src/refute/cli.py") == "refute"
    assert package_of("src/refute/packs/tess/plots.py") == "refute.packs.tess"
    assert package_of("docs/validation/x/tool.py") is None


def test_docs_modules_are_scanned() -> None:
    # regression: a module under docs/ that imports it is found
    tree = ast.parse("from refute.experimental import x\n")
    assert imports_experimental(tree, package_of("docs/validation/v0.5.14/tools/x.py")) == [1]
