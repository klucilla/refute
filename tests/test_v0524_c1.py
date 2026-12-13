"""v0.5.24 (C1 only, second attempt): the revalidation's signs (charter, section 3, the R3-6/G-1
row; lock-spec, section 3). Offline synthetic fixtures only; no network."""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "calibration" / "v0.5.24"
NAMES = ("check_rows",)


@pytest.fixture
def mods(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)  # the bundle must hold no bytecode
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE / "revalidation"))
    loaded = {name: importlib.import_module(name) for name in NAMES}
    yield loaded
    for name in NAMES:
        sys.modules.pop(name, None)


# ------------------------------------------------------------------ the revalidation's signs

HEADER = "id,check_line,page,printed_form,expr,scale,predicate,printed_value,note\n"
# C1-33 as block GA's manifest has it, and its script line with the literal 8e-5
C1_33 = (
    "1,1,The expected number of such stars within 114′′ of A is 8 × 10^−5,NEVER_READ,1,sig:1,8e-05,"
)
SCRIPT_33 = 'check("expected", 8e-5, x)\n'
LEAD = "===== PAGE 1 =====\nThe expected number of such stars within 114′′ of A is "


def _revalidate(tmp_path, mods, pages: str, rows: dict, script: str) -> tuple[int, list[str]]:
    (tmp_path / "pages.txt").write_text(pages, encoding="utf-8")
    body = "".join(f"{k},{v}\n" for k, v in rows.items())
    (tmp_path / "m.csv").write_text(HEADER + body, encoding="utf-8")
    (tmp_path / "s.py").write_text(script, encoding="utf-8")
    args = [str(tmp_path / n) for n in ("pages.txt", "m.csv", "s.py", "out.csv")]
    code = mods["check_rows"].main(args)
    with open(tmp_path / "out.csv", encoding="utf-8", newline="") as f:
        out = list(csv.DictReader(f))
    return code, [r["id"] + ":" + r["outcome"] for r in out]


@pytest.mark.parametrize(
    "page",
    [
        "8 × 10⁵\n",  # the superscript exponent with no minus sign
        "8 × 10\n5\n",  # the exponent on its own line, no minus sign
        "8 × 105\n",
    ],
)
def test_c1_33_without_its_minus_on_the_page_is_unresolved(tmp_path, mods, page):
    """G-1/R3-6: the v0.5.23 revalidation dropped every minus sign, so the printed 8 × 10^−5 of
    C1-33 matched a page reading 8 × 10⁵. The manifest and the script literal are right; the
    page lacks the minus: the row must be unresolved."""
    code, rows = _revalidate(tmp_path, mods, LEAD + page, {"C1-33": C1_33}, SCRIPT_33)
    assert (code, rows) == (1, ["C1-33:unresolved"])


@pytest.mark.parametrize(
    "page",
    [
        "8 × 10−5\n",  # U+2212
        "8 × 10⁻⁵\n",  # superscript minus and digit
        "8 × 10\n−5\n",  # the exponent on its own line, as the extractor writes a raised run
        "8 × 10 -5\n",  # a hyphen-minus after a space
        "8×10^−5\n",
    ],
)
def test_c1_33_with_its_minus_on_the_page_is_unchanged(tmp_path, mods, page):
    """The positive control: the same row on a page whose exponent keeps its minus sign."""
    code, rows = _revalidate(tmp_path, mods, LEAD + page, {"C1-33": C1_33}, SCRIPT_33)
    assert (code, rows) == (0, ["C1-33:unchanged"])


def test_a_positive_exponent_does_not_match_a_negative_one(tmp_path, mods):
    """C1-43's form (5×10^35) against a page whose exponent is negative."""
    row = "1,1,the quantity GM1M2/s is about 5×10^35 J,NEVER_READ,1,sig:1,5e+35,"
    script = 'check("e", 5e35, x)\n'
    page = "===== PAGE 1 =====\nthe quantity GM1M2/s is about 5×10−35 J\n"
    code, rows = _revalidate(tmp_path, mods, page, {"C1-43": row}, script)
    assert (code, rows) == (1, ["C1-43:unresolved"])


def test_an_unsigned_value_is_not_found_inside_a_signed_number(tmp_path, mods):
    """The manifest says 5; the excerpt prints −5: the 5 after a minus sign is not the value."""
    row = "1,1,a shift of −5 units,NEVER_READ,1,exact,5,"
    page = "===== PAGE 1 =====\na shift of −5 units\n"
    code, rows = _revalidate(tmp_path, mods, page, {"C1-90": row}, 'check("s", 5, x)\n')
    assert (code, rows) == (1, ["C1-90:unresolved"])


@pytest.mark.parametrize(
    "excerpt, page",
    [
        ("the seven-star group of 7", "the seven-\nstar group of 7"),  # a hyphenated word broken
        ("the quadrature sum of 7", "the quad-\nrature sum of 7"),  # a hyphen added at a break
        ("TYC 7188-1606-1 has 7 stars", "TYC 7188-\n1606-1 has 7 stars"),  # digits after hyphens
        ("within 3 km s−1 of 7 stars", "within 3 km s−1 of 7 stars"),  # a unit's exponent
    ],
)
def test_hyphens_and_line_breaks_still_match(tmp_path, mods, excerpt, page):
    """Only a dash right before a digit is a sign; other hyphens and line breaks are dropped on
    both sides, as before, so a word hyphenated at a line end still matches."""
    row = f"1,1,{excerpt},NEVER_READ,1,exact,7,"
    code, rows = _revalidate(
        tmp_path, mods, f"===== PAGE 1 =====\n{page}\n", {"C1-91": row}, 'check("n", 7, x)\n'
    )
    assert (code, rows) == (0, ["C1-91:unchanged"])


@pytest.mark.parametrize(
    "page",
    [
        "8 × 10⁻⁵⁰\n",  # the printed exponent is −50, not −5
        "8 × 10−50 stars\n",
        "8 × 10⁻⁵.3\n",  # a decimal continues the number
    ],
)
def test_b8_a_number_continuing_past_the_excerpts_end_is_unresolved(tmp_path, mods, page):
    """B8 (lock-spec round 1; DECIDE-V0524-R1, item 2): the excerpt ends on a digit, and the page
    continues that number; the substring match accepted it."""
    code, rows = _revalidate(tmp_path, mods, LEAD + page, {"C1-33": C1_33}, SCRIPT_33)
    assert (code, rows) == (1, ["C1-33:unresolved"])


@pytest.mark.parametrize("page", ["17 stars in the group\n", "0.7 stars in the group\n"])
def test_b8_a_number_continuing_before_the_excerpts_start_is_unresolved(tmp_path, mods, page):
    """B8: the excerpt begins on a digit, and the page's number begins earlier."""
    row = "1,1,7 stars in the group,NEVER_READ,1,exact,7,"
    code, rows = _revalidate(
        tmp_path, mods, f"===== PAGE 1 =====\n{page}", {"C1-92": row}, 'check("n", 7, x)\n'
    )
    assert (code, rows) == (1, ["C1-92:unresolved"])


@pytest.mark.parametrize(
    "page",
    [
        "8 × 10⁻⁵.\n",  # a full stop ends the sentence
        "8 × 10⁻⁵ (Table 2)\n",
        "8 × 10⁻⁵\n50 stars\n",  # the next number on the next line is another number
        "8 × 10⁻⁵ 50 stars\n",  # and after a space
    ],
)
def test_b8_controls_a_separate_number_or_a_full_stop_still_match(tmp_path, mods, page):
    code, rows = _revalidate(tmp_path, mods, LEAD + page, {"C1-33": C1_33}, SCRIPT_33)
    assert (code, rows) == (0, ["C1-33:unchanged"])


# ------------------------------------------------------------- the launcher (charter, section 4)

WINDOWS = pytest.mark.skipif(os.name != "nt", reason="the launcher uses a Windows Job Object")


@pytest.fixture
def launch(monkeypatch, tmp_path_factory):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.delitem(sys.modules, "launch", raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE))
    mod = importlib.import_module("launch")
    lock = tmp_path_factory.mktemp("lock") / "claim.lock.json"
    lock.write_text('{"synthetic": "lock"}\n', encoding="utf-8")
    monkeypatch.setattr(mod, "LOCK_FILE", lock, raising=False)  # a run needs a locked claim
    yield mod
    sys.modules.pop("launch", None)


def _first_cpu() -> int:
    """The lowest CPU this process may use (CI runners have fewer CPUs than the phase's CPU 8)."""
    if os.name != "nt":
        return 0
    import ctypes

    proc, system = ctypes.c_size_t(), ctypes.c_size_t()
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    k32.GetProcessAffinityMask(
        ctypes.c_void_p(k32.GetCurrentProcess()), ctypes.byref(proc), ctypes.byref(system)
    )
    mask = proc.value
    return (mask & -mask).bit_length() - 1


def _run(launch, tmp_path, exec_id, code, step="inputs-check", **kw):
    """One execution of a synthetic child through the launcher, in a temporary log and phase."""
    kw.setdefault("cpu", _first_cpu())
    return launch.launch(
        step,
        exec_id,
        "a synthetic question",
        kw.pop("inputs", []),
        [],
        log=tmp_path / "run-log.jsonl",
        phase=tmp_path / "phase",
        cmd=[sys.executable, "-I", "-B", "-c", code],
        **kw,
    )


def _log(tmp_path) -> list[dict]:
    path = tmp_path / "run-log.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def test_the_inner_command_is_exactly_the_venv_python_isolated(launch):
    """R3-8: the launcher builds exactly ``.venv\\Scripts\\python.exe -I -B <entry> <args>``."""
    cmd = launch.command("revalidation", ["--pins", "p"])
    assert cmd == [
        str(ROOT / ".venv" / "Scripts" / "python.exe"),
        "-I",
        "-B",
        str(BUNDLE / "revalidation" / "revalidate.py"),
        "--pins",
        "p",
    ]
    assert {k: v[0] for k, v in launch.ENTRY_POINTS.items()} == {
        "inputs-check": "inputs.py",
        "revalidation": "revalidation/revalidate.py",
        "run": "compare/run_c1.py",
    }


def test_a_torn_run_log_is_kept_and_blocks_the_next_launch(launch, tmp_path):
    """R3-4: a torn tail is kept byte for byte and refuses the next start; nothing runs."""
    log = tmp_path / "run-log.jsonl"
    torn = b'{"kind": "before", "id": "check-1"}\n{"kind": "aft'
    log.write_bytes(torn)
    assert _run(launch, tmp_path, "check-2", "pass") == 3
    assert log.read_bytes() == torn
    assert not (tmp_path / "phase" / "check-2").exists()


def test_an_execution_not_yet_counted_blocks_the_next(launch, tmp_path):
    log = tmp_path / "run-log.jsonl"
    log.write_text('{"id": "check-1", "kind": "before", "step_kind": "check"}\n', encoding="utf-8")
    assert _run(launch, tmp_path, "check-2", "pass") == 3


