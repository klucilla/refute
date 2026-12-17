"""B2 before-evidence: the AST check of test_b2_ applied to the reviewed test file."""

import ast
import sys
from pathlib import Path

DELETING = {"unlink", "rmtree", "rmdir", "removedirs"}
path = Path(sys.argv[1])
tree = ast.parse(path.read_text(encoding="utf-8"))
guard = next((n for n in tree.body if getattr(n, "name", None) == "remove_inside"), None)
inside = {id(n) for n in ast.walk(guard)} if guard else set()
calls = [
    n.lineno
    for n in ast.walk(tree)
    if isinstance(n, ast.Call)
    and id(n) not in inside
    and (
        getattr(n.func, "attr", getattr(n.func, "id", None)) in DELETING
        or (getattr(n.func, "attr", None) == "remove" and getattr(n.func.value, "id", "") == "os")
    )
]
defined = guard is not None
print(f"file={path.as_posix()} remove_inside_defined={defined}", end=" ")
print(f"deleting_calls_outside={sorted(calls)}")
sys.exit(1 if calls else 0)
