# ruff: noqa: E501
"""The logger of E4, C1 and V1 (charter, sections 5.2, 5.3, 7 and 10). A record of conduct.

    python -I -B calibration/v0.5.29/logger.py E4|C1 --approval N --commit K --lock-sha256 D
    python -I -B calibration/v0.5.29/logger.py V1 --approval N --commit K --lock-sha256 D \\
        --seal-commit S --core-sha256 X
    python -I -B calibration/v0.5.29/logger.py note --text TEXT

It runs from the fresh clean clone of ``K`` made for the execution, ``.cache/v0529/e4``, ``c1`` or
``v1`` (``bundle.main_of``), and writes to the working checkout that holds those clones: the one
log ``docs/validation/v0.5.29/run-log.jsonl`` and the private after-record ``.cache/v0529/ID-after.json``.

- **It never reads the log.** No code reads it to admit a start, classify an execution or compute a
  verdict; the operator, the recount and the gate read it (charter, section 5.2).
- **Prerequisites**, stateless, before anything begins: the interpreter runs with ``-I -B``; the
  clone is at its place, at ``K`` and clean; the bundle is the locked one (``bundle.load``); ``R``,
  and for E4 ``F``, are plain local inputs; the output, the after-record and the temporary folder
  are not there yet; for V1, the dossier is sealed with core ``X``; at least ``MINIMUM`` seconds of
  the bound are left for the child. A failure is written as a ``prerequisite_failed`` entry, with
  the seconds the logger ran, and nothing begins (section 11). Another start needs its own approval.
- **The execution begins when its before-entry is written** (durable, machine time): the question,
  the command and its folder, the approval, ``K``, ``D``, the locked identities of the inputs and of
  every file of the bundle, the interpreter with its SHA-256, its affinity and its priority, and the
  child's effective environment: the names, the SHA-256 of their values (``TEMP`` and ``TMP`` apart,
  which name each execution's own folder) and the ``git`` its ``PATH`` gives, with its SHA-256.
- **One child,** the logger's own interpreter with ``-I -B``, under one wall bound of ``BOUND``
  seconds counted from the logger's first line: the child gets what is left of it, minus
  ``RESERVE`` seconds kept for its end, the inventory and the after-entry. On a timeout the child
  is killed by its handle. The section 10 count of each execution is its recorded seconds; nothing
  measures the CPU.
- **The after-entry** holds neutral fields only (``PUBLIC``, C-28): exit code, timeout, interruption,
  elapsed seconds, whether the package is complete (section 5.3) and, for V1, equal to the sealed
  core byte for byte (5.5), and the SHA-256 of the private after-record. That record holds the
  output inventory, the provenance and coverage read from the outputs, and the error output.

Windows and POSIX alike; it confines nothing and retries nothing.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

LOADED = time.monotonic()  # the bound counts from here
HERE = Path(__file__).resolve().parent
for _folder in (HERE / "compare", HERE):
    if str(_folder) not in sys.path:
        sys.path.insert(0, str(_folder))

import bundle  # noqa: E402
import inputs  # noqa: E402
import package  # noqa: E402
import verdict  # noqa: E402

LOG = "docs/validation/v0.5.29/run-log.jsonl"
REPO, PDF = ".cache/v0522/inputs/repo", ".cache/v0522/inputs/pdf/tyc7188.pdf"
DOSSIER, E4_OUT = f"{bundle.PHASE}/dossier", f"{bundle.PHASE}/e4-out"
BOUND, RESERVE, MINIMUM = 120, 5, 60
PUBLIC = {"id", "kind", "machine_time", "exit_code", "timed_out", "interrupted"}
PUBLIC |= {"elapsed_seconds", "whole_seconds", "complete", "equal", "record_sha256"}
RUN = ["{F}/compare/run_c1.py", "--commit", "{K}", "--lock-sha256", "{D}", "--repo", "{R}"]
EXECUTIONS = {  # the command, its folder in the clone, its output there, the question
    "E4": (
        ["inputs.py", "--pins", "pins.json", "--repo", "{R}", "--pdf", "{P}"]
        + ["--manifest", "c1_manifest.csv"],
        bundle.FOLDER,
        "inputs.json",
        "Are the inputs the locked ones (a named rerun of E2b's check)?",
    ),
    "C1": ([*RUN, "--out", "run"], "", "run", "C1, the run under the lock"),
    "V1": ([*RUN, "--out", "run"], "", "run", "V1, the one verification rerun of C1"),
}


class PrerequisiteError(Exception):
    """A prerequisite does not hold; nothing began."""


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def append(main: Path, entry: dict) -> None:
    line = json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n"
    with open(main / LOG, "ab") as f:
        f.write(line.encode("utf-8"))
        f.flush()
        os.fsync(f.fileno())


def shown(path: str, main: Path) -> str:
    """A path for the public log: from the checkout if inside it, never with the user's name."""
    place = Path(path)
    if place.is_relative_to(main):
        return place.relative_to(main).as_posix()
    return place.as_posix().replace(Path.home().as_posix(), "~")


