"""The v0.5.18 run log and launcher (the charter, sections 8 and 9; OPEN-V0518, item 4; the D1
record, section 6), adapted from v0.5.17's ``runlog17.py``.

    runlog18.py --attempt <id> "<question, choices and the cases computed>"

Labels: exploratory, method_status: not_validated.

**The chain** (``CHAIN``): each attempt id is bound to one command and one output; an id outside it,
or already in the log, is refused. Its prerequisites must have ended with exit 0, not stopped, no
overrun and no leftover process, with their outputs recorded and unchanged, and with the same
SHA-256 of the files the attempt pins (``pin``) as when they ran. numpy and scipy must be the
versions locked in ``uv.lock``; the files an attempt reads must equal their committed blobs at
``HEAD``. **Every launch** needs a clean tree (``git diff HEAD`` empty, no untracked file under
``docs/validation/v0.5.18``) at a ``HEAD`` equal to ``origin/main`` and to the remote's
``refs/heads/main`` read by ``git ls-remote``. ``nrr5-1`` also needs the D1 revision's frozen record
(``FROZEN``) committed at ``HEAD`` (AMEND-V0518-1, item 3: every number of section 4 fixed before
NR-R5), whose projection fits NR-R5 in one 25-minute batch at 20 workers, and a launch outside
business hours (NR-R5 runs once and is never resumed).

**The meter:** every command runs in a Windows job object
(``docs/validation/v0.5.12/tools/jobrun.py``): created suspended, processors 8 to 31 and
BelowNormal priority for the whole tree, kill on close, the tree's CPU (user + kernel, ended
processes included) measured by the job, the job ended when the tree's CPU would pass the
attempt's allowance or at the 30-minute timeout. Python runs with ``-B`` and
``PYTHONDONTWRITEBYTECODE=1``; ``REFUTE_RUN_OUT`` is the run's own folder under
``.cache/v0518/runs/<seq>/``.

**Workers** (block CY; OPEN-V0518, item 4): 20 only if the launch and the next 30 minutes are
outside business hours (Monday to Friday, 08:00 to 18:00 local time), otherwise 10; passed as
``REFUTE_WORKERS`` and, where the command takes it, as ``{workers}``.

**The cap:** 150 CPU-h for the phase (OPEN-V0518, item 4). The allowance of a launch is what remains
after the CPU the earlier ``after`` lines record, less ``HEADROOM_S``. An ``after`` line with no CPU
figure, or a ``before`` line with no ``after`` line, refuses every later launch. **Sequence
numbers** are the largest ``seq`` of any log entry plus one (the log's first entry is block CY's
late entry, seq 1).
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from importlib import metadata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LOG = ROOT / "docs/validation/v0.5.18/run-log.jsonl"
RUNS = ROOT / ".cache/v0518/runs"
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.12/tools"))
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.17/tools"))
import jobrun  # noqa: E402
import seeds17  # noqa: E402

PHASE_CAP_S = 150 * 3600.0
HEADROOM_S = 120.0
TIMEOUT_S = 1800.0
T = "docs/validation/v0.5.18/tools"
D1 = "docs/validation/v0.5.18/d1"
SEED_CHECK = f"{D1}/seed-check.json"
GEOMETRY = f"{D1}/geometry.json"
TIMING = f"{D1}/timing-1.json"
FROZEN = f"{D1}/frozen.json"
NRR5_OUT = "docs/validation/v0.5.18/nrr5/nrr5-result.json"
RECOUNT_OUT = "docs/validation/v0.5.18/nrr5/nrr5-recount.json"
RUN_MANIFEST_5 = "docs/validation/v0.5.18/nrr5/run-0005-manifest.json"
V0517_CHECK = "docs/validation/v0.5.17/results/check.json"
MANIFEST_R = "docs/validation/v0.5.13/manifests/s3-manifest-r.json"
RESULT_R = "docs/validation/v0.5.13/step3/s3-result-r.json"
SIM_PIN = [
    f"{T}/sim18.py",
    f"{T}/seeds18.py",
    f"{T}/f1c5.py",
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.17/tools/seeds17.py",
]
CHAIN = {
    "seeds-1": {
        "argv": [f"{T}/seeds18.py", "check", SEED_CHECK],
        "output": SEED_CHECK,
        "after": [],
        "reads": [*seeds17.PRIOR_FILES, "docs/validation/v0.5.17/seed-check-2.json"],
        "pin": [f"{T}/seeds18.py", "docs/validation/v0.5.17/tools/seeds17.py"],
    },
    "geometry-1": {
        "argv": [f"{T}/sim18.py", "geometry", GEOMETRY],
        "output": GEOMETRY,
        "after": ["seeds-1"],
        "reads": [V0517_CHECK],
        # sim18.py changed after geometry-1 ran (Codex rounds 4 and 5: the binding form only). Its
        # later users verify the historical blob against the launch receipt and compare the
        # complete ordered module AST, exempting only the bodies of `occurrence` and `tally` and
        # the undecorated `arm_variances` and `cell_quadratic` additions (the D1 record, section 8)
        "pin": [
            *[p for p in SIM_PIN if p != f"{T}/sim18.py"],
            "docs/validation/v0.5.16/tools/seeds.py",
        ],
        "pin_ast": {
            f"{T}/sim18.py": {
                "exempt_bodies": ["occurrence", "tally"],
                "added": ["cell_quadratic", "arm_variances"],
            }
        },
    },
    "timing-1": {
        "argv": [f"{T}/sim18.py", "timing", "timing-1", "{workers}", TIMING],
        "output": TIMING,
        "after": ["seeds-1", "geometry-1"],
        "reads": [V0517_CHECK],
        "pin": SIM_PIN,
        "night": True,
    },
    "nrr5-1": {
        "argv": [f"{T}/nrr5.py", "run", NRR5_OUT],
        "output": NRR5_OUT,
        "after": ["seeds-1", "timing-1"],
        "reads": [MANIFEST_R, RESULT_R, FROZEN],
        "pin": [f"{T}/seeds18.py"],
        "frozen": True,
        "night": True,
        "timeout_s": 1500.0,
    },
    # block CZ (the maintainer's decision D1, #218): the artifact recount of nrr5-1's stored
    # per-star records, verification, not a rerun; nrr5-1 ended with exit 1 (gap 1), so it is not
    # a prerequisite. "Before appending `before`, verify the seq 5 launch and exit-1 receipt, the
    # two original tool hashes, and the committed manifest/result link." (Codex round 9, item 3)
    "recount-1": {
        "argv": [f"{T}/nrr5_recount.py", "run", RECOUNT_OUT],
        "output": RECOUNT_OUT,
        "after": [],
        "reads": [MANIFEST_R, RESULT_R, RUN_MANIFEST_5],
        "pin": [f"{T}/nrr5.py", f"{T}/seeds18.py", f"{T}/nrr5_recount.py"],
        "receipt": {
            "seq": 5,
            "attempt": "nrr5-1",
            "exit_code": 1,
            "files": [f"{T}/nrr5.py", f"{T}/seeds18.py"],
        },
    },
}
DISK_CAP_BYTES = 2 * 1024**3  # 2 GB peak disk (OPEN-V0518, item 4), metered as bytes written
EXECUTED_EXTRA = [
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.16/tools/seeds.py",
    "docs/validation/v0.5.17/tools/seeds17.py",
    "docs/validation/v0.5.12/tools/jobrun.py",
    "docs/validation/v0.5.13/tools/s3_panel.py",
    "docs/validation/v0.5.13/tools/s3_screen.py",
    "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py",
]
LOCKED = ("numpy", "scipy")


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def entries() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def next_seq(log: list[dict]) -> int:
    """The largest seq of any entry plus one (the late entry, seq 1, counts)."""
    return max((int(e["seq"]) for e in log if isinstance(e.get("seq"), int)), default=0) + 1


def _append(entry: dict) -> None:
    with LOG.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def executed_shas() -> dict:
    files = sorted((ROOT / T).glob("*.py")) + [ROOT / p for p in EXECUTED_EXTRA]
    return {f.relative_to(ROOT).as_posix(): _sha(f) for f in files}


def environment() -> dict:
    return {
        "python": sys.version,
        "executable": Path(sys.executable).as_posix(),
        "numpy": metadata.version("numpy"),
        "scipy": metadata.version("scipy"),
        "uv_lock_sha256": _sha(ROOT / "uv.lock"),
        "src_tree": _git("rev-parse", "HEAD:src").decode().strip(),
    }


def _locked_version(name: str) -> str | None:
    lines = (ROOT / "uv.lock").read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines[:-1]):
        if line == f'name = "{name}"' and lines[i + 1].startswith("version = "):
            return lines[i + 1].split('"')[1]
    return None


def business_hours(when: datetime) -> bool:
    return when.weekday() < 5 and 8 <= when.hour < 18


def workers_now(now: datetime | None = None) -> int:
    """20 only if the launch and the next 30 minutes are outside business hours, else 10."""
    now = now or datetime.now()
    window = [now + timedelta(minutes=k) for k in range(0, 31, 5)]
    return 10 if any(business_hours(w) for w in window) else 20


def cpu_used(log: list[dict]) -> tuple[float, str | None]:
    before = {e["seq"]: e for e in log if e.get("event") == "before"}
    after = {e["seq"]: e for e in log if e.get("event") == "after"}
    used = 0.0
    for seq in before:
        a = after.get(seq)
        if a is None:
            return used, f"seq {seq} has no after line"
        if a.get("job_cpu_s") is None:
            return used, f"seq {seq} has no CPU figure"
        used += float(a["job_cpu_s"])
    return used, None


def _summary(run_dir: Path) -> dict:
    raw = (run_dir / "stdout.txt").read_bytes() if (run_dir / "stdout.txt").is_file() else b""
    last = None
    for line in raw.decode("utf-8", "replace").splitlines():
        if line.startswith("{"):
            try:
                last = json.loads(line)
            except ValueError:
                pass
    return {
        "stdout_bytes": len(raw),
        "stdout_sha256": hashlib.sha256(raw).hexdigest(),
        "summary": last,
    }


def succeeded(log: list[dict], attempt: str) -> tuple[dict | None, dict | None]:
    """The before and after lines of the attempt's single launch, if it ended cleanly."""
    bs = [e for e in log if e.get("event") == "before" and e.get("attempt") == attempt]
    if len(bs) != 1:
        return None, None
    af = [e for e in log if e.get("event") == "after" and e.get("seq") == bs[0]["seq"]]
    if len(af) != 1:
        return None, None
    a = af[0]
    if (
        a.get("exit_code") != 0
        or a.get("stopped")
        or a.get("overrun")
        or a.get("leftover_processes_ended")
    ):
        return None, None
    return bs[0], a


