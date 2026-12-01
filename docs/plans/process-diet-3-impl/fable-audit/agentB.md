# Agent B: fail-open audit of path classification, RECORDED_VALUE_TESTS and the experimental-import detector

Checkout: /home/claude/lane-review at 003bcfaa (read only). Probes ran on copies in /tmp/auditB
with `python3 -I` (script: /tmp/auditB/run.py). Scope B only. limits.md (L1 to L6) and the two
known fail-opens (phase ID collision; `import_module(".experimental", package=__package__)`) are
not reported.

**Result: 5 findings (B1 to B5), all VERIFIED by running the code, plus 2 notes that are not
checker bugs.** The pattern-by-pattern comparison of `classify` with the three lists found no
mismatch for correctly cased paths: every status (A, M, D, rename old/new, copy, type change)
gives the class the text requires or a stricter one.

Ranked by likelihood of the honest mistake.

## B1. Tests reach `refute.experimental` through string-named import helpers (most likely)

- **Where:** tests/test_lane_experimental_imports.py:95-103 (only `import_module` / `__import__`
  calls are read).
- **Example (an ordinary test, free lane: a `.py` file added under `tests/`):**
  - `mod = pytest.importorskip("refute.experimental.probe")`
  - `@mock.patch("refute.experimental.probe.run")`
  - `monkeypatch.setattr("refute.experimental.probe.run", fake)`
  - also `runpy.run_module("refute.experimental.probe")`,
    `importlib.util.find_spec("refute.experimental.probe")`,
    `pkgutil.resolve_name("refute.experimental.probe:run")`,
    `subprocess.run([sys.executable, "-m", "refute.experimental.probe"])`
- **Required vs returned:** the text says no module outside the folder imports from it; each of
  these imports the module with a literal name; `imports_experimental` returns `[]` for all.
- **Why it is a mistake, not crafting:** the scanner covers `tests/`, so a test of an experimental
  feature cannot use a plain import; `pytest.importorskip` and `mock.patch("dotted.name")` are the
  everyday alternatives and are literal, not computed (so L3 does not cover them).
- **Reproduction:**
  `imports_experimental(ast.parse("import pytest\npytest.importorskip('refute.experimental.probe')"))`
  gives `[]`. Same for the other forms above.
- **Fix (1-3 lines):** in the `ast.walk` loop, also report any string constant that names the
  package: `if isinstance(node, ast.Constant) and isinstance(node.value, str) and
  re.match(r"refute\.experimental(\.|:|$)", node.value): lines.append(node.lineno)`.
  It is stricter (a docstring that starts with the name is reported), which is fail-closed.
- **Status:** VERIFIED.

## B2. A UTF-8 BOM hides `from refute import experimental`

- **Where:** tests/test_lane_experimental_imports.py:144 (`read_text(encoding="utf-8")` keeps
  U+FEFF) and :130-136 (the fallback for an unparsable file searches only the substrings
  `refute.experimental` and `experimental import`).
- **Example:** `scripts/a.py` saved with a BOM (Windows PowerShell 5 `Set-Content -Encoding UTF8`,
  some editors) holding `from refute import experimental`. Python runs the file normally.
  `ast.parse` of the str raises `SyntaxError` (U+FEFF), the fallback finds neither substring, and
  the file passes. The same fallback gap applies to any other unparsable record with
  `from refute import experimental` or `from . import experimental` (for example a Python 2
  record under docs/).
- **Required vs returned:** an ordinary static import must be reported; `scan` returns nothing.
- **Reproduction:**
  `scan(["scripts/a.py"], {"scripts/a.py": "﻿from refute import experimental\n"}.__getitem__)`
  gives `[]` (with `from refute.experimental import x` it is reported, by luck of the substring).
- **Fix:** read with `encoding="utf-8-sig"` at line 144, and make the fallback
  `if re.search(r"\bexperimental\b", source)`.
- **Status:** VERIFIED.

## B3. A wrong letter case in a new file's name turns a guarded or phase test/script path free

- **Where:** scripts/lane.py:223-230 (`fnmatch.fnmatchcase`) and :241-269 (`startswith` /
  `endswith`, all case-sensitive), while the dev machine is Windows (case-insensitive disk) and
  pytest/Python there treat the names as the same file.
- **Examples (status A; class the text requires for the real file, then what lane.py returns):**

  | path | required | returned |
  |---|---|---|
  | `tests/Conftest.py` | guarded (`tests/conftest.py`) | free |
  | `tests/Test_holdout_new.py` | phase (`tests/test_holdout*.py`) | free |
  | `tests/Test_lane_x.py` | guarded (`tests/test_lane*.py`) | free |
  | `tests/Fixtures/data.py` | phase (`tests/fixtures/**`) | free |
  | `tests/VM/helper.py` | guarded (`tests/vm/**`) | free |
  | `scripts/VM/setup.sh` | guarded (not "outside `scripts/vm/`") | free |
  | `scripts/CI_extra.py`, `scripts/Lane.py` | guarded (`scripts/ci_*.py`, `scripts/lane.py`) | free |
  | `Calibration/x.json`, `Src/refute/core/x.py`, `docs/Validation/x.md` | phase | guarded |

- **Likelihood:** low to medium. Git on Windows corrects the case of an existing directory when a
  file is added, so the directory rows need a commit made on Linux (a VM or a cloud session); the
  file-name rows (`Conftest.py`, `Test_holdout_new.py`) can happen on Windows directly.