def environment_of(main: Path, env: dict[str, str]) -> dict:
    exe = Path(sys.executable)
    git = shutil.which("git", path=env.get("PATH", ""))
    values = json.dumps({k: v for k, v in env.items() if k not in ("TEMP", "TMP")}, sort_keys=True)
    base = Path(getattr(sys, "_base_executable", sys.executable))
    if hasattr(os, "sched_getaffinity"):
        cpus, priority = sorted(os.sched_getaffinity(0)), os.getpriority(os.PRIO_PROCESS, 0)
    else:
        import ctypes

        k, own, system = ctypes.WinDLL("kernel32"), ctypes.c_size_t(), ctypes.c_size_t()
        k.GetCurrentProcess.restype = ctypes.c_void_p
        me = ctypes.c_void_p(k.GetCurrentProcess())
        k.GetProcessAffinityMask(me, ctypes.byref(own), ctypes.byref(system))
        cpus = [n for n in range(64) if own.value >> n & 1]
        priority = {0x4000: "BelowNormal"}.get(k.GetPriorityClass(me), "other")
    return {
        "interpreter": shown(str(exe), main),
        "interpreter_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(),
        "base_interpreter": shown(str(base), main),
        "base_interpreter_sha256": hashlib.sha256(base.read_bytes()).hexdigest(),
        "python": platform.python_version(),
        "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.dont_write_bytecode},
        "affinity": cpus,
        "priority": priority,
        "child_names": sorted(env),
        "child_values_sha256": hashlib.sha256(values.encode("utf-8")).hexdigest(),
        "git": git and shown(git, main),
        "git_sha256": git and hashlib.sha256(Path(git).read_bytes()).hexdigest(),
    }


def prepared(which: str, top: Path, opts: dict) -> tuple:
    """Every prerequisite, or ``PrerequisiteError``. Returns the main checkout and the snapshot."""
    if not (sys.flags.isolated and sys.dont_write_bytecode):
        raise PrerequisiteError("the interpreter does not run with -I -B")
    try:
        main = bundle.main_of(top)
        if top.name != which.lower():
            raise PrerequisiteError(f"not the clone of {which}")
        if bundle.git(top, "rev-parse", "HEAD").decode().strip() != opts["--commit"]:
            raise PrerequisiteError("the clone is not at the lock commit")
        if bundle.git(top, "status", "--porcelain", "--ignored").strip():
            raise PrerequisiteError("the clone is not clean")
        snapshot = bundle.load(top, opts["--commit"], opts["--lock-sha256"])
        bundle.local_repository(main / REPO)
        if which == "E4":
            bundle.local_path(main / PDF)
        _, where, output, _ = EXECUTIONS[which]
        places = [top / where / output, after_path(main, which), temporary(main, which)]
        places += [main / E4_OUT] if which == "E4" else []
        for place in places:
            if os.path.lexists(place):
                raise PrerequisiteError(f"it is there already: {place.name}")
        if which == "V1":
            sealed = bundle.strict_json((main / DOSSIER / "SEAL.json").read_bytes())
            if sealed.get("core_sha256") != opts["--core-sha256"]:
                raise PrerequisiteError("the dossier is not sealed with that core")
            bundle.git(main, "merge-base", "--is-ancestor", opts["--seal-commit"], "origin/main")
    except (bundle.BundleError, inputs.InputError, OSError, ValueError) as exc:
        raise PrerequisiteError(f"{type(exc).__name__}: {exc.args[:1]}") from None
    except subprocess.SubprocessError:
        raise PrerequisiteError("git refused or did not answer") from None
    if BOUND - RESERVE - (time.monotonic() - LOADED) < MINIMUM:
        raise PrerequisiteError("too little of the bound is left for the child")
    temporary(main, which).mkdir()
    return main, snapshot


