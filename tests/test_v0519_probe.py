"""Synthetic, network-free tests of the v0.5.19 probe (block DP, PROBE-V0519, #218, #224).

The probe is ``docs/validation/v0.5.19/probe/probe.py``; every input here is made up in a
temporary folder (or a temporary git repository), never real data.
"""

from __future__ import annotations

import concurrent.futures as cf
import gzip
import importlib.util
import io
import json
import re
import shutil
import struct
import subprocess
import tarfile
import threading
import time
import zipfile
import zlib
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "v0519_probe", ROOT / "docs" / "validation" / "v0.5.19" / "probe" / "probe.py"
)
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)


def collect(units_dir: Path, parts) -> dict[str, set[int]]:
    out = {f: set() for f in probe.FAMILIES}
    for f, name in parts:
        out[f] |= {int(x) for x in probe.load_part(units_dir, name)}
    return out


def scan_bytes(tmp_path: Path, data: bytes, with_b4: bool = False):
    acc = probe.Acc(tmp_path / "u", "t")
    ctx = probe.Ctx(tmp_path / "tmp", acc)
    probe.scan_stream(io.BytesIO(data), ctx, with_b4)
    return collect(tmp_path / "u", acc.close()), ctx


def layer_bytes(tmp_path: Path, data: bytes, name: str = "top"):
    acc = probe.Acc(tmp_path / "u", "t")
    ctx = probe.Ctx(tmp_path / "tmp", acc)
    probe.layer(probe.Src(name, data=data), 0, ctx, top=True)
    return collect(tmp_path / "u", acc.close()), ctx


def test_guard_by_name():
    names = (".ssh/config", "a/gnupg/x", "id_rsa", "x/server.pem", ".env", ".env.local",
             "My Tokens/a.txt", "K:/Meu Drive/Pessoal/Segurança/a.txt", "x/Credentials.json",
             "k/private-keys-v1.d/a", "known_hosts", "vm/user-data", "a/b_ed25519.pub")  # fmt: skip
    for p in names:
        assert probe.guarded(p), p
    for p in ("data/tic_123.csv", "docs/report.md", "keys.md", "src/a.py"):
        assert not probe.guarded(p), p


def test_decimal_runs_strip_zeros_and_skip_long_runs(tmp_path):
    vals, ctx = scan_bytes(tmp_path, b"x 0012 y 12345678901 z 9876543210 w 007 0000 v")
    assert {12, 9876543210, 7} <= vals["A"]
    assert not vals["A"] & {1234567890, 2345678901, 0}
    assert dict(ctx.long) == {11: 1}
    assert vals["F"] == vals["I"] == set()


def test_utf16_both_orders(tmp_path):
    for enc in ("utf-16-le", "utf-16-be"):
        vals, _ = scan_bytes(tmp_path / enc, "TIC 123456789 end".encode(enc))
        assert 123456789 in vals["A"], enc


def test_exponent_notation():
    buf = b"a 1.2345e+08 b 1e3 c 1.5e0 d 2.5E1 e 3.14159e2 f x1e5 "
    assert set(probe.exponents(buf, True, True).tolist()) == {123450000, 1000, 25}


def test_float64_int64_and_four_byte_forms(tmp_path):
    data = (b"\x01" + struct.pack("<d", 123456789.0) + b"\x07\x07\x07"
            + struct.pack(">d", 2345678.0) + struct.pack("<q", 987654321) + b"\x05"
            + struct.pack(">q", 8765432))  # fmt: skip
    vals, _ = scan_bytes(tmp_path, data)
    assert {123456789, 2345678} <= vals["F"]
    assert {987654321, 8765432} <= vals["I"]
    v = probe.b4(np.frombuffer(struct.pack("<I", 4000000000) + struct.pack(">I", 77), np.uint8))
    assert {4000000000, 77} <= set(v.tolist())


def bitmap_values(bdir: Path, limit: int) -> set[int]:
    out = set()
    for f in sorted(bdir.glob("*.u8")):
        arr = np.fromfile(f, dtype=np.uint8)
        for i in np.flatnonzero(arr):
            out |= {int(i) * 8 + k for k in range(8) if arr[i] >> k & 1 and int(i) * 8 + k < limit}
    return out


