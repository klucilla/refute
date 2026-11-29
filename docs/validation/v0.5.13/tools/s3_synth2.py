"""Step 3 (#224), S2: the new measurement of correction 3, revision 4 (section 7), on the
synthetic families under correlated noise, with Part S's generators, pairing, control depths,
rule and decision unchanged, and new seeds (AY3, #218).

    s3_synth2.py freeze                     # manifest S2's content: cells, seeds, pairing,
                                            # control depths, every case's input SHA-256, the
                                            # cap check, the identity catalogue, the binding
    s3_synth2.py run <manifest>             # F1 on every case, once (single use, BE2)
    s3_synth2.py decide <manifest>          # the frozen rule, from the batch records only

**This file is a copy of Part S's ``s3_synth.py``** (the version Part S used, its SHA-256 in
manifest S's ``code_sha256``). The freeze writes the diff between the two files, and the manifest
records both SHA-256 values. Only the infrastructure changes that revision 4, section 7 authorizes
differ:
- the seed base is 225,000,000 and every seed formula, range and string is derived from it;
- the identity catalogue adds Part S's 36,000 input hashes (manifest S), AU3's 6,000 and AV1's
  13,200, the seed ranges of Part S, AU3, AV1 and of correction 3's tests and timing runs
  (``tests/v0513_sc3_seeds.py``), and the seeds and hashes of the named prior records;
- S2's own schema, gate kind (``synth2``), measurement ID, approval record and output paths;
- each ``pass`` or ``fail`` row also records ``sigma_r``, ``s2``, ``baseline_points_capped``,
  ``red_r0`` and ``red_shift_mean`` (report-only); a ``not_assessed`` row has none of them;
- the cap check: the freeze counts, from each frozen input's ``flux_err`` and the baseline
  (``d(t, 0) > T``), the cadences whose weight ``1/sigma^2`` is above ``100 median_b(w)``, and
  requires 1 in every B6 case and 0 in every U case; the decision refuses a ``pass`` or ``fail``
  row without ``baseline_points_capped`` or with another value than the freeze's;
- the binding: revision 4's SHA-256, the ``src/`` commit that implements it (the approved diff
  applied to its parent, checked here), the committed AY2 CI evidence on that commit, and the
  launch checks of section 7 (the executed ``src/`` equal to that commit, its correction constant,
  ``scripts/ci_evidence.py <commit> --level full``, #227's JUnit on that commit (section 6), and
  ``s3_gate.check("synth2", ...)``).

**Added in BE2 (#218):**
- the binding also holds the AZ1 exception (``step3/ay2-exception.md`` and its JUnit), BE1's JUnit
  record of #227's 183 assertions on the src/ commit (``step3/s2/m227-sc3-junit.json`` and its
  XML: schema 2, ``ok``, 183 of 183 passed, 0 failures, errors and skips, the XML's SHA-256), and
  Part S's cell order read from ``s3-result-s.json`` and manifest S; each is checked at the
  freeze, which refuses otherwise, and BE1's record again at launch;
- **the run is single-use**, as BD1 made the rerun (``tools/m227_sc3_probe_v2.py``, whose guards
  are reused): ``run`` takes the manifest and no other argument; it refuses unless this is the
  live run of the unit ``s3-synth2-run``'s only launch in the journal (by ``launch_v8.py``, the
  unit's argv, no approval, no retry, the tool's and the unit's identity equal to their blobs),
  the process is the meter's child (the launcher's lock held, a job object, its stdout the
  launch's ``stdout.txt``), the bound code (``code_sha256``'s files, ``pyproject.toml``, the run
  unit, the binding's records, the approval record, the manifest) is committed and clean in the
  index and the tree, ``src/`` holds no stray file but ``__pycache__`` bytecode, ``refute`` comes
  from ``src/refute``, the batch folder is empty and the consumption marker
  ``step3/s2/s3-synth2-run-consumed-<key[:16]>.json`` (keyed by the manifest, the src/ commit, the
  code and the unit) does not exist; it then creates the marker exclusively, before any F1 call.
  Bytecode is read only under the run's own prefix (``sys.pycache_prefix``, in the run and in each
  worker, whose initializer also checks ``refute``'s origin). A refusal or a run that stops with
  batches left is a stop, never resumed (a new run needs its own approval).

**The geometry and the white recipes** are the frozen v0.5.12 M1 ones
(``docs/validation/v0.5.12/step1/m1_common.py``): two sectors, 37,440 cadences, a 0.002 box at
P = 3.7 d, T0 = 1326.3, T = 2.5 h; flux ``box + sigma_i z_i`` with z from
``default_rng([seed, 222])``; ``flux_err = sigma_i``; families U and B6.

**The ten cells:**
- eight AR(1) cells, {U, B6} x RMS {3e-4, 1e-3} x tau {1 h, 6 h}: stationary Gaussian AR(1)
  added to the flux, ``rho = exp(-dt/tau)`` between successive observed cadences (gaps
  included), its innovations from ``default_rng([seed, 224, 1])``;
- two B6 block cells at RMS 1e-3, one Gaussian offset per block (``default_rng([seed, 224,
  1])``): ``aligned``, the v0.5.12 rule (``docs/validation/v0.5.12/step4/explore_candidate3.py``,
  ``blocks``: each transit epoch's window is one block, every other cadence its width-T bin from
  the first time); ``anchored``, width-T blocks anchored half a duration after the first cadence
  (``floor((t - t_first - T/2)/T)``), with no transit-aligned override.
``flux_err`` is never changed by the red noise.

**The cases per cell:** 3,000 nulls (equal depths), each with its own seed; 300 control pairs,
each with ONE background seed that draws its white and red noise once; on that background, the
white control adds ``5 sqrt(1/W_odd + 1/W_even)`` to the odd depth and the red control adds
``5 sqrt(1/W_odd + 1/W_even + Var_red(odd_mean - even_mean))``, with the fixed inverse-variance
weights W over each parity's in-transit cadences and the generating covariance
(``RMS^2 exp(-|dt|/tau)``, or ``RMS^2`` within a block). Neither depth uses an F1 output.

**The seeds:** null ``225,000,000 + 10,000 c + i`` (i < 3,000), control background
``225,005,000 + 10,000 c + j`` (j < 300), for cell index c = 0..9 in Part S's cell order (the
order of ``s3-result-s.json``): disjoint by cell and by role, and disjoint from every prior range
(checked at freeze, from the prior records).

**The input identity:** the SHA-256 of each case's realized (time, flux, flux_err) arrays
(``m1_common.input_sha256``), frozen before any F1 call and compared with every 64-hex value in
the catalogue's records and with the realized inputs of the three v0.5.12 explorations, rebuilt
from their archived recipes with no score; every seed range and every seed of the catalogue's
records must lie outside S2's range; a collision, a duplicate, an overlap, a catalogue count other
than 36,000, 6,000 and 13,200, a failed cap check or a failed binding refuses the freeze, which
then writes no manifest. There is one freeze: it refuses if manifest S2 already exists, and the
``--expect`` mode of Part S's tool is not offered (BE2).

**The run** starts only if the code files of ``code_sha256`` are unchanged, ``src/`` in the
working tree and at HEAD equals the recorded ``src/`` commit's, that commit's
``CORRECTION_3_SHA256`` is revision 4's SHA-256, ``scripts/ci_evidence.py <commit> --level full``
passes (GitHub GET), #227's JUnit record on that commit is committed and passes, and
``s3_gate.check("synth2", <manifest>)`` passes: the committed approval record written by
``s3_approval.py`` from the maintainer's unedited #218 comment holding
``APPROVE-S3-SYNTH2 <manifest S2's SHA-256>`` alone on a line, and manifest S2's passed
order-proof receipt. F1 (``refute.packs.tess.screen_d5.f1_box``) at the injected ephemeris
(P, T0, T). Batches of 500 cases (cell, role, chunk); each batch is marked by an exclusive,
fsynced ``<batch>.started``, rebuilds all its cases and refuses on any input-hash difference
BEFORE its first F1 call, appends each scored row to ``<batch>.partial.jsonl`` as it goes, and
writes ``<batch>.json`` atomically with the SHA-256 of its content and the manifest's SHA-256.
Each worker checks that the manifest's bytes still have the gated SHA-256. The part dispatches no
further wave after a refusal, and takes one snapshot of the worker limit. The decision requires
the ten expected cells and exactly 3,000, 300 and 300 checked rows per cell, from one snapshot of
the manifest's bytes. The run (single use, above) starts only on an empty batch folder; it stops
starting batches after 25 minutes, and a run left incomplete is a stop. Workers: at most 10
whenever the 30-minute window from the start touches business hours (Monday to Friday, 08:00 to
18:00 local), at most 20 otherwise, and never more than the allowed CPUs minus 2.

**The rule** (frozen, Part S's): z = 1.959963984540054 (reported Wilson intervals); every null
cell at most 19 F1 rejections (``fail``) of 3,000 and zero ``not_assessed``; every red-control
cell at least 281 rejections of 300 and zero ``not_assessed``. The white control is reported
beside the red one. Labels: exploratory, method_status: not_validated.
"""

from __future__ import annotations

import ast
import glob
import hashlib
import json
import math
import os
import re
import secrets
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

# BE2 (Codex round 1, finding 6): under the meter, bytecode is read and written only under the
# run's own prefix, set before any bound module is imported, in the run and in every worker
# (a spawned worker imports this module again with the same environment); no
# ``__pycache__`` file of the tree is read
if os.environ.get("REFUTE_RUN_OUT"):
    sys.pycache_prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step1"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.12" / "step4"))
sys.path.insert(0, str(ROOT / "docs" / "validation" / "v0.5.13" / "tools"))
import explore_candidate3 as ec3  # noqa: E402
import m1_common as mc  # noqa: E402
import m227_sc3_probe_v2 as guard  # noqa: E402 - BD1's guards (lock, job, stdout, src/ strays)