@pytest.mark.parametrize(
    "inputs",
    [
        [Path("\\\\server\\share\\repo")],  # a UNC path
        [Path("//server/share/tyc7188.pdf")],
    ],
)
def test_a_non_local_input_is_refused_before_launch(launch, tmp_path, inputs):
    """R3-7: a UNC input is refused before anything runs or is appended."""
    assert _run(launch, tmp_path, "check-1", "pass", inputs=inputs) == 3
    assert not (tmp_path / "run-log.jsonl").exists()


def test_a_remote_alternate_object_path_is_refused(launch, tmp_path):
    repo = tmp_path / "repo.git"
    (repo / "objects" / "info").mkdir(parents=True)
    (repo / "objects" / "info" / "alternates").write_text(
        "\\\\server\\share\\objects\n", encoding="utf-8"
    )
    assert _run(launch, tmp_path, "check-1", "pass", inputs=[repo]) == 3


@WINDOWS
def test_b4_a_local_alternate_is_refused_too(launch, tmp_path):
    """B4: a local alternate can name a UNC one in turn; the object store must be self-contained."""
    repo = tmp_path / "repo.git"
    (repo / "objects" / "info").mkdir(parents=True)
    other = tmp_path / "other"
    other.mkdir()
    (repo / "objects" / "info" / "alternates").write_text(str(other) + "\n", encoding="utf-8")
    assert _run(launch, tmp_path, "check-1", "pass", inputs=[repo], limit_s=2) == 3
    assert not (tmp_path / "run-log.jsonl").exists()


def test_b4_inherited_git_object_overrides_never_reach_the_child(launch, tmp_path, monkeypatch):
    """B4: inherited Git variables can select an object store outside the checked paths."""
    for key in ("GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_DIR"):
        monkeypatch.setenv(key, str(tmp_path))
    env = launch.child_env(tmp_path)
    assert not {"GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_DIR"} & set(env)
    assert env["GIT_NO_LAZY_FETCH"] == "1" and env["GIT_CONFIG_VALUE_0"] == "never"


def test_b4_the_checked_paths_come_from_the_entry_points_own_arguments(launch, tmp_path):
    repo, pdf = tmp_path / "repo", tmp_path / "p.pdf"
    repo.mkdir()
    pdf.write_bytes(b"%PDF")
    paths, repos = launch.entry_paths(["--repo", str(repo), "--pdf", str(pdf)])
    assert (paths, repos) == ([pdf], [repo])
    assert launch.entry_paths(["--repo", "repo"]) is None  # relative
    assert launch.entry_paths(["--other", str(repo)]) is None  # an option no entry point takes


@WINDOWS
def test_an_execution_is_counted_at_no_less_than_its_limit(launch, tmp_path):
    code = "open('out.txt', 'w').write('x')"
    pins = BUNDLE / "pins.json"
    assert _run(launch, tmp_path, "check-1", code, limit_s=2, inputs=[pins]) == 0
    record = _log(tmp_path)[0]["inputs"][0]
    assert record["sha256"] == hashlib.sha256(pins.read_bytes()).hexdigest()
    assert record["path"] == "calibration/v0.5.24/pins.json"
    before, after = _log(tmp_path)
    assert before["kind"] == "before" and before["limit_s"] == 2 and before["step_kind"] == "check"
    assert before["reserve_bytes"] == launch.DISK_RESERVE
    assert after["cause"] == "exited" and after["exit_code"] == 0 and not after["stop"]
    assert "out.txt" in after["files_sha256"] and after["folder_bytes"] > 0
    used = launch.usage(_log(tmp_path), tmp_path / "phase")
    assert used["check"] == 1 and used["cpu_seconds"] == 2.0
    assert used["disk_bytes"] == launch.DISK_RESERVE


def test_cpu_is_counted_at_the_largest_of_reservation_wall_and_job_time(launch, tmp_path):
    """B10: an execution whose measured user plus kernel time passes its reservation and its wall
    time is counted at that measured time."""
    before = {"kind": "before", "id": "c", "step_kind": "check", "limit_s": 300, "reserve_bytes": 1}
    after = {
        "kind": "after",
        "id": "c",
        "counted_wall_s": 10,
        "job_user_s": 290,
        "job_kernel_s": 20,
    }
    after["folder_bytes"] = 5
    assert launch.usage([before, after], tmp_path)["cpu_seconds"] == 310
    after.update(job_user_s=1, job_kernel_s=1, counted_wall_s=420)
    assert launch.usage([before, after], tmp_path)["cpu_seconds"] == 420
    after.update(counted_wall_s=2)
    assert launch.usage([before, after], tmp_path)["cpu_seconds"] == 300


def test_each_execution_is_ended_a_margin_before_its_reservation(launch):
    for step, (_entry, _kind, reserved) in launch.ENTRY_POINTS.items():
        assert reserved - launch.KILL_MARGIN_S >= 60, step
    assert launch.KILL_MARGIN_S == 60 and launch.TERMINATION_S == 30
    assert launch.RECORDS_BOUND == 64 * 1024


@WINDOWS
def test_the_caps_refuse_a_start(launch, tmp_path, monkeypatch):
    monkeypatch.setattr(launch, "CAPS", {**launch.CAPS, "check": 1})
    assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 0
    assert _run(launch, tmp_path, "check-2", "pass", limit_s=1) == 3  # a second check
    monkeypatch.setattr(launch, "CAPS", {**launch.CAPS, "check": 6, "cpu_seconds": 1.5})
    assert _run(launch, tmp_path, "check-3", "pass", limit_s=1) == 3  # 1 + 1 > 1.5
    monkeypatch.setattr(
        launch, "CAPS", {**launch.CAPS, "cpu_seconds": 3600, "disk_bytes": launch.DISK_RESERVE}
    )
    assert _run(launch, tmp_path, "check-4", "pass", limit_s=1) == 3  # the disk reservation
    assert len(_log(tmp_path)) == 2


@WINDOWS
def test_the_launcher_ends_a_job_at_its_wall_limit(launch, tmp_path):
    code = "import time; time.sleep(30)"
    assert _run(launch, tmp_path, "check-1", code, limit_s=10, kill_s=1) == 1
    after = _log(tmp_path)[-1]
    assert after["cause"] == "wall_limit" and 1 <= after["counted_wall_s"] < 10


@WINDOWS
def test_a_stalled_watchdog_still_ends_the_job_at_the_os_time_limit(launch, tmp_path):
    """B10: with the launcher's own kill disabled (a stalled watchdog), the operating system's
    user-time limit ends a CPU-bound job; user plus kernel time stays within the wall time."""
    code = "while True: pass"
    assert _run(launch, tmp_path, "check-1", code, limit_s=60, kill_s=1, kill=False) == 1
    after = _log(tmp_path)[-1]
    assert after["cause"] == "os_time_limit"
    # the system checks the limit periodically: block IE saw 7.5 s of user time at a 1 s limit
    assert 0.9 <= after["job_user_s"] < 30
    assert after["job_user_s"] + after["job_kernel_s"] <= after["counted_wall_s"] + 0.1


KERNEL_LOOP = "import os\nwhile True:\n    os.stat('.')\n"


@WINDOWS
def test_b1_the_guard_ends_a_kernel_heavy_job_with_the_launchers_kill_disabled(launch, tmp_path):
    """B1 (DECIDE-V0524-R1): with the launcher's kill disabled and a system time limit far away, a
    job that spends kernel time is ended by the guard at its deadline; its user plus kernel time
    stays within the wall time, and the wall time within the deadline plus the measured
    termination."""
    code = _run(launch, tmp_path, "check-1", KERNEL_LOOP, limit_s=4, kill_s=15, kill=False)
    after = _log(tmp_path)[-1]
    assert code == 1 and after["cause"] == "guard_limit" and not after["stop"], after
    assert after["exit_code"] == launch.GUARD_CODE
    assert 0 <= after["guard_termination_s"] < launch.TERMINATION_S
    assert after["counted_wall_s"] <= 4  # the guard's deadline plus its termination
    assert after["job_user_s"] + after["job_kernel_s"] <= after["counted_wall_s"] + 0.1
    assert after["job_kernel_s"] > 0


@WINDOWS
def test_a_job_with_a_child_is_ended_with_its_child(launch, tmp_path):
    """The kill covers every process of the job: a child started by the step goes too."""
    pidfile = tmp_path / "grandchild.pid"
    inner = f"import os, time; open({str(pidfile)!r}, 'w').write(str(os.getpid())); time.sleep(60)"
    code = (
        "import subprocess, sys, time; "
        f"subprocess.Popen([sys.executable, '-c', {inner!r}]); time.sleep(60)"
    )
    assert _run(launch, tmp_path, "check-1", code, limit_s=10, kill_s=2) == 1
    assert _log(tmp_path)[-1]["job_processes"] >= 2
    assert not _alive(int(pidfile.read_text()))


@WINDOWS
def test_a_killed_launcher_takes_its_job_with_it(launch, tmp_path):
    pidfile = tmp_path / "child.pid"
    child = f"import os, time; open({str(pidfile)!r}, 'w').write(str(os.getpid())); time.sleep(60)"
    script = (
        f"import sys; sys.path.insert(0, {str(BUNDLE)!r}); import launch; "
        f"sys.exit(launch.launch('inputs-check', 'check-1', 'q', [], [], "
        f"log=__import__('pathlib').Path({str(tmp_path / 'run-log.jsonl')!r}), "
        f"phase=__import__('pathlib').Path({str(tmp_path / 'phase')!r}), "
        f"cmd=[{sys.executable!r}, '-c', {child!r}], cpu={_first_cpu()}))"
    )
    launcher = subprocess.Popen([sys.executable, "-I", "-B", "-c", script])
    try:
        for _ in range(200):
            if pidfile.exists() and pidfile.read_text():
                break
            time.sleep(0.05)
        pid = int(pidfile.read_text())
        assert _alive(pid)
    finally:
        launcher.kill()  # this test's own launcher, by its handle
        launcher.wait()
    for _ in range(100):
        if not _alive(pid):
            break
        time.sleep(0.05)
    assert not _alive(pid)
    assert [e["kind"] for e in _log(tmp_path)] == ["before"]  # not counted: the next start waits
    assert _run(launch, tmp_path, "check-2", "pass") == 3
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    for _ in range(100):  # the guard ends the job when the launcher dies, then exits
        if launch.recover("check-1", log=log, phase=phase) == 0:  # counted at its full limit
            break
        time.sleep(0.05)
    after = _log(tmp_path)[-1]
    assert after["cause"] == "launcher_lost" and after["counted_wall_s"] == 300
    assert after["folder_bytes"] == launch.DISK_RESERVE
    assert launch.recover("check-1", log=log, phase=phase) == 3  # nothing left to recover
    assert _run(launch, tmp_path, "check-2", "pass", limit_s=2) == 0


@WINDOWS
def test_recovery_is_refused_while_the_recorded_process_lives(launch, tmp_path):
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    launch.append(log, {"kind": "before", "id": "check-1", "step_kind": "check", "limit_s": 300})
    (phase / "check-1").mkdir(parents=True)
    (phase / "check-1" / "job.pid").write_text(str(os.getpid()), encoding="ascii")
    assert launch.recover("check-1", log=log, phase=phase) == 3
    assert [e["kind"] for e in _log(tmp_path)] == ["before"]