def windows(data: bytes) -> set[int]:
    out = set()
    for i in range(len(data) - 3):
        out |= {int.from_bytes(data[i : i + 4], "little"), int.from_bytes(data[i : i + 4], "big")}
    return out - {0}


def test_four_byte_family_only_in_numpy_and_pickle_layers(tmp_path):
    data = b"\x93NUMPY\x01\x00" + struct.pack("<I", 4242) + struct.pack(">I", 977)
    acc = probe.Acc(tmp_path / "u", "t")
    ctx = probe.Ctx(tmp_path / "tmp", acc)
    probe.layer(probe.Src("x.npy", data=data), 0, ctx, top=True)
    acc.close()
    probe.close_bitmaps()
    assert ctx.b4 == len(data)
    got = bitmap_values(tmp_path / "b4map", 2**32)
    assert got == windows(data)
    assert {4242, 977} <= got
    acc = probe.Acc(tmp_path / "v", "t", bdir=tmp_path / "b4text")
    ctx = probe.Ctx(tmp_path / "tmp", acc)
    probe.layer(probe.Src("x.bin", data=b"\x00\x01" + data[8:]), 0, ctx, top=True)
    acc.close()
    assert ctx.b4 == 0 and not (tmp_path / "b4text").exists()


def test_chunk_boundary_values_found_once(tmp_path, monkeypatch):
    monkeypatch.setattr(probe, "CHUNK", 64)
    monkeypatch.setattr(probe, "CARRY", 16)
    vals, ctx = scan_bytes(tmp_path / "a", b"a" * 60 + b"123456789" + b"b" * 60)
    assert vals["A"] == {123456789}
    assert not ctx.long
    vals, _ = scan_bytes(tmp_path / "b", b"\x07" * 60 + struct.pack("<d", 5555555.0) + b"\x07" * 60)
    assert 5555555 in vals["F"]


def test_containers_and_guarded_members_never_opened(tmp_path, monkeypatch):
    tar_io = io.BytesIO()
    with tarfile.open(fileobj=tar_io, mode="w") as tf:
        body = b"333333333\n"
        info = tarfile.TarInfo("t/b.txt")
        info.size = len(body)
        tf.addfile(info, io.BytesIO(body))
    zip_io = io.BytesIO()
    with zipfile.ZipFile(zip_io, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("a.txt.gz", gzip.compress(b"value 222222222\n"))
        z.writestr("t.tar", tar_io.getvalue())
        z.writestr(".ssh/id_rsa", b"444444444")
        z.writestr("notes/secret-plan.txt", b"555555555")
    opened = []
    real_open = zipfile.ZipFile.open

    def spy(self, name, *a, **k):
        opened.append(name.filename if isinstance(name, zipfile.ZipInfo) else name)
        return real_open(self, name, *a, **k)

    monkeypatch.setattr(zipfile.ZipFile, "open", spy)
    vals, ctx = layer_bytes(tmp_path, zip_io.getvalue())
    assert {222222222, 333333333} <= vals["A"]
    assert not vals["A"] & {444444444, 555555555}
    assert ctx.guarded == [2, 18]
    assert ".ssh/id_rsa" not in opened and "notes/secret-plan.txt" not in opened
    assert {"zip", "gzip", "tar", "text"} <= set(ctx.formats)
    assert ctx.containers["zip"] > 0 and ctx.containers["gzip"] > 0 and ctx.containers["tar"] > 0


def test_partial_layers_are_recorded(tmp_path):
    _, ctx = layer_bytes(tmp_path / "a", b"\x1f\x8b" + b"not a gzip stream at all" * 4)
    assert any(k.startswith("gzip") for k in ctx.partial)
    _, ctx = layer_bytes(tmp_path / "b", b"(\xb5/\xfd" + b"\x00" * 32)
    assert "no reader: zstd" in ctx.partial


def make_root(root: Path, files: dict[str, bytes]) -> None:
    for rel, data in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def threads(**k):
    return cf.ThreadPoolExecutor(**k)


def test_plan_and_run_never_open_guarded_paths(tmp_path, monkeypatch):
    root, state = tmp_path / "root", tmp_path / "probe" / "state"
    make_root(root, {"a/data.txt": b"123456789", ".ssh/id_ed25519": b"999999999",
                     "b/Secrets/x.txt": b"888888888", "c/k.pem": b"777"})  # fmt: skip
    pl = probe.plan(state, [("cache", str(root))], [str(state.parent)], git_dirs=[])
    assert pl["guarded"]["cache"] == [3, 21]
    assert [f[0] for u in pl["units"] for f in u["files"]] == [
        str(root / "a/data.txt").replace("\\", "/")
    ]
    opened = []
    monkeypatch.setattr(
        probe,
        "open",
        lambda p, *a, **k: (opened.append(str(p)), open(p, *a, **k))[1],
        raising=False,
    )
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    assert not any(probe.guarded(p) for p in opened)
    assert any(p.endswith("data.txt") for p in opened)


def git(repo: Path, *args: str, data: bytes | None = None) -> None:
    cfg = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(
        ["git", "-C", str(repo), *cfg, *args], check=True, capture_output=True, input=data
    )


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_git_objects_read_and_guarded_blobs_never_requested(tmp_path):
    repo, state = tmp_path / "repo", tmp_path / "probe" / "state"
    make_root(repo, {"data.txt": b"TIC 123456789\n", ".ssh/known": b"987654321\n",
                     "keys/a.pem": b"876543210\n"})  # fmt: skip
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "m")
    make_root(repo, {"x/.env": b"765432109\n"})
    git(repo, "add", "x/.env")
    empty = tmp_path / "empty"
    empty.mkdir()
    probe.plan(state, [("cache", str(empty))], [str(state.parent)], git_dirs=[str(repo / ".git")])
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    g = json.loads((state / "git-plan.json").read_text(encoding="utf-8"))
    assert g["stores"] == 1 and g["guarded_blobs"][0] == 3
    vals = {f: set() for f in probe.FAMILIES}
    for m in probe.done_units(state).values():
        for f, v in collect(state / "units", m["parts"]).items():
            vals[f] |= v
    assert 123456789 in vals["A"]
    assert not vals["A"] & {987654321, 876543210, 765432109}