def after_path(main: Path, which: str) -> Path:
    return main / bundle.PHASE / f"{which}-after.json"


def temporary(main: Path, which: str) -> Path:
    return main / bundle.PHASE / f"tmp-{which.lower()}"


def run(which: str, opts: dict, top: Path) -> int:
    try:
        main, snapshot = prepared(which, top, opts)
    except PrerequisiteError as exc:
        try:
            main = bundle.main_of(top)
            entry = {"kind": "prerequisite_failed", "machine_time": now(), "reason": exc.args[0]}
            entry["whole_seconds"] = round(time.monotonic() - LOADED, 3)
            append(main, {"id": which, "approval": opts["--approval"], **entry})
        except (bundle.BundleError, OSError):
            pass
        print(f"{which}: not begun; {exc.args[0]}")
        return 3
    command, where, output, question = EXECUTIONS[which]
    shown_as = {"{R}": REPO, "{P}": PDF, "{K}": opts["--commit"], "{D}": opts["--lock-sha256"]}
    real = shown_as | {"{R}": str(main / REPO), "{P}": str(main / PDF)}
    args = [real.get(a, a).replace("{F}", bundle.FOLDER) for a in command]
    fixed = bundle.strict_json(snapshot.files["expected_inputs.json"])
    expected = {f"{REPO} {name}": x for name, x in fixed["c1_inputs"].items()}
    folder = temporary(main, which)
    keep = {"SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "PATH", "COMSPEC", "PATHEXT"}
    env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    env |= {"TEMP": str(folder), "TMP": str(folder)}
    before = {
        "id": which,
        "kind": "before",
        "machine_time": now(),
        "question": question,
        "command": [shown(sys.executable, main), "-I", "-B"]
        + [shown_as.get(a, a).replace("{F}", bundle.FOLDER) for a in command],
        "working_folder": (top / where).relative_to(main).as_posix(),
        "approval": opts["--approval"],
        "commit": opts["--commit"],
        "lock_sha256": opts["--lock-sha256"],
        "inputs_expected_sha256": expected | ({PDF: fixed["pdf_sha256"]} if which == "E4" else {}),
        "bundle_sha256": snapshot.digests(),
        "environment": environment_of(main, env),
        "bound_seconds": BOUND,
    }
    if which == "V1":
        before |= {"seal_commit": opts["--seal-commit"], "core_sha256": opts["--core-sha256"]}
    append(main, before)  # the execution begins here
    child = {"exit_code": None, "timed_out": False, "interrupted": None, "out": b"", "err": b""}
    started = time.monotonic()
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-B", *args],
            cwd=top / where,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=max(BOUND - RESERVE - (started - LOADED), 0),
        )
        child |= {"exit_code": done.returncode, "out": done.stdout, "err": done.stderr}
    except subprocess.TimeoutExpired as exc:  # the child is killed by ``subprocess.run`` itself
        child |= {"timed_out": True, "out": exc.stdout or b"", "err": exc.stderr or b""}
    except OSError as exc:
        child["interrupted"] = type(exc).__name__
    elapsed = time.monotonic() - started
    record, public = judged(which, snapshot, main, top / where / output, child)
    data = package.dumps(record)
    with open(after_path(main, which), "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    after = {
        "id": which,
        "kind": "after",
        "machine_time": now(),
        "exit_code": child["exit_code"],
        "timed_out": child["timed_out"],
        "interrupted": child["interrupted"],
        "elapsed_seconds": round(elapsed, 3),
        "whole_seconds": round(time.monotonic() - LOADED, 3),
        "record_sha256": hashlib.sha256(data).hexdigest(),
        **public,
    }
    append(main, {k: v for k, v in after.items() if k in PUBLIC})  # nothing else is public (C-28)
    print(f"{which}: ended; " + ", ".join(f"{k} {v}" for k, v in sorted(public.items())))
    return 0 if all(public.values()) else 1