def test_a_start_needs_the_free_space_it_reserves(launch, tmp_path, monkeypatch):
    usage = launch.shutil.disk_usage(tmp_path)
    monkeypatch.setattr(
        launch.shutil, "disk_usage", lambda _p: usage._replace(free=launch.DISK_RESERVE - 1)
    )
    assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 3
    assert not (tmp_path / "run-log.jsonl").exists()


@WINDOWS
def test_writing_past_the_reservation_is_a_stop(launch, tmp_path, monkeypatch):
    """B11: the folder's bytes after the job, copies included, are checked against the
    reservation; past it, the execution is a stop and every later start is refused."""
    monkeypatch.setattr(launch, "DISK_RESERVE", launch.RECORDS_BOUND + 1000)
    code = "open('big.bin', 'wb').write(b'x' * 600)"
    dest = tmp_path / "copied" / "big.bin"
    assert _run(launch, tmp_path, "check-1", code, limit_s=2, copies=[("big.bin", dest)]) == 4
    after = _log(tmp_path)[-1]
    assert after["stop"]
    assert not dest.exists()  # B2: refused by its size before any byte is written
    assert _run(launch, tmp_path, "check-2", "pass", limit_s=1) == 3


@WINDOWS
def test_b2_a_transient_write_past_the_reservation_is_a_stop(launch, tmp_path, monkeypatch):
    """B2, DECIDE-V0524-R1 item 1 (a): a file written and deleted before the job ends is counted
    by the system's count of bytes the job wrote; past the reservation it is a stop."""
    monkeypatch.setattr(launch, "DISK_RESERVE", launch.RECORDS_BOUND + 1_000_000)
    code = "import os; open('t.bin', 'wb').write(b'x' * 3_000_000); os.remove('t.bin')"
    assert _run(launch, tmp_path, "check-1", code, limit_s=5) == 4
    after = _log(tmp_path)[-1]
    assert after["job_write_bytes"] >= 3_000_000 and after["folder_bytes"] < 1_000_000
    assert "disk_over_reservation" in after["stop"]


@WINDOWS
def test_a_run_after_entry_is_sealed(launch, tmp_path):
    assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=1) == 0
    after = _log(tmp_path)[-1]
    assert set(after) == {"kind", "id", "sealed_sha256"}
    sealed = tmp_path / "phase" / "sealed" / "run-1" / "after.json"
    assert hashlib.sha256(sealed.read_bytes()).hexdigest() == after["sealed_sha256"]
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 3  # the run is not closed
    assert launch.close("run-1", tmp_path / "drive", log=log, phase=phase) == 0
    assert launch.usage(_log(tmp_path), phase)["run"] == 1
    sealed.write_text("{}", encoding="utf-8")  # a changed sealed record refuses the next start
    assert _run(launch, tmp_path, "check-2", "pass", limit_s=1) == 3


@WINDOWS
def test_b3_one_launcher_at_a_time(launch, tmp_path):
    """B3: two starts must not read the same log before either appends; a second launcher (or a
    recovery) is refused while another holds the phase's lock."""
    phase = tmp_path / "phase"
    phase.mkdir()
    holder = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-c",
            "import msvcrt, os, sys, time; "
            "fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT); "
            "msvcrt.locking(fd, msvcrt.LK_NBLCK, 1); print('locked', flush=True); time.sleep(60)",
            str(phase / "launcher.lock"),
        ],
        stdout=subprocess.PIPE,
    )
    try:
        assert holder.stdout.readline().strip() == b"locked"
        assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 3
        assert not (tmp_path / "run-log.jsonl").exists()
    finally:
        holder.kill()  # this test's own helper, by its handle
        holder.wait()
    # a virtual environment's python.exe starts the interpreter as a child, which keeps the file
    # lock for some milliseconds after the kill: wait until it is free
    import msvcrt

    for _ in range(500):
        fd = os.open(phase / "launcher.lock", os.O_RDWR)
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            break
        except OSError:
            time.sleep(0.01)
        finally:
            os.close(fd)
    else:
        pytest.fail("the killed helper still holds the lock after 500 tries")
    assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 0


def test_b3_recovery_completes_a_record_sealed_before_its_hash_was_appended(launch, tmp_path):
    """B3: the launcher was lost after writing the run's sealed after-entry, before appending its
    hash; recovery appends the hash of that record and never rewrites it."""
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    launch.append(
        log,
        {"kind": "before", "id": "run-1", "step_kind": "run", "limit_s": 900, "reserve_bytes": 1},
    )
    sealed = phase / "sealed" / "run-1" / "after.json"
    sealed.parent.mkdir(parents=True)
    body = {"kind": "after", "id": "run-1", "cause": "exited", "started": True, "stop": []}
    sealed.write_text(json.dumps(body), encoding="utf-8")
    data = sealed.read_bytes()
    assert launch.recover("run-1", log=log, phase=phase) == 0
    assert sealed.read_bytes() == data
    assert _log(tmp_path)[-1] == {
        "kind": "after",
        "id": "run-1",
        "sealed_sha256": hashlib.sha256(data).hexdigest(),
    }


def test_b3_a_partial_file_left_by_a_lost_writer_does_not_block_recovery(launch, tmp_path):
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    launch.append(
        log,
        {"kind": "before", "id": "run-1", "step_kind": "run", "limit_s": 900, "reserve_bytes": 1},
    )
    partial = phase / "sealed" / "run-1" / "after.json.partial"
    partial.parent.mkdir(parents=True)
    partial.write_bytes(b'{"kind": "aft')
    assert launch.recover("run-1", log=log, phase=phase) == 0
    sealed = phase / "sealed" / "run-1" / "after.json"
    assert json.loads(sealed.read_text(encoding="utf-8"))["cause"] == "launcher_lost_unstarted"
    assert not partial.exists()


@WINDOWS
def test_b7_a_failed_start_is_recorded_as_such_and_nothing_ran(launch, tmp_path):
    """B7: a process never resumed is a failed start, not a lost launcher; the record says so."""
    code = launch.launch(
        "inputs-check",
        "check-1",
        "q",
        [],
        [],
        log=tmp_path / "run-log.jsonl",
        phase=tmp_path / "phase",
        cmd=[str(tmp_path / "absent.exe")],
        limit_s=2,
        cpu=_first_cpu(),
    )
    after = _log(tmp_path)[-1]
    assert code == 1 and after["kind"] == "after"
    assert after["cause"] == "start_failed" and after["started"] is False
    assert not (tmp_path / "phase" / "check-1" / "started.json").exists()


@WINDOWS
def test_b7_disk_full_needs_affirmative_evidence(launch, tmp_path, monkeypatch):
    """B7: an ordinary failure on a low-space drive is not ``disk_full``; the job's own error,
    on a drive below the floor, is."""
    monkeypatch.setattr(launch, "FREE_FLOOR", 10**18)
    assert _run(launch, tmp_path, "check-1", "import sys; sys.exit(1)", limit_s=2) == 1
    assert _log(tmp_path)[-1]["cause"] == "exited"
    code = (
        "import sys; sys.stderr.write('OSError: [Errno 28] No space left on device'); sys.exit(1)"
    )
    assert _run(launch, tmp_path, "check-2", code, limit_s=2) == 1
    assert _log(tmp_path)[-1]["cause"] == "disk_full"


@WINDOWS
def test_b7_r3_3_both_states_through_the_launch_records(launch, cmp, tmp_path):
    """B7, B11 (R3-3): the outcome comes from the launcher's records, never from a flag: a run
    never launched is ``not_run``; a run ended at its limit with no output is ``INCONCLUSIVE`` and
    eligible for the named rerun, by its sealed trigger; the rerun links to it by hash."""
    log, phase, drive = tmp_path / "run-log.jsonl", tmp_path / "phase", tmp_path / "drive"
    eff = cmp["effective"]
    assert eff.effective(BUNDLE, phase, log, "run-1")["outcome"] == "not_run"
    code = _sleep_until(tmp_path / "go")  # the rerun runs the same command (R2-B7)
    assert _run(launch, tmp_path, "run-1", code, step="run", limit_s=10, kill_s=1) == 1
    assert launch.close("run-1", drive, log=log, phase=phase) == 0
    (tmp_path / "go").write_text("", encoding="ascii")
    record = eff.effective(BUNDLE, phase, log, "run-1")
    assert record["cause"] == "wall_limit" and record["outcome"] == "INCONCLUSIVE"
    assert record["rerun_eligible"] and not record["output_emitted"]
    sums = (drive / "run-1" / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert sums and all((drive / "run-1" / x.split("  ", 1)[1]).is_file() for x in sums)
    assert _run(launch, tmp_path, "run-2", code, step="run", limit_s=5) == 3  # no --prior
    assert _run(launch, tmp_path, "run-2", code, step="run", limit_s=5, prior="run-1") == 0
    before = [e for e in _log(tmp_path) if e.get("id") == "run-2" and e["kind"] == "before"][0]
    lines = log.read_bytes().split(b"\n")
    after_line = [x for x in lines if b'"after"' in x and b'"run-1"' in x][0] + b"\n"
    assert before["prior"]["after_line_sha256"] == hashlib.sha256(after_line).hexdigest()
    assert _run(launch, tmp_path, "run-3", code, step="run", limit_s=5, prior="run-2") == 3


def _sleep_until(marker: Path) -> str:
    return f"import os, time\nwhile not os.path.exists({str(marker)!r}):\n    time.sleep(0.1)\n"


@WINDOWS
def test_r2_b7_a_rerun_must_match_the_first_attempts_lock_inputs_and_command(
    launch, tmp_path, monkeypatch, capsys
):
    """R2-B7: a valid trigger is not enough; a rerun with another command, another input or
    another lock is refused before anything is appended, and the same one is admitted."""
    log, phase, drive = tmp_path / "run-log.jsonl", tmp_path / "phase", tmp_path / "drive"
    code = _sleep_until(tmp_path / "go")
    data = tmp_path / "data.bin"
    data.write_bytes(b"input")
    assert _run(launch, tmp_path, "run-1", code, step="run", inputs=[data], limit_s=10,
                kill_s=1) == 1  # fmt: skip
    assert launch.close("run-1", drive, log=log, phase=phase) == 0
    (tmp_path / "go").write_text("", encoding="ascii")
    kept = log.read_bytes()
    capsys.readouterr()
    other = code + "pass\n"
    assert _run(launch, tmp_path, "run-2", other, step="run", inputs=[data], limit_s=5,
                prior="run-1") == 3  # fmt: skip
    assert "rerun_differs_command" in capsys.readouterr().out
    data.write_bytes(b"changed")
    assert _run(launch, tmp_path, "run-2", code, step="run", inputs=[data], limit_s=5,
                prior="run-1") == 3  # fmt: skip
    assert "rerun_differs_inputs" in capsys.readouterr().out
    data.write_bytes(b"input")
    launch.LOCK_FILE.write_text('{"synthetic": "another lock"}\n', encoding="utf-8")
    assert _run(launch, tmp_path, "run-2", code, step="run", inputs=[data], limit_s=5,
                prior="run-1") == 3  # fmt: skip
    assert "rerun_differs_lock_sha256" in capsys.readouterr().out
    assert log.read_bytes() == kept and not (phase / "run-2" / "tmp").exists()
    launch.LOCK_FILE.write_text('{"synthetic": "lock"}\n', encoding="utf-8")
    assert _run(launch, tmp_path, "run-2", code, step="run", inputs=[data], limit_s=5,
                prior="run-1") == 0  # fmt: skip


def test_r2_b7_a_run_needs_the_lock(launch, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(launch, "LOCK_FILE", tmp_path / "absent.lock.json")
    assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=1) == 3
    assert "not_locked" in capsys.readouterr().out
    assert not (tmp_path / "run-log.jsonl").exists()


@WINDOWS
def test_b7_a_failed_start_of_a_run_is_not_run(launch, cmp, tmp_path, monkeypatch):
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    method = "create" if hasattr(launch.Job, "create") else "start"
    real = getattr(launch.Job, method)

    def fail_once(self, *a, **k):
        monkeypatch.setattr(launch.Job, method, real)
        raise OSError("CreateProcess")

    monkeypatch.setattr(launch.Job, method, fail_once)
    assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=1) == 1
    assert launch.close("run-1", tmp_path / "drive", log=log, phase=phase) == 0
    record = cmp["effective"].effective(BUNDLE, phase, log, "run-1")
    assert record["outcome"] == "not_run" and not record["rerun_eligible"]
    assert _run(launch, tmp_path, "run-2", "pass", step="run", limit_s=1, prior="run-1") == 0


