"""The v0.5.16 run log and launcher (the charter, sections 8 and 10; Process diet 2, item 4).

    runlog.py --attempt <id> [--binding] [--needs <attempt>=<path>] "<question and choices>" \
        <output> -- <command> [args...]

Every command runs in a Windows job object (``docs/validation/v0.5.12/tools/jobrun.py``): created
suspended and assigned before it starts, processors 8 to 31 and BelowNormal priority for the
whole tree, kill on close, the tree's CPU (user + kernel, terminated processes included) measured
by the job, and the job terminated when the tree's CPU would pass the attempt's allowance or at the
30-minute timeout.

**The caps** (the charter, section 8): the phase 4 CPU-h; D2 (attempts ``d2-*``) 3 CPU-h; D3
(``d3-*``) 0.5 CPU-h. The allowance of an attempt is the smallest remaining of the caps that apply,
from the CPU the earlier ``after`` lines record (``job_cpu_s``; for the two entries logged before
this launcher, the tool's own report). An earlier ``after`` line with no CPU figure, or a
``before`` line with no ``after`` line, refuses every later launch: the phase's consumption is
then unknown (a stop).

**Attempts:** ``--attempt`` names it; an id already in the log is refused (one launched attempt per
id). ``--binding`` also requires a clean tree (``git diff HEAD`` empty, no untracked file under
``docs/validation/v0.5.16/tools``) at a ``HEAD`` equal to ``origin/main`` (pushed), and
``--needs a=path`` requires that attempt ``a`` ended with exit 0 and recorded ``path`` with the
SHA-256 the file has now. The output path must not exist.

Before the command: one ``before`` line (machine UTC time, sequence, attempt, question and
choices, command, ``HEAD``, the SHA-256 of ``git diff HEAD --binary``, this tool's SHA-256, the
allowance). After it: one ``after`` line (exit code, wall time, the job's CPU and process count,
why it was stopped if it was, the captured stdout's SHA-256 and size, the last JSON object it
printed, the SHA-256 of each output file). A launcher error is logged as an ``after`` line with
``failure``. Output goes to ``.cache/v0516/runs/<seq>/``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LOG = ROOT / "docs/validation/v0.5.16/run-log.jsonl"
RUNS = ROOT / ".cache/v0516/runs"
sys.path.insert(0, str(ROOT / "docs/validation/v0.5.12/tools"))
import jobrun  # noqa: E402

PHASE_CAP_S, D2_CAP_S, D3_CAP_S = 4 * 3600.0, 3 * 3600.0, 0.5 * 3600.0
TIMEOUT_S = 1800.0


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


def _cpu_used(entries: list[dict]) -> tuple[dict[str, float], str | None]:
    """CPU seconds by step, or the reason the consumption is unknown."""
    before = {e["seq"]: e for e in entries if e.get("event") == "before"}
    after = {e["seq"]: e for e in entries if e.get("event") == "after"}
    used = {"phase": 0.0, "d2": 0.0, "d3": 0.0}
    for seq, b in before.items():
        a = after.get(seq)
        if a is None:
            return used, f"seq {seq} has no after line"
        cpu = a.get("job_cpu_s")
        if cpu is None:
            cpu = (a.get("summary") or {}).get("cpu_seconds")
        if cpu is None:
            return used, f"seq {seq} has no CPU figure"
        used["phase"] += float(cpu)
        step = str(b.get("attempt") or "")[:2]
        if step in ("d2", "d3"):
            used[step] += float(cpu)
    return used, None


def _outputs(output: Path) -> dict:
    files = {}
    if output.is_file():
        files[output.relative_to(ROOT).as_posix()] = _sha(output)
    elif output.is_dir():
        for p in sorted(output.rglob("*")):
            if p.is_file():
                files[p.relative_to(ROOT).as_posix()] = _sha(p)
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempt", required=True)
    ap.add_argument("--binding", action="store_true")
    ap.add_argument("--needs", action="append", default=[])
    ap.add_argument("question")
    ap.add_argument("output")
    ap.add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.rest[1:] if a.rest and a.rest[0] == "--" else a.rest  # argparse may drop the "--"
    if not cmd:
        print("usage: ... <question> <output> -- <command> [args...]", file=sys.stderr)
        return 2
    if cmd[0] == "{python}":
        cmd = [sys.executable, *cmd[1:]]
    output = ROOT / a.output
    entries = _entries()
    problems = []
    if output.exists():
        problems.append(f"the output exists: {a.output}")
    if any(e.get("attempt") == a.attempt for e in entries if e.get("event") == "before"):
        problems.append(f"attempt {a.attempt} is already in the log")
    used, unknown = _cpu_used(entries)
    if unknown:
        problems.append(f"the phase's CPU is unknown: {unknown}")
    caps = [PHASE_CAP_S - used["phase"]]
    if a.attempt.startswith("d2"):
        caps.append(D2_CAP_S - used["d2"])
    if a.attempt.startswith("d3"):
        caps.append(D3_CAP_S - used["d3"])
    allowance = min(caps)
    if allowance <= 0:
        problems.append("a cap is reached")
    head = _git("rev-parse", "HEAD").decode().strip()
    patch = _git("diff", "HEAD", "--binary")
    if a.binding:
        untracked = _git("ls-files", "--others", "--exclude-standard",
                         "docs/validation/v0.5.16/tools").decode().strip()  # fmt: skip
        if patch or untracked:
            problems.append("binding: the tree is not clean")
        if head != _git("rev-parse", "origin/main").decode().strip():
            problems.append("binding: HEAD is not origin/main")
    for need in a.needs:
        att, _, path = need.partition("=")
        p = ROOT / path
        seqs = [e["seq"] for e in entries if e.get("event") == "before" and e.get("attempt") == att]
        ok_after = [e for e in entries if e.get("event") == "after" and e.get("seq") in seqs
                    and e.get("exit_code") == 0]  # fmt: skip
        rec = ok_after[0]["outputs"].get(path) if ok_after else None
        if rec is None or not p.is_file() or _sha(p) != rec:
            problems.append(f"needs {att}={path}: no matching successful record")
    if problems:
        print(json.dumps({"refused": problems}), file=sys.stderr)
        return 2
    seq = sum(1 for e in entries if e.get("event") == "before") + 1
    run_dir = RUNS / f"{seq:04d}"
    run_dir.mkdir(parents=True, exist_ok=False)
    _append({"event": "before", "seq": seq, "utc": _now(), "attempt": a.attempt,
             "binding": a.binding, "needs": a.needs, "question": a.question, "argv": cmd,
             "output": a.output, "head": head,
             "patch_sha256": hashlib.sha256(patch).hexdigest(), "patch_bytes": len(patch),
             "tool_sha256": _sha(Path(__file__)), "jobrun_sha256": _sha(Path(jobrun.__file__)),
             "cpu_used_before_s": used, "allowance_s": round(allowance, 3)})  # fmt: skip
    try:
        rec = jobrun.run(cmd, ROOT, run_dir / "stdout.txt", run_dir / "stderr.txt",
                         cpu_limit_s=allowance, timeout_s=TIMEOUT_S)  # fmt: skip
    except BaseException as error:
        _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": None,
                 "job_cpu_s": None, "failure": f"{type(error).__name__}: {error}",
                 **_summary(run_dir), "outputs": _outputs(output)})  # fmt: skip
        raise
    _append({"event": "after", "seq": seq, "utc": _now(), "exit_code": rec["exit_code"],
             "wall_s": rec["wall_s"], "job_cpu_s": rec["cpu_s"],
             "job_processes": rec.get("processes"), "stopped": rec["stopped"],
             **_summary(run_dir), "outputs": _outputs(output)})  # fmt: skip
    print(json.dumps({"seq": seq, "exit_code": rec["exit_code"], "wall_s": rec["wall_s"],
                      "job_cpu_s": rec["cpu_s"], "stopped": rec["stopped"]}))  # fmt: skip
    return 0 if rec["exit_code"] == 0 and not rec["stopped"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
