# Refute v0.5.14: the odd–even test F1 on 40 real TESS light curves (exploratory records)

Labels: `exploratory`, `method_status: not_validated`. The records carry the limits label of the
phase that produced them (Refute v0.5.13): 'closed with declared limits (gate REFUTED: criteria 3
to 6 not met; #224 not met: F1 fails the real-curve null gate and the zero not_assessed
requirement; criterion 6: X8 and X2-r21 recorded late; steps 4 and 5 not run)'. Nothing here is a
verdict on any star, candidate or planet, and nothing is a discovery.

## What this is

The records behind the research note "An odd–even depth test read as a 3σ rule rejects 5–8% of
equal-depth injections in detrended TESS light curves" (the note is in the Refute repository,
`docs/validation/v0.5.14/note/`). Refute's odd–even test F1 implements the OE_box statistic
described for LEO-Vetter (Kunimoto et al. 2025, arXiv:2509.10619); **LEO-Vetter's code was never
run**, and these records say nothing about its behaviour. They describe Refute's implementation,
its detrending procedure and this panel of 40 previously examined stars (20 quiet, 20 active; one
SPOC 2-minute sector each).

## The files

| File | What it is | Repository source |
| --- | --- | --- |
| `s3-result-r.json` | The single pre-registered run of the real-curve panel ("panel R", 2026-11-29): per class and per arm, the fails, `not_assessed` counts and intervals; per star counts | `docs/validation/v0.5.13/step3/s3-result-r.json` |
| `bm-diagnostic-v2.json` | The BM diagnostic (exploratory, post hoc): the scatter of in-transit epoch means against baseline bins, on the panel's records | `docs/validation/v0.5.13/step3/bm/bm-diagnostic-v2.json` |
| `c4a-stage-a.json` | Stage A (exploratory, post hoc): a variance-inflation rule scored on the panel's recorded cases over a fixed grid; exit 1, no grid value met every limit | `docs/validation/v0.5.13/step3/c4a/c4a-stage-a.json` |
| `table1.csv` | The note's Table 1 | made by `make_table.py` |
| `make_table.py` | Makes Table 1 from the three records: formatting and direct arithmetic only | `docs/validation/v0.5.14/note/make_table.py` |
| `LICENSE` | The Apache License 2.0 text, for `make_table.py` | `LICENSE` |
| `README.md` | This file | `docs/validation/v0.5.14/zenodo/deposit/README.md` |

`MANIFEST-sha256.json` gives each file's size and SHA-256 and the repository commit at which each
was byte-equal to its source. Each record also cites, inside it, the SHA-256 of its own inputs.

## What is not here, and why

- **No light curve, pixel file or other TESS product.** They are available from MAST at STScI.
- **Manifest R** (the panel's inputs) is left out: it holds catalogue-derived ephemerides of known
  TESS Objects of Interest, used as transit masks, which are third-party rows. It is cited by path
  and SHA-256: `docs/validation/v0.5.13/manifests/s3-manifest-r.json`, SHA-256
  `fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391`, in the Refute repository.
- **The language-model reviews** of these results stay in the repository; they are not part of the
  measurement.

## Terms

- **Proposed license: CC BY 4.0** for Refute's original dataset content (the three records and
  `table1.csv`); `make_table.py` is licensed under Apache-2.0 (`LICENSE`). The license is the
  maintainer's decision for this record.
- **The records hold TIC identifiers** (the TESS Input Catalog; Stassun et al. 2019, AJ 158, 138);
  no TIC rows. Any data terms of the TIC are unconfirmed (Refute's record
  `docs/sources/tic-credit-2026-11-03.md`).
- **TESS data:** MAST states that most data it hosts are in the public domain under CC0, with
  listed exceptions (exclusive-access data, high-level science products, the GSC and DSS); the
  reading that the SPOC products used here are outside those exceptions is **unconfirmed**. Sources,
  with URLs, dates and excerpts: `docs/validation/v0.5.14/zenodo/sources/sources-2026-11-30.md`.

## Acknowledgement

This paper includes data collected with the TESS mission, obtained from the MAST data archive at
the Space Telescope Science Institute (STScI). Funding for US Institutions for the TESS mission is
provided by the NASA Explorer Program. STScI is operated by the Association of Universities for
Research in Astronomy, Inc., under NASA contract NAS5–26555.