SCHEMA = "refute-v0513-s3-manifest-s2-1"
RESULT_SCHEMA = "refute-v0513-s3-result-s2-1"
MEASUREMENT_ID = "v0513-s3-s2"
GATE_KIND = "synth2"
MANIFEST_PATH = "docs/validation/v0.5.13/manifests/s3-manifest-s2.json"
RESULT_PATH = "docs/validation/v0.5.13/step3/s3-result-s2.json"
APPROVAL_RECORD = "docs/validation/v0.5.13/step3/prereg-approval-synth2.json"
BATCH_FOLDER = ".cache/v0513/s3-synth2"
Z = 1.959963984540054
BASE = 225_000_000
CELL_STRIDE = 10_000
PAIR_OFFSET = 5_000
N_NULL = 3_000
N_PAIRS = 300
RED_STREAM = (224, 1)
BATCH = 500
PART_SECONDS = 25 * 60
NULL_MAX_FAIL = 19
RED_MIN_FAIL = 281
CAP_KAPPA = 100.0
MIN_BASELINE = 10
CAP_EXPECTED = {"U": 0, "B6": 1}
ROW_FIELDS = ("sigma_r", "s2", "baseline_points_capped", "red_r0", "red_shift_mean")
CELLS = [
    *(
        {"id": f"{fam}-ar1-{rms:g}-{tau}h", "family": fam, "kind": "ar1", "rms": rms, "tau_h": tau}
        for fam in ("U", "B6")
        for rms in (3e-4, 1e-3)
        for tau in (1, 6)
    ),
    {"id": "B6-blocks-aligned-0.001", "family": "B6", "kind": "aligned", "rms": 1e-3},
    {"id": "B6-blocks-anchored-0.001", "family": "B6", "kind": "anchored", "rms": 1e-3},
]
PRIOR = [
    "docs/validation/v0.5.12/step1/m1-inputs.json",
    "docs/validation/v0.5.12/step4/m2-inputs.json",
    "docs/validation/v0.5.12/step4/explore-candidate.json",
    "docs/validation/v0.5.12/step4/explore-candidate2.json",
    "docs/validation/v0.5.12/step4/explore-candidate3.json",
    "docs/validation/v0.5.11/recount/recount.json",
    "docs/validation/v0.5.13/manifests/s3-costprobe-manifest.json",
]
# S2's additions to the catalogue (revision 4, section 7)
MANIFEST_S = "docs/validation/v0.5.13/manifests/s3-manifest-s.json"
RESULT_S = "docs/validation/v0.5.13/step3/s3-result-s.json"
AU3 = "docs/validation/v0.5.13/step3/au3-diagnostic.json"
AU3_CASES = "docs/validation/v0.5.13/step3/au3-diagnostic-cases.json"
AV1 = "docs/validation/v0.5.13/step3/av1-check.json"
AV1_CASES = "docs/validation/v0.5.13/step3/av1-check-cases.json"
TEST_SEEDS = "tests/v0513_sc3_seeds.py"
CATALOGUE_EXTRA = [
    MANIFEST_S,
    RESULT_S,
    AU3,
    AU3_CASES,
    AV1,
    AV1_CASES,
    "tests/v0513_sc3_golden.json",
    "tests/v0513_sc3_clip_seeds.json",
]
CATALOGUE_GLOBS = [
    "docs/validation/v0.5.12/step1/m1-*.json",
    "docs/validation/v0.5.12/step2/cases.json",
    "docs/validation/v0.5.12/step3/f1-result.json",
    "docs/validation/v0.5.12/step4/control-*.json",
    "docs/validation/v0.5.12/step4/m2-*.json",
    "docs/validation/v0.5.13/step2/recipes.json",
]
DECLARED_RANGES = {
    "part_s": [224_000_000, 224_095_299],
    "au3": [226_000_000, 226_002_999],
    "av1": [227_000_000, 227_035_299],
}
CATALOGUE_COUNTS = {"part_s": 36_000, "au3": 6_000, "av1": 13_200}
# the binding (revision 4, section 7, "Bound to the approved code")
REV4 = "docs/plans/v0.5.13-spec-correction-3-r4.md"
CORRECTION_FILE = "docs/plans/v0.5.13-spec-correction-3-r4/correction-2026-11-29.md"
ADOPTION = "docs/plans/v0.5.13-spec-correction-3-r4/adoption.md"
APPROVED_PATCH = "docs/plans/v0.5.13-spec-correction-3-r4/src-diff-proposed.patch"
SRC_F1 = "src/refute/packs/tess/screen_d5.py"
AY0_CHECK = "docs/validation/v0.5.13/step3/s2/ay0-check.json"
AY2_EVIDENCE = "docs/validation/v0.5.13/step3/s2/ay2-ci-evidence.json"
# AZ1 (#218): the maintainer's exception to revision 4, line 633 (the 13 SAME_PLATFORM skips)
AY2_EXCEPTION = "docs/validation/v0.5.13/step3/ay2-exception.md"
AY2_EXCEPTION_JUNIT = "docs/validation/v0.5.13/step3/ay2-exception-junit.xml"
# BE1 (#218): #227's 183 assertions on the src/ commit, version 2 of the approved procedure
M227_JUNIT = "docs/validation/v0.5.13/step3/s2/m227-sc3-junit.json"
M227_JUNIT_XML = "docs/validation/v0.5.13/step3/s2/m227-sc3-junit.xml"
M227_JUNIT_SCHEMA = "refute-v0513-m227-sc3-junit-2"
M227_N = 183
# BE2 (#218): S2's run is single-use, as BD1 made the rerun (one launch, no argument, no
# approval, no retry, an exclusive consumption marker, the code bound, refute from src/)
RUN_UNIT_NAME = "s3-synth2-run"
RUN_UNIT = "docs/validation/v0.5.13/units/s3-synth2-run.json"
LAUNCHER = "launch_v8.py"
GUARD = "docs/validation/v0.5.13/tools/m227_sc3_probe_v2.py"
MARKER_DIR = "docs/validation/v0.5.13/step3/s2"
RUN_CLEAN = ["pyproject.toml", RUN_UNIT, AY0_CHECK, AY2_EVIDENCE, AY2_EXCEPTION,
             AY2_EXCEPTION_JUNIT, M227_JUNIT, M227_JUNIT_XML, APPROVAL_RECORD]  # fmt: skip
PART_S_TOOL = "docs/validation/v0.5.13/tools/s3_synth.py"
THIS_TOOL = "docs/validation/v0.5.13/tools/s3_synth2.py"
CODE = [
    THIS_TOOL,
    "docs/validation/v0.5.13/tools/s3_gate.py",
    "docs/validation/v0.5.12/step1/m1_common.py",
    "docs/validation/v0.5.12/step4/explore_candidate3.py",
    "docs/validation/v0.5.12/step4/explore_candidate.py",
    "docs/validation/v0.5.12/step4/explore_candidate2.py",
    "src/refute/packs/tess/screen_d5.py",
    "src/refute/packs/tess/synthetic.py",
    "scripts/ci_evidence.py",
    "scripts/ci_plan.py",
    "scripts/ci_shard.py",
    "uv.lock",
    GUARD,
    # the run and decision units (argv, env, reserve, timeout) are pinned too (BE2)
    "docs/validation/v0.5.13/units/s3-synth2-run.json",
    "docs/validation/v0.5.13/units/s3-synth2-decide.json",
]
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
CONST = re.compile(r'^CORRECTION_3_SHA256 = "([0-9a-f]{64})"', re.MULTILINE)
EXPECTED_N = {"null": N_NULL, "white": N_PAIRS, "red": N_PAIRS}
EARLIER_ATTEMPTS_NOTE = (
    "Process diet 2, item 4: S2 cites every earlier attempt on the same question (revision 4, "
    "section 7). Part S is a measurement under correction 2 revision 1's F1 (its decision "
    "failed); AU3 and AV1 are exploratory, post hoc records that decide nothing."
)
# revision 4, section 7, word for word (the limits S2's result carries; blind review B3)
LIMITS = [
    "(1) the aligned-block cell is assessed with an estimator grid that shares the generator's "
    "block origin (`t_min`), and by section 5 the shift average alone would see 0.6875 of the "
    "needed variance there;",
    "(2) the white-only regression of the seven families is unmeasured under the corrected F1 "
    "(A1, A′);",
    "(3) the cap's declared limits of section 5;",
    "(4) F1's calibration is unestablished for block-like noise whose phase against the grid and "
    "against the transit windows differs from the two cells'.",
]
KNOWN_RISK = (
    "A known risk (the maintainer's decision AW2): a correctly behaving F1 still has roughly a 10 "
    "to 20 % chance of failing at least one of the 20 criteria by chance. This is the blind "
    "reviewer's estimate from the U rates of Part S and AV1, not a derivation. The handling of a "
    "failure stays as this item says, unchanged."
)


# --- the noise -----------------------------------------------------------------------------------


def ar1(t: np.ndarray, rms: float, tau: float, rng: np.random.Generator) -> np.ndarray:
    """Stationary Gaussian AR(1), rho = exp(-dt/tau) between successive cadences."""
    z = rng.standard_normal(t.size)
    x = np.empty(t.size)
    x[0] = rms * z[0]
    rho = np.exp(-np.diff(t) / tau)
    innov = rms * np.sqrt(1.0 - rho * rho) * z[1:]
    for i in range(1, t.size):
        x[i] = rho[i - 1] * x[i - 1] + innov[i - 1]
    return x


def anchored_blocks(t: np.ndarray) -> np.ndarray:
    key = np.floor((t - (t.min() + mc.T / 2.0)) / mc.T).astype(np.int64)
    return np.unique(key, return_inverse=True)[1].ravel()


