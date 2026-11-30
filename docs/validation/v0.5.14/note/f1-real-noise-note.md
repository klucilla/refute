<!-- Draft for the maintainer's approval (v0.5.14, stop 2). Labels: exploratory,
method_status: not_validated. Every number is copied from the committed records cited in
docs/validation/v0.5.14/note/README.md or computed from them by make_table.py (Table 1). Not
submitted anywhere; the maintainer decides any submission after a reading by someone in the field.
Codex's round on this draft (its six blocking items) is applied: see the phase report. -->

# Refute's 3σ odd–even rule rejected 5.1% and 7.9% of planned equal-depth slots on a 40-star TESS panel

Klauber Lucilla (ORCID 0009-0002-4519-5457)

## Abstract

I tested how often Refute's odd–even transit-depth test rejects equal-depth signals injected into
TESS 2-minute light curves. I used the form of the published OE_box statistic with Refute's noise
estimates and a fixed threshold of 3. On a panel of 40 previously examined stars, Refute rejected
51 of 1,000 planned quiet-star slots and 79 of 1,000 planned active-star slots. It assessed 998
and 979 slots, respectively. The Gaussian reference gives a two-sided tail of 0.27%. A post hoc
diagnostic found higher median reduced chi-square for in-transit epoch means than for baseline
bins. No setting on the post hoc variance-inflation grid met the calibration limits. These
results describe this panel and Refute's implementation and detrending. I did not run
LEO-Vetter's code.

## 1. Introduction

Comparing the depths of odd- and even-numbered transits is a standard vetting step against
eclipsing binaries detected at half their period (Thompson et al. 2018; Kunimoto et al. 2025).
Correlated noise inflates transit statistics above their white-noise expectation (Pont et al.
2006). Masking known transits during detrending protects their shape (Hippke et al. 2019), but it
leaves the trend under each mask to be interpolated from its surroundings.

Refute's battery version 5 uses an odd–even test, F1, that implements the OE_box statistic of
Kunimoto et al. (2025). Before F1 could be used, Refute required that, on real light curves and
per activity class, at most 3 of 1,000 equal-depth injections be rejected, at least 937 of 1,000
red-noise control injections be rejected, and no planned injection be left unassessed. I report
the panel outcome and the results of the post hoc diagnostic.

## 2. Procedure

The panel comprised 40 previously examined TESS targets (Ricker et al. 2015), with one SPOC
2-minute sector per star. Before F1 scoring, a binned-scatter statistic classified 20 stars as
quiet and 20 as active. Each star had 50 planned slots. For each slot, I drew periods
log-uniformly from 1 to 6 days and accepted the first geometry meeting the predeclared
cadence-coverage rule. I used 2.5-hour boxes and target signal-to-noise ratios of 12.5, 22.5 and
45. I sized the depths using a reference noise estimate from the uninjected curve. The four paired
arms shared the same background and geometry: equal depths, alternating depths, and two controls.
The white control raised one parity's depth by five white-noise contrast standard errors. The red
control used five contrast standard errors with an estimated red-noise contribution. The deeper
parity alternated by slot. Previously recorded transit windows were masked before injection.

I injected the signals into normalized flux before detrending. Refute fitted robust local
quadratics in 1-day windows at knots spaced 0.1 day apart, with the scheduled transit windows
masked from the fit. It divided the flux and its errors by the trend at every retained cadence,
including cadences flagged by the final upper clip. F1 divides the absolute difference of the
inverse-variance-weighted odd and even in-transit means by the square root of the sum of their
variances. Each variance combines a white term with a red term estimated from baseline bins and
scaled by the effective number of epochs. F1 rejected a scored case when this statistic exceeded
3. Panel R ran once, on 2026 November 29, under a frozen, hash-checked manifest. The diagnostic
and calibration were post hoc.

## 3. Results

Table 1 gives the recorded values. The null arm was rejected in 51 of 1,000 planned slots in the
quiet class and 79 of 1,000 in the active class. The red-noise control was rejected 972 and 976
times, above 937, but 2 and 21 planned slots per arm could not be sized, so the requirement also
failed on coverage.

The post hoc diagnostic found a median reduced chi-square of 1.65 for in-transit epoch means and
0.77 for baseline bins in the quiet class. Of the 51 quiet null slots rejected by F1, 50 had an
absolute white-noise-standardized odd–even contrast above 3 after detrending, and 5 did on the
undetrended curves. The undetrended active curves also showed substantial scatter in this
contrast.