def judged(which: str, snapshot, main: Path, made: Path, child: dict) -> tuple[dict, dict]:
    """The private after-record and the public ``complete`` (and ``equal``)."""
    ended = child["exit_code"] == 0 and not child["timed_out"] and not child["interrupted"]
    if which == "E4":
        try:
            bundle.plain(made)
            files = {"inputs.json": made.read_bytes()}
        except (inputs.InputError, OSError):
            files = None
        complete = ended and files == {"inputs.json": snapshot.files["expected_inputs.json"]}
        if files is not None:
            (main / E4_OUT).mkdir()
            (main / E4_OUT / "inputs.json").write_bytes(files["inputs.json"])
        problems, rebuilt = ([] if complete else ["not the locked inputs"]), None
    else:
        files = package.outputs_of(made)
        problems, rebuilt = package.problems_of(snapshot, files, None)
        complete = ended and not problems
    public = {"complete": complete}
    if which == "V1":
        try:
            core = bundle.on_disk(main / DOSSIER / "results")
            public["equal"] = complete and files == {f"results/{n}": d for n, d in core.items()}
        except (bundle.BundleError, OSError):
            public["equal"] = False
    record = {
        "id": which,
        "complete": complete,
        "problems": problems,
        "outputs": {
            n: {"bytes": len(d), "sha256": bundle.sha256(d)}
            for n, d in sorted((files or {}).items())
        },
        "provenance": provenance_of(files),
        "stdout": child["out"].decode("utf-8", "replace")[-4000:],
        "stderr": child["err"].decode("utf-8", "replace")[-16000:],
    }
    if which == "C1":  # 5.3: a package that is not complete is INCONCLUSIVE; the labels go with it
        record["outcome"] = rebuilt["verdict"] if rebuilt and complete else "INCONCLUSIVE"
        record["coverage"] = (
            {k: rebuilt[k] for k in ("expected", "completed", "failed")} if rebuilt else None
        )
        record |= verdict.LABELS
    if which == "V1":  # it yields no result of its own (section 7)
        record["equal"] = public["equal"]
    return record, public


def provenance_of(files: dict | None):
    try:
        return bundle.strict_json(files["results/provenance.json"])
    except (KeyError, TypeError, ValueError):
        return None


def main(argv=None, top: Path = HERE.parents[1]) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["note"]:
        opts = inputs.options(argv[1:], ("--text",))
        if opts:
            try:
                where = bundle.main_of(top)
            except bundle.BundleError:
                where = top
            append(
                where,
                {"id": "operator", "kind": "note", "machine_time": now(), "text": opts["--text"]},
            )
            return 0
    names = ["--approval", "--commit", "--lock-sha256"]
    names += ["--seal-commit", "--core-sha256"] if argv[:1] == ["V1"] else []
    opts = inputs.options(argv[1:], tuple(names)) if argv[:1] in (["E4"], ["C1"], ["V1"]) else None
    if not opts or not opts["--approval"].isdigit():
        print("usage: see the first lines of logger.py")
        return 2
    return run(argv[0], opts, top)


if __name__ == "__main__":
    sys.exit(main())
