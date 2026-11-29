"""AX4 (#218): test 1's capture (correction 3, revision 4, section 8, test 1): the current code's
values, taken from ``src/`` at the pre-change commit and stored exactly (``float.hex``), before the
source changes. Also test 10's reference: the SHA-256 of the source text of ``_noise``.

    sc3_golden.py run

**The fixtures** (seeds in ``tests/v0513_sc3_seeds.py``): the M1 recipe (``m1_common.curve``),
white noise, for U, S9.5, P2.4, P9.5, T2 and T6; and U with red noise, AR(1) RMS 1e-3 at tau 1 h
(``s3_synth.background``). For each: the full record of ``screen_d5.f1_box`` (every float as
``float.hex``), and ``_noise_f1``'s first three values (``s2``, ``sigma_r2``, ``m_b``) as
``float.hex``. It refuses (exit 3) if any fixture is not assessed. The capture names the commit
(``git rev-parse HEAD``) and the SHA-256 of ``src/refute/packs/tess/screen_d5.py``.
Output: ``v0513_sc3_golden.json``. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import s3_synth as s3  # noqa: E402

import v0513_sc3_seeds as seeds  # noqa: E402

mc = s3.mc
SCREEN = "src/refute/packs/tess/screen_d5.py"


def hexed(x):
    if isinstance(x, float):
        return float(x).hex()
    if isinstance(x, dict):
        return {k: hexed(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [hexed(v) for v in x]
    return x


def fixtures(g):
    for fam, seed in seeds.TEST1_WHITE.items():
        yield f"{fam}-white", seed, mc.curve(g, fam, seed)
    cell = {"id": "U-ar1", "family": "U", "kind": "ar1", "rms": 1e-3, "tau_h": 1}
    yield "U-ar1-0.001-1h", seeds.TEST1_AR1_U, s3.background(g, cell, None, seeds.TEST1_AR1_U)


def main() -> int:
    if sys.argv[1:] != ["run"]:
        sys.stderr.write(__doc__)
        return 2
    from refute.packs.tess import screen_d5 as sd  # noqa: PLC0415

    head = subprocess.run(  # noqa: S603
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,  # noqa: S607
    ).stdout.strip()
    if (ROOT / sd.__file__).resolve() != (ROOT / SCREEN).resolve():
        print(json.dumps({"refused": f"screen_d5 imported from {sd.__file__}"}))
        return 3
    g = mc.geometry()
    out = {}
    for name, seed, (t, f, s) in fixtures(g):
        rec = sd.f1_box(t, f, s, mc.P, mc.T0, mc.T)
        if rec["state"] == "not_assessed":
            print(json.dumps({"refused": f"{name} is not assessed: {rec['reason']}"}))
            return 3
        noise = sd._noise_f1(t, f, 1.0 / s**2, mc.P, mc.T0, mc.T)
        out[name] = {"seed": seed, "input_sha256": mc.input_sha256(t, f, s),
                     "record": hexed(rec), "noise_f1": hexed(list(noise[:3]))}  # fmt: skip
    doc = {
        "schema": "refute-v0513-sc3-golden-1",
        "labels": ["exploratory", "method_status: not_validated"],
        "what": "test 1's current-code values (correction 3, revision 4, section 8), captured "
        "from src/ before the source changes; floats as float.hex",
        "commit": head,
        "screen_d5_sha256": hashlib.sha256((ROOT / SCREEN).read_bytes()).hexdigest(),
        "noise_source_sha256": hashlib.sha256(inspect.getsource(sd._noise).encode()).hexdigest(),
        "numpy": np.__version__,
        "fixtures": out,
    }
    (Path(os.environ["REFUTE_RUN_OUT"]) / "v0513_sc3_golden.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"fixtures": len(out), "commit": head}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