Stage A evaluated a fixed grid of variance inflations based on shrunken per-epoch scatter. Its
calibration-only exception excluded 23 non-evaluable star-slot pairs from the null and
red-control gates, leaving 998 quiet and 979 active slots per gated arm. Quiet null rejections
ranged from 6 to 24 and quiet red-control rejections from 848 to 949. No recorded grid value met
every calibration limit in both classes. The Panel R decision stands.

**Table 1.** Recorded values of the real-curve panel (40 TESS stars). "Panel R" is the single
pre-registered run; "BM" and "stage A" are post hoc. Counts are of planned slots unless stated.
The star-cluster interval resamples stars.

| Quantity | Quiet (20 stars) | Active (20 stars) | Record |
| --- | --- | --- | --- |
| Null (equal-depth) slots planned; not assessed | 1000; 2 | 1000; 21 | panel R |
| Null slots failed by F1 (OE_box > 3) | 51 | 79 | panel R |
| Null fail fraction of planned slots; star-cluster 95% interval | 0.0510; [0.036, 0.068] | 0.0790; [0.058, 0.101] | panel R |
| Fraction of scored null slots with OE_box > 3, vs the Gaussian reference | 0.0511 vs 0.0027 (18.9x); n = 998 | 0.0807 vs 0.0027 (29.9x); n = 979 | BM (post hoc) |
| Red-control slots rejected (of 1,000); not assessed (gate: >= 937 and 0) | 972; 2 | 976; 21 | panel R |
| Median reduced chi-square: in-window epoch means vs baseline bins | 1.65 vs 0.77 | 6.99 vs 2.77 | BM (post hoc) |
| Stage A null fails, nu0 in {2, 4, 8, 16, 32, 64} | 6 to 24 of 998 | 9 to 35 of 979 | stage A (post hoc) |
| Stage A red-control fails, nu0 in {2, 4, 8, 16, 32, 64} | 848 to 949 of 998 | 957 to 973 of 979 | stage A (post hoc) |

<!-- The table rows above are table1.md, generated by make_table.py from the committed records;
word_count.py compares them byte for byte. -->

## 4. Discussion

Among scored equal-depth slots, Refute rejected about 19 times the Gaussian reference fraction in
the quiet class and about 30 times in the active class. The post hoc comparison motivates the
hypothesis that trend-estimation error inside masked windows adds epoch-to-epoch variance that
the baseline estimate misses. The comparison does not establish that mechanism. These are
descriptive results for 40 previously examined stars, with one sector per star and repeated slots
on each star. Refute used the form of Equation 11 of Kunimoto et al. (2025) with its own noise
estimates and detrending. Refute never ran LEO-Vetter's code.

**Data availability.** The records, Table 1 script and SHA-256 manifest are available in the
Refute repository (https://github.com/klucilla/refute). A Zenodo deposit is in preparation.
Refute labels the results exploratory and the method status not validated.

**Disclosure of AI use.** Refute's code, the measurement's tools and records, and a draft of
this note were produced by LLM agents under my direction: Claude Opus 5.5 (Anthropic) wrote and
ran them; OpenAI Codex reviewed them; Fable (Anthropic) reviewed decisions. I checked the text
against the cited records. Responsibility for this note lies entirely with me; AI tools are not
authors.

**Acknowledgements.** This paper includes data collected with the TESS mission, obtained from
the MAST data archive at the Space Telescope Science Institute (STScI). Funding for US
Institutions for the TESS mission is provided by the NASA Explorer Program. STScI is operated by
the Association of Universities for Research in Astronomy, Inc., under NASA contract
NAS5–26555. Targets are identified in the TESS Input Catalog (Stassun et al. 2019).

## References

Hippke, M., David, T. J., Mulders, G. D., & Heller, R. 2019, AJ, 158, 143

Kunimoto, M., Bryson, S., Jaffee, D., et al. 2025, AJ, 170, 280

Pont, F., Zucker, S., & Queloz, D. 2006, MNRAS, 373, 231

Ricker, G. R., Winn, J. N., Vanderspek, R., et al. 2015, JATIS, 1, 014003

Stassun, K. G., Oelkers, R. J., Paegert, M., et al. 2019, AJ, 158, 138

Thompson, S. E., Coughlin, J. L., Hoffman, K., et al. 2018, ApJS, 235, 38