def labels_for(g: dict, kind: str) -> np.ndarray | None:
    if kind == "aligned":
        return ec3.blocks(g)
    if kind == "anchored":
        return anchored_blocks(g["t"])
    return None


def red_noise(g: dict, cell: dict, labels, seed: int) -> np.ndarray:
    rng = np.random.default_rng([seed, *RED_STREAM])
    if cell["kind"] == "ar1":
        return ar1(g["t"], cell["rms"], cell["tau_h"] / 24.0, rng)
    return cell["rms"] * rng.standard_normal(int(labels.max()) + 1)[labels]


def ar1_contrast_var(t: np.ndarray, d: np.ndarray, rms: float, tau: float) -> float:
    """sum_ij d_i d_j rms^2 exp(-|t_i - t_j|/tau), by a forward recursion (t sorted)."""
    acc, total, prev = 0.0, 0.0, None
    for ti, di in zip(t, d, strict=True):
        acc = di + (acc * math.exp(-(ti - prev) / tau) if prev is not None else 0.0)
        total += di * acc
        prev = ti
    return rms * rms * (2.0 * total - float(np.sum(d * d)))


def block_contrast_var(labels: np.ndarray, d: np.ndarray, rms: float) -> float:
    sums = np.bincount(labels, weights=d)
    return rms * rms * float(np.sum(sums * sums))


def control_depths(g: dict, cell: dict, labels) -> dict:
    s = mc.sigmas(g, cell["family"])
    w = 1.0 / s**2
    k = np.floor((g["t"] - mc.T0) / mc.P + 0.5)
    odd_in = g["intr"] & (np.mod(k, 2) == 1)
    even_in = g["intr"] & (np.mod(k, 2) == 0)
    w_odd, w_even = float(w[odd_in].sum()), float(w[even_in].sum())
    sel = g["intr"]
    d = np.where(odd_in[sel], w[sel] / w_odd, -w[sel] / w_even)
    if cell["kind"] == "ar1":
        var_red = ar1_contrast_var(g["t"][sel], d, cell["rms"], cell["tau_h"] / 24.0)
    else:
        var_red = block_contrast_var(labels[sel], d, cell["rms"])
    white = 5.0 * math.sqrt(1.0 / w_odd + 1.0 / w_even)
    red = 5.0 * math.sqrt(1.0 / w_odd + 1.0 / w_even + var_red)
    return {"W_odd": w_odd, "W_even": w_even, "var_red": var_red, "white": white, "red": red}


# --- the cap check (S2's addition; no F1 call) ---------------------------------------------------


def capped_count(t: np.ndarray, f: np.ndarray, s: np.ndarray) -> int | None:
    """The baseline cadences (d(t, 0) > T, valid: t, f, s finite and s > 0) whose weight 1/s^2
    is above 100 times the baseline's median weight (numpy.median), from the frozen input
    alone; None with fewer than 10 baseline points. Written from rule 1's text; it calls no
    F1 code."""
    ok = np.isfinite(t) & np.isfinite(f) & np.isfinite(s) & (s > 0)
    t, s = t[ok], s[ok]
    d0 = np.abs(np.mod(t - mc.T0 + mc.P / 2.0, mc.P) - mc.P / 2.0)
    wb = 1.0 / s[d0 > mc.T] ** 2
    if wb.size < MIN_BASELINE:
        return None
    return int(np.sum(wb > CAP_KAPPA * float(np.median(wb))))


# --- the cases -----------------------------------------------------------------------------------


def null_seed(c: int, i: int) -> int:
    return BASE + CELL_STRIDE * c + i


def pair_seed(c: int, j: int) -> int:
    return BASE + CELL_STRIDE * c + PAIR_OFFSET + j


def seed_range() -> list[int]:
    return [BASE, pair_seed(len(CELLS) - 1, N_PAIRS - 1)]


def roles(c: int) -> list[tuple[str, list[int]]]:
    pairs = [pair_seed(c, j) for j in range(N_PAIRS)]
    return [
        ("null", [null_seed(c, i) for i in range(N_NULL)]),
        ("white", pairs),
        ("red", pairs),
    ]


def background(g, cell, labels, seed):
    """The white (M1 recipe) plus red background of one seed, drawn once."""
    t, f, s = mc.curve(g, cell["family"], seed)
    return t, f + red_noise(g, cell, labels, seed), s


def arm(g, bg, depths, role):
    t, f, s = bg
    if role != "null":
        k = np.floor((t - mc.T0) / mc.P + 0.5)
        f = f - np.where(g["intr"] & (np.mod(k, 2) == 1), depths[role], 0.0)
    return t, f, s


def case(g, cell, labels, depths, role, seed):
    return arm(g, background(g, cell, labels, seed), depths, role)


def freeze_cell(c: int) -> dict:
    g = mc.geometry()
    cell = CELLS[c]
    labels = labels_for(g, cell["kind"])
    depths = control_depths(g, cell, labels)
    out = {"cell": cell, "index": c, "depths": depths, "roles": {}}
    rs = dict(roles(c))
    nulls, capped = {"h": [], "k": []}, {"white": [], "red": []}
    for sd in rs["null"]:
        t, f, s = case(g, cell, labels, depths, "null", sd)
        nulls["h"].append(mc.input_sha256(t, f, s))
        nulls["k"].append(capped_count(t, f, s))
    white, red = [], []
    for sd in rs["white"]:
        bg = background(g, cell, labels, sd)
        for role, hs in (("white", white), ("red", red)):
            t, f, s = arm(g, bg, depths, role)
            hs.append(mc.input_sha256(t, f, s))
            capped[role].append(capped_count(t, f, s))
    for role, hashes, ks in (("null", nulls["h"], nulls["k"]), ("white", white, capped["white"]),
                             ("red", red, capped["red"])):  # fmt: skip
        out["roles"][role] = {"seeds": [rs[role][0], rs[role][-1]], "input_sha256": hashes,
                              "baseline_points_capped": ks}  # fmt: skip
    if labels is not None:
        out["blocks"] = int(labels.max()) + 1
    return out


def explore_job(args) -> tuple[str, str, list[str]]:
    """The realized-input SHA-256 of every case of one v0.5.12 exploration and family, rebuilt
    from its archived recipe (no score is computed)."""
    import explore_candidate as ec1  # noqa: PLC0415
    import explore_candidate2 as ec2  # noqa: PLC0415

    which, fam = args
    g = mc.geometry()
    k = np.floor((g["t"] - mc.T0) / mc.P + 0.5)
    odd_in = g["intr"] & (np.mod(k, 2) == 1)
    even_in = g["intr"] & (np.mod(k, 2) == 0)
    hashes = []
    if which in ("explore-candidate", "explore-candidate2"):
        mod = ec1 if which == "explore-candidate" else ec2
        w = 1.0 / mc.sigmas(g, fam) ** 2
        extra = 5.0 * math.sqrt(1.0 / w[odd_in].sum() + 1.0 / w[even_in].sum())
        for seeds, depth in ((mod.NULL_SEEDS, None), (mod.SENS_SEEDS, extra)):
            for s in seeds:
                hashes.append(mc.input_sha256(*mc.curve(g, fam, s, depth_odd_extra=depth)))
    else:
        labels = ec3.blocks(g)
        w = 1.0 / ec3.sigmas(g, fam) ** 2
        extra = 5.0 * math.sqrt(1.0 / w[odd_in].sum() + 1.0 / w[even_in].sum())
        for j, red in enumerate(ec3.RED):
            for seeds, depth in ((ec3.null_seeds(j), None), (ec3.sens_seeds(j), extra)):
                for s in seeds:
                    hashes.append(mc.input_sha256(*ec3.curve(g, labels, fam, s, red, depth)))
    return which, fam, hashes


def explore_jobs() -> list[tuple[str, str]]:
    return [
        *(("explore-candidate", f) for f in mc.FAMILIES),
        *(("explore-candidate2", f) for f in mc.FAMILIES),
        *(("explore-candidate3", f) for f in ec3.FAMILIES),
    ]


def workers() -> int:
    from refute.core.runner import default_workers  # noqa: PLC0415

    def business(t: datetime) -> bool:
        return t.weekday() < 5 and 8 <= t.hour < 18

    # the cap is 10 whenever the metered window (up to 30 minutes from now) touches business
    # hours (Codex's manifest S round 2, finding 4)
    now = datetime.now()
    window = [now + timedelta(minutes=m) for m in range(0, 31)]
    limit = 10 if any(business(t) for t in window) else 20
    return max(1, min(limit, default_workers()))


def walk_record(node, path=(), hexes=None, ranges=None, points=None):
    """Every 64-hex value, every [lo, hi] pair of ints under a seed path, and every int under a
    key that names a seed."""

    def seedy(p) -> bool:
        return any("seed" in x.lower() for x in p)

    if isinstance(node, dict):
        for k, v in node.items():
            walk_record(v, (*path, str(k)), hexes, ranges, points)
    elif isinstance(node, list):
        if (
            seedy(path)
            and len(node) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in node)
        ):
            ranges.append([node[0], node[1]])
        for v in node:
            walk_record(v, path, hexes, ranges, points)
    elif isinstance(node, str):
        hexes.update(HEX64.findall(node))
    elif isinstance(node, int) and not isinstance(node, bool) and seedy(path[-1:]):
        points.add(node)


def catalogue_files() -> list[str]:
    found = []
    for pattern in CATALOGUE_GLOBS:
        found += sorted(
            Path(p).relative_to(ROOT).as_posix() for p in glob.glob(str(ROOT / pattern))
        )
    out = []
    for rel in [*PRIOR, *CATALOGUE_EXTRA, *found]:
        if rel not in out:
            out.append(rel)
    return out


