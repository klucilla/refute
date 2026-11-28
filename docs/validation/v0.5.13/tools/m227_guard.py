"""Step 2 (#227): the generator's guard, run by ``m227_complete.py`` in a clean process.

    m227_guard.py <scratch folder>

Before anything else is imported, it installs:
- an audit hook that records every file opened;
- a meta-path finder that records every attempt to import ``refute``, ``v0512_oracles`` or
  ``v0512_case_eval``, and refuses it.

It then loads ``tests/v0512_fixtures.py`` and wraps its ``build`` so that every recipe passed to it
is checked for a seed, from the generator's first call; loads the generator
(``m227_expect.py``) from its path, which imports that same wrapped module; and runs its ``main``
with ``REFUTE_RUN_OUT`` set to the scratch folder.

Writes ``<scratch>/guard.json``: the files opened (relative to the project, or classed as the
Python installation, the virtual environment or the scratch folder), any other file opened, the
forbidden imports attempted, the fixtures built and those built with a seed, and the generator's
exit code. The checks and their verdict are ``m227_complete.py``'s.
"""

import sys

OPENED: list[str] = []
_ON = [True]


def _hook(event, args):
    if _ON[0] and event == "open" and args and isinstance(args[0], str | bytes):
        OPENED.append(args[0] if isinstance(args[0], str) else args[0].decode("utf-8", "replace"))


sys.addaudithook(_hook)

import importlib.abc  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from pathlib import Path  # noqa: E402

FORBIDDEN = ("refute", "v0512_oracles", "v0512_case_eval")
ATTEMPTS: list[str] = []


class _Refuse(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in FORBIDDEN:
            ATTEMPTS.append(fullname)
            raise ImportError("refused by the guard")
        return None


sys.meta_path.insert(0, _Refuse())

ROOT = Path(__file__).resolve().parents[4]
GENERATOR = ROOT / "docs" / "validation" / "v0.5.13" / "tools" / "m227_expect.py"


def main() -> int:
    scratch = Path(sys.argv[1]).resolve()
    os.environ["REFUTE_RUN_OUT"] = str(scratch)
    sys.path.insert(0, str(ROOT / "tests"))
    import v0512_fixtures as fx  # noqa: PLC0415

    seeds: list[bool] = []
    real_build = fx.build

    def build(recipe):
        seeds.append("seed" in recipe)
        return real_build(recipe)

    fx.build = build
    spec = importlib.util.spec_from_file_location("m227_expect_guarded", GENERATOR)
    mod = importlib.util.module_from_spec(spec)
    code = -1
    try:
        spec.loader.exec_module(mod)
        code = mod.main()
    finally:
        _ON[0] = False
    same_module = mod.fx is fx
    root, venv = ROOT.resolve(), (ROOT / ".venv").resolve()
    base = Path(sys.base_prefix).resolve()
    files, other = set(), set()
    for p in OPENED:
        try:
            q = Path(p).resolve()
        except (OSError, ValueError):
            other.add(p)
            continue
        if q.is_relative_to(scratch):
            files.add("<scratch>")
        elif q.is_relative_to(venv):
            files.add("<venv>")
        elif q.is_relative_to(base):
            files.add("<python>")
        elif q.is_relative_to(root):
            files.add(q.relative_to(root).as_posix())
        else:
            other.add(str(q))
    doc = {
        "exit_code": code,
        "opened_in_project": sorted(f for f in files if not f.startswith("<")),
        "opened_classes": sorted(f for f in files if f.startswith("<")),
        "opened_elsewhere": sorted(other),
        "forbidden_imports_attempted": sorted(set(ATTEMPTS)),
        "forbidden_modules_loaded": sorted(m for m in sys.modules if m.split(".")[0] in FORBIDDEN),
        "generator_uses_the_wrapped_fixtures": same_module,
        "fixtures_built": len(seeds),
        "fixtures_built_with_a_seed": sum(seeds),
    }
    (scratch / "guard.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