def module_shape(src: str, exempt_bodies: list[str], added: list[str]) -> list[str]:
    """The complete ordered module AST (every top-level node, decorators, defaults and entry
    points included), with only the bodies of ``exempt_bodies`` blanked and the undecorated
    top-level functions named in ``added`` removed. A decorated ``added`` function raises."""
    tree = ast.parse(src)
    out = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in added:
            if node.decorator_list or getattr(node, "type_params", []) or any(d is not None and not isinstance(d, ast.Constant) for d in (*node.args.defaults, *node.args.kw_defaults)):  # noqa: E501  # fmt: skip
                raise ValueError(f"{node.name} must be undecorated, have no type parameters, and use only literal defaults")  # noqa: E501  # fmt: skip
            continue
        if isinstance(node, ast.FunctionDef) and node.name in exempt_bodies:
            node = ast.FunctionDef(
                name=node.name,
                args=node.args,
                body=[ast.Pass()],
                decorator_list=node.decorator_list,
                returns=node.returns,
                type_comment=node.type_comment,
                type_params=getattr(node, "type_params", []),
            )
        out.append(ast.dump(node, include_attributes=False))
    return out


def pin_ast_ok(path: str, rule: dict, receipt_sha: str | None, head: str) -> bool:
    """The blob at the head where the prerequisite ran must match its launch receipt; then the
    module shapes, old and current, must be equal under the rule."""
    then = _git("show", f"{head}:{path}")
    if hashlib.sha256(then).hexdigest() != receipt_sha:
        return False
    old = module_shape(then.decode("utf-8"), rule["exempt_bodies"], [])
    now = module_shape((ROOT / path).read_text("utf-8"), rule["exempt_bodies"], rule["added"])
    return old == now