def test_merge_counts_frozen_size_and_rule(tmp_path):
    root, state = tmp_path / "root", tmp_path / "probe" / "state"
    npy = b"\x93NUMPY\x01\x00" + struct.pack("<I", 4242)
    files = {"a.txt": b"12 345 6789 12345 999999 1000000\n", "b.bin": struct.pack("<d", 4321.0),
             "c.npy": npy}  # fmt: skip
    make_root(root, files)
    probe.plan(state, [("cache", str(root))], [str(state.parent)], git_dirs=[])
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    res = probe.merge(state, tmp_path / "out.json", digits=6, gaps=5, pack=0)
    names = [str(root / n).replace("\\", "/") for n in files]
    af = {12, 345, 6789, 12345, 999999, 4321}
    af |= {int(x) for n in names for x in re.findall(r"[0-9]+", n) if 0 < int(x) < 10**6}
    eight = set()
    for data in files.values():
        b = np.frombuffer(data, np.uint8)
        eight |= {int(v) for v in np.concatenate((probe.f8(b), probe.i8(b))) if v < 10**6}
    want = af | eight | {v for v in windows(npy) if v < 10**6}
    assert 4242 in want
    by_d = {str(d): sum(1 for v in want if len(str(v)) == d) for d in range(1, 7)}
    assert res["M_d_all_forms"] == by_d
    assert res["eight_byte_set_by_digits"] == {
        str(d): sum(1 for v in eight if len(str(v)) == d) for d in range(1, 7)
    }
    assert res["B4"]["distinct_content_bytes"] == len(npy)
    text = (json.dumps({"gap": "catch-all", "kind": "bounded", "schema": probe.GAP_SCHEMA,
                        "tics": sorted(want)}, indent=1) + "\n").encode()  # fmt: skip
    assert res["frozen"]["plain_bytes"] == res["frozen"]["zlib6_plain_read"] == len(text)
    assert res["frozen"]["zlib6_bytes"] == len(zlib.compress(text, 6))
    assert res["rule"]["result"] == "CONTINUE"
    assert res["labels"] == ["exploratory", "method_status: not_validated"]


