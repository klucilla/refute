"""v0.5.19 block DN (#218, #224; PREPLOCK-V0519): the lock's input tools, on synthetic data only.

``lock/tools/scan_shards.py`` must give ``exposed_tics.scan_extra``'s answer (on a root with no
secret-named file) and ``exposed_tics.main``'s inventory, sharded and resumed, and stop when a
folder changed since its shard was scanned; ``gap_superset.py`` never opens a secret, reads each
format whole (or leaves it residual) and attaches a structured bound only where its reader
verified it; ``zenodo_superset.collect`` reads every version and stops on an unread mention;
``build_lock.py`` builds the lock inputs that ``runner19`` reads (a real parent and lock commit),
and stops on every difference it names. The cases of Codex's lock round 19 are reproduced here.
No network: every answer is synthetic; no real target list, product or catalogue. Labels:
``exploratory``, ``method_status: not_validated``.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "docs" / "validation" / "v0.5.19" / "lock" / "tools"


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_test_v0519", TOOLS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, str(TOOLS))
sys.path.insert(1, str(ROOT / "docs" / "validation" / "v0.5.19" / "tools"))
import build_lock as bl  # noqa: E402
import gap_superset as gs  # noqa: E402
import runner19 as r  # noqa: E402
import scan_shards as ss  # noqa: E402  (importable by name: the process pool pickles its worker)
import zenodo_superset as zs  # noqa: E402

PRODUCT = "tess2019032160000-s0008-0000000350445771-0136-s_lc.fits"


def zip_bytes(names: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n, b in names.items():
            z.writestr(n, b)
    return buf.getvalue()


def make_tree(root: Path) -> None:
    """A synthetic off-repository folder with every case of ``scan_extra``."""
    files = {
        "top.json": json.dumps({"tic": 111, "order": [222, 333]}).encode(),
        "a/ok.csv": b"TIC ID,x\n444,1\n555,2\n",
        "a/notes.txt": b"we looked at TIC 666 here\n",
        "a/b/bad.json": b'{"tic": 777, "x": [1, 2',
        "a/b/lines.jsonl": b'{"tid": 888}\nnot json\n{"pool": [999]}\n',
        "a/b/c/TIC-1212/run.log": b"nothing\n",
        "a/b/c/deep.yaml": b"target: TIC 1313\n",
        f"d/{PRODUCT}": b"SIMPLE  = T",
        "d/0f3a9c.fits": b"SIMPLE  = T",
        "d/image.png": b"\x89PNG\r\n",
        "d/raw": b"\x00\x01",
        "d/bundle.zip": zip_bytes({f"x/{PRODUCT}": b"1", "y/TIC 1414.txt": b"2"}),
        "d/broken.zip": b"not a zip",
        "e/f/g/h.md": b"TIC-1515 and TIC 1616\n",
        "e/f/i.csv": b"tic_id\nTIC 1717\n",
    }
    for rel, data in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (root / "empty" / "nested").mkdir(parents=True)


def sharded(root: Path, state: Path, split: int):
    state.mkdir(parents=True, exist_ok=True)
    pl = ss.plan(str(root), split)
    ss.write_whole(state / "plan.json", pl)
    for s in pl["shards"]:
        ss.write_whole(state / f"{s['id']:05d}.json", ss.scan_shard(s))
    return pl


@pytest.mark.parametrize("split", [0, 1, 3, 10_000])
def test_shards_equal_serial_scan_extra(tmp_path: Path, split: int) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    et = ss.tool()
    want = et.scan_extra(root, False)
    pl = sharded(root, tmp_path / "state", split)
    if split == 0:
        assert len(pl["shards"]) > 5
    m = ss.merge(tmp_path / "state")
    got = (m["sources"], m["gaps"], set(m["union"]), m["n"])
    assert got == want
    assert {111, 222, 333, 444, 555, 666, 888, 999, 1212, 1313, 350445771} <= set(m["union"])
    assert 777 not in m["union"]  # a JSON that does not parse is read by tokens only: a gap
    assert {"source": (root / "a/b/bad.json").as_posix(), "bounded": False,
            "scope": "JSON does not parse: tokens and product names only"} in m["gaps"]  # fmt: skip
    kinds = {k for _r, k, _s in m["unread"]}
    assert kinds == {"zip members' content", "binary files (.png)", "binary files (no suffix)",
                     "FITS files whose name carries no TIC"}  # fmt: skip
    assert m["also_read"] == [[(root / "d" / PRODUCT).as_posix(),
                               "FITS files whose name carries a TIC", 11]]  # fmt: skip


def test_merge_stops_when_a_folder_changed_since_its_shard(tmp_path: Path) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    st = tmp_path / "state"
    sharded(root, st, 1)
    ss.merge(st)  # unchanged: it merges
    (root / "e" / "f" / "i.csv").write_bytes(b"tic_id\nTIC 1717\nTIC 1818\n")
    with pytest.raises(ValueError, match="changed since it was scanned"):
        ss.merge(st)
    st2 = tmp_path / "state2"
    sharded(root, st2, 1)
    (root / "new" / "deeper").mkdir(parents=True)  # a folder the plan does not hold
    (root / "new" / "deeper" / "x.txt").write_bytes(b"TIC 1919\n")
    with pytest.raises(ValueError, match="changed since the plan"):
        ss.merge(st2)


def test_a_secret_is_never_opened_by_the_scan(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    (root / "keys").mkdir()
    (root / "keys" / ".env").write_bytes(b"TIC 5555\n")
    (root / "keys" / "notes.txt").write_bytes(b"TIC 5656\n")
    real = Path.read_bytes

    def guarded(self):
        assert not gs.secret(str(self)), f"opened {self}"
        return real(self)

    monkeypatch.setattr(Path, "read_bytes", guarded)
    st = tmp_path / "state"
    sharded(root, st, 1)
    m = ss.merge(st)
    assert 5656 in m["union"] and 5555 not in m["union"]
    assert [(root / "keys" / ".env").as_posix(), ss.SECRET_KIND, 9] in m["unread"]


def test_run_resumes_and_skips_finished_shards(tmp_path: Path) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    st = tmp_path / "state"
    st.mkdir()
    ss.write_whole(st / "plan.json", ss.plan(str(root), 1))
    first = ss.run(st, workers=1, minutes=0)  # a batch that ends before it starts
    assert first["done_now"] == 0 and first["left"] == first["shards"]
    done = ss.run(st, workers=2, minutes=5)
    assert done["left"] == 0
    stamp = {p.name: p.stat().st_mtime_ns for p in st.glob("0*.json")}
    again = ss.run(st, workers=2, minutes=5)
    assert again["done_now"] == 0
    assert stamp == {p.name: p.stat().st_mtime_ns for p in st.glob("0*.json")}
    assert not list(st.glob("*.part"))
    et = ss.tool()
    m = ss.merge(st)
    assert (m["sources"], m["gaps"], set(m["union"]), m["n"]) == et.scan_extra(root, False)


def test_plan_refuses_the_security_folder(tmp_path: Path) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    (root / "a" / "Segurança").mkdir()
    with pytest.raises(SystemExit):
        ss.plan(str(root), 1)


def test_merge_refuses_a_shard_of_another_plan(tmp_path: Path) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    st = tmp_path / "state"
    pl = sharded(root, st, 1)
    other = json.loads((st / "00001.json").read_text(encoding="utf-8"))
    other["shard"] = pl["shards"][2]
    ss.write_whole(st / "00001.json", other)
    with pytest.raises(ValueError, match="not the planned one"):
        ss.merge(st)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                          text=True).stdout.strip()  # fmt: skip


def required_repo(tmp_path: Path, et) -> Path:
    """A tiny git repository holding exposed_tics.REQUIRED's records (synthetic TICs)."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.invalid")
    git(repo, "config", "user.name", "t")
    git(repo, "config", "core.autocrlf", "false")
    bodies = {
        "docs/validation/v0.5.6/part-b-exposure.json": {"exposed_tics": [10, 11]},
        "docs/validation/v0.5.13/step3/pools-r3.json": {"order": {"DEV-H": [12], "DEV-T": [13]}},
        "docs/validation/v0.5.13/manifests/s3-manifest-r.json": {"stars": [{"tic": 14}]},
    }
    assert set(bodies) == {p for p, _k in et.REQUIRED}
    for rel, body in bodies.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(body), encoding="utf-8")
    (repo / "notes.md").write_text("TIC 15\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "synthetic")
    return repo


def test_inventory_equals_the_serial_main(tmp_path: Path, monkeypatch) -> None:
    serial, shards = ss.tool(), ss.tool()
    repo = required_repo(tmp_path, serial)
    serial.ROOT = shards.ROOT = repo
    make_tree(repo / ".cache")
    other = tmp_path / "drive"
    make_tree(other)
    monkeypatch.chdir(repo)
    assert serial.main([str(tmp_path / "serial.json"), "--extra", str(other), "--extra",
                        ".cache"]) == 0  # fmt: skip
    st1, st2 = tmp_path / "s1", tmp_path / "s2"
    sharded(other, st1, 1)
    sharded(Path(".cache"), st2, 2)
    assert ss.inventory(str(tmp_path / "sharded.json"), [st1, st2], et=shards) == 0
    a = (tmp_path / "serial.json").read_bytes()
    assert a == (tmp_path / "sharded.json").read_bytes()
    inv = json.loads(a)
    assert {g["source"] for g in inv["gaps"]} >= {"the Zenodo records", other.as_posix()}
    assert "the project cache" not in {g["source"] for g in inv["gaps"]}


# --- the state folder is never scanned --------------------------------------------------------


def test_an_excluded_state_folder_is_a_gap_and_the_scan_is_stable(tmp_path: Path) -> None:
    root = tmp_path / "extra"
    make_tree(root)
    want = ss.tool().scan_extra(root, False)  # before any state exists
    state = root / "state"
    exclude = [state.as_posix()]
    for split in (0, 1, 10_000):
        st = state / f"s{split}"
        st.mkdir(parents=True)
        ss.write_whole(st / "plan.json", ss.plan(str(root), split, exclude))
        assert ss.run(st, workers=1, minutes=5)["left"] == 0
        m = ss.merge(st)
        ss.write_whole(st / "merged.json", m)
        assert not any(s["path"].startswith(state.as_posix()) for s in m["sources"])
        assert {"source": state.as_posix(), "bounded": False,
                "scope": ss.EXCLUDED_SCOPE} in m["gaps"]  # fmt: skip
        if split == 0:
            first = bl.scan_digest(m)
        assert bl.scan_digest(m) == first  # later states (inside it) change nothing
    assert set(m["union"]) == want[2] and m["n"] == want[3]
    assert m["sources"] == want[0]


# --- gap_superset: secrets and text ------------------------------------------------------------


def test_a_secret_is_never_opened(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    for rel in (
        "vm/ssh/refute_vm_ed25519",
        "vm/gnupg/private-keys-v1.d/ABC.key",
        "x/id_rsa",
        "x/known_hosts",
        "x/.env",
    ):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"TIC 123456 secret material")
    opened = []
    real_open = open
    monkeypatch.setattr(
        "builtins.open", lambda f, *a, **k: opened.append(f) or real_open(f, *a, **k)
    )
    for rel in (
        "vm/ssh/refute_vm_ed25519",
        "vm/gnupg/private-keys-v1.d/ABC.key",
        "x/id_rsa",
        "x/known_hosts",
        "x/.env",
    ):
        rec = gs.one_file((rel, "binary files (no suffix)", 26, str(tmp_path / "tmp")))
        assert rec["method"] == "secret: not opened" and "sha256" not in rec
        assert 123456 not in rec["tics"] and rec["residual"] == [rel]
        assert gs.bound_of(rel) == "secrets-not-opened"
    assert opened == []
    z = zip_bytes({"keys/id_ed25519": b"TIC 999 key", "ok/notes": b"TIC 4242\n"})
    tics, res = gs.member_tics("bundle.zip", z)
    assert 999 not in tics and 4242 in tics and res == ["bundle.zip!keys/id_ed25519"]


def test_text_of_no_rule_suffix_is_read_by_the_history_rule() -> None:
    tics, res = gs.member_tics("MANIFEST.sha256", b"abc  TIC-777/x.json\nTIC 8888\n")
    assert {777, 8888} <= tics and res == []
    tics, res = gs.member_tics("blob.bin", b"\x00\x01TIC 31337")
    assert 31337 in tics and res == ["blob.bin"]
    assert gs.all_integers(b"a 0042 b 1234567890123 c 77") == {42, 1234567890123, 77}
    assert 123 in gs.all_integers(b'{"tic": "\\u0031\\u0032\\u0033"}')  # JSON escapes


def test_codex_r19_readers_drop_no_tic() -> None:
    """Lock round 19, finding 2: each case read whole, or left residual."""
    multiline = b'TIC ID,note\n"12345","a\nb"\n67890,x\n'
    assert {12345, 67890} <= gs.member_tics("t.csv", multiline)[0]
    tics, res = gs.member_tics("u.csv", "TIC ID,x\n24680,1\n".encode("utf-16"))
    assert 24680 in tics and res == []
    tics, res = gs.member_tics("m.json", b'{"tic": 13579, "x": [')  # malformed JSON member
    assert 13579 in tics and res == []
    hexed = b"%PDF-1.4\n1 0 obj<<>>\nBT <54494320313233343536> Tj ET\nendobj\n"  # TIC 123456
    tics, res = gs.member_tics("p.pdf", hexed)
    assert 123456 in tics and res == []
    lzw = b"%PDF-1.4\n1 0 obj<</Length 3 /Filter /LZWDecode>>stream\nabc\nendstream endobj\n"
    assert gs.member_tics("p.pdf", lzw)[1] == ["p.pdf"]
    import base64  # noqa: PLC0415
    import zlib  # noqa: PLC0415

    a85 = base64.a85encode(zlib.compress(b"BT (TIC 97) Tj (8642) Tj ET")) + b"~>"
    chained = (b"%PDF-1.4\n1 0 obj<</Filter [/ASCII85Decode /FlateDecode]>>stream\n" + a85
               + b"\nendstream endobj\n")  # fmt: skip
    tics, res = gs.member_tics("p.pdf", chained)
    assert {97, 8642} <= tics and res == []
    tics, res = gs.member_tics("x.rpc", b"not the bytes of the case\n")  # a tamper fixture
    assert res == []
    assert 1234567890123 in gs.member_tics("n.json", b'{"tic": 1234567890123}')[0]


def rpc_case(meta: dict, body: bytes) -> bytes:
    raw = json.dumps(meta).encode()
    return gs.RPC_MAGIC + len(raw).to_bytes(8, "little") + raw + body


def test_new_formats_are_read_or_bound_by_their_reader(tmp_path: Path, monkeypatch) -> None:
    import zlib  # noqa: PLC0415

    meta = {"target": "x", "tic": 314159, "arrays": [["flux", "<f8", [3]], ["ok", "|b1", [2]]]}
    tics, res = gs.member_tics("c.rpc", rpc_case(meta, b"\0" * 26))
    assert 314159 in tics and res == []
    assert gs.member_tics("c.rpc", rpc_case(meta, b"\0" * 25))[1] == ["c.rpc"]  # sizes do not close
    pyc = b"\x6f\x0d\r\n" + b"\0" * 12 + b"\xfa\x08TIC 2718"
    tics, res = gs.member_tics("m.cpython-313.pyc", pyc)
    assert 2718 in tics and res == []
    chunk = b"Comment\0TIC 1618"
    png = (b"\x89PNG\r\n\x1a\n" + len(chunk).to_bytes(4, "big") + b"tEXt" + chunk + b"\0" * 4
           + b"\0\0\0\0IEND\xaeB`\x82")  # fmt: skip
    tics, res = gs.member_tics("plot.png", png)
    assert 1618 in tics and res == [{"member": "plot.png", "bound": "images-and-fonts",
                                     "evidence": {"format": "PNG", "text_chunks": 1}}]  # fmt: skip
    z = zlib.compress(b"TIC 1719")
    ztxt = b"k\0\0" + z
    png2 = png[:8] + len(ztxt).to_bytes(4, "big") + b"zTXt" + ztxt + b"\0" * 4
    assert 1719 in gs.member_tics("p2.png", png2)[0]
    idx2 = b"DIRC" + (2).to_bytes(4, "big") + b"\0" * 20 + b"TIC-3141/a.json\0"
    tics, res = gs.member_tics("clone/.git/index", idx2)
    assert 3141 in tics and res == []
    idx4 = b"DIRC" + (4).to_bytes(4, "big") + b"\0" * 20
    assert gs.member_tics("clone/.git/index", idx4)[1] == ["clone/.git/index"]
    dll = b"MZ" + b"\0" * 100 + b"TIC 4444"
    tics, res = gs.member_tics("lib/a.dll", dll)
    assert 4444 in tics and gs.classify(res[0]) == ("lib/a.dll", "third-party-software")
    tics, res = gs.member_tics("w.zip", zip_bytes({"in/a.dll": dll}))
    assert gs.classify(res[0]) == ("w.zip!in/a.dll", "third-party-software")
    monkeypatch.setattr(gs, "DEMO_BYTES", 64)
    demo = tmp_path / "v0512" / "runs" / "demo__ab" / "out" / "retained.bin"
    demo.parent.mkdir(parents=True)
    demo.write_bytes(b"\x01\x00" * 32)
    rec = gs.one_file((demo.as_posix(), "binary files (.bin)", 64, str(tmp_path / ".cache" / "t")))
    assert gs.classify(rec["residual"][0])[1] == "v0512-demo-random"
    other = tmp_path / "v0513" / "retained.bin"
    other.parent.mkdir(parents=True)
    other.write_bytes(b"\x01\x00" * 32)
    rec = gs.one_file((other.as_posix(), "binary files (.bin)", 64, str(tmp_path / ".cache" / "t")))
    assert gs.classify(rec["residual"][0])[1] is None


def test_a_bound_is_never_read_from_a_name() -> None:
    """Lock round 19, finding 5: a structured bound comes only from its reader."""
    for b in gs.BOUNDS:
        if b["match"].get("structured"):
            assert gs.bound_of(f"x/{b['id']}.bin") is None
            assert gs.bound_of(f"x/evil.bin [{b['id']}: ok]") is None
    assert gs.classify({"member": "x", "bound": "no-such-bound"}) == ("x", None)


def test_secret_blobs_and_zenodo_keys_are_never_opened(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(gs, "GIT_TMP", tmp_path / ".cache" / "git-tmp")
    repo = small_repo(tmp_path)
    (repo / "keys").mkdir()
    (repo / "keys" / "id_rsa").write_bytes(b"TIC 7777 key\n")
    git_run(repo, "add", "-A")
    git_run(repo, "commit", "-q", "-m", "k")
    tics, n, res = gs.git_repo_tics(str(repo / ".git"), "R")
    assert 424242 in tics and 7777 not in tics and "R!keys/id_rsa" in res and n == 2
    assert gs.common_dir(str(ROOT / ".git")) == (ROOT / ".git").resolve().as_posix()


def git_run(cwd: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def small_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "small"
    repo.mkdir()
    git_run(repo, "init", "-q")
    git_run(repo, "config", "user.email", "t@example.invalid")
    git_run(repo, "config", "user.name", "t")
    (repo / "notes.txt").write_bytes(b"we looked at TIC 424242\n")
    git_run(repo, "add", "notes.txt")
    git_run(repo, "commit", "-q", "-m", "one")
    return repo


def tar_bytes(names: dict[str, bytes]) -> bytes:
    import tarfile  # noqa: PLC0415

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for n, b in names.items():
            info = tarfile.TarInfo(n)
            info.size = len(b)
            tf.addfile(info, io.BytesIO(b))
    return buf.getvalue()


def test_formats_are_read_by_content_as_well_as_by_name(tmp_path: Path, monkeypatch) -> None:
    import gzip  # noqa: PLC0415
    import pickle  # noqa: PLC0415
    import zlib  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    from astropy.io import fits  # noqa: PLC0415

    monkeypatch.setattr(gs, "GIT_TMP", tmp_path / ".cache" / "git-tmp")
    hdr = fits.PrimaryHDU()
    hdr.header["TICID"] = 111222
    buf = io.BytesIO()
    hdr.writeto(buf)
    cases = {
        "store/abc": (buf.getvalue(), 111222),  # FITS with no suffix
        "x.blob": (gzip.compress(b'{"tic": 333444}'), 333444),  # gzip by magic
        "dataset": (pickle.dumps({"tic_id": [555666]}, protocol=4), 555666),  # pickle by magic
        "arr": (pickle.dumps({"tics": np.array([777888], dtype="<i8")}, protocol=5), 777888),
        "conf.reg": ('{"tic": 999000}'.encode("utf-16"), 999000),  # UTF-16 with its BOM
        "r/.git/objects/ab/" + "c" * 38: (zlib.compress(b"blob 15\0TIC 12121212 x"), 12121212),
    }
    for name, (data, tic) in cases.items():
        tics, res = gs.member_tics(name, data)
        assert tic in tics and res == [], name
    repo = small_repo(tmp_path)
    git_run(repo, "bundle", "create", "b.bundle", "--all")
    tics, res = gs.member_tics(
        "c.zip", zip_bytes({"round/b.bundle": (repo / "b.bundle").read_bytes()})
    )
    assert 424242 in tics and res == []
    git_run(repo, "repack", "-a", "-d", "-q")
    pack = next((repo / ".git" / "objects" / "pack").glob("*.pack"))
    idx = pack.with_suffix(".idx")
    members = {f"clone/.git/objects/pack/{pack.name}": pack.read_bytes(),
               f"clone/.git/objects/pack/{idx.name}": idx.read_bytes()}  # fmt: skip
    tics, res = gs.member_tics("vm.tar", tar_bytes(members))
    assert 424242 in tics and res == []  # the pack's index is read for tokens: no residual
    assert not list((tmp_path / ".cache" / "git-tmp").iterdir())  # read-only packs removed too


def test_pdf_fits_tables_and_parquet_are_read(tmp_path: Path) -> None:
    import zlib  # noqa: PLC0415

    from astropy.io import fits  # noqa: PLC0415

    body = zlib.compress(b"BT (TIC) Tj (5150) Tj ET")
    pdf = b"%%PDF-1.4\n1 0 obj<</Length %d /Filter /FlateDecode>>stream\n%s\nendstream endobj\n" % (
        len(body), body)  # fmt: skip
    tics, res = gs.member_tics("paper.pdf", pdf)
    assert 5150 in tics and res == []
    cid = pdf.replace(b"%PDF-1.4\n", b"%PDF-1.4\n2 0 obj<</Type /Font /Subtype /Type0>>endobj\n")
    assert gs.member_tics("paper.pdf", cid)[1] == ["paper.pdf"]
    table = fits.BinTableHDU.from_columns([fits.Column(name="TICID", format="K", array=[13579])])
    buf = io.BytesIO()
    fits.HDUList([fits.PrimaryHDU(), table]).writeto(buf)
    assert gs.member_tics("cat.fits", buf.getvalue()) == ({13579}, [])
    buf = io.BytesIO()
    fits.PrimaryHDU(data=[[1.0, 2.0]]).writeto(buf)
    assert gs.member_tics("synthetic/tpf.fits", buf.getvalue()) == (set(), [])
    pa = pytest.importorskip("pyarrow")
    import pyarrow.parquet as pq  # noqa: PLC0415

    out = io.BytesIO()
    pq.write_table(pa.table({"tic_id": [246810], "note": ["TIC 97531"], "x": [1]}), out)
    tics, res = gs.member_tics("frame.parquet", out.getvalue())
    assert {246810, 97531} <= tics and 1 not in tics and res == []


def test_declared_bounds_match_only_where_their_evidence_holds(tmp_path: Path) -> None:
    root = "K:/drive/v0.5.2-closing-2026-11-11/v052/s2/plasmode/power/ab/shards/p-1.bin"
    assert gs.bound_of(root) == "v052-plasmode-shards"
    assert gs.bound_of("K:/drive/other/shards/p-1.bin") is None
    vm = "K:/drive/arquivo-v0.3-selo/vm/vm-records.tar.gz!"
    assert gs.bound_of(vm + "papers/p230212465/work/source/model.pth") == "v0.3-ml-reproductions"
    assert gs.bound_of(vm + "papers/p999999999/work/source/model.pth") is None
    assert gs.bound_of(vm + "measure/lra/clone/.git/index") == "v0.3-ml-reproductions"
    assert gs.bound_of("K:/drive/other/clone/.git/index") is None
    assert gs.bound_of("K:/drive/data/mnist/train-images.idx") is None
    ro = tmp_path / ".cache" / "t" / "x"
    ro.mkdir(parents=True)
    (ro / "f").write_bytes(b"1")
    (ro / "f").chmod(0o444)
    gs.remove_tree(ro, tmp_path / ".cache" / "t")
    assert not ro.exists()
    demo = "K:/drive/cache-archive-2026-11-26-v0512-close/v0512/runs/demo__1bc307ef44d2/out/"
    assert gs.bound_of(demo + "retained.bin") is None  # only one_file's size check binds it
    tb = ".cache/lock-compat/wt/tests/fixtures/tensorboard/tf1/events.out.tfevents.1"
    assert gs.bound_of(tb) == "v0.3-ml-reproductions"


def test_package_files_are_bound_only_when_their_record_and_pin_match(tmp_path: Path) -> None:
    import base64  # noqa: PLC0415

    proj = tmp_path / "proj"
    proj.mkdir()
    git_run(proj, "init", "-q")
    git_run(proj, "config", "user.email", "t@example.invalid")
    git_run(proj, "config", "user.name", "t")
    git_run(proj, "config", "core.autocrlf", "false")
    lock = b'version = 1\n\n[[package]]\nname = "pkg"\nversion = "1.0"\n'
    (proj / "uv.lock").write_bytes(lock)
    git_run(proj, "add", "uv.lock")
    git_run(proj, "commit", "-q", "-m", "lock")
    (proj / ".venv").mkdir()
    (proj / ".venv" / "pyvenv.cfg").write_text("home = x\n", encoding="utf-8")
    site = proj / ".venv" / "Lib" / "site-packages"
    (site / "pkg" / "data").mkdir(parents=True)
    (site / "pkg-1.0.dist-info").mkdir()
    blobs = {
        name: b"\x00\x01" + name.encode() + b"\x00" * 20 for name in ("x.mat", "y.mat", "z.mat")
    }
    blobs["w.tar"] = tar_bytes({"m.bin": b"\x00\x02 member"})  # its member is residual
    blobs["v.gz"] = gzip.compress(b"\x00\x03 one stream")  # its member loses the suffix
    blobs["k.tar"] = tar_bytes({"m.bin": b"\x00\x04", "id_rsa": b"not opened"})
    rows = []
    for name, data in blobs.items():
        (site / "pkg" / "data" / name).write_bytes(data)
        listed = name in ("x.mat", "w.tar", "v.gz", "k.tar")
        digest = hashlib.sha256(data if listed else b"other").digest()
        b64 = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
        if name != "z.mat":  # z is not listed; y is listed with another hash
            rows.append(f"pkg/data/{name},sha256={b64},{len(data)}")
    (site / "pkg-1.0.dist-info" / "RECORD").write_text("\n".join(rows) + "\n", encoding="utf-8")
    tmp = str(tmp_path / ".cache" / "gt")

    def bounds() -> dict:
        gs.venv_records.cache_clear()
        gs.uv_pins.cache_clear()
        got = {}
        for name in blobs:
            p = (site / "pkg" / "data" / name).as_posix()
            rec = gs.one_file((p, "file", len(blobs[name]), tmp))
            assert rec["residual"], name
            got[name] = sorted({str(gs.classify(x)[1]) for x in rec["residual"]})
            got[name] = None if got[name] == ["None"] else "|".join(got[name])
        return got

    assert bounds() == {"x.mat": "installed-package-files", "y.mat": None, "z.mat": None,
                        "w.tar": "installed-package-files", "v.gz": "installed-package-files",
                        "k.tar": "installed-package-files|secrets-not-opened"}  # fmt: skip
    (proj / "uv.lock").write_bytes(lock.replace(b"1.0", b"1.1"))  # modified: not authenticated
    assert bounds()["x.mat"] is None
    git_run(proj, "commit", "-q", "-am", "pin 1.1")  # tracked, but 1.0 is no longer pinned
    assert bounds()["x.mat"] is None
    assert gs.bound_of((site / "pkg" / "data" / "x.mat").as_posix()) is None  # never by name


def test_profiles_and_thin_bundles_are_read(tmp_path: Path, monkeypatch) -> None:
    import marshal  # noqa: PLC0415

    prof = marshal.dumps({("TIC 31337 notes.py", 1, "f"): (1, 1, 0.0, 0.0, {})})
    assert gs.member_tics("accept/prof.out", prof) == ({31337}, [])
    monkeypatch.setattr(gs, "GIT_TMP", tmp_path / ".cache" / "git-tmp")
    repo = small_repo(tmp_path)
    (repo / "more.txt").write_bytes(b"and then at TIC 868686\n")
    git_run(repo, "add", "more.txt")
    git_run(repo, "commit", "-q", "-m", "two")
    branch = git_run(repo, "rev-parse", "--abbrev-ref", "HEAD").decode().strip()
    git_run(repo, "bundle", "create", "thin.bundle", branch, "--not", "HEAD~1")
    raw = (repo / "thin.bundle").read_bytes()
    thin = zip_bytes({"round8/thin.bundle": raw})
    for root in (tmp_path / "elsewhere", repo):  # its pack holds no delta: no base is needed
        monkeypatch.setattr(gs, "ROOT", root)
        tics, res = gs.member_tics("c.zip", thin)
        assert 868686 in tics and 424242 not in tics and res == []  # the bundle's own objects
    cut = zip_bytes({"round8/thin.bundle": raw[:-30]})  # a pack that does not index: residual
    assert gs.member_tics("c.zip", cut)[1] == ["c.zip!round8/thin.bundle"]
    assert not list((tmp_path / ".cache" / "git-tmp").iterdir())


# --- zenodo_superset --------------------------------------------------------------------------


RID, CONCEPT = 500001, 500000


def zenodo_api(files: dict[str, bytes], rid: int = RID, concept: int = CONCEPT) -> dict[str, bytes]:
    hits = [{"id": rid, "doi": f"10.5281/zenodo.{rid}", "conceptrecid": str(concept),
             "metadata": {"version": "v1"},
             "files": [{"key": k, "size": len(b), "links": {"self": f"https://z.invalid/{k}"},
                        "checksum": "md5:" + hashlib.md5(b, usedforsecurity=False).hexdigest()}
                       for k, b in files.items()]}]  # fmt: skip
    page = json.dumps({"hits": {"total": 1, "hits": hits}}).encode()
    return {zs.API.format(id=rid): page} | {f"https://z.invalid/{k}": b for k, b in files.items()}


def answer(table: dict[str, bytes], final: dict[str, str] | None = None):
    def get(url: str):
        data = table[url]
        return data, {"url": url, "final_url": (final or {}).get(url, url), "status": 200,
                      "declared": len(data), "bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest()}  # fmt: skip

    return get


def test_zenodo_collect_reads_every_file_and_stops_on_an_unread_mention(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.invalid")
    git(repo, "config", "user.name", "t")
    (repo / "README.md").write_text(f"doi 10.5281/zenodo.{CONCEPT} and zenodo.org/records/{RID}\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "x")
    files = {"d.zip": zip_bytes({"TIC-31/a.json": b'{"tic": 4141}', "LICENSE": b"text\n"}),
             "s.json": json.dumps({"tics": [5151]}).encode()}  # fmt: skip

    def collect(store: str, table: dict[str, bytes]) -> dict:
        return zs.collect(tmp_path / store, root=repo, getter=answer(table), seeds=(RID,))

    out = collect("store", zenodo_api(files))
    assert {31, 4141, 5151} <= set(out["tics"]) and out["unbound"] == []
    assert out["mentioned"] == [CONCEPT, RID]
    assert collect("store", zenodo_api(files))["tics"] == out["tics"]  # reused by its MD5
    # Built in parts: the repository's own HEAD must not name a record that does not exist.
    (repo / "README.md").write_text("zenodo.org/" + "records/" + "9" * 6 + "\n")
    git(repo, "commit", "-q", "-am", "y")
    with pytest.raises(ValueError, match="not read"):
        collect("store", zenodo_api(files))
    bad = zenodo_api(files)
    bad["https://z.invalid/s.json"] = b"other bytes"
    with pytest.raises(ValueError, match="MD5"):
        collect("store2", bad)
    git(repo, "commit", "-q", "--allow-empty", "-m", "z")
    (repo / "README.md").write_text(f"zenodo.org/records/{RID}\n")
    git(repo, "commit", "-q", "-am", "back")
    keyed = zenodo_api(files | {"deploy/.env": b"TIC 6161"})
    del keyed["https://z.invalid/deploy/.env"]  # a request for it fails (KeyError)
    out = collect("store3", keyed)
    assert 6161 not in out["tics"] and out["unbound"] == []
    f = next(f for f in out["records"][0]["files"] if f["key"] == "deploy/.env")
    assert f["method"] == "secret: not downloaded" and f["residual_bounds"] == {
        "secrets-not-opened": 1
    }


# --- build_lock -------------------------------------------------------------------------------


def test_build_lock_names_what_runner19_reads() -> None:
    assert bl.OUT == {k: r.LOCKED_FILES[k] for k in bl.OUT}
    assert set(r.LOCKED_FILES) - set(bl.OUT) == {"zero_count"}
    assert (bl.DRN_URL, bl.TARGET_LISTS_URL) == (r.DRN_INDEX_URL, r.TARGET_LISTS_INDEX_URL)
    assert bl.GAP_SCHEMA == r.GAP_SCHEMA
    pilot = (ROOT / "src/refute/packs/tess/discover/pilot.py").read_text(encoding="utf-8")
    assert f'TOI_URL = "{bl.TOI_URL}"' in pilot


EB_LINK = "/hlsps/tess-ebs/hlsp_tess-ebs_tess_lcf-ffi_s0001-s0026_tess_v1.0_cat.csv"


def web(**over: bytes) -> dict[str, bytes]:
    """Synthetic answers for every URL the build fetches (no real catalogue or list)."""
    drn = "".join(f"<tr><td>DRN {n} Sector {n}</td></tr>" for n in range(1, 108))
    table = {
        bl.DRN_URL: f"<html><body><table>{drn}</table></body></html>".encode(),
        bl.TARGET_LISTS_URL: b'<html><a href="/x/all_targets_S110_v1.csv">S110</a></html>',
        bl.TOI_URL: b'"TOI","TIC ID","x"\n"1.01","9000001","a"\n"2.01","9000002","b"\n',
        bl.EB_PAGE: f'<html><a href="{EB_LINK}">catalogue</a></html>'.encode(),
        "https://archive.stsci.edu"
        + EB_LINK: b"# comment\ntess_id,signal_id\n0009000003,1\n9000003,2\n",
    }
    return table | over


def lock_repo(tmp_path: Path, et) -> Path:
    """A synthetic repository (REQUIRED records, a .cache ignored, a history JSON that does not
    parse) pushed to a bare origin."""
    repo = required_repo(tmp_path, et)
    (repo / ".gitignore").write_text(".cache/\n", encoding="utf-8")
    (repo / "broken.json").write_text('{"tic": 4242, "x": [1,', encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "parent")
    bare = tmp_path / "origin.git"
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(repo, "remote", "add", "origin", str(bare))
    git(repo, "push", "-q", "origin", "HEAD:refs/heads/main")
    git(repo, "fetch", "-q", "origin")
    return repo


def clean_tree(root: Path) -> None:
    """Off-repository files with every disposition kind and no unbound residual."""
    files = {
        "top.json": json.dumps({"tic": 111, "order": [222]}).encode(),
        "a/bad.json": b'{"tic": 777, "x": [1, 2',
        "a/lines.jsonl": b'{"tid": 888}\nnot json 9090\n',
        "a/plot.png": b"\x89PNG\r\n\x1a\n\x00\x00TIC 3131",
        "a/keys/id_ed25519": b"never read 5555",
        "b/notes.txt": b"TIC 666\n",
    }
    for rel, data in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def run_build(tmp_path: Path, monkeypatch, *, table=None, getter=None, expect=None, extra=None):
    """The whole build on a synthetic repository, Drive and cache (the tool's Drive area pointed
    at the synthetic Drive), with synthetic answers and the real runner functions."""
    et = ss.tool()
    repo = lock_repo(tmp_path, et)
    et.ROOT = repo
    drive = tmp_path / "drive"
    et.OFF_REPOSITORY = [a | {"path": drive.as_posix()} if a["area"] == "the Drive archives"
                         else a for a in et.OFF_REPOSITORY]  # fmt: skip
    monkeypatch.chdir(repo)
    clean_tree(repo / ".cache" / "runs")
    clean_tree(drive)
    for rel, data in (extra or {}).items():
        (repo / rel).write_bytes(data)
    head = git(repo, "rev-parse", "HEAD")
    zen = {"records": [{"id": 1, "files": [{"residual": []}]}], "captures": [{"sha256": "0" * 64}],
           "tics": [7070]}  # fmt: skip
    rec = bl.build(repo, head, state=Path(".cache/v0519-lockbuild"), workers=1,
                   minutes=5, expect=expect or {}, drive=drive.as_posix(),
                   getter=getter or answer(table or web()), zenodo=lambda root, st: zen,
                   runner=r, et=et)  # fmt: skip
    return repo, head, rec, et


def test_build_lock_round_trips_through_the_runner(tmp_path: Path, monkeypatch) -> None:
    repo, parent, rec, et = run_build(tmp_path, monkeypatch)
    exposed = json.loads((repo / bl.OUT["exposed"]).read_bytes())
    srcs = {g["source"]: g for g in exposed["gaps"]}
    assert {"broken.json", "the Zenodo records", ".cache", ".cache/v0519-lockbuild",
            (tmp_path / "drive").as_posix()} <= set(srcs)  # fmt: skip
    kinds = {s: json.loads((repo / g["disposition"]["record"]).read_bytes())["kind"]
             for s, g in srcs.items()}  # fmt: skip
    assert kinds["broken.json"] == "superset" and kinds[".cache/v0519-lockbuild"] == "bounded"
    assert kinds[".cache"] == "bounded"  # the PNG and the key: declared bounds
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "lock")
    lock = git(repo, "rev-parse", "HEAD")
    assert git(repo, "rev-parse", "HEAD^") == parent
    out = r.exposure_exclusions(
        json.loads(git(repo, "show", f"{lock}:{bl.OUT['exposed']}")), parent,
        lambda rel: subprocess.run(["git", "show", f"{lock}:{rel}"], cwd=repo, check=True,
                                   capture_output=True).stdout,
        lambda rel: subprocess.run(["git", "show", f"{parent}:{rel}"], cwd=repo, check=True,
                                   capture_output=True).stdout, et)  # fmt: skip
    assert {10, 11, 12, 13, 14, 15, 111, 222, 666, 777, 888, 9090, 4242, 7070} <= out
    assert 5555 not in out  # the key file was never opened
    toi = json.loads(git(repo, "show", f"{lock}:{bl.OUT['toi']}"))
    ebs = json.loads(git(repo, "show", f"{lock}:{bl.OUT['ebs']}"))
    assert toi["tics"] == [9000001, 9000002] and ebs["tics"] == [9000003] and ebs["rows"] == 2
    assert ebs["url"] == "https://archive.stsci.edu" + EB_LINK == bl.recorded_eb_url()
    assert r.drn_sectors(git_bytes(repo, f"{lock}:{bl.OUT['drn']}")) is not None
    for rel, digest in rec["files"].items():
        assert hashlib.sha256(git_bytes(repo, f"{lock}:{rel}")).hexdigest() == digest
    assert set(rec["scans"]) == {(tmp_path / "drive").as_posix(), ".cache"}
    v = bl.verify(repo, lock)
    assert v["parent"] == parent and v["other_paths"] == []
    (repo / bl.OUT["toi"]).write_text("{}", encoding="utf-8")
    git(repo, "commit", "-q", "-am", "tampered")
    with pytest.raises(bl.Stop, match="parents"):
        bl.verify(repo, git(repo, "rev-parse", "HEAD"))


def git_bytes(repo: Path, spec: str) -> bytes:
    return subprocess.run(["git", "show", spec], cwd=repo, check=True, capture_output=True).stdout


@pytest.mark.parametrize(("over", "match"), [
    ({bl.TOI_URL: b'"TIC ID"\n"12x"\n'}, "not a TIC"),
    ({bl.TOI_URL: b'"TOI"\n"1.01"\n'}, "not once"),
    ({bl.TOI_URL: b'"TIC ID","TIC ID"\n"111","222"\n'}, "not once"),  # round 19, finding 6
    ({bl.TOI_URL: b'"TOI","TIC ID"\n"1.01","9000001","extra"\n'}, "cells"),
    ({bl.EB_PAGE: (f'<html><a href="{EB_LINK}">a</a>'
                   f'<a href="{EB_LINK.replace("lcf-ffi", "lcf")}">b</a></html>').encode()},
     "links 2"),
    ({bl.EB_PAGE: f'<html><a href="https://evil.invalid{EB_LINK}">a</a></html>'.encode()},
     "not the recorded"),
    ({bl.EB_PAGE: f'<html><a href="{EB_LINK.replace("lcf-ffi", "lcf")}">a</a></html>'.encode()},
     "not the recorded"),
    ({bl.DRN_URL: b"<html>DRN 1 Sector 1</html>"}, "not complete"),
    ({bl.TARGET_LISTS_URL: b"<html></html>"}, "no target list"),
])  # fmt: skip
def test_build_lock_stops_on_a_bad_answer(tmp_path: Path, monkeypatch, over, match) -> None:
    with pytest.raises(bl.Stop, match=match):
        run_build(tmp_path, monkeypatch, table=web(**{}) | over)


def test_twice_accepts_a_chunked_answer_only_when_complete_and_identical() -> None:
    def server(body: bytes, declared):
        return lambda url: (body, {"url": url, "status": 200, "declared": declared})

    page = b"<html><body>x</body></html>"
    assert bl.twice("u", server(page, None), html=True)[0] == page  # chunked: no length declared
    assert bl.twice("u", server(b"a,b\n1,2\n", None))[0] == b"a,b\n1,2\n"
    with pytest.raises(bl.Stop, match="declared Content-Length"):
        bl.twice("u", server(page, len(page) + 1), html=True)
    with pytest.raises(bl.Stop, match="does not close"):
        bl.twice("u", server(b"<html><body>cut", None), html=True)
    with pytest.raises(bl.Stop, match="HTTP 404"):
        bl.twice("u", lambda url: (page, {"status": 404, "declared": None}))


def test_build_lock_stops_when_two_retrievals_differ(tmp_path: Path, monkeypatch) -> None:
    table, calls = web(), []

    def flaky(url: str):
        calls.append(url)
        data = table[url] + (b"x" if url == bl.TOI_URL and calls.count(url) == 2 else b"")
        return data, {"url": url, "status": 200, "declared": len(data)}

    with pytest.raises(bl.Stop, match="two retrievals differ"):
        run_build(tmp_path, monkeypatch, getter=flaky)


def test_build_lock_stops_on_an_unbound_residual(tmp_path: Path, monkeypatch) -> None:
    with pytest.raises(bl.Stop, match="under no bound"):
        run_build(tmp_path, monkeypatch, extra={".cache/blob.bin": b"\x00\x01\x02"})


def test_build_lock_stops_on_a_redirected_catalogue(tmp_path: Path, monkeypatch) -> None:
    url = "https://archive.stsci.edu" + EB_LINK
    with pytest.raises(bl.Stop, match="answered from"):
        run_build(tmp_path, monkeypatch, getter=answer(web(), {url: "https://evil.invalid/x"}))


def test_build_lock_writes_nothing_before_its_checks(tmp_path: Path, monkeypatch) -> None:
    """Lock round 19, finding 7: a stop after the dispositions leaves no lock input."""
    with pytest.raises(bl.Stop):
        run_build(tmp_path, monkeypatch, table=web(**{bl.TOI_URL: b'"TOI"\n"1.01"\n'}))
    repo = tmp_path / "repo"
    assert not (repo / bl.DISPOSITIONS).exists() and not (repo / bl.OUT["exposed"]).exists()


def test_build_lock_state_folder_is_its_own(tmp_path: Path) -> None:
    root = tmp_path / "r"
    (root / ".cache").mkdir(parents=True)
    head = "a" * 40
    for bad in (Path(".cache/other"), Path("docs/v0519-lockbuild"), Path(".cache")):
        with pytest.raises(bl.Stop, match="must be"):
            bl.own_state(root, bad, head)
    bl.own_state(root, Path(".cache/v0519-lockbuild"), head)
    bl.own_state(root, Path(".cache/v0519-lockbuild"), head)  # a resume of the same parent
    with pytest.raises(bl.Stop, match="not this build's state"):
        bl.own_state(root, Path(".cache/v0519-lockbuild"), "b" * 40)
    (root / ".cache" / "v0519-lockbuild-x").mkdir()
    with pytest.raises(bl.Stop, match="not this build's state"):
        bl.own_state(root, Path(".cache/v0519-lockbuild-x"), head)


def test_a_superset_must_be_of_its_merged_scan() -> None:
    m = {"root": "K:/d", "listing": "L", "unread": [["a", "k", 1]], "also_read": []}
    rows = json.dumps([["a", "k", 1]], sort_keys=True).encode()
    good = {"root": "K:/d", "listing": "L", "unread_sha256": hashlib.sha256(rows).hexdigest()}
    bl.check_superset(good, m)
    for k, v in (("root", "K:/e"), ("listing", "M"), ("unread_sha256", "0" * 64)):
        with pytest.raises(bl.Stop, match="not of its merged scan"):
            bl.check_superset(good | {k: v}, m)


def test_build_lock_preflight_stops(tmp_path: Path, monkeypatch) -> None:
    et = ss.tool()
    repo = lock_repo(tmp_path, et)
    head = git(repo, "rev-parse", "HEAD")
    assert bl.preflight(repo, head) == head
    with pytest.raises(bl.Stop, match="full commit SHA"):
        bl.preflight(repo, head[:12])
    with pytest.raises(bl.Stop, match="not the approved parent"):
        bl.preflight(repo, "0" * 40)
    (repo / "stray.txt").write_text("x", encoding="utf-8")
    with pytest.raises(bl.Stop, match="not clean"):
        bl.preflight(repo, head)
    (repo / "stray.txt").unlink()
    (repo / "local.md").write_text("x", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "not pushed")
    with pytest.raises(bl.Stop, match="origin/main"):
        bl.preflight(repo, git(repo, "rev-parse", "HEAD"))
    git(repo, "push", "-q", "origin", "HEAD:refs/heads/main")
    git(repo, "fetch", "-q", "origin")
    out = repo / bl.OUT["toi"]
    out.parent.mkdir(parents=True)
    out.write_text("{}", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "an input exists")
    git(repo, "push", "-q", "origin", "HEAD:refs/heads/main")
    git(repo, "fetch", "-q", "origin")
    with pytest.raises(bl.Stop, match="already exist"):
        bl.preflight(repo, git(repo, "rev-parse", "HEAD"))


def test_build_lock_stops_when_a_scan_differs(tmp_path: Path, monkeypatch) -> None:
    with pytest.raises(bl.Stop, match="differs from the recorded one"):
        run_build(tmp_path, monkeypatch, expect={".cache": "0" * 64})