def problems_for(attempt: str, log: list[dict], executed: dict, env: dict) -> list[str]:
    spec = CHAIN[attempt]
    bad = []
    if spec["output"] and (ROOT / spec["output"]).exists():
        bad.append(f"the output exists: {spec['output']}")
    if any(e.get("attempt") == attempt for e in log if e.get("event") == "before"):
        bad.append(f"attempt {attempt} is already in the log")
    for name in LOCKED:
        if env[name] != _locked_version(name):
            bad.append(f"{name} {env[name]} is not the version locked in uv.lock")
    for prior in spec["after"]:
        b, a = succeeded(log, prior)
        if a is None:
            bad.append(f"prerequisite {prior}: no single successful launch")
            continue
        for path in CHAIN[prior]["pin"]:
            if b["executed_sha256"].get(path) != executed.get(path):
                bad.append(f"prerequisite {prior}: {path} differs from when it ran")
        for path, rule in CHAIN[prior].get("pin_ast", {}).items():
            try:
                same = pin_ast_ok(path, rule, b["executed_sha256"].get(path), b["head"])
            except (subprocess.CalledProcessError, KeyError, SyntaxError, ValueError):
                same = False
            if not same:
                bad.append(f"prerequisite {prior}: the code it ran in {path} differs")
        if b["environment"] != env:
            bad.append(f"prerequisite {prior}: it ran in another environment")
        for path, sha in a.get("outputs", {}).items():
            if not (ROOT / path).is_file() or _sha(ROOT / path) != sha:
                bad.append(f"prerequisite {prior}: {path} differs from its record")
    for path in spec["reads"]:
        try:
            blob = _git("show", f"HEAD:{path}")
        except subprocess.CalledProcessError:
            blob = None
        if blob is None or not (ROOT / path).is_file() or (ROOT / path).read_bytes() != blob:
            bad.append(f"{path} is not the committed blob at HEAD")
    if spec.get("frozen"):
        # NR-R5 is one batch, never resumed: the frozen projection must fit it in 25 minutes at
        # 20 workers, and the launch must have them (outside business hours)
        try:
            proj = json.loads((ROOT / FROZEN).read_text("utf-8"))["projection"] or {}
        except (OSError, ValueError, KeyError):
            proj = {}
        if proj.get("nrr5_fits_one_batch") is not True:
            bad.append("the frozen projection does not fit NR-R5 in one batch")
    bad += receipt_problems(spec.get("receipt"), log, executed)
    return bad


