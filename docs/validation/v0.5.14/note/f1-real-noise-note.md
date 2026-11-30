<!-- Draft for the maintainer's approval (v0.5.14, stop 2). Labels: exploratory,
method_status: not_validated. Every number is copied from the committed records cited in
docs/validation/v0.5.14/note/README.md or computed from them by make_table.py (Table 1). Not
submitted anywhere; the maintainer decides any submission after a reading by someone in the field. -->

# An odd–even depth test read as a 3σ rule rejects 5–8% of equal-depth injections in detrended TESS light curves

Klauber Lucilla (ORCID 0009-0002-4519-5457)

## Abstract

I report a measurement, made with the open-source framework Refute, of how often an odd–even
transit-depth test rejects equal-depth injected transits in real TESS 2-minute light curves. The
test implements the OE_box statistic described for LEO-Vetter and was read as a fixed 3σ rule.
On 40 stars, it rejected 51 of 1,000 planned equal-depth injections on 20 quiet stars and 79 of
1,000 on 20 active stars, against about 3 expected for a Gaussian statistic. A post hoc
diagnostic places the excess scatter in the in-transit epoch means of the detrended curves. A
grid of variance inflations found no setting that met the panel's limits on false rejection and
sensitivity together. The result concerns Refute's implementation, its detrending procedure and
this panel; LEO-Vetter's own code was not run. The records and scripts are archived.

## 1. Introduction

Comparing the depths of odd- and even-numbered transits is a standard vetting step against
eclipsing binaries detected at half their period (Thompson et al. 2018; Kunimoto et al. 2025).
Correlated noise inflates transit statistics above their white-noise expectation (Pont et al.
2006). Masking known transits during detrending protects their shape (Hippke et al. 2019), but it
leaves the trend under each mask to be interpolated from its surroundings.

Refute's battery version 5 uses an odd–even test, F1, that implements the OE_box statistic of
Kunimoto et al. (2025). Before F1 could be used, Refute required that, on real light curves and
per activity class, at most 3 of 1,000 equal-depth injections be rejected, at least 937 of 1,000
red-noise control injections be rejected, and no planned injection be left unassessed. This note
reports that the requirement was not met, and what the records show about why.

## 2. Procedure

The panel holds 40 previously examined TESS (Ricker et al. 2015) targets from Refute's development pools, classed
before any test as 20 quiet and 20 active by a binned-scatter activity statistic, with one SPOC
2-minute sector each. Each star received 50 injection slots: periods drawn log-uniformly between
1 and 6 days, a 2.5-hour box, and depths sized to expected signal-to-noise ratios of 12.5, 22.5
and 45 against an independent reference noise. Each slot had four arms on the same background:
equal depths (the null arm), a red-noise control whose odd depth is raised by five reference
standard deviations, a white-noise control, and alternating depths. Recorded transits of known
TESS Objects of Interest were masked.

Refute detrends with robust local quadratic fits (1-day windows, knots every 0.1 day), with the
scheduled windows masked from the fit. F1 divides the difference of the odd and even in-transit
means by the square root of the sum of their variances; each variance has a white term and a
per-epoch red term estimated from baseline bins, in the form of Pont et al. (2006). A case is
rejected when the statistic exceeds 3. The panel ran once, on 2026 November 29, under a frozen,
hash-checked manifest. A diagnostic and a calibration attempt followed on the same records; both
are post hoc.

## 3. Results

Table 1 gives the recorded values. The null arm was rejected in 51 of 1,000 planned slots in the
quiet class and 79 of 1,000 in the active class. Among scored null slots, the fraction above 3
was about 19 times the Gaussian reference in the quiet class and about 30 times in the active
class. The red-noise control was rejected
972 and 976 times, above 937, but 2 and 21 planned slots per arm could not be sized, so the
requirement also failed on coverage.

The diagnostic compared the scatter of in-transit epoch means with that of baseline bins. In the
quiet class the median reduced chi-square was 1.65 for the epoch means against 0.77 for the
baseline bins. Of the 51 quiet null failures, 50 exceed |z| = 3 on the detrended curve and 5 on
the raw curve; the active class shows substantial variability on raw curves too.

A calibration attempt inflated F1's variance by a shrunken per-epoch scatter, with prior strength
ν₀ on a fixed grid. Null failures fell to 6–24 in the quiet class, but red-control rejections
fell to 848–949; no grid value met every limit in both classes.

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
a test of the note's build compares them byte for byte (word_count.py). -->


## 4. Discussion

On this panel, a fixed 3σ reading of an odd–even depth statistic rejected equal-depth signals
about 19 to 30 times more often than its Gaussian reference. The records support a panel-specific
failure and a hypothesis: that the interpolation of the trend under masked windows adds per-epoch
variance which the baseline estimate does not contain. They establish neither a population-wide
error rate nor a cause. The 40 stars had been examined in earlier development work, each
contributes one sector, slots on one star are not independent, and the result belongs to
Refute's implementation and detrending procedure.

LEO-Vetter's code was never run in this work, and nothing here describes its behaviour. Vetting
pipelines that use odd–even tests set their thresholds on injected signals and simulated false
alarms (Thompson et al. 2018; Kunimoto et al. 2025); the present result is consistent with the
view that a Gaussian reading of such a statistic is not a nominal false-rejection rate on
detrended real light curves.

**Data availability.** The records, the table script and a SHA-256 manifest are archived on
Zenodo (DOI to be assigned) and in the Refute repository (https://github.com/klucilla/refute).
Refute labels them exploratory, method status not validated.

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

Kunimoto, M., Bryson, S., Jaffee, D., et al. 2025, arXiv:2509.10619 (accepted for publication in AJ)

Pont, F., Zucker, S., & Queloz, D. 2006, MNRAS, 373, 231

Ricker, G. R., Winn, J. N., Vanderspek, R., et al. 2015, JATIS, 1, 014003

Stassun, K. G., et al. 2019, AJ, 158, 138

Thompson, S. E., Coughlin, J. L., Hoffman, K., et al. 2018, ApJS, 235, 38
