"""Correction 3, revision 4, section 6 (lines 492 to 494): run #227's 183 assertions (the 16
derived again and the other 167) on the src/ commit, once, by JUnit (unit ``m227-sc3-probe-v2``).
PROPOSED: it runs only after the maintainer approves this exact procedure in #218.

    m227_sc3_probe_v2.py          # no argument; any argument is a refusal

**Version 2 (BD1, #218).** It replaces ``m227_sc3_probe.py`` (commit ``506d6f32``, kept unedited
as a record; its approval was voided by BD0 after Codex's BC1 round). It adds, and changes
nothing else:
- **the code that runs is bound** (BC1, finding 3): besides ``src/`` (equal to the src/ commit
  at HEAD, in the index and in the working tree, with no untracked or ignored file other than
  ``__pycache__`` bytecode, which this run never reads), the runner
  (``scripts/run_tests_affinity.ps1``), ``pyproject.toml``, ``uv.lock``, v0.5.12's
  ``step2/cases.json`` and every module of ``tests/`` that the probe or the evaluator imports
  (found by reading their imports, transitively; ``tests/v0512_case_eval.py`` and
  ``tests/v0512_fixtures.py`` must be among them) must be committed, clean and equal to HEAD; the
  probe itself refuses, before its first case, unless ``refute`` is imported from this
  checkout's ``src/refute``;
- **one run** (BC1, finding 5), as in #227's probe (``tools/m227_probe.py`` and
  ``step2/probe_m227.py``, ``_claim``):
  - any argument is a refusal;
  - this must be the live run of the unit's only launch: the journal holds exactly one
    ``before`` entry of ``m227-sc3-probe-v2`` (whatever its arguments, its ``--approval`` or its
    retry), it is the journal's last entry, with no ``after`` or ``abandoned`` entry, its run
    folder is ``.cache/v0513/runs/m227-sc3-probe-v2__<attempt id[:12]>/out``, it was launched by
    ``launch_v8.py`` with the unit's own argv, no approval and no retry, and its recorded
    identity SHA-256 of the three files equal their committed blobs;
  - the consumption marker ``step3/s2/m227-sc3-probe-v2-consumed-<key[:16]>.json`` does not
    exist, where the key is the SHA-256 of the src/ commit and of the three files' SHA-256 (this
    tool, the probe ``step3/s2/probe_m227_sc3_v2.py`` and the unit
    ``units/m227-sc3-probe-v2.json``);
  - this process is the meter's child for that launch (BD2, round 1): the launcher's lock is
    held, the process is in a job object, and its standard output is the launch's own
    ``stdout.txt``;
  - the tool draws a single-use credential and creates the marker EXCLUSIVELY (mode ``"x"``)
    before pytest starts; the probe requires both before its first case, requires the marker
    to name the unit's only launch in the journal, still open, and claims the run;
- **the overlay rows** (BC1, finding 2): exactly 16 rows with 16 distinct IDs, all among #227's.

**Also refused before pytest (unchanged from version 1):** the src/ commit must be the one named
by the maintainer (``774ce6e8a76d3d48b18a9c88b8b7bc767041359f``), AY2's committed evidence
(``after_sha``, ``ok``) and the last commit of ``screen_d5.py``; the probe, both manifests, the
recipes, this tool, the unit and AY2's record committed and equal to HEAD; the new manifest names
#227's manifest and the recipes by the SHA-256 of their bytes.

**The run (unchanged):** ``scripts/run_tests_affinity.ps1`` (threads 8 to 31) runs pytest on the
probe alone, with ``--junitxml``, in #227's probe environment (no inherited ``PYTHON*``/``PYTEST*``
variable, no user site, plugins not autoloaded, the project's ``pyproject.toml``, ``--noconftest``,
strict xfail, bytecode in this run's folder), with the bound SHA-256 values.

**The record (unchanged):** ``m227-sc3-junit.json`` (``src_commit``, the bound SHA-256 values, the
JUnit totals, ``assertion_ids``, ``passed``, ``failing``, ``errors``, ``skipped``, the IDs that did
not pass, missing, extra or repeated, ``ok``: 183 test cases, each once, every one passed, pytest
exit 0) and ``junit.xml``. Any failure is a stop: the unit is scientific and gets no retry.
Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import secrets
import subprocess
import sys
import xml.etree.ElementTree as ET  # noqa: S405 - a local JUnit file written by pytest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
V = ROOT / "docs" / "validation" / "v0.5.13"
SRC_COMMIT = "774ce6e8a76d3d48b18a9c88b8b7bc767041359f"  # named by the maintainer (BD1)
UNIT_NAME = "m227-sc3-probe-v2"
LAUNCHER = "launch_v8.py"
PROBE = "docs/validation/v0.5.13/step3/s2/probe_m227_sc3_v2.py"
THIS = "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py"
UNIT = "docs/validation/v0.5.13/units/m227-sc3-probe-v2.json"
M227 = "docs/validation/v0.5.13/manifests/m227-manifest.json"
SC3 = "docs/validation/v0.5.13/manifests/m227-sc3-manifest.json"
RECIPES = "docs/validation/v0.5.13/step2/recipes.json"
AY2 = "docs/validation/v0.5.13/step3/s2/ay2-ci-evidence.json"
SRC_F1 = "src/refute/packs/tess/screen_d5.py"
CLASSNAME = "docs.validation.v0.5.13.step3.s2.probe_m227_sc3_v2"
FIXED_CLEAN = (PROBE, THIS, UNIT, M227, SC3, RECIPES, AY2, "scripts/run_tests_affinity.ps1",
               "pyproject.toml", "uv.lock", "docs/validation/v0.5.12/step2/cases.json")  # fmt: skip
EVALUATOR = "tests/v0512_case_eval.py"
REQUIRED_TESTS = ("tests/v0512_case_eval.py", "tests/v0512_fixtures.py")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=False,
    )


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def blob_sha(rel: str) -> str | None:
    out = _git("show", f"HEAD:{rel}")
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None


def binding_key(src_commit: str, files: dict) -> str:
    """The consumption key: the SHA-256 of the canonical JSON of the src/ commit and the three
    files' SHA-256 (the same function as the probe's)."""
    doc = {"src_commit": src_commit, "files": dict(sorted(files.items()))}
    return hashlib.sha256(
        json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def marker_path(key: str, folder: Path | None = None) -> Path:
    return (folder or V / "step3" / "s2") / f"m227-sc3-probe-v2-consumed-{key[:16]}.json"


def imported_names(path: Path) -> set[str]:
    """The top-level module names a Python file imports: ``import x``, ``from x import ...``
    (absolute only) and ``importlib.import_module("x...")`` with a literal name, at any depth."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
        elif (
            isinstance(node, ast.Call)
            and getattr(node.func, "attr", getattr(node.func, "id", "")) == "import_module"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            names.add(node.args[0].value.split(".")[0])
    return names


def tests_modules(sources: list[Path], tests_dir: Path) -> list[Path]:
    """Every ``tests/<name>.py`` reached from the sources through their imports, transitively."""
    seen: list[Path] = []
    todo = list(sources)
    while todo:
        names = imported_names(todo.pop(0))
        for name in sorted(names):
            p = tests_dir / f"{name}.py"
            if p.is_file() and p not in seen:
                seen.append(p)
                todo.append(p)
    return sorted(seen)


def _differs(*paths: str) -> bool:
    """True if the working tree or the index differs from HEAD for these paths."""
    tree = _git("diff", "--quiet", "HEAD", "--", *paths).returncode != 0
    return tree or _git("diff", "--cached", "--quiet", "HEAD", "--", *paths).returncode != 0


def clean_problems(rels: list[str]) -> list[str]:
    """Each file tracked, equal to HEAD in the index and the working tree."""
    bad = []
    for rel in rels:
        tracked = _git("ls-files", "--error-unmatch", "--", rel).returncode == 0
        if not tracked or _differs(rel):
            bad.append(f"{rel} is not committed as it is")
        elif blob_sha(rel) != sha(rel):
            bad.append(f"{rel} differs from its blob at HEAD")
    return bad


def stray_src_files(listing: str) -> list[str]:
    """The untracked or ignored files of ``git ls-files --others -- src/`` that could change
    what runs: every one except bytecode in a ``__pycache__`` folder, which this run never reads
    (pytest's ``PYTHONPYCACHEPREFIX`` is this run's own folder, so imports read and write
    bytecode only there)."""
    out = []
    for line in listing.splitlines():
        p = line.strip()
        if not p:
            continue
        parts = p.replace("\\", "/").split("/")
        if "__pycache__" in parts[:-1] and parts[-1].endswith(".pyc"):
            continue
        out.append(p)
    return out


def _final_path(handle: int) -> str | None:
    """The final path of an open Windows file handle, without the ``\\\\?\\`` prefix."""
    import ctypes  # noqa: PLC0415 - Windows only

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    buf = ctypes.create_unicode_buffer(32768)
    n = k32.GetFinalPathNameByHandleW(ctypes.c_void_p(handle), buf, 32768, 0)
    if not n:
        return None
    p = buf.value
    return p[4:] if p.startswith("\\\\?\\") else p


def same_file(a: str | None, b: Path) -> bool:
    return a is not None and os.path.normcase(os.path.normpath(a)) == os.path.normcase(
        os.path.normpath(str(b.resolve()))
    )


def lock_held(lock: Path) -> bool:
    """True if another process holds the launcher's lock (the first byte, as launch_v1.py takes
    it): a meter launch is live. The probe never takes the lock (it releases a lock it got)."""
    import msvcrt  # noqa: PLC0415 - Windows only

    with open(lock, "a+b") as fh:
        try:
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return True
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        return False


def in_job() -> bool:
    import ctypes  # noqa: PLC0415 - Windows only

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    result = ctypes.c_int(0)
    ok = k32.IsProcessInJob(ctypes.c_void_p(k32.GetCurrentProcess()), None, ctypes.byref(result))
    return bool(ok) and bool(result.value)


def launcher_problems(out: Path, lock: Path, stdout_path: str | None, job: bool) -> list[str]:
    """The run must be the meter's child for this launch (BD2, Codex round 1, finding 2): the
    launcher's lock is held, the process is in a job object (``jobrun.run`` assigns its child to
    one), and its standard output is the launch's own ``stdout.txt``, which the meter opened and
    gave it. Under #227's threat model (``manifests/m227-launch-threat-model.md``) these defend
    against accidental runs, not deliberate tampering by the machine's operator."""
    bad = []
    if not lock_held(lock):
        bad.append("no meter launch holds the launcher's lock")
    if not job:
        bad.append("the process is not in the meter's job object")
    if not same_file(stdout_path, out.parent / "stdout.txt"):
        bad.append("the standard output is not the launch's own stdout.txt")
    return bad


def overlay_problems(sc3: dict, m227: dict) -> list[str]:
    rows = [a.get("id") for a in sc3.get("assertions", [])]
    old = [a.get("id") for a in m227.get("assertions", [])]
    bad = []
    if len(rows) != 16 or len(set(rows)) != 16:
        bad.append("the new manifest does not hold exactly 16 rows with distinct IDs")
    if not set(rows) <= set(old) or len(old) != 183 or len(set(old)) != 183:
        bad.append("the IDs are not 16 within #227's 183")
    return bad


def attempt_problems(entries: list[dict], out: Path, runs: Path, unit_argv: list) -> list[str]:
    """This run must be the live run of the unit's ONLY launch (whatever its arguments, its
    approval or its retry): exactly one ``before`` entry of the unit in the journal, the last
    entry, open, in its own run folder, launched by launch_v8.py with the unit's argv, no
    approval and no retry."""
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == UNIT_NAME]
    if len(befores) != 1:
        return [f"the journal holds {len(befores)} launches of {UNIT_NAME}, not exactly one"]
    own = befores[0]
    bad = []
    folder = out.resolve().parent
    tag = own.get("attempt_id", "")[:12]
    if out.name != "out" or folder.parent != runs.resolve() or folder.name != f"{UNIT_NAME}__{tag}":
        bad.append("this is not the run folder of the unit's launch")
    if entries[-1] is not own or any(
        e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own.get("attempt_id")
        for e in entries
    ):
        bad.append("the unit's launch is not the journal's last, open entry")
    if own.get("launcher") != LAUNCHER:
        bad.append(f"the unit was not launched by {LAUNCHER}")
    if own.get("argv") != unit_argv:
        bad.append("the launch carried arguments")
    if own.get("approval_or_trigger") is not None or own.get("retry") is not None:
        bad.append("the launch carried an approval or a retry")
    return bad