def test_seed_ranges() -> dict:
    """RANGE and TIMING of correction 3's test seeds, read as literals (the module is not run)."""
    tree = ast.parse((ROOT / TEST_SEEDS).read_text(encoding="utf-8"))
    got = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", "")
            if name in ("RANGE", "TIMING", "CLIP_SEARCH"):
                got[name] = list(ast.literal_eval(node.value))
    return got


def catalogue() -> dict:
    hexes, ranges, points = set(), [], set()
    files = catalogue_files()
    for rel in files:
        walk_record(json.loads((ROOT / rel).read_text(encoding="utf-8")), (), hexes, ranges, points)
    man_s = json.loads((ROOT / MANIFEST_S).read_text(encoding="utf-8"))
    part_s = [h for c in man_s["cells"] for r in c["roles"].values() for h in r["input_sha256"]]
    ranges += [r["seeds"] for c in man_s["cells"] for r in c["roles"].values()]
    au3_doc = json.loads((ROOT / AU3_CASES).read_text(encoding="utf-8"))
    au3 = [r["input_sha256"] for rows in au3_doc["rows"].values() for r in rows]
    av1_doc = json.loads((ROOT / AV1_CASES).read_text(encoding="utf-8"))
    col_h = av1_doc["columns"].index("input_sha256")
    col_s = av1_doc["columns"].index("seed")
    av1_rows = [row for roles_ in av1_doc["cells"].values() for rs in roles_.values() for row in rs]
    av1 = [row[col_h] for row in av1_rows]
    points |= {int(row[col_s]) for row in av1_rows}
    tests = test_seed_ranges()
    ranges += [tests[k] for k in sorted(tests)]
    ranges += list(DECLARED_RANGES.values())
    counts = {"part_s": len(set(part_s)), "au3": len(set(au3)), "av1": len(set(av1))}
    hexes |= set(part_s) | set(au3) | set(av1)
    return {"hexes": hexes, "ranges": ranges, "points": points, "counts": counts,
            "test_ranges": tests, "files": files}  # fmt: skip


def rec_sha(rel: str) -> str:
    """A committed record's SHA-256: its blob at HEAD (Codex BE2 round 2, finding 2: a record
    checked out with CRLF over an LF blob is recorded by its committed bytes)."""
    out = _git("show", f"HEAD:{rel}")
    if out.returncode != 0:
        raise RuntimeError(f"{rel} is not committed at HEAD")
    return hashlib.sha256(out.stdout).hexdigest()


def sha_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _git(*args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        check=False,
        env=env,
    )


def _git_out(*args: str) -> str:
    out = _git(*args)
    if out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed")
    return out.stdout.decode().strip()


def _blob_sha256(rev: str, rel: str) -> str | None:
    out = _git("show", f"{rev}:{rel}")
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None


def approved_patch_gives(src_commit: str) -> dict:
    """The approved patch (at HEAD) applied to the parent's screen_d5.py, in a temporary index;
    its blob compared with the src/ commit's."""
    work = ROOT / ".cache" / "v0513" / "s3-synth2-binding"
    work.mkdir(parents=True, exist_ok=True)
    patch = work / "approved.patch"
    patch.write_bytes(_git("show", f"HEAD:{APPROVED_PATCH}").stdout)
    index = work / "index.tmp"
    if index.exists():
        index.unlink()
    env = dict(os.environ)
    env["GIT_INDEX_FILE"] = str(index)
    _git("read-tree", f"{src_commit}^", env=env)
    applied = _git("apply", "--cached", str(patch), env=env)
    ls = _git("ls-files", "-s", "--", SRC_F1, env=env).stdout.decode().split()
    index.unlink(missing_ok=True)
    want = _git_out("rev-parse", f"{src_commit}:{SRC_F1}")
    return {"apply_exit": applied.returncode, "applied_blob": ls[1] if len(ls) > 1 else None,
            "commit_blob": want, "equal": applied.returncode == 0 and len(ls) > 1
            and ls[1] == want}  # fmt: skip


def committed_problems(rels: list[str]) -> list[str]:
    """Each file tracked, with no change in the working tree or the index against HEAD (git's
    comparison, which applies the checkout's line-ending conversion: a record checked out with
    CRLF over an LF blob is unchanged; Codex BE2 round 1, finding 3)."""
    bad = []
    for rel in rels:
        tracked = _git("ls-files", "--error-unmatch", "--", rel).returncode == 0
        tree = _git("diff", "--quiet", "HEAD", "--", rel).returncode != 0
        index = _git("diff", "--cached", "--quiet", "HEAD", "--", rel).returncode != 0
        if not tracked or tree or index or not (ROOT / rel).is_file():
            bad.append(f"{rel} is not committed as it is")
    return bad


def exception_problems(text: str, src_commit: str, run_url: str | None, xml_sha: str) -> list[str]:
    """AZ1's exception applies to this binding: it names the src/ commit and AY2's after run,
    and the SHA-256 it states for its JUnit is that file's (Codex BE2 round 1, finding 3)."""
    bad = []
    run_id = (run_url or "").rstrip("/").rsplit("/", 1)[-1]
    first = text.splitlines()[0] if text else ""
    named_commit = re.search(r"\bcommit ([0-9a-f]{8,40})\b", first)
    named_run = re.search(r"\brun (\d+)\b", first)
    if (
        not src_commit
        or src_commit not in text
        or not named_commit
        or not src_commit.startswith(named_commit.group(1))
    ):
        bad.append("AZ1's exception does not name the src/ commit")
    if not run_id.isdigit() or not named_run or named_run.group(1) != run_id:
        bad.append("AZ1's exception does not name AY2's after run")
    stated = re.findall(r"SHA-256 `([0-9a-f]{64})`\)", text)
    if stated != [xml_sha]:
        bad.append("AZ1's exception does not state its JUnit's SHA-256")
    return bad


def m227_junit_problems(j: dict, commit: str, xml_sha: str | None) -> list[str]:
    """BE1's record (revision 4, section 6): #227's 183 assertions, every one passing, on the
    src/ commit, by the approved version 2 of the procedure."""
    want = {"schema": M227_JUNIT_SCHEMA, "src_commit": commit, "ok": True,
            "assertion_ids": M227_N, "testcases": M227_N, "passed": M227_N,
            "failing": 0, "errors": 0, "skipped": 0, "pytest_exit": 0}  # fmt: skip
    bad = [f"#227's JUnit record: {k} is not {v!r}" for k, v in want.items() if j.get(k) != v]
    for k in ("not_passed", "missing", "extra", "repeated", "wrong_classname"):
        if j.get(k) != []:
            bad.append(f"#227's JUnit record: {k} is not empty")
    if not xml_sha or j.get("junit_sha256") != xml_sha:
        bad.append("#227's JUnit XML is not the one its record names")
    return bad


def cell_order_problems(result_s: dict, manifest_s: dict) -> list[str]:
    """The cell index c of the seed formulas is Part S's cell order, read from its records."""
    ids = [c["id"] for c in CELLS]
    bad = []
    if [c.get("cell") for c in result_s.get("cells", [])] != ids:
        bad.append("the cell order differs from s3-result-s.json's")
    if [(c.get("cell") or {}).get("id") for c in manifest_s.get("cells", [])] != ids:
        bad.append("the cell order differs from manifest S's")
    return bad


def _m227_junit_check(commit: str) -> tuple[dict, list[str]]:
    bad = committed_problems([M227_JUNIT, M227_JUNIT_XML])
    if bad:
        return {}, bad
    j = json.loads((ROOT / M227_JUNIT).read_text(encoding="utf-8"))
    return j, m227_junit_problems(j, commit, sha_file(M227_JUNIT_XML))


