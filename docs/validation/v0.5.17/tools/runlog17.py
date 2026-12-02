"""The v0.5.17 run log and launcher (the charter, sections 8 and 10), adapted from v0.5.16's.

    runlog17.py --attempt <id> "<question, choices and the cases computed>"

**The chain** (D1 record, revision 2, section 6): each attempt id is bound to one command and one
output (``CHAIN``); an id outside it, or already in the log, is refused. Its prerequisites must have
ended with exit 0, not stopped, no overrun and no leftover process, with their canonical outputs
recorded and unchanged, and with the same executed files' SHA-256 and environment as the launch
now (one frozen tool set for the whole chain); numpy and scipy must be the versions locked in
``uv.lock``; the files an attempt reads (for ``seeds-2``, the prior seed sources) must equal their
committed blobs at ``HEAD``; the pool file must be absent before the check and match the committed
check's ``pool_sha256`` after it. A binding attempt also needs a clean tree (``git
diff HEAD`` empty, no untracked file under ``docs/validation/v0.5.17``) at a ``HEAD`` that is both
``origin/main`` and the remote's ``refs/heads/main`` read by ``git ls-remote`` before the launch.

Every command runs in a Windows job object (``docs/validation/v0.5.12/tools/jobrun.py``): created
suspended and assigned before it starts, processors 8 to 31 and BelowNormal priority for the whole
tree, kill on close, the tree's CPU (user + kernel, terminated processes included) measured by the
job, and the job terminated when the tree's CPU would pass the attempt's allowance or at the
30-minute timeout.

**The cap** (the charter, section 8): 3 CPU-h for the phase. The allowance of an attempt is what
remains, from the CPU the earlier ``after`` lines record (``job_cpu_s``), less a headroom of
``HEADROOM_S`` for the meter's one-second poll; a run whose CPU passes its allowance is recorded as
an overrun. An earlier ``after`` line with no CPU figure, or a ``before`` line with no ``after``
line, refuses every later launch. **The planning stop:** before ``d17-derive``, the CPU used plus
the forecast from ``selftest-timing-1`` (its projected worker CPU and ``balance()`` CPU for the
derivation and the verification, two runs' fixed overhead measured as the timing run's job CPU less
its worker and ``balance()`` CPU, all times ``FORECAST_MARGIN``) must not pass 80 % of the cap.

The ``before`` line records the SHA-256 of every file executed (``docs/validation/v0.5.17/tools``,
v0.5.16's ``d2_sim.py`` and ``seeds.py``, F1's and the synthetic sector's sources, ``jobrun.py``),
the tree of ``src``, ``uv.lock``, the interpreter and the numpy and scipy versions. Output goes to
``.cache/v0517/runs/<seq>/``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOG = ROOT / "docs/validation/v0.5.17/run-log.jsonl"
RUNS = ROOT / ".cache/v0517/runs"
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.12/tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jobrun  # noqa: E402
import seeds17  # noqa: E402

PHASE_CAP_S = 3 * 3600.0
PLANNING_SHARE = 0.80
HEADROOM_S = 120.0
FORECAST_MARGIN = 1.25
TIMEOUT_S = 1800.0
EXECUTED = [
    "docs/validation/v0.5.16/tools/d2_sim.py",
    "docs/validation/v0.5.16/tools/seeds.py",
    "docs/validation/v0.5.12/tools/jobrun.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/synthetic.py",
]
SIM = "docs/validation/v0.5.17/tools/sim17.py"
SEEDS = "docs/validation/v0.5.17/tools/seeds17.py"
RES = "docs/validation/v0.5.17/results"
CHECK, DERIVE, VERIFY = f"{RES}/check.json", f"{RES}/derive.json", f"{RES}/verify.json"
SEED_CHECK = "docs/validation/v0.5.17/seed-check-2.json"
POOL = ".cache/v0517/pool.npz"
CHAIN = {
    "seeds-2": {"argv": [SEEDS, "check", SEED_CHECK], "output": SEED_CHECK, "binding": False,
                "after": [], "reads": list(seeds17.PRIOR_FILES), "pool": None},
    "selftest-toy-2": {"argv": [SIM, "selftest", "toy-2"], "output": None, "binding": False,
                       "after": ["seeds-2"], "reads": [], "pool": None},
    "d17-check": {"argv": [SIM, "check", CHECK], "output": CHECK, "binding": True,
                  "after": ["seeds-2", "selftest-toy-2"], "reads": [], "pool": "absent"},
    "selftest-timing-1": {"argv": [SIM, "timing", "timing-1", CHECK], "output": None,
                          "binding": False, "after": ["d17-check"], "reads": [CHECK],
                          "pool": "checked"},
    "d17-derive": {"argv": [SIM, "derive", CHECK, DERIVE], "output": DERIVE, "binding": True,
                   "after": ["d17-check", "selftest-timing-1"], "reads": [CHECK],
                   "forecast": "selftest-timing-1", "pool": "checked"},
    "d17-verify": {"argv": [SIM, "verify", CHECK, DERIVE, VERIFY], "output": VERIFY,
                   "binding": True, "after": ["d17-check", "d17-derive"],
                   "reads": [CHECK, DERIVE], "pool": "checked"},
}  # fmt: skip
LOCKED = ("numpy", "scipy")


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _entries() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines() if x.strip()]


def _append(entry: dict) -> None:
    with LOG.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def _git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _executed_shas() -> dict:
    files = sorted((ROOT / "docs/validation/v0.5.17/tools").glob("*.py"))
    files += [ROOT / p for p in EXECUTED]
    return {f.relative_to(ROOT).as_posix(): _sha(f) for f in files}


def _environment() -> dict:
    return {"python": sys.version, "executable": Path(sys.executable).as_posix(),
            "numpy": metadata.version("numpy"), "scipy": metadata.version("scipy"),
            "uv_lock_sha256": _sha(ROOT / "uv.lock"),
            "src_tree": _git("rev-parse", "HEAD:src").decode().strip()}  # fmt: skip


def _locked_version(name: str) -> str | None:
    lines = (ROOT / "uv.lock").read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines[:-1]):
        if line == f'name = "{name}"' and lines[i + 1].startswith("version = "):
            return lines[i + 1].split('"')[1]
    return None


def _cpu_used(entries: list[dict]) -> tuple[float, str | None]:
    before = {e["seq"]: e for e in entries if e.get("event") == "before"}
    after = {e["seq"]: e for e in entries if e.get("event") == "after"}
    used = 0.0
    for seq in before:
        a = after.get(seq)
        if a is None:
            return used, f"seq {seq} has no after line"
        if a.get("job_cpu_s") is None:
            return used, f"seq {seq} has no CPU figure"
        used += float(a["job_cpu_s"])
    return used, None


def _outputs(output: Path | None) -> dict:
    files = {}
    if output is not None and output.is_file():
        files[output.relative_to(ROOT).as_posix()] = _sha(output)
    return files


def _summary(run_dir: Path) -> dict:
    raw = (run_dir / "stdout.txt").read_bytes() if (run_dir / "stdout.txt").is_file() else b""
    last = None
    for line in raw.decode("utf-8", "replace").splitlines():
        if line.startswith("{"):
            try:
                last = json.loads(line)
            except ValueError:
                pass
    return {"stdout_bytes": len(raw), "stdout_sha256": hashlib.sha256(raw).hexdigest(),
            "summary": last}  # fmt: skip


def _succeeded(entries: list[dict], attempt: str) -> dict | None:
    """The after line of the attempt's launch if it ended with exit 0, not stopped, no overrun."""
    seqs = [e["seq"] for e in entries if e.get("event") == "before" and e.get("attempt") == attempt]
    if len(seqs) != 1:
        return None
    after = [e for e in entries if e.get("event") == "after" and e.get("seq") == seqs[0]]
    if len(after) != 1:
        return None
    a = after[0]
    if (
        a.get("exit_code") != 0
        or a.get("stopped")
        or a.get("overrun")
        or a.get("leftover_processes_ended")
    ):
        return None
    return a