def argv_problems(argv: list[str]) -> list[str]:
    return ["the tool takes no argument"] if argv else []


def refusals(argv: list[str], out: Path) -> tuple[list[str], dict]:
    """Every check before the run. Returns (problems, context)."""
    bad = argv_problems(argv)
    ev = json.loads((ROOT / AY2).read_text(encoding="utf-8"))
    if ev.get("ok") is not True or ev.get("after_sha") != SRC_COMMIT:
        bad.append("AY2's evidence does not hold for the src/ commit")
    last = _git("log", "-1", "--format=%H", "--", SRC_F1).stdout.decode().strip()
    if last != SRC_COMMIT:
        bad.append("the last commit of screen_d5.py is not the src/ commit")
    if _git("diff", "--quiet", SRC_COMMIT, "HEAD", "--", "src/").returncode != 0:
        bad.append("src/ at HEAD differs from the src/ commit")
    if _differs("src/"):
        bad.append("src/ in the working tree or the index differs from HEAD")
    stray = stray_src_files(_git("ls-files", "--others", "--", "src/").stdout.decode())
    if stray:
        bad.append(f"untracked or ignored files in src/: {stray[:5]}")
    found = tests_modules([ROOT / PROBE, ROOT / EVALUATOR], ROOT / "tests")
    tests = sorted({p.relative_to(ROOT).as_posix() for p in found} | {EVALUATOR})
    if not set(REQUIRED_TESTS) <= set(tests):
        bad.append("the evaluator's imports do not reach the expected tests/ modules")
    bad += clean_problems([*FIXED_CLEAN, *tests])
    sc3 = json.loads((ROOT / SC3).read_text(encoding="utf-8"))
    m227 = json.loads((ROOT / M227).read_text(encoding="utf-8"))
    if sc3["frozen_manifest"]["sha256"] != sha(M227):
        bad.append("the new manifest names another #227 manifest")
    if sc3["inputs"]["recipes.json"] != sha(RECIPES):
        bad.append("the new manifest names other recipes")
    bad += overlay_problems(sc3, m227)
    log = V / "log.jsonl"
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    unit = json.loads((ROOT / UNIT).read_text(encoding="utf-8"))
    bad += attempt_problems(entries, out, ROOT / ".cache" / "v0513" / "runs", unit["argv"])
    import msvcrt  # noqa: PLC0415 - Windows only

    stdout_path = _final_path(msvcrt.get_osfhandle(sys.stdout.fileno()))
    bad += launcher_problems(
        out, ROOT / ".cache" / "v0513" / "launcher.lock", stdout_path, in_job()
    )
    files = {PROBE: blob_sha(PROBE), THIS: blob_sha(THIS), UNIT: blob_sha(UNIT)}
    own = next((e for e in entries if e.get("event") == "before"
                and e.get("unit") == UNIT_NAME), {})  # fmt: skip
    ident = own.get("identity_sha256") or {}
    if any(ident.get(k) != v for k, v in files.items()):
        bad.append("the launch's identity SHA-256 of the three files differ from their blobs")
    key = binding_key(SRC_COMMIT, files)
    if marker_path(key).exists():
        bad.append("the consumption marker of this procedure exists")
    return bad, {"files": files, "key": key, "tests_modules": tests, "own": own}