def receipt_problems(rc: dict | None, log: list[dict], executed: dict) -> list[str]:
    """For an attempt that reads an earlier launch's records (``recount-1``): that launch's single
    ``before`` line, its ``after`` line's exit code, the tool hashes its receipt recorded, and the
    committed manifest/result link, all checked before the ``before`` line (Codex round 9)."""
    if not rc:
        return []
    bad = []
    bs = [e for e in log if e.get("event") == "before" and e.get("seq") == rc["seq"]]
    af = [e for e in log if e.get("event") == "after" and e.get("seq") == rc["seq"]]
    same = [e for e in log if e.get("event") == "before" and e.get("attempt") == rc["attempt"]]
    if len(bs) != 1 or bs[0].get("attempt") != rc["attempt"] or same != bs:
        bad.append(f"seq {rc['seq']} is not the single {rc['attempt']} launch")
    elif len(af) != 1 or af[0].get("exit_code") != rc["exit_code"]:
        bad.append(f"seq {rc['seq']} has no single after line with exit {rc['exit_code']}")
    else:
        for path in rc["files"]:
            if bs[0].get("executed_sha256", {}).get(path) != executed.get(path):
                bad.append(f"{path} differs from seq {rc['seq']}'s receipt")
    try:
        result = json.loads(_git("show", f"HEAD:{RESULT_R}").decode("utf-8"))
        manifest_sha = hashlib.sha256(_git("show", f"HEAD:{MANIFEST_R}")).hexdigest()
    except (subprocess.CalledProcessError, ValueError):
        result, manifest_sha = {}, None
    if result.get("manifest_sha256") != manifest_sha:
        bad.append("the committed result R does not name the committed manifest R")
    return bad


def disk_used(log: list[dict]) -> float:
    """Bytes written by earlier launches: the job's write count, or, for an after line recorded
    before the count was logged, the size of its outputs."""
    used = 0.0
    for e in log:
        if e.get("event") != "after":
            continue
        if e.get("job_write_bytes") is not None:
            used += float(e["job_write_bytes"])
        else:
            used += sum(
                (ROOT / p).stat().st_size for p in e.get("outputs", {}) if (ROOT / p).is_file()
            )
    return used


