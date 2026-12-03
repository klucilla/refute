"""scripts/launch_pinned.ps1 builds its mask in 64 bits and pins the child to it at BelowNormal
priority from its creation (v0.5.19, block DD: block DC's launcher set [IntPtr]0xFFFFFF00, the
int32 -256, after the child had started, so the child ran unpinned). Windows only; no network.

The launched runs use the machine's last logical processor, so a local run stays off CPUs 0 to 7
and a CI runner with few CPUs still has it."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "scripts" / "launch_pinned.ps1"
POWERSHELL = shutil.which("powershell") if sys.platform == "win32" else None
LAST = (os.cpu_count() or 1) - 1
BELOW_NORMAL_PRIORITY_CLASS = 0x4000


def test_the_launcher_has_no_hex_literal_mask():
    """The source never casts a hex literal to IntPtr (the int32 trap); it runs everywhere."""
    text = LAUNCHER.read_text(encoding="utf-8")
    code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    assert not re.search(r"\[IntPtr\]\s*0x", code, re.IGNORECASE)
    assert "BelowNormal" in code
    assert "[int64]1 -shl" in code


windows = pytest.mark.skipif(POWERSHELL is None, reason="Windows PowerShell only")


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(LAUNCHER), *args],
        capture_output=True,
        text=True,
        timeout=120,
    )


@windows
@pytest.mark.parametrize(
    ("threads", "mask"),
    [
        ("8-31", "0xFFFFFF00"),  # 4294967040: above the int32 range, the case that failed
        ("31-31", "0x80000000"),  # the int32 sign bit alone
        ("0-31", "0xFFFFFFFF"),
        ("0-7", "0xFF"),
        ("32-33", "0x300000000"),
    ],
)
def test_the_mask_is_built_in_64_bits(threads, mask):
    out = _run("-Threads", threads, "-MaskOnly")
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == mask
    first, last = map(int, threads.split("-"))
    assert int(mask, 16) == sum(1 << i for i in range(first, last + 1))


@windows
@pytest.mark.parametrize("threads", ["31-8", "8", "0-64"])
def test_an_invalid_range_is_refused(threads):
    assert _run("-Threads", threads, "-MaskOnly").returncode != 0


PROBE = """import ctypes, sys, time
from ctypes import wintypes
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetCurrentProcess.restype = wintypes.HANDLE
k.GetProcessAffinityMask.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(ctypes.c_size_t),
    ctypes.POINTER(ctypes.c_size_t),
]
k.GetPriorityClass.argtypes = [wintypes.HANDLE]
k.GetPriorityClass.restype = wintypes.DWORD
process, system = ctypes.c_size_t(), ctypes.c_size_t()
k.GetProcessAffinityMask(k.GetCurrentProcess(), ctypes.byref(process), ctypes.byref(system))
print(hex(process.value), hex(k.GetPriorityClass(k.GetCurrentProcess())), sys.argv[1:])
time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 0)
"""


@windows
def test_the_child_is_pinned_and_below_normal_from_its_start(tmp_path):
    """The child reads its own mask and class at its first statement: the launcher's mask and
    BELOW_NORMAL_PRIORITY_CLASS (0x4000). It sleeps, so the launcher also reads it alive."""
    probe = tmp_path / "probe.py"
    probe.write_text(PROBE)
    log = tmp_path / "run"
    threads = f"{LAST}-{LAST}"
    want = hex(1 << LAST)
    shown = "0x" + format(1 << LAST, "X")
    out = _run("-Script", str(probe), "-Arguments", "2,b c", "-Log", str(log), "-Threads", threads)
    assert out.returncode == 0, out.stderr
    line = out.stdout.splitlines()[0]
    assert f" affinity={shown} " in line
    assert " priority=BelowNormal " in line
    assert f"child_affinity={shown} " in line
    assert "child_priority=BelowNormal" in line
    assert "exit=0" in out.stdout
    got = (tmp_path / "run.out.txt").read_text().strip()
    assert got == f"{want} {hex(BELOW_NORMAL_PRIORITY_CLASS)} ['2', 'b c']"
    assert (tmp_path / "run.pid").read_text().strip().isdigit()


@windows
def test_the_check_log_gets_one_appended_json_line(tmp_path):
    probe = tmp_path / "probe.py"
    probe.write_text(PROBE)
    check = tmp_path / "check.jsonl"
    check.write_bytes(b'{"event":"earlier"}\n')
    threads = f"{LAST}-{LAST}"
    out = _run(
        "-Script", str(probe), "-Arguments", "1", "-Log", str(tmp_path / "run"),
        "-Threads", threads, "-CheckLog", str(check),
    )  # fmt: skip
    assert out.returncode == 0, out.stderr
    raw = check.read_bytes()
    assert raw.startswith(b'{"event":"earlier"}\n') and not raw.startswith(b"\xef\xbb\xbf")
    lines = raw.decode("utf-8").splitlines()
    assert len(lines) == 2
    entry = json.loads(lines[1])
    assert entry["event"] == "launcher_check"
    assert entry["mask"] == "0x" + format(1 << LAST, "X")
    assert entry["mask_decimal"] == 1 << LAST
    assert entry["launcher_priority"] == "BelowNormal"
    assert entry["child_affinity"] == entry["mask"]
    assert entry["child_priority"] == "BelowNormal"
    assert entry["exit_code"] == 0 and entry["ok"] is True
    assert entry["launcher_sha256"] == hashlib.sha256(LAUNCHER.read_bytes()).hexdigest()


@windows
def test_the_launcher_returns_the_exit_code_of_the_script(tmp_path):
    probe = tmp_path / "fail.py"
    probe.write_text("raise SystemExit(3)\n")
    out = _run("-Script", str(probe), "-Log", str(tmp_path / "run"), "-Threads", f"{LAST}-{LAST}")
    assert out.returncode == 3 and "exit=3" in out.stdout