def claim_marker(path: Path, doc: dict) -> None:
    """The consumption: an exclusive creation, before anything runs (FileExistsError if taken)."""
    with open(path, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(doc, indent=1) + "\n")


def main() -> int:
    out = Path(os.environ["REFUTE_RUN_OUT"])
    bad, ctx = refusals(sys.argv[1:], out)
    if bad:
        sys.stdout.write(json.dumps({"refused": bad}) + "\n")
        return 2
    token = secrets.token_hex(32)
    tsha = hashlib.sha256(token.encode("utf-8")).hexdigest()
    try:
        claim_marker(marker_path(ctx["key"]), {
            "key": ctx["key"], "src_commit": SRC_COMMIT, "files": ctx["files"],
            "attempt_id": ctx["own"]["attempt_id"], "token_sha256": tsha,
        })  # fmt: skip
    except FileExistsError:
        sys.stdout.write(json.dumps({"refused": ["the consumption marker exists"]}) + "\n")
        return 2
    m227 = json.loads((ROOT / M227).read_text(encoding="utf-8"))
    new = {a["id"] for a in json.loads((ROOT / SC3).read_text(encoding="utf-8"))["assertions"]}
    frozen = [f"test_m227[{a['id']}]" for a in m227["assertions"]]
    sums = {"m227": sha(M227), "sc3": sha(SC3), "recipes": sha(RECIPES),
            "evaluator": sha(EVALUATOR), "probe": sha(PROBE)}  # fmt: skip
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("PYTHON", "PYTEST"))}  # fmt: skip
    env.update({
        "PYTHONNOUSERSITE": "1",
        "PYTHONSAFEPATH": "1",
        "PYTHONPYCACHEPREFIX": str(out / "pycache"),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "PYTEST_ADDOPTS": (f"-c {(ROOT / 'pyproject.toml').as_posix()} --rootdir={ROOT.as_posix()} "
                           "--noconftest -p pytest_socket -p pytest_timeout "
                           "-o xfail_strict=true"),
        "REFUTE_M227SC3_TOKEN": token,
        "REFUTE_M227SC3_KEY": ctx["key"],
        "REFUTE_M227SC3_M227_SHA256": sums["m227"],
        "REFUTE_M227SC3_SC3_SHA256": sums["sc3"],
        "REFUTE_M227SC3_RECIPES_SHA256": sums["recipes"],
    })  # fmt: skip
    junit = out / "junit.xml"
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
           str(ROOT / "scripts" / "run_tests_affinity.ps1"), "-Junit", str(junit),
           "-Tests", PROBE]  # fmt: skip
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False, env=env)  # noqa: S603
    doc: dict = {"schema": "refute-v0513-m227-sc3-junit-2",
                 "labels": ["exploratory", "method_status: not_validated"],
                 "src_commit": SRC_COMMIT, "sha256": sums, "procedure": ctx["files"],
                 "consumption_key": ctx["key"], "tests_modules": ctx["tests_modules"],
                 "pytest_exit": res.returncode,
                 "assertion_ids": len(frozen), "derived_again": sorted(new)}  # fmt: skip
    if not junit.exists():
        doc.update({"passed": 0, "failing": None, "ok": False, "decision": "no JUnit XML"})
    else:
        root = ET.parse(junit).getroot()  # noqa: S314 - a local JUnit file written by pytest
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        totals = {k: sum(int(s.get(k, 0)) for s in suites)
                  for k in ("tests", "failures", "errors", "skipped")}  # fmt: skip
        cases = list(root.iter("testcase"))
        names = Counter(c.get("name") for c in cases)
        status = {}
        for c in cases:
            kids = {k.tag for k in c}
            status[c.get("name")] = ("failure" if "failure" in kids else "error" if "error" in kids
                                     else "skipped" if "skipped" in kids else "passed")  # fmt: skip
        counts = Counter(status.values())
        not_passed = sorted(n for n, s in status.items() if s != "passed")
        missing = sorted(set(frozen) - set(names))
        extra = sorted(set(names) - set(frozen))
        twice = sorted(n for n, k in names.items() if k != 1)
        wrong_class = sorted(c.get("name") for c in cases if c.get("classname") != CLASSNAME)
        clean = {"tests": len(frozen), "failures": 0, "errors": 0, "skipped": 0}
        ok = (res.returncode == 0 and len(cases) == len(frozen)
              and not (not_passed or missing or extra or twice or wrong_class)
              and totals == clean)  # fmt: skip
        doc.update({
            "suite_totals": totals, "testcases": len(cases),
            "passed": counts.get("passed", 0), "failing": counts.get("failure", 0),
            "errors": counts.get("error", 0), "skipped": counts.get("skipped", 0),
            "not_passed": not_passed, "missing": missing, "extra": extra, "repeated": twice,
            "wrong_classname": wrong_class,
            "junit_sha256": hashlib.sha256(junit.read_bytes()).hexdigest(),
            "ok": ok,
        })  # fmt: skip
    (out / "m227-sc3-junit.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8",
                                             newline="\n")  # fmt: skip
    keys = ("ok", "assertion_ids", "passed", "failing", "errors", "skipped")
    sys.stdout.write(json.dumps({k: doc.get(k) for k in keys}) + "\n")
    return 0 if doc.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
