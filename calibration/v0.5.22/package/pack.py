"""The sealed package (lock-spec, section 8; charter amendment 1, section A).

    python3 -I pack.py build PACKAGE_DIR OUT_DIR   -> OUT_DIR/package.tar, OUT_DIR/commitment.txt
    python3 -I pack.py seal OUT_DIR PUBKEY FINGERPRINT GNUPGHOME
        -> OUT_DIR/package.tar.gpg, OUT_DIR/hashes.txt; the plaintext tar is deleted
    python3 -I pack.py verify OUTER_TAR COMMITMENT
        -> after the embargo, on the maintainer's machine: prints "pack-verify: pass" or
           "pack-verify: fail" and exits 0 or 3

``build``: the scanned files go into an inner tar with sorted names, mtime 0, owner 0 and mode
0644. A 32-byte salt is drawn; the commitment is SHA-256(salt || inner tar). The outer tar holds
``salt.hex`` and ``inner.tar`` and is padded with zero bytes to ``PAD_BYTES``; a larger tar fails.
``seal``: the public key is imported into an empty keyring, its primary fingerprint must equal
FINGERPRINT, and the outer tar is encrypted to it without compression, so the encrypted size
does not depend on the content. The uploaded ``hashes.txt`` holds the SHA-256 of the encrypted
file and the commitment, and no plaintext digest.
"""

from __future__ import annotations

import hashlib
import io
import os
import secrets
import subprocess
import sys
import tarfile
from pathlib import Path

PAD_BYTES = 16 * 1024 * 1024
GPG_ENCRYPT = [
    "gpg",
    "--batch",
    "--yes",
    "--no-tty",
    "--quiet",
    "--trust-model",
    "always",
    "--compress-algo",
    "none",
    "--set-filename",
    "package.tar",
    "--no-emit-version",
]


def _tar_bytes(members: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name, data in sorted(members):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def build(package_dir: Path, out_dir: Path, salt: bytes | None = None) -> str:
    files = sorted(p for p in Path(package_dir).iterdir() if p.is_file())
    inner = _tar_bytes([(p.name, p.read_bytes()) for p in files])
    salt = salt if salt is not None else secrets.token_bytes(32)
    if len(salt) != 32:
        raise ValueError("salt")
    commitment = hashlib.sha256(salt + inner).hexdigest()
    outer = _tar_bytes([("salt.hex", salt.hex().encode() + b"\n"), ("inner.tar", inner)])
    if len(outer) > PAD_BYTES:
        raise ValueError("package larger than the declared size")
    outer += b"\0" * (PAD_BYTES - len(outer))
    out_dir = Path(out_dir)
    (out_dir / "package.tar").write_bytes(outer)
    (out_dir / "commitment.txt").write_text(commitment + "\n", encoding="ascii")
    return commitment


def verify(outer_path: Path, commitment: str) -> bool:
    """After the embargo: the salt and the inner tar in the decrypted package match the line."""
    with tarfile.open(outer_path, mode="r") as tar:
        salt = bytes.fromhex(tar.extractfile("salt.hex").read().decode().strip())
        inner = tar.extractfile("inner.tar").read()
    return hashlib.sha256(salt + inner).hexdigest() == commitment


def primary_fingerprint(colons: str) -> str:
    lines = colons.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("pub:"):
            for nxt in lines[i + 1 :]:
                if nxt.startswith("fpr:"):
                    return nxt.split(":")[9]
    raise ValueError("no primary key")


def seal(out_dir: Path, pubkey: Path, fingerprint: str, gnupghome: Path) -> str:
    out_dir = Path(out_dir)
    env = dict(os.environ, GNUPGHOME=str(gnupghome))
    Path(gnupghome).mkdir(mode=0o700, parents=True, exist_ok=False)
    subprocess.run(
        ["gpg", "--batch", "--quiet", "--import", str(pubkey)],
        env=env,
        check=True,
        capture_output=True,
    )
    listed = subprocess.run(
        ["gpg", "--batch", "--with-colons", "--list-keys"],
        env=env,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    if sum(1 for line in listed.splitlines() if line.startswith("pub:")) != 1:
        raise ValueError("keyring must hold one key")
    if primary_fingerprint(listed) != fingerprint.upper():
        raise ValueError("fingerprint")
    plain, enc = out_dir / "package.tar", out_dir / "package.tar.gpg"
    subprocess.run(
        GPG_ENCRYPT
        + ["--recipient", fingerprint.upper(), "--output", str(enc), "--encrypt", str(plain)],
        env=env,
        check=True,
        capture_output=True,
    )
    plain.unlink()
    digest = hashlib.sha256(enc.read_bytes()).hexdigest()
    commitment = (out_dir / "commitment.txt").read_text(encoding="ascii").strip()
    (out_dir / "hashes.txt").write_text(
        f"encrypted-sha256 {digest}\ncommitment-sha256 {commitment}\n", encoding="ascii"
    )
    (out_dir / "commitment.txt").unlink()
    return digest


def main(argv: list[str]) -> int:
    if argv[:1] == ["build"] and len(argv) == 3:
        build(Path(argv[1]), Path(argv[2]))
        return 0
    if argv[:1] == ["seal"] and len(argv) == 5:
        seal(Path(argv[1]), Path(argv[2]), argv[3], Path(argv[4]))
        return 0
    if argv[:1] == ["verify"] and len(argv) == 3:
        try:
            ok = verify(Path(argv[1]), argv[2].strip().lower())
        except (OSError, KeyError, ValueError, AttributeError, tarfile.TarError):
            ok = False
        print("pack-verify: pass" if ok else "pack-verify: fail")
        return 0 if ok else 3
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