def binding() -> tuple[dict, list[str]]:
    """Revision 4's SHA-256, the src/ commit that implements it, the approval of its diff and the
    AY2 CI evidence on it. Returns (record, problems)."""
    problems = []
    rev4_sha = _blob_sha256("HEAD", REV4)
    if committed_problems([REV4]):
        problems.append("revision 4 differs from HEAD")
    src_commit = _git_out("log", "-1", "--format=%H", "--", SRC_F1)
    parent_files = _git_out("diff", "--name-only", f"{src_commit}^", src_commit).splitlines()
    if parent_files != [SRC_F1]:
        problems.append(f"the src/ commit changes {parent_files}, not only {SRC_F1}")
    if _git("diff", "--quiet", src_commit, "HEAD", "--", "src/", "pyproject.toml",
            "uv.lock").returncode != 0:  # fmt: skip
        problems.append("src/, pyproject.toml or uv.lock changed after the src/ commit")
    if _git("diff", "--quiet", "HEAD", "--", "src/").returncode != 0:
        problems.append("src/ in the working tree differs from HEAD")
    const = CONST.search(_git("show", f"{src_commit}:{SRC_F1}").stdout.decode())
    if not const or const.group(1) != rev4_sha:
        problems.append("the src/ commit's CORRECTION_3_SHA256 is not revision 4's SHA-256")
    patch = approved_patch_gives(src_commit)
    if not patch["equal"]:
        problems.append("the approved patch applied to the parent does not give the src/ commit")
    ay0 = json.loads((ROOT / AY0_CHECK).read_text(encoding="utf-8"))
    approval = (ay0.get("matches") or [{}])[0]
    if not (ay0.get("ok") and ay0.get("patch_sha256_in_git") == _blob_sha256("HEAD", APPROVED_PATCH)
            and ay0.get("rev4_sha256_in_git") == rev4_sha):  # fmt: skip
        problems.append("AY0's check does not hold for the approved patch and revision 4")
    ev = json.loads((ROOT / AY2_EVIDENCE).read_text(encoding="utf-8"))
    if not (ev.get("ok") is True and ev.get("after_sha") == src_commit
            and (ev.get("ci_evidence") or {}).get("exit_code") == 0):  # fmt: skip
        problems.append("AY2's CI evidence does not hold for the src/ commit")
    for rel in (AY0_CHECK, AY2_EVIDENCE):
        if (
            _git("ls-files", "--error-unmatch", rel).returncode != 0
            or _git("diff", "--quiet", "HEAD", "--", rel).returncode != 0
        ):
            problems.append(f"{rel} is not committed as it is")
    # BE2: the AZ1 exception, BE1's JUnit (checked at the freeze too) and Part S's cell order
    exc_bad = committed_problems([AY2_EXCEPTION, AY2_EXCEPTION_JUNIT])
    problems += exc_bad
    if not exc_bad:
        problems += exception_problems(
            (ROOT / AY2_EXCEPTION).read_text(encoding="utf-8"),
            src_commit,
            ((ev.get("after") or {}).get("run") or {}).get("html_url"),
            sha_file(AY2_EXCEPTION_JUNIT),
        )
    junit, bad = _m227_junit_check(src_commit)
    problems += bad
    problems += cell_order_problems(
        json.loads((ROOT / RESULT_S).read_text(encoding="utf-8")),
        json.loads((ROOT / MANIFEST_S).read_text(encoding="utf-8")),
    )
    rec = {
        "revision_4": {"file": REV4, "sha256": rev4_sha},
        "sha256_rule": "every record's SHA-256 here is its committed blob's at HEAD (git show)",
        "correction_2026_11_29": {"file": CORRECTION_FILE, "sha256": rec_sha(CORRECTION_FILE)},
        "adoption": {"file": ADOPTION, "sha256": rec_sha(ADOPTION)},
        "approved_patch": {"file": APPROVED_PATCH, "sha256": rec_sha(APPROVED_PATCH),
                           "approval_comment": approval.get("url"),
                           "approval_check": {"file": AY0_CHECK, "sha256": rec_sha(AY0_CHECK)}},
        "src_commit": src_commit,
        "src_commit_screen_d5_sha256": _blob_sha256(src_commit, SRC_F1),
        "src_commit_correction_3_sha256": const.group(1) if const else None,
        "approved_patch_applied_to_parent": patch,
        "ci_evidence": {"file": AY2_EVIDENCE, "sha256": rec_sha(AY2_EVIDENCE),
                        "run": ((ev.get("after") or {}).get("run") or {}).get("html_url"),
                        "level": "full", "ok": ev.get("ok")},
        "ci_evidence_exception": {
            "decision": "AZ1 (#218): the maintainer's exception to revision 4, line 633 (the 13 "
            "SAME_PLATFORM digest tests skipped on one runner, passing locally)",
            "file": AY2_EXCEPTION, "sha256": rec_sha(AY2_EXCEPTION),
            "junit": {"file": AY2_EXCEPTION_JUNIT, "sha256": rec_sha(AY2_EXCEPTION_JUNIT),
                      "sha256_as_written": sha_file(AY2_EXCEPTION_JUNIT)}},
        "m227_junit_record": {
            "note": "revision 4, section 6: #227's 183 assertions on the src/ commit, by one "
            "JUnit, all passing (BE1, #218: version 2 of the approved procedure, run once)",
            "file": M227_JUNIT, "sha256": rec_sha(M227_JUNIT),
            "junit_xml": {"file": M227_JUNIT_XML, "sha256": rec_sha(M227_JUNIT_XML),
                          "sha256_as_written": sha_file(M227_JUNIT_XML)},
            "src_commit": junit.get("src_commit"), "procedure": junit.get("procedure"),
            "passed": junit.get("passed"), "assertion_ids": junit.get("assertion_ids"),
            "ok": junit.get("ok"), "checked_at_freeze_and_at_launch": True},
        "cell_order": {"from": [RESULT_S, MANIFEST_S], "ids": [c["id"] for c in CELLS]},
        "head_at_freeze": _git_out("rev-parse", "HEAD"),
    }  # fmt: skip
    return rec, problems


def earlier_attempts() -> dict:
    """Part S, AU3 and AV1, read from their records (nothing typed), with each record's SHA-256."""
    res_s = json.loads((ROOT / RESULT_S).read_text(encoding="utf-8"))
    part_s = {
        "manifest": {"file": MANIFEST_S, "sha256": rec_sha(MANIFEST_S)},
        "result": {"file": RESULT_S, "sha256": rec_sha(RESULT_S)},
        "part_s_passes": res_s.get("part_s_passes"),
        "cells": [{"cell": c.get("cell"), "null_fail": (c.get("null") or {}).get("fail"),
                   "null_not_assessed": (c.get("null") or {}).get("not_assessed"),
                   "red_fail": (c.get("red") or {}).get("fail"),
                   "red_not_assessed": (c.get("red") or {}).get("not_assessed"),
                   "null_ok": c.get("null_ok"), "red_ok": c.get("red_ok")}
                  for c in res_s.get("cells", [])],
    }  # fmt: skip
    au3 = json.loads((ROOT / AU3).read_text(encoding="utf-8"))
    av1 = json.loads((ROOT / AV1).read_text(encoding="utf-8"))
    return {
        "note": EARLIER_ATTEMPTS_NOTE,
        "part_s": part_s,
        "au3": {"record": {"file": AU3, "sha256": rec_sha(AU3)},
                "cases": {"file": AU3_CASES, "sha256": rec_sha(AU3_CASES)},
                "labels": au3.get("labels"), "seeds": au3.get("seeds")},
        "av1": {"record": {"file": AV1, "sha256": rec_sha(AV1)},
                "cases": {"file": AV1_CASES, "sha256": rec_sha(AV1_CASES)},
                "labels": av1.get("labels"), "seeds": av1.get("seeds"),
                "all_cells_within_limits": av1.get("all_cells_within_limits")},
    }  # fmt: skip