def tree_problems() -> tuple[list[str], str, str | None, bytes]:
    bad = []
    head = _git("rev-parse", "HEAD").decode().strip()
    patch = _git("diff", "HEAD", "--binary")
    untracked = (
        _git("ls-files", "--others", "--exclude-standard", "docs/validation/v0.5.18")
        .decode()
        .strip()
    )
    if patch or untracked:
        bad.append("the tree is not clean")
    if head != _git("rev-parse", "origin/main").decode().strip():
        bad.append("HEAD is not origin/main")
    remote = _git("ls-remote", "origin", "refs/heads/main").decode().split()[:1]
    remote_head = remote[0] if remote else None
    if remote_head != head:
        bad.append("HEAD is not the remote's main (ls-remote)")
    return bad, head, remote_head, patch


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempt", required=True)
    ap.add_argument("question")
    a = ap.parse_args()
    spec = CHAIN.get(a.attempt)
    if spec is None:
        print(
            json.dumps({"refused": [f"attempt {a.attempt} is not in the chain"]}), file=sys.stderr
        )
        return 2
    log = entries()
    executed = executed_shas()
    env = environment()
    problems = problems_for(a.attempt, log, executed, env)
    used, unknown = cpu_used(log)
    if unknown:
        problems.append(f"the phase's CPU is unknown: {unknown}")
    allowance = PHASE_CAP_S - used - HEADROOM_S
    if allowance <= 0:
        problems.append("the cap is reached")
    disk_allowance = DISK_CAP_BYTES - disk_used(log)
    if disk_allowance <= 0:
        problems.append("the disk cap is reached")
    timeout = float(spec.get("timeout_s", TIMEOUT_S))
    tree_bad, head, remote, patch = tree_problems()
    problems += tree_bad
    workers = workers_now()
    if spec.get("night") and workers != 20:
        problems.append(f"{a.attempt} requires 20 workers outside business hours")
    if problems:
        print(json.dumps({"refused": problems}), file=sys.stderr)
        return 2
    seq = next_seq(log)
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=False)
    argv = [w.replace("{workers}", str(workers)) for w in spec["argv"]]
    cmd = [sys.executable, "-B", *argv]
    env_run = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONIOENCODING": "utf-8",
        "REFUTE_WORKERS": str(workers),
        "REFUTE_RUN_OUT": str(run_dir),
    }
    _append(
        {
            "event": "before",
            "seq": seq,
            "utc": _now(),
            "attempt": a.attempt,
            "binding": False,
            "after": spec["after"],
            "reads": spec["reads"],
            "question": a.question,
            "argv": cmd,
            "output": spec["output"],
            "head": head,
            "remote_main": remote,
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "workers": workers,
            "local_time": datetime.now().isoformat(timespec="seconds"),
            "executed_sha256": executed,
            "environment": env,
            "labels": ["exploratory", "method_status: not_validated"],
            "cpu_used_before_s": round(used, 3),
            "headroom_s": HEADROOM_S,
            "allowance_s": round(allowance, 3),
            "write_allowance_bytes": round(disk_allowance),
            "timeout_s": timeout,
        }
    )
    output = ROOT / spec["output"] if spec["output"] else None
    try:
        rec = jobrun.run(
            cmd,
            ROOT,
            run_dir / "stdout.txt",
            run_dir / "stderr.txt",
            env=env_run,
            cpu_limit_s=allowance,
            write_limit_bytes=disk_allowance,
            timeout_s=timeout,
        )
    except BaseException as error:
        _append(
            {
                "event": "after",
                "seq": seq,
                "utc": _now(),
                "exit_code": None,
                "job_cpu_s": None,
                "failure": f"{type(error).__name__}: {error}",
                **_summary(run_dir),
                "outputs": {spec["output"]: _sha(output)} if output and output.is_file() else {},
            }
        )
        raise
    overrun = rec["cpu_s"] is not None and rec["cpu_s"] > allowance
    outputs = {spec["output"]: _sha(output)} if output is not None and output.is_file() else {}
    _append(
        {
            "event": "after",
            "seq": seq,
            "utc": _now(),
            "exit_code": rec["exit_code"],
            "wall_s": rec["wall_s"],
            "job_cpu_s": rec["cpu_s"],
            "job_write_bytes": rec.get("write_bytes"),
            "job_processes": rec.get("processes"),
            "stopped": rec["stopped"],
            "leftover_processes_ended": rec.get("leftover_processes_ended"),
            "overrun": overrun,
            **_summary(run_dir),
            "outputs": outputs,
        }
    )
    print(
        json.dumps(
            {
                "seq": seq,
                "exit_code": rec["exit_code"],
                "wall_s": rec["wall_s"],
                "job_cpu_s": rec["cpu_s"],
                "stopped": rec["stopped"],
                "overrun": overrun,
                "workers": workers,
            }
        )
    )
    ok = (
        rec["exit_code"] == 0
        and not rec["stopped"]
        and not overrun
        and not rec.get("leftover_processes_ended")
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