def _marker_code(marker: Path) -> str:
    return f"open({str(marker)!r}, 'w').close()"


@WINDOWS
def test_r2_b1_a_guard_past_its_ready_window_never_resumes(launch, tmp_path, monkeypatch):
    """R2-B1: only the guard resumes the job, and only within its ready window; a process ID that
    arrives later is never resumed, so no job runs without its guard."""
    monkeypatch.setattr(launch, "READY_S", 2, raising=False)
    assert hasattr(launch, "Guard"), "the launcher resumes the job itself, not the guard"
    real = launch.Guard.resume

    def late(self, pid):
        time.sleep(3)
        return real(self, pid)

    monkeypatch.setattr(launch.Guard, "resume", late)
    marker = tmp_path / "ran"
    assert _run(launch, tmp_path, "check-1", _marker_code(marker), limit_s=5) == 1
    after = _log(tmp_path)[-1]
    assert after["cause"] == "start_failed" and after["started"] is False
    assert after["start_error"] == "not_resumed" and not marker.exists()
    record = json.loads((tmp_path / "phase" / "check-1" / "guard.json").read_text("utf-8"))
    assert record["resumed"] is False and record["active"] == 0


def _fake_guard(launch, monkeypatch, code: str) -> None:
    """The guard replaced by a process that prints ``ready`` and then runs ``code``; the launcher
    is driven through its own ``launch`` (R2-B10)."""
    real = subprocess.Popen

    def popen(args, *a, **k):
        if "--guard" in list(args):
            args = [sys.executable, "-I", "-B", "-c", "print('ready', flush=True)\n" + code]
        return real(args, *a, **k)

    monkeypatch.setattr(launch.subprocess, "Popen", popen)


@WINDOWS
def test_r2_b1_a_guard_lost_before_the_resume_means_nothing_runs(launch, tmp_path, monkeypatch):
    """R2-B1: a guard that is gone after saying ``ready``: the job must never run unguarded."""
    _fake_guard(launch, monkeypatch, "")
    marker = tmp_path / "ran"
    code = _run(launch, tmp_path, "check-1", _marker_code(marker), limit_s=5)
    assert not marker.exists(), "the job ran with no guard"
    after = _log(tmp_path)[-1]
    assert code in (1, 4) and after["cause"] in ("start_failed", "start_unconfirmed"), after


@WINDOWS
def test_r2_b1_an_unanswered_resume_is_a_start_and_a_stop(launch, tmp_path, monkeypatch, cmp):
    """R2-B1: a guard that took the process ID and is gone without an answer may have resumed the
    job: never ``not_run``, never eligible for the rerun, and a stop."""
    _fake_guard(launch, monkeypatch, "import sys\nsys.stdin.readline()\n")
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=5) == 4
    after = json.loads((phase / "sealed" / "run-1" / "after.json").read_text(encoding="utf-8"))
    assert after["cause"] == "start_unconfirmed" and after["started"] is None
    assert "start_unconfirmed" in after["stop"]
    record = cmp["effective"].effective(BUNDLE, phase, log, "run-1")
    assert record["outcome"] == "INCONCLUSIVE" and not record["rerun_eligible"]


@WINDOWS
def test_r2_b1_the_guard_says_terminated_only_with_no_process_left(
    launch, tmp_path, monkeypatch, capsys
):
    """R2-B1: a job the guard cannot empty within ``TERMINATION_S`` is ``not_gone``, never
    ``terminated``; the record says whether the system accepted a termination call."""
    import inspect

    name = f"refute-test-{os.getpid()}-{time.monotonic_ns()}"
    job = launch.Job(name, 30, cpu=_first_cpu())
    cmd = [sys.executable, "-I", "-B", "-c", "import time; time.sleep(30)"]
    if hasattr(job, "create"):
        proc = job.create(cmd, tmp_path, os.environ.copy())
    else:  # an earlier revision: the launcher resumes the process itself
        out = open(tmp_path / "o.txt", "wb")  # noqa: SIM115
        proc = job.start(cmd, tmp_path, os.environ.copy(), out, out)
    real = launch.accounting_of
    monkeypatch.setattr(launch, "accounting_of", lambda h: {**real(h), "active": 1})
    params = inspect.signature(launch.guard).parameters
    extra = (tmp_path, 2) if "folder" in params else ()
    monkeypatch.setattr(launch, "TERMINATION_S", 0.5)
    monkeypatch.setattr(
        launch, "_stdin_line", lambda _t: f"{proc.pid}\n".encode("ascii"), raising=False
    )
    try:
        launch.guard(name, 0.2, os.getpid(), *extra)
    finally:
        job.terminate()
        proc.wait(timeout=30)
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                stream.close()
        job.close()
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert last.startswith("done "), f"the guard reported {last!r} with a process left"
    record = json.loads(last[5:])
    assert record["resumed"] is True and record["outcome"] == "not_gone"
    assert record["terminate_accepted"] is True


def _before(launch, log, exec_id, kind="check"):
    launch.append(log, {
        "kind": "before", "id": exec_id, "step_kind": kind, "limit_s": 300,
        "reserve_bytes": launch.DISK_RESERVE,
    })  # fmt: skip


def _dead_pid() -> int:
    proc = subprocess.Popen([sys.executable, "-I", "-B", "-c", "pass"])
    proc.wait()
    return proc.pid


def test_r2_b4_recovery_reads_the_intent_and_the_guards_accounting(launch, tmp_path):
    """R2-B4: no intent on disk, nothing was resumed (``launcher_lost_unstarted``); an intent with
    the guard's record keeps the job's written bytes; an intent without it is a stop."""
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    for exec_id in ("check-1", "check-2", "check-3"):
        _before(launch, log, exec_id)
        (phase / exec_id).mkdir(parents=True)
    intent = json.dumps({"pid": _dead_pid(), "job_name": "absent"})
    for exec_id in ("check-2", "check-3"):
        (phase / exec_id / "resuming.json").write_text(intent, encoding="utf-8")
    guard = {"resumed": True, "write_bytes": 123, "user_s": 0.1, "kernel_s": 0.1}
    (phase / "check-3" / "guard.json").write_text(json.dumps(guard), encoding="utf-8")
    afters = {}
    for exec_id in ("check-1", "check-2", "check-3"):
        assert launch.recover(exec_id, log=log, phase=phase) == 0
        afters[exec_id] = _log(tmp_path)[-1]
    assert afters["check-1"]["cause"] == "launcher_lost_unstarted"
    assert afters["check-1"]["started"] is False and not afters["check-1"]["stop"]
    assert afters["check-2"]["cause"] == "launcher_lost"
    assert afters["check-2"]["stop"] == ["accounting_missing"]
    assert afters["check-2"]["job_write_bytes"] is None
    assert afters["check-3"]["cause"] == "launcher_lost" and not afters["check-3"]["stop"]
    assert afters["check-3"]["job_write_bytes"] == 123


def test_r2_b4_written_bytes_past_the_reservation_found_at_recovery_are_a_stop(launch, tmp_path):
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    _before(launch, log, "check-1")
    (phase / "check-1").mkdir(parents=True)
    intent = json.dumps({"pid": _dead_pid(), "job_name": "absent"})
    (phase / "check-1" / "resuming.json").write_text(intent, encoding="utf-8")
    guard = {"resumed": True, "write_bytes": launch.DISK_RESERVE + 1}
    (phase / "check-1" / "guard.json").write_text(json.dumps(guard), encoding="utf-8")
    assert launch.recover("check-1", log=log, phase=phase) == 0
    assert "disk_over_reservation" in _log(tmp_path)[-1]["stop"]


@WINDOWS
def test_r2_b5_a_job_left_running_is_pending_never_closed(launch, tmp_path, monkeypatch):
    """R2-B5: if processes of the job are left, the launcher writes no inventory and no
    after-entry; nothing can close the run; once the job is gone, recovery records a stop."""
    log, phase, drive = tmp_path / "run-log.jsonl", tmp_path / "phase", tmp_path / "drive"
    monkeypatch.setattr(launch, "wait_gone", lambda *a, **k: (False, 1.0))
    code = launch.launch(
        "run", "run-1", "q", [], [], log=log, phase=phase,
        cmd=[sys.executable, "-I", "-B", "-c", "import time; time.sleep(60)"],
        limit_s=4, cpu=_first_cpu(),
    )  # fmt: skip
    assert code == 4 and (phase / "run-1" / "pending.json").is_file()
    assert [e["kind"] for e in _log(tmp_path)] == ["before"]
    assert launch.close("run-1", drive, log=log, phase=phase) == 3
    name = _log(tmp_path)[0]["job_name"]
    for _ in range(300):  # the guard ends the job at its deadline, then closes its handle
        if not launch.job_exists(name):
            break
        time.sleep(0.1)
    assert launch.recover("run-1", log=log, phase=phase) == 0
    after = json.loads((phase / "sealed" / "run-1" / "after.json").read_text(encoding="utf-8"))
    assert after["cause"] == "not_gone" and "not_gone" in after["stop"]
    assert launch.close("run-1", drive, log=log, phase=phase) == 3  # a stop is never closed
    assert not drive.exists()