def tool_diff() -> tuple[str, dict]:
    """The diff of this file against Part S's, with both SHA-256 values."""
    out = _git("diff", "--no-index", "--no-color", PART_S_TOOL, THIS_TOOL)
    text = out.stdout.decode("utf-8")
    return text, {
        "part_s_tool": {"file": PART_S_TOOL, "sha256": sha_file(PART_S_TOOL)},
        "s2_tool": {"file": THIS_TOOL, "sha256": sha_file(THIS_TOOL)},
        "diff_file": "docs/validation/v0.5.13/step3/s2/s3-synth2-vs-s3-synth.diff",
        "diff_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }


def freeze(expect_rel: str | None = None) -> int:
    # single freeze (Codex BE2 round 1, finding 2): no manifest S2 may exist yet, so a repeated
    # freeze, whatever its meter key or retry, refuses and publishes nothing
    if (ROOT / MANIFEST_PATH).exists():
        print(json.dumps({"refused": "manifest S2 already exists", "ok": False}))
        return 3
    bound, problems = binding()
    cat = catalogue()
    # every file the freeze reads or pins is committed and clean, checked before any case is
    # built (the manifest records committed blob hashes)
    pinned = {*cat["files"], *CODE, CORRECTION_FILE, ADOPTION, TEST_SEEDS, PART_S_TOOL,
              APPROVED_PATCH, REV4}  # fmt: skip
    problems += committed_problems(sorted(pinned))
    counts_ok = cat["counts"] == CATALOGUE_COUNTS
    if problems or not counts_ok:
        # refused before any case is built
        print(json.dumps({"binding_problems": problems, "catalogue_counts": cat["counts"],
                          "ok": False}))  # fmt: skip
        return 3
    n = workers()
    prefix = str(Path(os.environ["REFUTE_RUN_OUT"]) / "pycache")
    sys.pycache_prefix = prefix
    origin = refute_origin_problems()
    if origin:
        print(json.dumps({"refused": origin, "ok": False}))
        return 3
    with ProcessPoolExecutor(max_workers=n, initializer=_worker_init, initargs=(prefix,)) as pool:
        cells = list(pool.map(freeze_cell, range(len(CELLS))))
        explored = list(pool.map(explore_job, explore_jobs()))
    explore = {}
    for which, fam, hs in explored:
        e = explore.setdefault(which, {"cases": 0, "families": [], "hashes": []})
        e["cases"] += len(hs)
        e["families"].append(fam)
        e["hashes"] += hs
    explore_hexes = {h for e in explore.values() for h in e["hashes"]}
    explore_report = {
        k: {
            "cases": v["cases"],
            "families": v["families"],
            "hashes_sha256": hashlib.sha256("\n".join(v["hashes"]).encode()).hexdigest(),
        }
        for k, v in explore.items()
    }
    mine = [h for c in cells for r in c["roles"].values() for h in r["input_sha256"]]
    collisions = sorted(set(mine) & (cat["hexes"] | explore_hexes))
    mismatch = None
    if expect_rel:
        first = json.loads((ROOT / expect_rel).read_text(encoding="utf-8"))
        for a, b in zip(first["cells"], cells, strict=True):
            for role in ("null", "white", "red"):
                if a["roles"][role] != b["roles"][role] or a["depths"] != b["depths"]:
                    mismatch = f"{a['cell']['id']} {role}"
                    break
            if mismatch:
                break
    dup = len(mine) - len(set(mine))
    lo, hi = seed_range()
    overlap = [r for r in cat["ranges"] if not (r[1] < lo or r[0] > hi)]
    points_inside = sorted(p for p in cat["points"] if lo <= p <= hi)
    cap = {}
    for c in cells:
        want = CAP_EXPECTED[c["cell"]["family"]]
        ks = [k for r in c["roles"].values() for k in r["baseline_points_capped"]]
        cap[c["cell"]["id"]] = {"family": c["cell"]["family"], "required": want,
                                "cases": len(ks), "equal": sum(k == want for k in ks),
                                "values": sorted({str(k) for k in ks})}  # fmt: skip
    cap_ok = all(v["equal"] == v["cases"] for v in cap.values())
    diff_text, diff_rec = tool_diff()
    g = mc.geometry()
    doc = {
        "schema": SCHEMA,
        "measurement_id": MEASUREMENT_ID,
        "labels": ["exploratory", "method_status: not_validated"],
        "decision": "specification correction 3, revision 4, section 7 (adopted, #218 comment "
        "7250204519) and its correction of 2026-11-29; AY3 (#218)",
        "tool": THIS_TOOL,
        "tool_diff_against_part_s": diff_rec,
        "code_sha256": {rel: sha_file(rel) for rel in CODE},
        "numpy": np.__version__,
        "geometry": {"cadences": int(g["t"].size), "P": mc.P, "T0": mc.T0, "T": mc.T},
        "rule": {
            "z": Z,
            "null": {"n": N_NULL, "max_fail": NULL_MAX_FAIL, "not_assessed": 0},
            "red_control": {"n": N_PAIRS, "min_fail": RED_MIN_FAIL, "not_assessed": 0},
            "white_control": "reported beside the red control",
            "f1": "refute.packs.tess.screen_d5.f1_box(t, f, s, P, T0, T); 'fail' is a rejection",
            "changes": "none: Part S's rule, cells, case counts, control depths and decision",
        },
        "seeds": {
            "base": BASE,
            "null": f"{BASE} + {CELL_STRIDE} c + i, i < {N_NULL}",
            "control_background": f"{BASE + PAIR_OFFSET} + {CELL_STRIDE} c + j, j < {N_PAIRS} "
            "(one per pair)",
            "cell_order": "c = 0 to 9 in Part S's cell order (the order of s3-result-s.json)",
            "range": [lo, hi],
            "white_stream": "default_rng([seed, 222])",
            "red_stream": "default_rng([seed, 224, 1])",
        },
        "pairing": "each control pair's white and red arms share one background seed",
        "identity_check": {
            "catalogue_records": {rel: rec_sha(rel) for rel in cat["files"]},
            "catalogue_counts": cat["counts"],
            "catalogue_counts_required": CATALOGUE_COUNTS,
            "catalogue_hex_values": len(cat["hexes"]),
            "collisions": collisions,
            "duplicates_within": dup,
            "seed_ranges_checked": cat["ranges"],
            "correction_3_test_seed_ranges": cat["test_ranges"],
            "declared_prior_ranges": DECLARED_RANGES,
            "overlapping_ranges": overlap,
            "prior_seeds_checked": len(cat["points"]),
            "prior_seeds_inside_s2_range": points_inside,
            "explorations_rebuilt": explore_report,
            "explorations_rule": "the realized inputs of the three v0.5.12 explorations, rebuilt "
            "from their archived recipes (no score), compared with every case of this manifest",
        },
        "cap_check": {
            "rule": "from each frozen input's flux_err and the baseline (d(t, 0) > T): the "
            "cadences whose weight 1/sigma^2 exceeds 100 times the baseline's median weight; 1 "
            "in every B6 case, 0 in every U case; no F1 call",
            "by_cell": cap,
            "passes": cap_ok,
        },
        "same_as_first_freeze": {"pinned": expect_rel, "mismatch": mismatch},
        "binding": bound,
        "binding_problems": problems,
        "earlier_attempts": earlier_attempts(),
        "limits": LIMITS,
        "known_risk": KNOWN_RISK,
        "white_only_regression": "A1 and A' (revision 4, section 6): declared a limit for the "
        "seven families; M2's results are cited as records of the old estimator, not run again",
        "row_fields": {
            "every_row": ["seed", "input_sha256", "state", "oe_box", "reason"],
            "pass_or_fail_rows_also": list(ROW_FIELDS),
            "not_assessed_rows": "none of the five",
        },  # fmt: skip
        "outputs": {
            "manifest": MANIFEST_PATH,
            "approval_record": APPROVAL_RECORD,
            "approval_line": "APPROVE-S3-SYNTH2 followed by this manifest's SHA-256, alone on a "
            "line of the maintainer's unedited #218 comment (written by the maintainer only)",
            "batches": f"{BATCH_FOLDER}/<first 16 hex of the manifest's SHA-256>/",
            "result": RESULT_PATH,
        },
        "part_s_is_kept": "Part S's first result stays recorded and reported; nothing of it is "
        "replaced",
        "batch": {"size": BATCH, "part_seconds": PART_SECONDS},
        "single_use": {
            "decision": "BE2 (#218): S2 is single-use, as BD1 made the rerun",
            "run_unit": RUN_UNIT_NAME,
            "launch": "the unit's only launch in the journal, live, by launch_v8.py with the "
            "unit's argv and no further argument; no --approval (not even empty), no retry, no "
            "label (the meter's own command line is read); the process is the meter's child "
            "(the launcher's lock held, a job object, its stdout the launch's stdout.txt)",
            "code": "code_sha256's files, pyproject.toml, the run unit, the binding's records, "
            "the approval record and this manifest committed and clean (index and tree); src/ "
            "with no stray file but __pycache__ bytecode; bytecode read only under the run's "
            "own prefix; refute from src/refute, in the run and in every worker",
            "marker": f"{MARKER_DIR}/s3-synth2-run-consumed-<key[:16]>.json, created "
            "exclusively before any F1 call, keyed by this manifest, the src/ commit, the code "
            "and the run unit, holding the SHA-256 of the run's single-use credential; every "
            "batch checks it before its first F1 call",
            "batches": "the batch folder must be empty at the start; a refused run or one that "
            "stops with batches left is a stop, never resumed (a new run needs its own "
            "approval)",
            "freeze": "one freeze: it refuses if this manifest already exists",
            "run_projection": "revision 4, section 7, the CPU projection: S2's run, 36,000 cases "
            "at 71 to 212 ms, about 2,600 to 7,700 CPU-s (projections, not measurements); the "
            "run unit's reserve and timeout below must hold the whole run in one launch",
            "run_unit_limits": {
                k: json.loads((ROOT / RUN_UNIT).read_text(encoding="utf-8")).get(k)
                for k in ("reserve", "timeout_s")
            },
        },
        "cells": cells,
    }
    ok = not collisions and dup == 0 and not overlap and not points_inside and mismatch is None
    ok = ok and all(v["cases"] > 0 for v in explore.values()) and len(explore) == 3
    ok = ok and cap_ok and counts_ok and not problems
    print(json.dumps({"cases": len(mine), "collisions": len(collisions), "duplicates": dup,
                      "overlapping_ranges": overlap, "prior_seeds_inside": len(points_inside),
                      "catalogue_counts": cat["counts"], "cap_ok": cap_ok,
                      "explorations": {k: v["cases"] for k, v in explore.items()},
                      "binding_problems": problems, "mismatch": mismatch,
                      "ok": ok}))  # fmt: skip
    if not ok:
        return 3
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-manifest-s2.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    (out / "s3-synth2-vs-s3-synth.diff").write_text(diff_text, encoding="utf-8", newline="\n")
    return 0


# --- the run and the decision -------------------------------------------------------------------


def batches(man: dict) -> list[tuple[int, str, int]]:
    out = []
    for c in man["cells"]:
        for role, r in c["roles"].items():
            n = len(r["input_sha256"])
            out.extend((c["index"], role, start) for start in range(0, n, BATCH))
    return out


def batch_name(c: int, role: str, start: int) -> str:
    return f"c{c:02d}-{role}-{start:05d}"


_WORKER_READY = False


def batch_authorization_problems(gated_sha: str, folder: str, key: str, token: str) -> list[str]:
    """The scoring entry point's own check (Codex BE2 round 1, finding 5): this worker was
    initialized by the guarded run (bytecode prefix, refute from src/), the batch folder is the
    manifest's, and the run's consumption marker exists for this manifest with this run's
    single-use credential."""
    bad = []
    if not _WORKER_READY:
        bad.append("the worker was not initialized by the guarded run")
    if Path(folder).resolve() != (ROOT / BATCH_FOLDER / gated_sha[:16]).resolve():
        bad.append("the batch folder is not the manifest's")
    try:
        m = json.loads(run_marker(key).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [*bad, "no consumption marker of this run"]
    tsha = hashlib.sha256(token.encode("utf-8")).hexdigest() if token else None
    if m.get("key") != key or m.get("manifest_sha256") != gated_sha:
        bad.append("the consumption marker names another run")
    if not tsha or m.get("token_sha256") != tsha:
        bad.append("not this run's single-use credential")
    return bad


def run_batch(args) -> dict:
    man_path, gated_sha, c, role, start, folder, key, token = args
    why = batch_authorization_problems(gated_sha, folder, key, token)
    if why:
        return {"batch": batch_name(c, role, start), "refused": why}
    from refute.packs.tess.screen_d5 import f1_box  # noqa: PLC0415

    man_bytes = Path(man_path).read_bytes()
    if hashlib.sha256(man_bytes).hexdigest() != gated_sha:
        return {"batch": batch_name(c, role, start), "refused": "manifest bytes changed"}
    man = json.loads(man_bytes.decode("utf-8"))
    cell_doc = man["cells"][c]
    cell = cell_doc["cell"]
    g = mc.geometry()
    labels = labels_for(g, cell["kind"])
    depths = cell_doc["depths"]
    r = cell_doc["roles"][role]
    first = r["seeds"][0]
    expected = r["input_sha256"][start : start + BATCH]
    name = batch_name(c, role, start)
    try:
        fd = os.open(Path(folder, f"{name}.started"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    except FileExistsError:
        return {"batch": name, "refused": "batch already started"}
    os.fsync(fd)
    os.close(fd)
    # every input is rebuilt and checked before the first F1 call of the batch
    cases = []
    for i, want in enumerate(expected):
        seed = first + start + i
        t, f, s = case(g, cell, labels, depths, role, seed)
        if mc.input_sha256(t, f, s) != want:
            return {"batch": name, "refused": f"input hash differs at seed {seed} (no F1 call)"}
        cases.append((seed, want, t, f, s))
    rows = []
    partial = Path(folder, f"{name}.partial.jsonl")
    with partial.open("a", encoding="utf-8", newline="\n") as fh:
        for seed, want, t, f, s in cases:
            res = f1_box(t, f, s, mc.P, mc.T0, mc.T)
            m = res.get("metrics") or {}
            row = {"seed": seed, "input_sha256": want, "state": res["state"],
                   "oe_box": m.get("oe_box"), "reason": res["reason"]}  # fmt: skip
            if res["state"] in ("pass", "fail"):
                row |= {k: m[k] for k in ROW_FIELDS if k in m}
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            rows.append(row)
    doc = {"batch": name, "manifest_sha256": gated_sha, "cell": cell["id"],
           "role": role, "rows": rows}  # fmt: skip
    body = json.dumps(doc, sort_keys=True)
    out = {"record": doc, "record_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest()}
    tmp = Path(folder, f"{name}.tmp")
    tmp.write_text(json.dumps(out) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, Path(folder, f"{name}.json"))
    return {"batch": name, "n": len(rows)}


def man_sha_of(man_path) -> str:
    return hashlib.sha256(Path(man_path).read_bytes()).hexdigest()


def read_batch(path: Path, man_sha: str, expected: list[str]) -> list[dict] | None:
    """A batch record's rows, only if its hash, manifest and input hashes all check."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    rec = doc.get("record") or {}
    body = json.dumps(rec, sort_keys=True)
    if hashlib.sha256(body.encode("utf-8")).hexdigest() != doc.get("record_sha256"):
        return None
    if rec.get("manifest_sha256") != man_sha:
        return None
    rows = rec.get("rows") or []
    return rows if [x["input_sha256"] for x in rows] == expected else None


def launch_problems(man: dict) -> list[str]:
    """Revision 4, section 7's launch refusals, checked before any F1 call."""
    b = man.get("binding") or {}
    commit = str(b.get("src_commit") or "")
    rev4 = (b.get("revision_4") or {}).get("sha256")
    out = []
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        return ["the manifest names no src/ commit"]
    if _git("diff", "--quiet", commit, "HEAD", "--", "src/").returncode != 0:
        out.append("src/ at HEAD differs from the recorded src/ commit")
    if _git("diff", "--quiet", "HEAD", "--", "src/").returncode != 0:
        out.append("src/ in the working tree differs from HEAD")
    const = CONST.search(_git("show", f"{commit}:{SRC_F1}").stdout.decode())
    if not const or const.group(1) != rev4 or _blob_sha256("HEAD", REV4) != rev4:
        out.append("the src/ commit does not implement revision 4's adopted SHA-256")
    # its own interpreter reads bytecode only under this run's prefix (Codex BE2 round 2,
    # finding 5); ci_evidence.py and its helpers are in code_sha256
    prefix = str(Path(os.environ.get("REFUTE_RUN_OUT", ROOT / ".cache" / "v0513")) / "pycache")
    ev = subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-B", "-X", f"pycache_prefix={prefix}",
         str(ROOT / "scripts" / "ci_evidence.py"), commit, "--level", "full"],
        capture_output=True, text=True, check=False, cwd=ROOT,
    )  # fmt: skip
    if ev.returncode != 0:
        out.append("scripts/ci_evidence.py <src/ commit> --level full does not pass")
    out += _m227_junit_check(commit)[1]
    m227 = (man.get("binding") or {}).get("m227_junit_record") or {}
    if m227.get("sha256") != rec_sha(M227_JUNIT):
        out.append("#227's JUnit record differs from the one the manifest binds")
    return out


# --- single use (BE2, #218): as BD1 made the rerun ----------------------------------------------


def run_launch_problems(entries: list[dict], out: Path, runs: Path, unit_argv: list) -> list[str]:
    """The run must be the live run of the unit's ONLY launch, whatever its arguments, its
    approval or its retry: exactly one ``before`` entry of the unit in the journal, the last
    entry, open, in its own run folder, launched by launch_v8.py with the unit's argv (no
    extra argument), no approval and no retry."""
    befores = [e for e in entries if e.get("event") == "before" and e.get("unit") == RUN_UNIT_NAME]
    if len(befores) != 1:
        return [f"the journal holds {len(befores)} launches of {RUN_UNIT_NAME}, not exactly one"]
    own = befores[0]
    bad = []
    folder = out.resolve().parent
    tag = own.get("attempt_id", "")[:12]
    if (
        out.name != "out"
        or folder.parent != runs.resolve()
        or folder.name != f"{RUN_UNIT_NAME}__{tag}"
    ):
        bad.append("this is not the run folder of the unit's launch")
    if entries[-1] is not own or any(
        e.get("event") in ("after", "abandoned") and e.get("attempt_id") == own.get("attempt_id")
        for e in entries
    ):
        bad.append("the unit's launch is not the journal's last, open entry")
    if own.get("launcher") != LAUNCHER:
        bad.append(f"the unit was not launched by {LAUNCHER}")
    if own.get("argv") != unit_argv:
        bad.append("the launch carried arguments")
    if own.get("approval_or_trigger") is not None or own.get("retry") is not None:
        bad.append("the launch carried an approval or a retry")
    return bad


def split_cmdline(cmdline: str) -> list[str]:
    """A Windows command line split as the C runtime and CPython split it
    (``CommandLineToArgvW``)."""
    import ctypes  # noqa: PLC0415 - Windows only
    from ctypes import wintypes  # noqa: PLC0415

    shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    shell32.CommandLineToArgvW.restype = ctypes.POINTER(wintypes.LPWSTR)
    shell32.CommandLineToArgvW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    n = ctypes.c_int(0)
    argv = shell32.CommandLineToArgvW(cmdline, ctypes.byref(n))
    try:
        return [argv[i] for i in range(n.value)]
    finally:
        k32.LocalFree(argv)


def launcher_cmdline_problems(args: list[str] | None, unit_rel: str) -> list[str]:
    """The meter's own command line, split into its arguments: the script launch_v8.py
    followed by EXACTLY the unit's spec and nothing else, so no launcher option, abbreviated
    (``--app=``), empty or not, and no extra argument (Codex BE2 rounds 1 and 2, finding 5 and
    3). Only interpreter options may precede the script."""
    if not args:
        return ["the launcher's command line could not be read"]
    norm = [a.replace("\\", "/") for a in args]
    script = [
        i for i, a in enumerate(norm) if a.endswith("docs/validation/v0.5.13/tools/launch_v8.py")
    ]
    if len(script) != 1:
        return ["the ancestor process is not launch_v8.py"]
    i = script[0]
    bad = []
    if norm[i + 1 :] != [unit_rel]:
        bad.append("the launch carried an option or an argument besides the unit's spec")
    if any(not a.startswith("-") for a in norm[1:i]):
        bad.append("the interpreter carried an argument before launch_v8.py")
    return bad


def launcher_cmdline(levels: int = 6) -> str | None:
    """The command line of the nearest ancestor process running launch_v8.py (Windows, read
    through CIM). The venv's ``python.exe`` may be a redirector that starts the interpreter as
    its child, so the meter can be the parent or a further ancestor."""
    script = (
        f"$p = {int(os.getppid())}; for ($i = 0; $i -lt {levels} -and $p; $i++) {{ "
        '$w = Get-CimInstance Win32_Process -Filter "ProcessId=$p"; if (-not $w) { break }; '
        "if ($w.CommandLine -match 'launch_v8\\.py') { $w.CommandLine; break }; "
        "$p = $w.ParentProcessId }"
    )
    res = subprocess.run(  # noqa: S603
        ["powershell", "-NoProfile", "-Command", script],  # noqa: S607
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    return res.stdout.strip() or None


def run_key(man_sha: str, src_commit: str, code: dict, unit_sha: str | None) -> str:
    """The consumption key: the manifest, the src/ commit, the bound code and the run unit."""
    doc = {"manifest_sha256": man_sha, "src_commit": src_commit,
           "code_sha256": dict(sorted(code.items())), "run_unit_sha256": unit_sha}  # fmt: skip
    text = json.dumps(doc, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def run_marker(key: str, folder: Path | None = None) -> Path:
    return (folder or ROOT / MARKER_DIR) / f"s3-synth2-run-consumed-{key[:16]}.json"


def refute_origin_problems() -> list[str]:
    """``refute`` imported from this checkout's ``src/refute``."""
    import refute  # noqa: PLC0415

    want = (ROOT / "src" / "refute").resolve()
    bad = []
    if Path(refute.__file__).resolve() != want / "__init__.py":
        bad.append("refute is not imported from src/refute")
    if [Path(p).resolve() for p in refute.__path__] != [want]:
        bad.append("refute's package path is not src/refute")
    return bad


def _worker_init(prefix: str) -> None:
    """Each worker, before any task: bytecode only under this run's own prefix (never a
    ``src/**/__pycache__`` file), and refute from src/; otherwise the pool breaks before any
    F1 call."""
    global _WORKER_READY  # noqa: PLW0603 - set once per worker, before any task
    sys.pycache_prefix = prefix
    bad = refute_origin_problems()
    if bad:
        raise RuntimeError("; ".join(bad))
    _WORKER_READY = True


def single_use_problems(man: dict, man_sha: str, out: Path) -> tuple[list[str], str]:
    """Every single-use check before the run (BE2). Returns (problems, consumption key)."""
    bad = []
    commit = str((man.get("binding") or {}).get("src_commit") or "")
    bad += committed_problems([*CODE, *RUN_CLEAN, MANIFEST_PATH])
    if _git("diff", "--cached", "--quiet", "HEAD", "--", "src/").returncode != 0:
        bad.append("src/ in the index differs from HEAD")
    stray = guard.stray_src_files(_git("ls-files", "--others", "--", "src/").stdout.decode())
    if stray:
        bad.append(f"untracked or ignored files in src/: {stray[:5]}")
    log = ROOT / "docs" / "validation" / "v0.5.13" / "log.jsonl"
    entries = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    unit = json.loads((ROOT / RUN_UNIT).read_text(encoding="utf-8"))
    bad += run_launch_problems(entries, out, ROOT / ".cache" / "v0513" / "runs", unit["argv"])
    own = next((e for e in entries if e.get("event") == "before"
                and e.get("unit") == RUN_UNIT_NAME), {})  # fmt: skip
    unit_sha = _blob_sha256("HEAD", RUN_UNIT)
    ident = own.get("identity_sha256") or {}
    if ident.get(RUN_UNIT) != unit_sha or ident.get(THIS_TOOL) != _blob_sha256("HEAD", THIS_TOOL):
        bad.append("the launch's identity SHA-256 of the tool or the unit differ from their blobs")
    import msvcrt  # noqa: PLC0415 - Windows only

    stdout_path = guard._final_path(msvcrt.get_osfhandle(sys.stdout.fileno()))  # noqa: SLF001
    lock = ROOT / ".cache" / "v0513" / "launcher.lock"
    bad += guard.launcher_problems(out, lock, stdout_path, guard.in_job())
    cmd = launcher_cmdline()
    bad += launcher_cmdline_problems(split_cmdline(cmd) if cmd else None, RUN_UNIT)
    bad += refute_origin_problems()
    key = run_key(man_sha, commit, man.get("code_sha256") or {}, unit_sha)
    if run_marker(key).exists():
        bad.append("the consumption marker of this run exists")
    return bad, key


def run(man_rel: str) -> int:
    import s3_gate  # noqa: PLC0415

    out = Path(os.environ["REFUTE_RUN_OUT"])
    prefix = str(out / "pycache")
    sys.pycache_prefix = prefix  # before any refute import: no src/**/__pycache__ file is read
    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    if man.get("schema") != SCHEMA or man_rel != MANIFEST_PATH:
        print(json.dumps({"refused": "not manifest S2 of this schema and path"}))
        return 2
    for rel in CODE:
        if man.get("code_sha256", {}).get(rel) != sha_file(rel):
            print(json.dumps({"refused": f"{rel} differs from the manifest"}))
            return 2
    why = launch_problems(man)
    if why:
        print(json.dumps({"refused": why}))
        return 2
    why = s3_gate.check(GATE_KIND, man_rel, man_sha)
    if why:
        print(json.dumps({"refused": why}))
        return 2
    bad, key = single_use_problems(man, man_sha, out)
    if bad:
        print(json.dumps({"refused": bad}))
        return 2
    folder = ROOT / BATCH_FOLDER / man_sha[:16]
    if folder.exists() and any(folder.iterdir()):
        print(json.dumps({"refused": "the batch folder of this manifest is not empty"}))
        return 2
    token = secrets.token_hex(32)  # the run's single-use credential, never written
    try:
        guard.claim_marker(run_marker(key), {
            "key": key, "manifest": man_rel, "manifest_sha256": man_sha,
            "src_commit": (man.get("binding") or {}).get("src_commit"),
            "run_unit_sha256": _blob_sha256("HEAD", RUN_UNIT),
            "code_sha256": man.get("code_sha256"),
            "token_sha256": hashlib.sha256(token.encode("utf-8")).hexdigest(),
        })  # fmt: skip
    except FileExistsError:
        print(json.dumps({"refused": "the consumption marker of this run exists"}))
        return 2
    folder.mkdir(parents=True, exist_ok=True)
    todo = []
    for c, role, start in batches(man):
        name = batch_name(c, role, start)
        expected = man["cells"][c]["roles"][role]["input_sha256"][start : start + BATCH]
        if (folder / f"{name}.json").is_file():
            if read_batch(folder / f"{name}.json", man_sha, expected) is None:
                print(json.dumps({"refused": f"batch {name}: a record that does not check"}))
                return 4
            continue
        if (folder / f"{name}.started").exists():
            print(json.dumps({"refused": f"batch {name} started without finishing"}))
            return 4
        todo.append((str(man_path), man_sha, c, role, start, str(folder), key, token))
    t0 = time.monotonic()
    results = []
    n = workers()  # one snapshot of the worker limit for the whole run
    with ProcessPoolExecutor(max_workers=n, initializer=_worker_init, initargs=(prefix,)) as pool:
        pending = list(todo)
        while pending and time.monotonic() - t0 < PART_SECONDS:
            wave, pending = pending[:n], pending[n:]
            got = list(pool.map(run_batch, wave))
            results.extend(got)
            if any("refused" in r for r in got):
                break  # no further wave after a refusal
    refused = [r for r in results if "refused" in r]
    print(json.dumps({"consumption_key": key, "batches_run": len(results), "left": len(pending),
                      "refused": refused}))  # fmt: skip
    # single use: a run that is refused or stops with batches left is a stop for the maintainer
    # (a new run needs its own approval); it is never resumed
    return 5 if refused else 6 if pending else 0


def wilson(k: int, n: int) -> list[float]:
    p = k / n
    den = 1 + Z * Z / n
    centre = p + Z * Z / (2 * n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n))
    return [(centre - half) / den, (centre + half) / den]


def row_problem(row: dict, frozen_capped) -> str | None:
    """None if the row has the fields its state requires (S2's rows), else the reason."""
    if row["state"] in ("pass", "fail"):
        missing = [k for k in ROW_FIELDS if row.get(k) is None]
        if missing:
            return f"a {row['state']} row lacks {missing}"
        if row["baseline_points_capped"] != frozen_capped:
            return "baseline_points_capped differs from the freeze's"
        return None
    if row["state"] == "not_assessed":
        extra = [k for k in ROW_FIELDS if k in row]
        return f"a not_assessed row holds {extra}" if extra else None
    return f"unknown state {row['state']!r}"


def decide(man_rel: str) -> int:
    man_path = ROOT / man_rel
    man_bytes = man_path.read_bytes()  # one snapshot of the manifest
    man_sha = hashlib.sha256(man_bytes).hexdigest()
    man = json.loads(man_bytes.decode("utf-8"))
    folder = ROOT / BATCH_FOLDER / man_sha[:16]
    ids = [c["cell"]["id"] for c in man.get("cells", [])]
    if man.get("schema") != SCHEMA or ids != [c["id"] for c in CELLS]:
        print(json.dumps({"refused": "the manifest is not S2 or does not hold the ten cells"}))
        return 4
    cells, ok_all = [], True
    for c in man["cells"]:
        row = {"cell": c["cell"]["id"]}
        if sorted(c["roles"]) != sorted(EXPECTED_N):
            print(json.dumps({"refused": f"{row['cell']}: roles differ"}))
            return 4
        for role, r in c["roles"].items():
            if len(r["input_sha256"]) != EXPECTED_N[role]:
                print(json.dumps({"refused": f"{row['cell']} {role}: not {EXPECTED_N[role]}"}))
                return 4
            rows = []
            for start in range(0, len(r["input_sha256"]), BATCH):
                p = folder / f"{batch_name(c['index'], role, start)}.json"
                got = read_batch(p, man_sha, r["input_sha256"][start : start + BATCH])
                if got is None:
                    print(json.dumps({"refused": f"missing or unchecked batch {p.name}"}))
                    return 4
                rows.extend(got)
            if [x["input_sha256"] for x in rows] != r["input_sha256"]:
                print(json.dumps({"refused": f"{c['cell']['id']} {role}: hashes differ"}))
                return 4
            for x, k in zip(rows, r["baseline_points_capped"], strict=True):
                why = row_problem(x, k)
                if why:
                    print(json.dumps({"refused": f"{c['cell']['id']} {role} seed {x['seed']}: "
                                      f"{why}"}))  # fmt: skip
                    return 4
            n = len(rows)
            fail = sum(x["state"] == "fail" for x in rows)
            na = [x for x in rows if x["state"] == "not_assessed"]
            row[role] = {"n": n, "fail": fail, "not_assessed": len(na),
                         "not_assessed_cases": [[x["seed"], x["reason"]] for x in na],
                         "wilson_95": wilson(fail, n)}  # fmt: skip
        row["null_ok"] = row["null"]["fail"] <= NULL_MAX_FAIL and row["null"]["not_assessed"] == 0
        row["red_ok"] = row["red"]["fail"] >= RED_MIN_FAIL and row["red"]["not_assessed"] == 0
        ok_all = ok_all and row["null_ok"] and row["red_ok"]
        cells.append(row)
    doc = {
        "schema": RESULT_SCHEMA,
        "measurement_id": MEASUREMENT_ID,
        "labels": ["exploratory", "method_status: not_validated"],
        "manifest": man_rel,
        "manifest_sha256": man_sha,
        "cells": cells,
        "s2_passes": ok_all,
        "limits": man.get("limits"),
        "known_risk": man.get("known_risk"),
        "earlier_attempts": man.get("earlier_attempts"),
        "white_only_regression": man.get("white_only_regression"),
    }
    out = Path(os.environ["REFUTE_RUN_OUT"])
    (out / "s3-result-s2.json").write_text(
        json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps({"s2_passes": ok_all}))
    return 0


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "freeze" and len(sys.argv) == 2:  # one freeze, no --expect (BE2)
        return freeze()
    if mode == "run" and len(sys.argv) == 3:  # single use: no further argument (BE2)
        return run(sys.argv[2])
    if mode == "decide" and len(sys.argv) == 3:
        return decide(sys.argv[2])
    sys.stderr.write(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