- **Reproduction:** `lane.classify("tests/Conftest.py", "A")` gives `free`;
  `lane.classify("Calibration/x.json", "A")` gives `guarded`.
- **Fix:** in `classify`, also classify the lower-cased path and keep the strictest:
  `if path != path.lower(): return strictest([_classify(path, ...), _classify(path.lower(), ...)])`
  (or raise `LaneError` when a touched path differs only in case from a named pattern or folder).
- **Status:** VERIFIED (the classes); the Git-on-Windows behaviour is from memory, UNVERIFIED here.

## B4. A `RECORDED_VALUE_TESTS` entry that names no file is accepted silently

- **Where:** scripts/lane.py:335-339 (any string literal is accepted) and :245 (`p in recorded`,
  exact string equality).
- **Examples:**
  - a missing comma: `"tests/test_ml_papers.py"` newline `"tests/test_ml_data_sources.py",` is one
    string by implicit concatenation; the tuple is still a literal tuple of strings, so both files
    leave the list: required `phase`, returned `free`;
  - `"tests\\test_ml_schema.py"` (a Windows separator), `"./tests/test_ml_schema.py"`, a trailing
    space, `"test_ml_schema.py"`, `"tests/test_ml_schema.py::test_x"`, `"tests/test_ml_*.py"`:
    `tests/test_ml_schema.py` comes out `free` in every case.
- **Mitigation that exists:** the edit to `scripts/ci_plan.py` is itself `guarded` (approval), the
  parent's list is united with the commit's (so the edit commit still protects the files), and
  `tests/test_ci_plan.py:269-274` fails later in CI when an entry is not a file or differs from
  the workflow line. But the lane check itself passes, and from the next commit on the test files
  are `free` until someone fixes forward. On Windows `tests\\x.py` also passes `is_file()`.
- **Reproduction:** `lane.recorded_value_tests('RECORDED_VALUE_TESTS = (\n "tests/a.py"\n
  "tests/b.py",\n)\n')` gives `{'tests/a.pytests/b.py'}`; `classify("tests/b.py", "M", that)` is
  `free`.
- **Fix:** in `recorded_value_tests`, raise unless every entry matches
  `re.fullmatch(r"tests/[A-Za-z0-9_]+\.py", e)`; in `check`, add a problem when an entry of the
  commit's list is absent from the commit's tree (`read_path(root, sha, entry) is None`).
- **Status:** VERIFIED.

## B5. A missing `scripts/ci_plan.py` means "no recorded-value tests", with no error

- **Where:** scripts/lane.py:317-318 (`if ci_plan is None: return frozenset()`).
- **Example:** a refactor renames or moves the file (`scripts/ci_plan.py` to `scripts/ci/plan.py`,
  or into a package). That commit is guarded and still protected by the parent's list; every
  later commit reads no list, and `tests/test_ml_schema.py`, `tests/test_ml_papers.py` and
  `tests/test_ml_data_sources.py` are `free` (required: `phase`). Nothing reports it.
- **Reproduction:** `lane.classify("tests/test_ml_schema.py", "M",
  lane.recorded_value_tests(None))` gives `free`.
- **Fix:** raise `LaneError(f"{CI_PLAN} is missing")` when the snapshot has no file (keep `None`
  only for the root commit / `rev is None` case), so the change fails as an error (`phase`).
- **Likelihood:** low (it needs an approved move of the file).
- **Status:** VERIFIED.

## Notes (not checker bugs; no action asked of this audit)

- **N1. The adopted text names root-level patterns only, and lane.py follows it.**
  `tests/v059/conftest.py`, `tests/packs/test_holdout_tess.py` and `tests/sub/test_lane_x.py`
  (added or modified) are `free`, because `tests/conftest.py`, `tests/test_holdout*.py` and
  `tests/test_lane*.py` match one segment. The folders `tests/v053/` to `tests/v059/` exist
  (none holds such a file today). This is a gap of the rule text, which needs a blind review to
  change; lane.py matches the text as written.
- **N2. Same family as the known `package=__package__` miss:** `package=__name__` (in an
  `__init__.py`) and `load = importlib.import_module; load("refute.experimental.x")` are missed
  too. `from refute import *` is not reported, but it imports the subpackage only if
  `refute/__init__.py` (guarded) lists it.

## Checked and found fail-closed or correct

- Statuses: rename gives both names (old as deleted, new as added; a test file on either side is
  guarded); copy destination is added (and `-M` alone never emits a copy); type change is
  modified; an unknown status raises. Rename detection falling back to add + delete is not looser.
- `dir/**` needs a path strictly under the folder; `*` never crosses `/`; no pattern has a
  bracket. Order: `src/refute/` rule, named phase, recorded, named guarded, then the conditional
  rules; no named guarded or phase path can reach a free rule when correctly cased.
- `tests/` non-`.py` files (including `.PY`, `.pyi`) are phase; `scripts/vm/` additions are
  guarded; `docs/plans/` and `docs/maintenance/` added vs modified/deleted follow the text.
- `RECORDED_VALUE_TESTS`: annotated, augmented, nested, repeated, computed or parenthesised-string
  forms all raise; an undecodable or unparsable `ci_plan.py` raises.
- Detector: absolute and relative `import` / `from` forms at any nesting (`TYPE_CHECKING`,
  `try`, functions), aliases, `from ... import experimental` at three levels, adjacent literal
  concatenation: all found.