def test_empty_frozen_set_matches_json():
    bm = np.zeros(10**3 // 8 + 1, np.uint8)
    text = (json.dumps({"gap": "catch-all", "kind": "bounded", "schema": probe.GAP_SCHEMA,
                        "tics": []}, indent=1) + "\n").encode()  # fmt: skip
    plain, comp, done = probe.frozen_zlib(bm, 10**3)
    assert (plain, comp, done) == (len(text), len(zlib.compress(text, 6)), True)
    assert probe.plain_size({1: 0, 2: 0, 3: 0}) == len(text)
    probe.set_bits(bm, np.array([5, 50, 500], np.uint64), 10**3)
    assert probe.frozen_zlib(bm, 10**3, stop_at=0)[2] is False


def test_resume_reads_again_only_changed_content(tmp_path):
    root, state = tmp_path / "root", tmp_path / "probe" / "state"
    make_root(root, {"a.txt": b"111111\n"})
    probe.plan(state, [("cache", str(root))], [str(state.parent)], git_dirs=[])
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    first = probe.done_units(state)["f000000"]["files"][0]["sha256"]
    stamp = (state / "units" / "f000000.json").stat().st_mtime_ns
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    assert (state / "units" / "f000000.json").stat().st_mtime_ns == stamp
    (root / "a.txt").write_bytes(b"222222\n")
    assert probe.run(state, pool=threads, limits=lambda: (2, 1)) == 0
    again = probe.done_units(state)["f000000"]
    assert again["files"][0]["sha256"] != first
    assert 222222 in collect(state / "units", again["parts"])["A"]


def test_cpu_cap_stops_and_merge_refuses(tmp_path, monkeypatch):
    root, state = tmp_path / "root", tmp_path / "probe" / "state"
    make_root(root, {f"d{i}/a.txt": b"x 123" for i in range(3)})
    monkeypatch.setattr(probe, "UNIT_FILES", 1)
    probe.plan(state, [("cache", str(root))], [str(state.parent)], git_dirs=[])
    assert probe.run(state, cap_s=0.0, pool=threads, limits=lambda: (1, 1)) == 3
    st = json.loads((state / "status.json").read_text(encoding="utf-8"))
    assert st["status"] == "stopped at 80 % of the CPU cap"
    with pytest.raises(SystemExit):
        probe.merge(state, tmp_path / "out.json", digits=6, gaps=5, pack=0)


def test_drive_units_respect_the_download_limit(tmp_path, monkeypatch):
    state = tmp_path / "state"
    state.mkdir()
    units = [{"id": f"f{i:06d}", "drive": i < 6, "files": []} for i in range(8)]
    (state / "plan.json").write_text(json.dumps({"units": units, "git_dirs": [], "allowed": []}))
    lock, now, peak = threading.Lock(), {"drive": 0, "all": 0}, {"drive": 0, "all": 0}

    def fake(unit, st):
        with lock:
            now["all"] += 1
            now["drive"] += unit["drive"]
            peak["all"], peak["drive"] = (
                max(peak["all"], now["all"]),
                max(peak["drive"], now["drive"]),
            )
        time.sleep(0.05)
        with lock:
            now["all"] -= 1
            now["drive"] -= unit["drive"]
        meta = {"id": unit["id"], "files": [], "parts": [], "cpu_s": 0.0}
        probe.write_meta(Path(st) / "units", unit["id"], meta)
        return meta

    monkeypatch.setattr(probe, "file_unit", fake)
    assert probe.run(state, pool=threads, limits=lambda: (4, 1)) == 0
    assert peak["drive"] == 1 and peak["all"] <= 4


def test_runner_memory_measure():
    assert probe.physical_memory() > 2**30
    assert 20 < probe.runner_bytes_per_value(10**5) < 1000


def test_decision_rule_boundaries():
    assert probe.decide(500_000_000, 0.20, True) == "CONTINUE"
    assert probe.decide(500_000_001, 0.0, True) == "STOP"
    assert probe.decide(0, 0.2000001, True) == "STOP"
    assert probe.decide(0, 0.0, False) == "STOP"