def _forecast(entries: list[dict], timing: str) -> tuple[float | None, dict]:
    a = _succeeded(entries, timing)
    s = (a or {}).get("summary") or {}
    keys = ("derive_worker_projection_s", "derive_balance_projection_s",
            "verify_worker_projection_s", "per_batch_cpu", "balance_cpu")  # fmt: skip
    if a is None or any(k not in s for k in keys):
        return None, {"error": f"no usable summary of {timing}"}
    measured = sum(s["per_batch_cpu"].values()) + sum(s["balance_cpu"].values())
    overhead = max(float(a["job_cpu_s"]) - measured, 0.0)
    raw = (s["derive_worker_projection_s"] + s["derive_balance_projection_s"]
           + s["verify_worker_projection_s"] + 2 * overhead)  # fmt: skip
    detail = {"timing_job_cpu_s": a["job_cpu_s"], "timing_measured_s": measured,
              "overhead_per_run_s": overhead, "raw_s": raw, "margin": FORECAST_MARGIN,
              "forecast_s": FORECAST_MARGIN * raw}  # fmt: skip
    return FORECAST_MARGIN * raw, detail


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempt", required=True)
    ap.add_argument("question")
    a = ap.parse_args()
    spec = CHAIN.get(a.attempt)
    if spec is None:
        refusal = {"refused": [f"attempt {a.attempt} is not in the chain"]}
        print(json.dumps(refusal), file=sys.stderr)
        return 2
    cmd = [sys.executable, *spec["argv"]]
    output = ROOT / spec["output"] if spec["output"] else None
    entries = _entries()
    problems = []
    if output is not None and output.exists():
        problems.append(f"the output exists: {spec['output']}")
    if any(e.get("attempt") == a.attempt for e in entries if e.get("event") == "before"):
        problems.append(f"attempt {a.attempt} is already in the log")
    used, unknown = _cpu_used(entries)
    if unknown:
        problems.append(f"the phase's CPU is unknown: {unknown}")
    allowance = PHASE_CAP_S - used - HEADROOM_S
    if allowance <= 0:
        problems.append("the cap is reached")
    executed = _executed_shas()
    env = _environment()
    for name in LOCKED:
        if env[name] != _locked_version(name):
            problems.append(f"{name} {env[name]} is not the version locked in uv.lock")
    for prior in spec["after"]:
        rec = _succeeded(entries, prior)
        if rec is None:
            problems.append(f"prerequisite {prior}: no single successful launch")
            continue
        launched = [e for e in entries if e.get("event") == "before" and e.get("attempt") == prior]
        if launched[0].get("executed_sha256") != executed:
            problems.append(f"prerequisite {prior}: it ran other executed files than these")
        if launched[0].get("environment") != env:
            problems.append(f"prerequisite {prior}: it ran in another environment")
        out_p = CHAIN[prior]["output"]
        if out_p and out_p not in rec.get("outputs", {}):
            problems.append(f"prerequisite {prior}: its output {out_p} is not in its record")
        for path, sha in rec.get("outputs", {}).items():
            if not (ROOT / path).is_file() or _sha(ROOT / path) != sha:
                problems.append(f"prerequisite {prior}: {path} differs from its record")
    head = _git("rev-parse", "HEAD").decode().strip()
    for path in spec["reads"]:
        try:
            blob = _git("show", f"HEAD:{path}")
        except subprocess.CalledProcessError:
            blob = None
        if blob is None or not (ROOT / path).is_file() or (ROOT / path).read_bytes() != blob:
            problems.append(f"{path} is not the committed blob at HEAD")
    pool = ROOT / POOL
    if spec["pool"] == "absent" and pool.exists():
        problems.append(f"{POOL} exists before the check")
    if spec["pool"] == "checked":
        try:
            want = json.loads(_git("show", f"HEAD:{CHECK}"))["pool_sha256"]
        except (subprocess.CalledProcessError, ValueError, KeyError):
            want = None
        if want is None or not pool.is_file() or _sha(pool) != want:
            problems.append(f"{POOL} does not match the committed check's pool_sha256")
    patch = _git("diff", "HEAD", "--binary")
    remote = None
    if spec["binding"]:
        untracked = _git("ls-files", "--others", "--exclude-standard",
                         "docs/validation/v0.5.17").decode().strip()  # fmt: skip
        if patch or untracked:
            problems.append("binding: the tree is not clean")
        if head != _git("rev-parse", "origin/main").decode().strip():
            problems.append("binding: HEAD is not origin/main")
        remote = _git("ls-remote", "origin", "refs/heads/main").decode().split()[:1]
        remote = remote[0] if remote else None
        if remote != head:
            problems.append("binding: HEAD is not the remote's main (ls-remote)")
    forecast = None
    if spec.get("forecast"):
        fc, forecast = _forecast(entries, spec["forecast"])
        if fc is None:
            problems.append(forecast["error"])
        elif used + fc > PLANNING_SHARE * PHASE_CAP_S:
            problems.append(f"planning stop: used {used:.0f} s + forecast {fc:.0f} s passes "
                            f"{PLANNING_SHARE:.0%} of the cap; ask for a cap raise")  # fmt: skip
    if problems:
        print(json.dumps({"refused": problems, "forecast": forecast}), file=sys.stderr)
        return 2
    seq = sum(1 for e in entries if e.get("event") == "before") + 1
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=False)
    _append({"event": "before", "seq": seq, "utc": _now(), "attempt": a.attempt,
             "binding": spec["binding"], "after": spec["after"], "reads": spec["reads"],
             "question": a.question, "argv": cmd, "output": spec["output"], "head": head,
             "remote_main": remote, "patch_sha256": hashlib.sha256(patch).hexdigest(),
             "patch_bytes": len(patch), "executed_sha256": executed,
             "environment": env, "forecast": forecast,
             "cpu_used_before_s": round(used, 3), "headroom_s": HEADROOM_S,
             "allowance_s": round(allowance, 3)})  # fmt: skip
    try:
        rec = jobrun.run(cmd, ROOT, run_dir / "stdout.txt", run_dir / "stderr.txt",
                         cpu_limit_s=allowance, timeout_s=TIMEOUT_S)  # fmt: skip
    except BaseException as error:
        _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": None,
                 "job_cpu_s": None, "failure": f"{type(error).__name__}: {error}",
                 **_summary(run_dir), "outputs": _outputs(output)})  # fmt: skip
        raise
    overrun = rec["cpu_s"] is not None and rec["cpu_s"] > allowance
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": rec["exit_code"],
             "wall_s": rec["wall_s"], "job_cpu_s": rec["cpu_s"],
             "job_processes": rec.get("processes"), "stopped": rec["stopped"],
             "leftover_processes_ended": rec.get("leftover_processes_ended"),
             "overrun": overrun, **_summary(run_dir), "outputs": _outputs(output)})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": rec["exit_code"], "wall_s": rec["wall_s"],
                      "job_cpu_s": rec["cpu_s"], "stopped": rec["stopped"],
                      "overrun": overrun}))  # fmt: skip
    ok = (rec["exit_code"] == 0 and not rec["stopped"] and not overrun
          and not rec.get("leftover_processes_ended"))  # fmt: skip
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