def test_r2_b6_a_unc_path_is_refused_from_its_text_with_no_probe(launch, monkeypatch):
    """R2-B6: a UNC path is refused before any call that could reach the server."""
    probes = []

    def probe(real, answer):
        def wrapped(p, *a, **k):
            if "server" in str(p):  # recorded, and never sent to the network
                probes.append(str(p))
                return answer(p)
            return real(p, *a, **k)

        return wrapped

    def missing(p):
        raise FileNotFoundError(str(p))

    monkeypatch.setattr(os, "lstat", probe(os.lstat, missing))
    monkeypatch.setattr(os, "stat", probe(os.stat, missing))
    monkeypatch.setattr(Path, "exists", probe(Path.exists, lambda p: True))
    monkeypatch.setattr(Path, "is_dir", probe(Path.is_dir, lambda p: True))
    monkeypatch.setattr(Path, "resolve", probe(Path.resolve, lambda p: p))
    unc = "\\\\server\\share\\repo"
    assert launch.entry_paths(["--repo", unc]) is None
    assert launch.entry_paths(["--pdf", "//server/share/p.pdf"]) is None
    assert not launch.is_local(Path(unc))
    with pytest.raises(launch.RefusedError):
        launch.check_repo(Path(unc))
    assert probes == []


@WINDOWS
def test_r2_b6_a_junction_in_the_object_store_is_refused(launch, tmp_path):
    """R2-B6: ``objects/pack`` (or any folder under ``objects``) redirected elsewhere."""
    import _winapi

    repo = tmp_path / "repo.git"
    (repo / "objects" / "info").mkdir(parents=True)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    _winapi.CreateJunction(str(elsewhere), str(repo / "objects" / "pack"))
    with pytest.raises(launch.RefusedError, match="object_path_not_local"):
        launch.check_repo(repo)
    assert _run(launch, tmp_path, "check-1", "pass", repos=[repo], limit_s=2) == 3
    assert not (tmp_path / "run-log.jsonl").exists()
    link = tmp_path / "link"
    _winapi.CreateJunction(str(repo), str(link))
    assert not launch.is_local(link) and not launch.is_local(link / "objects")


def test_r2_b3_a_before_entry_past_its_allowance_is_never_written(launch, tmp_path, monkeypatch):
    monkeypatch.setattr(launch, "BEFORE_BOUND", 100, raising=False)
    assert _run(launch, tmp_path, "check-1", "pass", limit_s=1) == 3
    assert not (tmp_path / "run-log.jsonl").exists()


@WINDOWS
def test_r2_b3_an_after_entry_past_its_allowance_keeps_a_digest_and_stops(
    launch, tmp_path, monkeypatch
):
    monkeypatch.setattr(launch, "AFTER_BOUND", 1500, raising=False)
    code = "\n".join(f"open('f{i:03d}.txt', 'w').close()" for i in range(60))
    assert _run(launch, tmp_path, "check-1", code, limit_s=5) == 4
    line = (tmp_path / "run-log.jsonl").read_bytes().split(b"\n")[-2]
    after = json.loads(line)
    assert "records_over_allowance" in after["stop"]
    assert set(after["files_sha256"]) == {"omitted_count", "sha256"}
    assert after["files_sha256"]["omitted_count"] >= 60


@WINDOWS
def test_r2_b3_the_close_is_planned_first_and_a_retry_keeps_its_drive(
    launch, tmp_path, monkeypatch
):
    """R2-B3: the close's plan is sealed before any write; a close cut short is completed by the
    next one only into the same Drive folder; past the reservation nothing is copied."""
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    drive, other = tmp_path / "drive", tmp_path / "other"
    assert _run(launch, tmp_path, "run-1", "open('x.txt', 'w').write('x')", step="run",
                limit_s=5) == 0  # fmt: skip
    real = launch.write_new

    def crash(path, data):
        if drive in Path(path).parents:
            raise OSError("cut short")
        return real(path, data)

    monkeypatch.setattr(launch, "write_new", crash)
    with pytest.raises(OSError):
        launch.close("run-1", drive, log=log, phase=phase)
    monkeypatch.setattr(launch, "write_new", real)
    assert (phase / "sealed" / "run-1" / "close-plan.json").is_file()
    assert launch.close("run-1", other, log=log, phase=phase) == 3
    assert not other.exists()
    assert launch.close("run-1", drive, log=log, phase=phase) == 0
    plan = json.loads((phase / "sealed" / "run-1" / "close-plan.json").read_text("utf-8"))
    sums = (drive / "run-1" / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert [x.split("  ", 1)[1] for x in sums] == [n for n, _d, _s in plan["files"]]


@WINDOWS
def test_r2_b3_a_close_past_the_reservation_copies_nothing(launch, tmp_path, monkeypatch):
    log, phase, drive = tmp_path / "run-log.jsonl", tmp_path / "phase", tmp_path / "drive"
    assert _run(launch, tmp_path, "run-1", "pass", step="run", limit_s=5) == 0
    monkeypatch.setattr(launch, "DISK_RESERVE", launch.RECORDS_BOUND + 10)
    assert launch.close("run-1", drive, log=log, phase=phase) == 4
    assert not drive.exists()
    assert not (phase / "sealed" / "run-1" / "close-plan.json").exists()
    close = json.loads((phase / "sealed" / "run-1" / "close.json").read_text(encoding="utf-8"))
    assert "disk_over_reservation" in close["stop"]


# R2-B10: the cases below drive each revision through its own supported entry points (the
# launcher's ``launch`` and ``main``, ``effective``'s own signature), with the same behavioral
# fixture, so an earlier revision fails by reaching the wrong outcome, never on an absent helper.


def _effective_outcomes(cmp, config, phase, log, exec_id, cause, statements=(True, False)):
    """Every outcome the revision's ``effective`` gives for the run: from the launcher's records
    alone, or (an earlier revision) for each of the operator's ``statements`` that it was
    launched."""
    eff = cmp["effective"]
    if hasattr(eff, "launch_record"):
        return [eff.effective(config, phase, log, exec_id)]
    return [eff.effective(config, phase / exec_id, said, cause) for said in statements]


@WINDOWS
def test_r2_b10_r3_3_a_launched_run_is_never_not_run_whatever_is_stated(launch, cmp, tmp_path):
    """R3-3, B7: a run that started and ended at its limit is ``INCONCLUSIVE`` and the next start
    needs it as its trigger; no statement can make it ``not_run``."""
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    code = _sleep_until(tmp_path / "go")
    assert _run(launch, tmp_path, "run-1", code, step="run", limit_s=10, kill_s=1) == 1
    records = _effective_outcomes(cmp, BUNDLE, phase, log, "run-1", "wall_limit")
    assert {r["outcome"] for r in records} == {"INCONCLUSIVE"}, records
    assert _run(launch, tmp_path, "run-2", code, step="run", limit_s=2, kill_s=1) == 3


def test_r2_b10_b4_main_checks_the_repository_the_entry_point_is_given(
    launch, tmp_path, monkeypatch
):
    """B4: through ``main``, a repository named only in the entry point's arguments (no
    ``--input``) is checked; one with an alternate object store is refused and nothing runs."""
    import functools

    repo, other = tmp_path / "repo.git", tmp_path / "other"
    (repo / "objects" / "info").mkdir(parents=True)
    other.mkdir()
    (repo / "objects" / "info" / "alternates").write_text(str(other) + "\n", encoding="utf-8")
    log, phase, marker = tmp_path / "run-log.jsonl", tmp_path / "phase", tmp_path / "ran"
    real_log = launch.RUN_LOG
    kept = real_log.read_bytes() if real_log.exists() else None
    bound = functools.partial(
        launch.launch, log=log, phase=phase, limit_s=5, cpu=_first_cpu(),
        cmd=[sys.executable, "-I", "-B", "-c", _marker_code(marker)],
    )  # fmt: skip
    monkeypatch.setattr(launch, "launch", bound)
    base = ["--step", "inputs-check", "--id", "check-1", "--question", "q", "--"]
    code = launch.main([*base, "--repo", str(repo)])
    assert not marker.exists() and not log.exists() and code != 0, code
    assert (real_log.read_bytes() if real_log.exists() else None) == kept


@WINDOWS
def test_r2_b10_b5_outputs_rewritten_after_the_job_leave_criterion_3_unmet(launch, cmp, tmp_path):
    """B5: the comparator runs under the launcher; its outputs and provenance are then rewritten
    consistently; criterion 3 must be unmet (it was met before the rewrite)."""
    config, repo, _work = _compare_case(tmp_path)
    log, phase = tmp_path / "run-log.jsonl", tmp_path / "phase"
    cmd = [sys.executable, "-I", "-B", str(BUNDLE / "compare" / "run_c1.py")]
    cmd += ["--config", str(config), "--repo", str(repo)]
    code = launch.launch(
        "run", "run-1", "q", [], [], log=log, phase=phase, cmd=cmd, limit_s=120,
        cpu=_first_cpu(),
    )  # fmt: skip
    assert code == 0
    records = _effective_outcomes(cmp, config, phase, log, "run-1", "exited", (True,))
    assert all(r["criterion_3_met"] for r in records), records  # the control
    results = phase / "run-1" / "results"
    c1 = results / "c1.json"
    c1.write_bytes(c1.read_bytes() + b"\n")
    path = results / "provenance.json"
    prov = json.loads(path.read_text(encoding="utf-8"))
    prov["outputs"]["c1.json"] = hashlib.sha256(c1.read_bytes()).hexdigest()
    path.write_bytes((json.dumps(prov, sort_keys=True, indent=1) + "\n").encode("utf-8"))
    records = _effective_outcomes(cmp, config, phase, log, "run-1", "exited", (True,))
    assert not any(r["criterion_3_met"] for r in records), records
    assert {r["outcome"] for r in records} == {"INCONCLUSIVE"}


@WINDOWS
def test_r2_b10_r3_5_a_start_whose_reservation_passes_the_disk_cap_is_refused(launch, tmp_path):
    """R3-5 (the pair of ``round-3/test_before_r3_5.py``): the disk used is 10 MB under the stop
    point, here the cap itself; a start that reserves 50 MB is refused; at 50 MB under, admitted."""
    log = tmp_path / "run-log.jsonl"
    for exec_id, used in (("check-1", launch.CAPS["disk_bytes"] - 10**7),):
        _before(launch, log, exec_id)
        launch.append(log, {
            "kind": "after", "id": exec_id, "folder_bytes": used, "counted_wall_s": 1.0,
            "job_user_s": 0.0, "job_kernel_s": 0.0, "stop": [],
        })  # fmt: skip
    assert _run(launch, tmp_path, "check-2", "pass", limit_s=1) == 3
    assert len(_log(tmp_path)) == 2
    control = tmp_path / "control"
    control.mkdir()
    _before(launch, control / "run-log.jsonl", "check-1")
    launch.append(control / "run-log.jsonl", {
        "kind": "after", "id": "check-1", "counted_wall_s": 1.0, "job_user_s": 0.0,
        "job_kernel_s": 0.0, "stop": [],
        "folder_bytes": launch.CAPS["disk_bytes"] - launch.DISK_RESERVE,
    })  # fmt: skip
    assert _run(launch, control, "check-2", "pass", limit_s=1) == 0


def test_b7_effective_takes_no_operator_flags(cmp, tmp_path):
    """B7: ``--launched`` and ``--cause`` from an operator could make a run eligible."""
    args = ["--config", str(tmp_path), "--work", str(tmp_path / "w"), "--launched", "yes"]
    args += ["--cause", "wall_limit", "--out", str(tmp_path / "e.json")]
    assert cmp["effective"].main(args) == 2
    assert not (tmp_path / "e.json").exists()


def _alive(pid: int) -> bool:
    import ctypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = ctypes.c_void_p
    handle = k32.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
    if not handle:
        return False
    try:
        return k32.WaitForSingleObject(ctypes.c_void_p(handle), 0) != 0
    finally:
        k32.CloseHandle(ctypes.c_void_p(handle))


# ------------------------------------------------------- inputs and the revalidation, end to end

SCRIPT_BODY = b'check("expected", 8e-5, x)\ncheck("n", 7, y)\n'


def _synthetic_pdf(text: str) -> bytes:
    """A one-page PDF whose page text is ``text`` (a font with no ToUnicode map, so each byte is
    its own character), enough for ``pdf_pages.py``."""
    lines = text.split("\n")
    ops = (
        "BT /F1 10 Tf 72 720 Td "
        + " ".join(
            "("
            + line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            + ") Tj 0 -14 Td"
            for line in lines
        )
        + " ET"
    )
    content = ops.encode("latin-1")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream",
    ]
    out = b"%PDF-1.4\n"
    for i, body in enumerate(objs, 1):
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    return out + b"trailer << /Root 1 0 R >>\n%%EOF\n"


