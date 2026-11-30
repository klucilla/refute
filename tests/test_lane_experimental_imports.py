"""No module outside src/refute/experimental/ imports from it (CLAUDE.md, Two lanes, section 2.1;
Process diet 3, #218 comment 7293536206). The folder does not exist yet; the test still reads
every Python file of src/, scripts/ and tests/."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTAL = ROOT / "src" / "refute" / "experimental"
NAME = "refute.experimental"


def imports_experimental(tree: ast.AST) -> list[int]:
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(a.name == NAME or a.name.startswith(NAME + ".") for a in node.names):
                lines.append(node.lineno)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            if node.module == NAME or node.module.startswith(NAME + "."):
                lines.append(node.lineno)
            elif node.module == "refute" and any(a.name == "experimental" for a in node.names):
                lines.append(node.lineno)
        elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "import_module":
            if node.args and isinstance(node.args[0], ast.Constant):
                value = str(node.args[0].value)
                if value == NAME or value.startswith(NAME + "."):
                    lines.append(node.lineno)
    return lines


def test_nothing_outside_experimental_imports_it() -> None:
    found = []
    for folder in ("src", "scripts", "tests"):
        for path in (ROOT / folder).rglob("*.py"):
            if EXPERIMENTAL in path.parents:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            found += [f"{path.relative_to(ROOT)}:{n}" for n in imports_experimental(tree)]
    assert found == []


def test_the_detector_finds_each_form() -> None:
    for source in (
        "import refute.experimental",
        "import refute.experimental.thing as t",
        "from refute.experimental import thing",
        "from refute.experimental.thing import x",
        "from refute import experimental",
        "importlib.import_module('refute.experimental.thing')",
    ):
        assert imports_experimental(ast.parse(source)) == [1], source
    assert imports_experimental(ast.parse("import refute.core\nfrom refute import cli")) == []