def _repo(path: Path, files: dict[str, bytes]) -> str:
    """A git repository whose one commit holds ``files`` (nested paths allowed), built with
    plumbing only."""
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "synthetic",
        "GIT_AUTHOR_EMAIL": "synthetic@example.invalid",
        "GIT_AUTHOR_DATE": "2026-12-10T00:00:00+0000",
        "GIT_COMMITTER_NAME": "synthetic",
        "GIT_COMMITTER_EMAIL": "synthetic@example.invalid",
        "GIT_COMMITTER_DATE": "2026-12-10T00:00:00+0000",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
    }
    run = dict(cwd=path, env=env, check=True, capture_output=True)
    path.mkdir()
    subprocess.run(["git", "init", "-q"], **run)

    def tree(entries: dict) -> str:
        lines = []
        for name, value in sorted(entries.items()):
            if isinstance(value, dict):
                lines.append(f"040000 tree {tree(value)}\t{name}\n")
            else:
                oid = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=value, **run)
                lines.append(f"100644 blob {oid.stdout.decode().strip()}\t{name}\n")
        out = subprocess.run(["git", "mktree"], input="".join(lines).encode(), **run)
        return out.stdout.decode().strip()

    nested: dict = {}
    for rel, data in files.items():
        *dirs, name = rel.split("/")
        node = nested
        for d in dirs:
            node = node.setdefault(d, {})
        node[name] = data
    out = subprocess.run(["git", "commit-tree", tree(nested), "-m", "x"], **run)
    return out.stdout.decode().strip()


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def _inputs_case(tmp_path, page_text: str, manifest_rows: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    repo = tmp_path / "repo"
    files = {
        "SHA256SUMS": b"",
        "check_paper_numbers.py": SCRIPT_BODY,
        "candidates_final.csv": b"a\n1\n",
    }
    commit = _repo(repo, files)
    pdf = tmp_path / "p.pdf"
    pdf.write_bytes(_synthetic_pdf(page_text))
    manifest = tmp_path / "m.csv"
    manifest.write_text(
        HEADER + "".join(f"{k},{v}\n" for k, v in manifest_rows.items()), encoding="utf-8"
    )
    data = pdf.read_bytes()
    pins = {
        "author_commit": commit,
        "preprint": {
            "bytes": len(data),
            "md5": hashlib.md5(data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(),
        },
        "c1_manifest": {"sha256": hashlib.sha256(manifest.read_bytes()).hexdigest()},
        "check_script": {"path": "check_paper_numbers.py", "blob": _blob_id(SCRIPT_BODY)},
    }
    return pins, repo, pdf, manifest


ROWS_E2E = {
    "C1-33": "1,1,expected number is 8 x 10-5,len(ROWS()),1,sig:1,8e-05,",
    "C1-92": "2,1,the 7 stars of TYC 7188-1606-1,len(ROWS()),1,exact,7,",  # no WORDS entry
}


@pytest.fixture
def tool(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    for name in ("inputs", "check_rows", "revalidate"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE / "revalidation"))
    monkeypatch.syspath_prepend(str(BUNDLE))
    yield {n: importlib.import_module(n) for n in ("inputs", "revalidate")}
    for name in ("inputs", "check_rows", "revalidate"):
        sys.modules.pop(name, None)


def test_the_inputs_check_passes_and_fails_closed(tool, tmp_path):
    page = "expected number is 8 x 10\n-5 and the 7 stars of TYC 7188-1606-1"
    pins, repo, pdf, manifest = _inputs_case(tmp_path, page, ROWS_E2E)
    check = tool["inputs"].check
    assert check(pins, repo, pdf, manifest)["pass"]
    wrong_blob = {**pins, "check_script": {**pins["check_script"], "blob": "0" * 40}}
    assert not check(wrong_blob, repo, pdf, manifest)["pass"]
    assert not check(pins, repo, tmp_path / "missing.pdf", manifest)["pass"]  # a missing PDF
    manifest.write_text(manifest.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert not check(pins, repo, pdf, manifest)["pass"]  # a changed manifest
    record = check({**pins, "author_commit": "1" * 40}, repo, pdf, manifest)
    assert not record["pass"] and record["error"] == "missing_object"  # an absent commit


def test_the_inputs_check_fixes_the_sha256_of_what_c1_reads(tool, tmp_path):
    page = "expected number is 8 x 10\n-5 and the 7 stars of TYC 7188-1606-1"
    pins, repo, pdf, manifest = _inputs_case(tmp_path, page, ROWS_E2E)
    record = tool["inputs"].check(pins, repo, pdf, manifest)
    assert record["c1_inputs"] == {
        "SHA256SUMS": hashlib.sha256(b"").hexdigest(),
        "candidates_final.csv": hashlib.sha256(b"a\n1\n").hexdigest(),
    }
    rows = {**ROWS_E2E, "C1-93": '3,1,x,"J(""absent.json"", ""n"")",1,exact,7,'}
    pins, repo, pdf, manifest = _inputs_case(tmp_path / "b", page, rows)
    record = tool["inputs"].check(pins, repo, pdf, manifest)
    assert not record["pass"] and record["c1_inputs_missing"] == ["selection/out/absent.json"]
    rows = {**ROWS_E2E, "C1-94": "4,1,x,__import__,1,exact,7,"}
    pins, repo, pdf, manifest = _inputs_case(tmp_path / "c", page, rows)
    record = tool["inputs"].check(pins, repo, pdf, manifest)
    assert not record["pass"] and record["error"] == "manifest_expressions"


@pytest.mark.parametrize(
    "page, code, outcomes",
    [
        ("expected number is 8 x 10\n-5 and the 7 stars of TYC 7188-1606-1", 0, (2, 0)),
        ("expected number is 8 x 10\n5 and the 7 stars of TYC 7188-1606-1", 1, (1, 1)),
    ],
)
def test_the_revalidation_end_to_end(tool, tmp_path, page, code, outcomes):
    pins, repo, pdf, manifest = _inputs_case(tmp_path, page, ROWS_E2E)
    work = tmp_path / "work"
    work.mkdir()
    record = tool["revalidate"].revalidate(pins, repo, pdf, manifest, work)
    assert record["inputs_ok"] and record["check_rows_exit"] == code and record["rows"] == 2
    assert (record["outcomes"]["unchanged"], record["outcomes"]["unresolved"]) == outcomes
    assert (work / "check_paper_numbers.py").read_bytes() == SCRIPT_BODY
    assert set(record["sha256"]) >= {"preprint", "manifest", "pages.txt", "revalidation.csv"}


def test_the_revalidation_compares_nothing_when_an_input_fails(tool, tmp_path):
    pins, repo, pdf, manifest = _inputs_case(tmp_path, "x", ROWS_E2E)
    work = tmp_path / "work"
    work.mkdir()
    bad = {**pins, "preprint": {**pins["preprint"], "sha256": "0" * 64}}
    record = tool["revalidate"].revalidate(bad, repo, pdf, manifest, work)
    assert record == {"inputs_ok": False, "error": "pdf"} and not list(work.iterdir())


def test_check_3_compares_only_the_pinned_page_text(tool, tmp_path):
    """DECIDE-V0524-R1, item 2: check-3 reads "the same pinned page text"; another text stops it
    before any comparison, and the pinned one compares as before."""
    page = "expected number is 8 x 10\n-5 and the 7 stars of TYC 7188-1606-1"
    pins, repo, pdf, manifest = _inputs_case(tmp_path, page, ROWS_E2E)
    work = tmp_path / "work"
    work.mkdir()
    record = tool["revalidate"].revalidate(pins, repo, pdf, manifest, work, "0" * 64)
    assert not record["inputs_ok"] and record["error"] == "pages_not_pinned"
    assert not (work / "revalidation.csv").exists()
    pinned = hashlib.sha256((work / "pages.txt").read_bytes()).hexdigest()
    (work / "pages.txt").unlink()
    record = tool["revalidate"].revalidate(pins, repo, pdf, manifest, work, pinned)
    assert record["inputs_ok"] and record["outcomes"] == {"unchanged": 2, "unresolved": 0}


# ---------------------------------------------------------------- the comparator (R3-1 to R3-3)

COMPARE_MODULES = ("c1", "inputs", "verdict", "run_c1", "effective")
CANDIDATES = b"star,n\nA,4\nB,5\n"
STATS = b'{"n": 7, "list": [1, 2]}'


@pytest.fixture
def cmp(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    for name in COMPARE_MODULES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(BUNDLE / "compare"))
    monkeypatch.syspath_prepend(str(BUNDLE))
    yield {n: importlib.import_module(n) for n in ("run_c1", "effective")}
    for name in COMPARE_MODULES:
        sys.modules.pop(name, None)


def _compare_case(tmp_path, *, sums=None, rows=None, fixed=None):
    """A config folder, a repository and a work folder for the comparator. ``sums`` overrides the
    author's SHA256SUMS; ``fixed`` overrides the SHA-256 recorded before the lock."""
    digest = {
        "candidates_final.csv": hashlib.sha256(CANDIDATES).hexdigest(),
        "selection/out/stats.json": hashlib.sha256(STATS).hexdigest(),
    }
    if sums is None:
        sums = "".join(f"{d}  {rel}\n" for rel, d in digest.items()).encode()
    files = {
        "SHA256SUMS": sums,
        "candidates_final.csv": CANDIDATES,
        "selection/out/stats.json": STATS,
    }
    commit = _repo(tmp_path / "repo", files)
    rows = rows or [
        ("C1-01", "len(ROWS())", "exact", "2"),
        ("C1-02", 'J("stats.json", "n")', "exact", "7"),
        ("C1-03", 'J("stats.json", "list")', "exact", "[1, 2]"),
    ]
    config = tmp_path / "config"
    config.mkdir()
    with open(config / "c1_manifest.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER.strip().split(","))
        for i, (rid, expr, pred, printed) in enumerate(rows):
            w.writerow([rid, i, 1, printed, expr, "1", pred, printed, ""])
    pins = {"author_commit": commit, "c1_expected_ids": [r[0] for r in rows]}
    (config / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    recorded = {**digest, "SHA256SUMS": hashlib.sha256(sums).hexdigest(), **(fixed or {})}
    (config / "inputs.json").write_text(json.dumps({"c1_inputs": recorded}), encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    return config, tmp_path / "repo", work


def _compare(cmp, monkeypatch, config, repo, work):
    monkeypatch.chdir(work)
    code = cmp["run_c1"].main(["--config", str(config), "--repo", str(repo)])
    v = json.loads((work / "results" / "verdicts.json").read_text(encoding="utf-8"))
    return code, v["verdicts"]["C1"], v["comparator_errors"]


def test_the_comparator_reproduces_and_criterion_3_is_met(cmp, tmp_path, monkeypatch):
    config, repo, work = _compare_case(tmp_path)
    code, v, errors = _compare(cmp, monkeypatch, config, repo, work)
    assert code == 0 and v["verdict"] == "REPRODUCED" and not errors
    assert (v["completed"], v["integrity_checked"], v["pin_failures"]) == (3, 2, 0)
    met, v = cmp["effective"].criterion3(config, work / "results")
    assert met and v["verdict"] == "REPRODUCED"
    prov = json.loads((work / "results" / "provenance.json").read_text(encoding="utf-8"))
    assert set(prov["files_read"]) == {
        "SHA256SUMS",
        "candidates_final.csv",
        "selection/out/stats.json",
    }
    assert not list(work.rglob("*.csv")) and not list(work.rglob("stats.json"))  # nothing exported


def test_r3_2_value_and_digest_come_from_the_one_verified_read(cmp, tmp_path, monkeypatch):
    """R3-2: a reader that would serve pinned bytes, then other valid bytes, then pinned bytes.
    Each file is read once, verified, and that buffer feeds evaluation and provenance."""
    config, repo, work = _compare_case(tmp_path)
    objects = sys.modules["inputs"].Objects
    real, served = objects.get, {}

    def pinned_then_other(self, oid, kind):
        served[oid] = served.get(oid, 0) + 1
        data = real(self, oid, kind)
        if kind == "blob" and data == CANDIDATES and served[oid] == 2:
            return CANDIDATES + b"C,6\n"  # other valid bytes, if it were ever read again
        return data

    monkeypatch.setattr(objects, "get", pinned_then_other)
    code, v, errors = _compare(cmp, monkeypatch, config, repo, work)
    assert v["verdict"] == "REPRODUCED" and not errors
    assert served  # the patched reader served the run
    blob = hashlib.sha1(b"blob %d\0" % len(CANDIDATES) + CANDIDATES).hexdigest()
    assert served.get(blob) == 1  # candidates_final.csv was read, exactly once
    assert not [n for n in served.values() if n > 1]  # every object read once
    c1 = json.loads((work / "results" / "c1.json").read_text(encoding="utf-8"))
    assert c1["rows"][0]["value"] == 2
    prov = json.loads((work / "results" / "provenance.json").read_text(encoding="utf-8"))
    assert prov["files_read"]["candidates_final.csv"] == hashlib.sha256(CANDIDATES).hexdigest()


def test_a_row_outside_its_predicate_is_not_reproduced(cmp, tmp_path, monkeypatch):
    rows = [("C1-01", "len(ROWS())", "exact", "3"), ("C1-02", 'J("stats.json", "n")', "exact", "7")]
    config, repo, work = _compare_case(tmp_path, rows=rows)
    assert _compare(cmp, monkeypatch, config, repo, work)[1]["verdict"] == "NOT_REPRODUCED"


def test_a_pin_failure_is_not_reproducible(cmp, tmp_path, monkeypatch):
    sums = ("0" * 64 + "  candidates_final.csv\n").encode()
    config, repo, work = _compare_case(tmp_path, sums=sums)
    code, v, errors = _compare(cmp, monkeypatch, config, repo, work)
    assert v["verdict"] == "NOT_REPRODUCIBLE" and v["pin_failures"] == 1 and not errors


def test_bytes_not_fixed_before_the_lock_are_inconclusive_never_a_defect(
    cmp, tmp_path, monkeypatch
):
    """R3-2: the bytes evaluated must be the bytes fixed before the lock."""
    sums = ("0" * 64 + "  candidates_final.csv\n").encode()
    config, repo, work = _compare_case(
        tmp_path, sums=sums, fixed={"candidates_final.csv": "1" * 64}
    )
    code, v, errors = _compare(cmp, monkeypatch, config, repo, work)
    assert v["verdict"] == "INCONCLUSIVE" and v["pin_failures"] == 0
    assert errors["inputs"] == "input_not_fixed"
    assert not cmp["effective"].criterion3(config, work / "results")[0]
    # B6: the row that reads the unfixed file gets no value from it
    c1 = json.loads((work / "results" / "c1.json").read_text(encoding="utf-8"))
    row = [r for r in c1["rows"] if r["id"] == "C1-01"][0]
    assert row["value"] is None and row["status"] == "error", row


def test_a_missing_row_id_is_inconclusive(cmp, tmp_path, monkeypatch):
    config, repo, work = _compare_case(tmp_path)
    pins = json.loads((config / "pins.json").read_text(encoding="utf-8"))
    pins["c1_expected_ids"] = [*pins["c1_expected_ids"], "C1-04"]
    (config / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    code, v, errors = _compare(cmp, monkeypatch, config, repo, work)
    assert v["verdict"] == "INCONCLUSIVE" and errors["manifest"] == "row_ids"


@pytest.mark.parametrize(
    "edit",
    [
        lambda p: p["files_read"].pop("candidates_final.csv"),
        lambda p: p["files_read"].update({"candidates_final.csv": None}),
        lambda p: p["inputs"].update({"inputs.json": "0" * 64}),
        lambda p: p["files_read"].update({"extra.csv": "0" * 64}),
        lambda p: p["files_read"].pop("SHA256SUMS"),  # B5
        lambda p: p.update({"author_commit": "0" * 40}),  # B5
    ],
)
def test_criterion_3_fails_on_any_provenance_gap(cmp, tmp_path, monkeypatch, edit):
    """R3-1: a deleted entry, a null or a wrong digest leaves criterion 3 unmet."""
    config, repo, work = _compare_case(tmp_path)
    _compare(cmp, monkeypatch, config, repo, work)
    path = work / "results" / "provenance.json"
    prov = json.loads(path.read_text(encoding="utf-8"))
    edit(prov)
    path.write_text(json.dumps(prov), encoding="utf-8")
    assert not cmp["effective"].criterion3(config, work / "results")[0]


def test_a_changed_output_fails_criterion_3(cmp, tmp_path, monkeypatch):
    config, repo, work = _compare_case(tmp_path)
    _compare(cmp, monkeypatch, config, repo, work)
    (work / "results" / "integrity.json").write_text("{}\n", encoding="utf-8")
    assert not cmp["effective"].criterion3(config, work / "results")[0]


def test_b5_the_outputs_must_be_those_the_launcher_sealed(cmp, tmp_path, monkeypatch):
    """B5: criterion 3 checks the four result files against the sealed after-entry."""
    config, repo, work = _compare_case(tmp_path)
    _compare(cmp, monkeypatch, config, repo, work)
    results = work / "results"
    sealed = {f"results/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest() for p in
              results.iterdir()}  # fmt: skip
    assert cmp["effective"].criterion3(config, results, sealed)[0]
    sealed["results/verdicts.json"] = "0" * 64
    assert not cmp["effective"].criterion3(config, results, sealed)[0]


def test_existing_results_are_never_overwritten(cmp, tmp_path, monkeypatch):
    config, repo, work = _compare_case(tmp_path)
    (work / "results.partial").mkdir()
    monkeypatch.chdir(work)
    assert cmp["run_c1"].main(["--config", str(config), "--repo", str(repo)]) == 3


# ---------------------------------------------------------------- the bundle (lock-spec, section 9)

DISCLOSURE = (
    "the author's files were read before the lock (v0.5.22, block GA); "
    "the checks and printed values are the author's"
)
REMOVED = ("budget.py", "fetch.py", "compare/common.py", "synthetic")


def test_the_lock_spec_copy_and_the_manifest_are_byte_equal():
    spec = ROOT / "docs" / "plans" / "v0.5.24-lock-spec.md"
    assert (BUNDLE / "lock-spec.md").read_bytes() == spec.read_bytes()
    manifest = (BUNDLE / "c1_manifest.csv").read_bytes()
    assert manifest == (ROOT / "calibration" / "v0.5.22" / "c1_manifest.csv").read_bytes()
    pins = json.loads((BUNDLE / "pins.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(manifest).hexdigest() == pins["c1_manifest"]["sha256"]
    with open(BUNDLE / "c1_manifest.csv", encoding="utf-8", newline="") as f:
        ids = [row["id"] for row in csv.DictReader(f)]
    assert ids == pins["c1_expected_ids"] and len(set(ids)) == 54


def test_the_bundle_holds_no_bytecode_and_none_of_the_removed_files():
    assert not [p for p in BUNDLE.rglob("*") if p.suffix == ".pyc" or p.name == "__pycache__"]
    assert not [name for name in REMOVED if (BUNDLE / name).exists()]


def test_the_disclosure_is_open_v0524s_and_every_report_carries_it():
    body = (ROOT / "docs" / "validation" / "v0.5.24" / "open-v0524-body.md").read_text("utf-8")
    assert DISCLOSURE in body
    text = (BUNDLE / "compare" / "verdict.py").read_text(encoding="utf-8")
    assert "DISCLOSURE = (" in text and all(part in text for part in DISCLOSURE.split("; "))
    records = [*(ROOT / "docs" / "reports").glob("v0.5.24*")]
    records += [
        p
        for p in (ROOT / "docs" / "validation" / "v0.5.24").rglob("*")
        if p.is_file() and any(w in p.name for w in ("report", "limits", "close", "gate"))
    ]
    assert not [p.name for p in records if DISCLOSURE not in p.read_text(encoding="utf-8")]


def test_the_pack_diff_touches_only_its_three_files():
    diff = (BUNDLE / "replicate-pack.diff").read_text(encoding="utf-8")
    names = [line.split(" b/")[1] for line in diff.splitlines() if line.startswith("diff --git")]
    assert names == [
        "pyproject.toml",
        "src/refute/packs/replicate/__init__.py",
        "tests/test_replicate_pack.py",
    ]
    added = [line for line in diff.splitlines() if line.startswith("+") and "toml" not in line]
    assert '+replicate = "refute.packs.replicate:PACK"' in diff.splitlines()
    assert added and "uv.lock" not in diff


def _git(path, *args, **kw):
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    env.update(GIT_AUTHOR_NAME="s", GIT_AUTHOR_EMAIL="s@example.invalid")
    env.update(GIT_COMMITTER_NAME="s", GIT_COMMITTER_EMAIL="s@example.invalid")
    return subprocess.run(["git", "-C", str(path), *args], env=env, check=True, **kw)


def test_the_bundle_check_sees_a_line_ending_change_and_a_file_left_out(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.syspath_prepend(str(BUNDLE))
    monkeypatch.delitem(sys.modules, "check_bundle", raising=False)
    check_bundle = importlib.import_module("check_bundle")
    folder = tmp_path / "calibration" / "v0.5.24"
    folder.mkdir(parents=True)
    claim = {"attachments": [{"path": "a.txt"}, {"path": "claim.yaml"}]}
    (folder / "claim.yaml").write_text(json.dumps(claim) + "\n", encoding="utf-8")
    (folder / "a.txt").write_bytes(b"x\n")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "-c", "core.autocrlf=false", "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "x")
    commit = _git(tmp_path, "rev-parse", "HEAD", capture_output=True).stdout.decode().strip()
    assert check_bundle.problems(tmp_path, commit) == []
    (folder / "a.txt").write_bytes(b"x\r\n")
    assert check_bundle.problems(tmp_path, commit) == ["bytes:a.txt"]
    (folder / "a.txt").write_bytes(b"x\n")
    (folder / "b.txt").write_bytes(b"y\n")
    assert check_bundle.problems(tmp_path, commit) == ["disk_vs_attachments"]
    sys.modules.pop("check_bundle", None)


def test_gen_claim_refuses_a_file_with_no_role(tmp_path):
    bundle = tmp_path / "b"
    bundle.mkdir()
    gen = [sys.executable, "-I", "-B", str(BUNDLE / "gen_claim.py"), str(bundle)]
    for name in (
        "c1_manifest.csv",
        "pins.json",
        "inputs.json",
        "inputs.py",
        "launch.py",
        "check_bundle.py",
        "lock-spec.md",
        "replicate-pack.diff",
        "gen_claim.py",
    ):
        (bundle / name).write_text("x\n", encoding="utf-8")
    (bundle / "compare").mkdir()
    (bundle / "compare" / "run_c1.py").write_text("x\n", encoding="utf-8")
    assert subprocess.run(gen, capture_output=True).returncode == 0
    roles = {a["path"]: a["role"] for a in _yaml(bundle / "claim.yaml")["attachments"]}
    assert roles["compare/run_c1.py"] == "comparator" and roles["claim.yaml"] == "claim"
    (bundle / "extra.txt").write_text("x\n", encoding="utf-8")
    assert subprocess.run(gen, capture_output=True).returncode != 0


def _yaml(path):
    import yaml

    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_the_claim_is_regenerated_byte_for_byte(tmp_path):
    if not (BUNDLE / "claim.yaml").exists():
        pytest.skip("claim.yaml is written once the bundle is complete (lock-spec, section 1)")
    copy = tmp_path / "v0.5.24"
    shutil.copytree(BUNDLE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    gen = [sys.executable, "-I", "-B", str(copy / "gen_claim.py"), str(copy)]
    assert subprocess.run(gen, capture_output=True).returncode == 0
    assert (copy / "claim.yaml").read_bytes() == (BUNDLE / "claim.yaml").read_bytes()


def test_the_fixed_inputs_are_exactly_what_the_manifest_names(cmp):
    if not (BUNDLE / "inputs.json").exists():
        pytest.skip("inputs.json is written by the inputs check (lock-spec, section 4)")
    fixed = json.loads((BUNDLE / "inputs.json").read_text(encoding="utf-8"))
    named = sys.modules["c1"].files_named(BUNDLE / "c1_manifest.csv")
    assert sorted(fixed["c1_inputs"]) == sorted([*named, "SHA256SUMS"])
    assert fixed["pass"] and not fixed["c1_inputs_missing"] and len(named) == 10


def test_every_text_the_bundle_writes_has_lf_line_ends():
    """A record written with CRLF on Windows would be stored with LF by git (``eol=lf``), so the
    SHA-256 in the run log would not be the committed file's (block IE): every text writer of the
    bundle fixes ``newline``."""
    import ast

    for path in sorted(BUNDLE.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            words = {k.arg for k in node.keywords}
            if name == "write_text":
                assert "newline" in words, f"{path.name}:{node.lineno}"
            if name == "open" and len(node.args) > 1:
                mode = node.args[1].value if isinstance(node.args[1], ast.Constant) else "?"
                if "b" not in mode and mode != "r":
                    assert "newline" in words, f"{path.name}:{node.lineno}"


ENTRY_POINT_WRITES = {
    # file: the names it writes (a literal, or the entry point's own argument), never another
    "inputs.py": ["inputs.json"],
    "revalidation/revalidate.py": ["check_paper_numbers.py", "revalidate.json"],
    "revalidation/pdf_pages.py": ["argv[2] (pages.txt)"],
    "revalidation/check_rows.py": ["argv[3] (revalidation.csv)"],
    "compare/run_c1.py": [
        "results.partial/<one of the four outputs>",
        "results.partial -> results",
    ],
}


def test_decision_1a_the_entry_points_write_only_named_files(launch):
    """DECIDE-V0524-R1, item 1 (a): the frozen entry points write only named files, each bounded by
    the inputs it is made from; no temporary file, no copy, no deletion, no folder walk."""
    import ast

    writers = {"write_text", "write_bytes", "mkdir", "replace", "rename", "unlink", "rmdir"}
    banned = {"tempfile", "shutil"}
    seen = {}
    for rel in ENTRY_POINT_WRITES:
        tree = ast.parse((BUNDLE / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] + [getattr(node, "module", None) or ""]
                assert not banned & set(names), f"{rel}:{node.lineno}"
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            write_open = (
                name == "open"
                and len(node.args) > 1
                and not (
                    isinstance(node.args[1], ast.Constant) and node.args[1].value in ("r", "rb")
                )
            )
            if name in {"replace", "rename"} and not (
                isinstance(f, ast.Attribute) and getattr(f.value, "id", "") == "os"
            ):
                continue  # str.replace: not a file operation
            if name in writers or write_open:
                # R2-B2: the destination expression of each write, not only its kind
                if name == "open":
                    dest = ast.unparse(node.args[0])
                elif isinstance(f, ast.Attribute) and getattr(f.value, "id", "") == "os":
                    dest = ", ".join(ast.unparse(a) for a in node.args)
                else:
                    dest = ast.unparse(f.value)
                seen.setdefault(rel, []).append((name, dest))
    assert {k: sorted(v) for k, v in seen.items()} == {
        "inputs.py": [("write_bytes", "Path('inputs.json')")],
        "revalidation/revalidate.py": [
            ("write_bytes", "script"),
            ("write_text", "work / 'revalidate.json'"),
        ],
        "revalidation/pdf_pages.py": [("open", "sys.argv[2]")],
        "revalidation/check_rows.py": [("open", "argv[3]")],
        "compare/run_c1.py": [
            ("mkdir", "partial"),
            ("replace", "partial, results"),
            ("write_bytes", "results / name"),
        ],
    }


def test_r2_b2_the_bounds_of_the_steps_still_to_run_fit_the_reservation(launch, cmp, tmp_path):
    """R2-B2: a numeric bound for every file the inputs check and the run write (revalidation is
    finished), the launcher's own files included; the run's bound counted twice for its Drive copy
    at close; the sum fits the reservation (lock-spec, section 7)."""
    inputs_mod = importlib.import_module("inputs")  # the bundle is on the path (cmp)
    caps = {
        "the job's streams": getattr(launch, "STREAM_CAP", None),
        "inputs.json": getattr(inputs_mod, "OUTPUT_CAP", None),
        "each output of the run": getattr(cmp["run_c1"], "OUTPUT_CAP", None),
    }
    assert None not in caps.values(), f"no bound: {[k for k, v in caps.items() if v is None]}"
    streams = 2 * caps["the job's streams"]
    bounds = {
        "inputs-check": caps["inputs.json"] + streams + launch.RECORDS_BOUND,
        "run": 4 * caps["each output of the run"] + streams + launch.RECORDS_BOUND,
    }
    assert bounds["inputs-check"] <= launch.DISK_RESERVE
    close = 2 * bounds["run"] + 3 * launch.RECORDS_BOUND  # copy, effective, plan, close record
    assert close <= launch.DISK_RESERVE, (bounds, close)


@WINDOWS
def test_r2_b2_a_stream_is_kept_to_its_cap(launch, tmp_path, monkeypatch):
    monkeypatch.setattr(launch, "STREAM_CAP", 1000, raising=False)
    code = "import sys; sys.stdout.write('x' * 5000); sys.stdout.flush()"
    assert _run(launch, tmp_path, "check-1", code, limit_s=5) == 0
    assert (tmp_path / "phase" / "check-1" / "stdout.txt").stat().st_size == 1000
    assert _log(tmp_path)[-1]["streams_dropped"]["stdout.txt"] == 4000


def test_r2_b2_an_output_past_its_bound_is_never_written(cmp, tmp_path, monkeypatch):
    run_c1 = cmp["run_c1"]
    monkeypatch.setattr(run_c1, "OUTPUT_CAP", 10, raising=False)
    with pytest.raises(Exception) as info:  # noqa: PT011
        run_c1.write(tmp_path, "c1.json", {"rows": list(range(100))})
    assert type(info.value).__name__ == "OutputTooLargeError"
    assert not (tmp_path / "c1.json").exists()


def test_a_relative_entry_path_is_refused_before_any_entry(launch, tmp_path, monkeypatch):
    """The child runs in its execution folder (block IE): a relative ``--config`` would name a file
    there and fail the run; the launcher refuses it before anything is launched or logged."""
    calls = []
    monkeypatch.setattr(launch, "launch", lambda *a, **k: calls.append(a) or 0)
    base = ["--step", "run", "--id", "run-1", "--question", "q", "--"]
    assert launch.main([*base, "--config", "calibration/v0.5.24"]) == 2
    assert launch.main([*base, "--config", str(tmp_path / "absent")]) == 2
    assert not calls
    assert launch.main([*base, "--config", str(tmp_path)]) == 0 and len(calls) == 1


def test_only_check_3s_page_digest_may_be_a_value_that_is_not_a_path(launch, tmp_path, monkeypatch):
    """DECIDE-V0524-R1, item 2: check-3 passes the pinned page text's SHA-256; that option alone
    may carry a value that is not a path, and only a 64-digit lower-case hexadecimal one."""
    calls = []
    monkeypatch.setattr(launch, "launch", lambda *a, **k: calls.append(a) or 0)
    base = ["--step", "revalidation", "--id", "check-9", "--question", "q", "--"]
    pdf = ["--pdf", str(tmp_path)]
    assert launch.main([*base, *pdf, "--pages-sha256", "ab" * 32]) == 0 and len(calls) == 1
    assert launch.main([*base, *pdf, "--pages-sha256", "AB" * 32]) == 2
    assert launch.main([*base, *pdf, "--pages-sha256", "ab" * 31]) == 2
    assert launch.main([*base, "--pdf", "ab" * 32]) == 2
    assert len(calls) == 1
