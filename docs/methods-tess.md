# How Refute tests a TESS transit signal

This page describes the set of tests (the "battery") that ran on 300 TESS Objects of Interest in the
locked claim of phase v0.5.6. It is written for someone who vets transit candidates and wants to know
what each test asks, where it fails, and what it does not see.

> [!IMPORTANT]
> **The method is not validated** (`method_status: not_validated`), and no astronomer has reviewed it
> yet. This battery failed four of the targets set for it in advance; its results carry the label
> "WEAKENED; does not meet D1, D2, D4, T2a" ([what that means](technical-report/README.md#4-a-pass-must-have-been-able-to-fail)).

The thresholds are those of the locked claim
([claim.yaml](../calibration/v0.5.6/claim.yaml), blocks `gauntlet` and `stronger`), and the behaviour is
that of the code at the tag
[`v0.5.6-partb-lock`](https://github.com/klucilla/refute/tree/v0.5.6-partb-lock/src/refute/packs/tess).
Most thresholds are conventions of this project, set by reasoning and checked on synthetic data. Where we
know a published source, we name it.

**Notation.** `P`: period found. `T`: duration found. `d`: depth. `e`: error of a depth.

## 1. From the archive to a signal

1. **Data.** Two-minute light curves from the SPOC pipeline (`PDCSAP_FLUX`), with lightkurve's
   default quality mask, each sector divided by its median; and the matching target pixel files.
   Full-frame image products (TESS-SPOC, QLP) and 20-second data are not accepted.
2. **Detrending.** A robust local quadratic in a 1-day window, with knots every 0.1 day. It runs
   once without a mask, for the search, and again with the transits masked, for the final fit and
   for `odd_even`, `secondary_eclipse` and `edge_events`. `period_alias` uses a longer window, of at
   least three periods, and `sinusoid` uses the flux without detrending. Only points above the trend
   are ever removed from the data. The trend fit itself ignores outliers on both sides.
3. **Search.** Box least squares (astropy) in each sector, then a joint refinement over all sectors
   at the best periods, their halves and their doubles. The search is set to periods from 0.5 to 20
   days, and in the first stage to half of a sector at most. The last, fine scan around the period
   chosen can end slightly outside that range.
4. **One signal per star.** The strongest signal is attacked. It is not subtracted to look for
   another, and a catalogued period does not guide the search.

**Noise.** There are several treatments, and the difference matters:

| Used by | Error of a depth |
|---|---|
| the detection gate | white noise only: one robust scatter per sector |
| odd-even, secondary eclipse, edge events | white noise plus a red-noise term measured at the scale of the transit (after Pont et al. 2006); for the mean of three transits or more, the larger of that and the scatter between them |
| depth by aperture, systematics | white noise; for three transits or more, the scatter between them if that is larger |
| centroid | the same, or the scatter of the same measurement at control times outside the transits, if that is larger |
| sinusoid | the error of the fit, enlarged by the binned scatter of the residuals at the transit duration |

A single transit counts if at least half of its expected cadences exist, inside it and in its baseline
(from 0.75 `T` to 2 `T` from the centre).

## 2. The tests that decide

"Fatal" means that a failure refutes the signal. "Warning" means that it can only weaken it.

| Test | Question | Fails if | Kind |
|---|---|---|---|
| `snr` | Is there a signal to attack? | depth / error below 7.1, the detection threshold that Kepler used | gate: a failure gives `INCONCLUSIVE` |
| `odd_even` | Do odd and even transits have the same depth? | they differ by more than 3 `e` | fatal |
| `aperture_depth` | Does the dip get deeper in a larger aperture? | deeper by at least 3 `e` and by a factor of 1.2 or more. Undecided if neither aperture shows the dip at 3 `e` | fatal |
| `period_alias` | Is it a box, or a smooth variation at the same period? | a box improves the BIC of a two-harmonic sinusoid by less than 10 | fatal |
| | Is `P` within 1 % of 13.7, 6.85, 4.57, 3.425 or 1 day? | yes | warning |
| `plausibility` | Is the companion too large for a planet? | radius above 2.5 Jupiter radii, for the star's radius in the TIC | fatal |
| | Is the transit too long for a circular orbit? | more than 1.5 times the longest one | warning |
| `duty_cycle` | Does it last too large a part of the orbit? | `T` above half of `P` | fatal |
| `secondary_eclipse` | Is there a dip or a brightening at phase 0.5? | a dip of 3 `e`; or a brightening of 3 `e` and 10 % of the depth | warning |
| `nearby_contamination` | Could a TIC neighbour within 21 arcseconds cause the dip by eclipsing? | yes for at least one; or `CROWDSAP` below 0.8 | warning |
| `systematics` | Do the dips follow momentum dumps, the background, or the correction of the flux? | half of the events near dumps (at least three events; near means within half of `T` plus one hour); or the `SAP` depth off by 50 % and 3 `e`; or a background rise of 50 % of the depth and 3 `e` | warning |
| `edge_events` | Do the events sit next to gaps in the data? | at least half within 2 `T` of the start or end of a stretch of data (split at gaps of 0.3 days or more), and at a depth 3 `e` away from the others. With fewer than half near an edge it passes at once; otherwise it is undecided if there are no others, or if they do not reach a ratio of 7.1 | warning |
| `sinusoid` | Is there a strong sinusoid at `P/2`, `P` or `2P`? | amplitude above 15 of its errors and at least half of the depth | warning |

`edge_events`, `sinusoid` and `duty_cycle` follow ideas of LEO-Vetter (Kunimoto et al. 2025), and
`sinusoid` also of the SWEET test (Thompson et al. 2018), with changes of our own.

### A pass must have been able to fail

Each test above that measures an effect also states the effect it would have to catch. If it could not
catch it with a probability of at least 0.95 on that star's data (for `period_alias`, in 45 of 50
simulations), a pass becomes `INCONCLUSIVE`. A failure is never changed.

| Test | The effect it must be able to catch |
|---|---|
| `odd_even` | a difference as large as the whole depth |
| `secondary_eclipse` | a dip, and a brightening, as large as the transit |
| `aperture_depth` | a dip 1.5 times deeper in the larger aperture |
| `systematics` | a `SAP` depth off by 80 %, and a background rise of 80 % of the depth |
| `edge_events` | edge events that differ by half of the depth of the others |
| `sinusoid` | a semi-amplitude as large as the depth |
| `period_alias` | a sinusoid whose full height, from peak to trough, equals the depth |

**This promise is weak, because smaller effects can pass.** In the 73 synthetic binaries that survived
at half their period, the odd and even depths differed by 1 to 50 % of the folded depth, and the test
had only been asked to see 100 %. `plausibility`, `duty_cycle`, `nearby_contamination`, the momentum-dump part of
`systematics`, and `edge_events` when few events are near gaps, are bounds or look-ups: they have no
such probability.

### From the tests to one word

The first line that applies decides:

1. the gate did not pass: `INCONCLUSIVE`;
2. a fatal test failed: `REFUTED`, even if others are undecided;
3. any deciding test is undecided or missing: `INCONCLUSIVE`;
4. a warning test failed: `WEAKENED`;
5. otherwise: `SURVIVED`.

There is no score and no probability of being a planet. A signal is "kept" when it ends `SURVIVED` or
`WEAKENED`.

## 3. What is measured and does not decide

- **`centroid_shift`:** does the light move during transit, sector by sector? Its acceptance on synthetic
  data could not be established, so it is only reported.
- **`single_event`** and **`event_consistency`:** does one event carry the detection, and do all agree on
  one depth? Both failed their acceptance on synthetic data.
- **The hidden year** (`holdout_by_year`): an ephemeris from the other years must predict the transits of
  a year kept aside. The claim lists it, but **it was not run on these 300 objects.**
- **The catalogue of eclipsing binaries** was not consulted either.

## 4. Blind spots

**Of the search**

- **A fraction of the true period.** The search can find `P/2`, `P/4` or `2P/3`. In the locked run
  it had found such a fraction for 5 of the 13 known planets that were refuted, and the odd-even
  test failed in all five (a recount made after the results). Our reading, not checked, is that some
  predicted transits were empty. The battery refutes a signal at that point. It could first check
  which predicted transits are empty, correct the period and test again; we have not tested this.
- **Several planets.** Only one signal is attacked. The transits of another planet are not masked.
- **Noise.** The gate counts white noise only, with no correction for the number of periods tried.
  On synthetic stars with correlated noise and no transit, 149 of 200 passed it. The other tests
  refuted or left undecided all of those.

**Of the decision**

- **It is not shown to be better than a plain threshold.** In a recount made after the results, at
  the same number of synthetic planets kept, the older battery with a higher limit on
  signal-to-noise let through about as many binaries, and no noise signal. The newer battery is
  ahead only if a warning counts as a catch. Part of the reason is that each power rule asks for a
  minimum signal-to-noise ratio: in a simple Gaussian case with equal errors, about 9 for `odd_even`
  and 13 for `aperture_depth`, in units of the error of that test ([report, section
  4](technical-report/README.md#would-a-plain-higher-threshold-do-the-same)).
- **Ten days or more can never survive.** `sinusoid` is undecided for `P` of 10 days or more, so
  such a signal can only end `REFUTED` or `INCONCLUSIVE`.
- **Few transits can never survive.** `odd_even` needs two odd and two even transits.
- **Missing catalogue values can block a decision** (a failure already found still counts): no TIC
  radius, or one with no error or an error above 30 %, no mass or gravity, no TIC magnitude, a TIC
  entry marked as split, duplicate or artifact, or no `CROWDSAP`.
- **Very short periods.** The red-noise term needs room between transits. For `P` below about 4.5
  `T` no transit can be measured, and the tests that need one are undecided. (Read from the code;
  not measured.)

**Of the tests**

- **Eclipsing binaries.** A deep eclipse at phase 0.5 only warns. Eclipses at another phase are not
  searched for. Two equal eclipses found at half the period look like one planet to the odd-even
  test, and can pass it. On synthetic data, 35 of 190 and 40 of 186 binaries survived (the second
  group was designed to be found at half its period); counting the weakened ones too, 72 and 44 were
  kept. Of the 75 that survived, 73 had been found at half their period.
- **Variable stars.** `period_alias`, the only fatal test that models a smooth wave, compares the
  signal with a wave of two harmonics at the period found. On synthetic data the stars varied in sine
  waves only, alone or summed, and none without a planet or an eclipse was kept. A star with a wave
  of another shape may be kept. This battery has no test that compares the signal with several
  periods at once ([open issue](https://github.com/klucilla/refute/issues/182)).
- **The odd-even error bar.** Its noise terms are measured outside the transits, after detrending,
  which changes the noise there. The scatter between transits can enlarge the error of the odd or of
  the even group, each on its own, and only in a group of three or more. A later version of the
  test, with another error bar, met its limits on synthetic noise, with four declared limits, and
  then rejected 51 of 1,000 equal-depth signals injected into quiet real stars ([report, section
  7](technical-report/README.md#7-an-odd-even-test-that-held-on-synthetic-noise-and-failed-on-real-light-curves)).
- **Close blends** cannot be refuted, only flagged, and only if the neighbour is in the TIC and
  within 21 arcseconds (about one pixel). Between about 1 and 1.5 pixels it may not even be flagged.
  An unresolved companion gives no warning.
- **A small aperture in the wrong place.** If a pixel file gives no position for the target, the
  smaller aperture of `aperture_depth` becomes the brightest pixel of the SPOC aperture, which may
  belong to a neighbour.
- **Stellar radius.** An error of up to 30 % is accepted, and it is not carried into the 2.5
  Jupiter-radius limit.
- **Transit shape.** There is no test of the ingress, and none of the stability of the depth between
  sectors.
- **No radial velocities.** A small star or a brown dwarf of planetary size, with no secondary
  eclipse that we can see, can survive: nothing here tells it from a planet.

A software defect is also known: a numerical error in the centroid diagnostic can turn a whole object
into `ERROR`, although that test does not decide.

## 5. How it did

The numbers, with the targets it met and missed, are in the
[technical report](technical-report/README.md). The page of the locked run, with commands to check it, is
[here](showcase/v0.5.6.md). More detail on the older parts of the battery is in the documents of
[v0.1](gauntlet-tess-v0.1.md), [v0.2](gauntlet-tess-v0.2.md) and [v0.2.1](gauntlet-tess-v0.2.1.md).

**If you see a mistake here, please [open an issue](https://github.com/klucilla/refute/issues).** This
page was drafted by AI agents from the code and checked against it by others, and a reader who does this
work for a living will see what they did not.

## References

- Kunimoto, M., et al. 2025, AJ, 170, 280 (LEO-Vetter). [doi:10.3847/1538-3881/ae070a](https://doi.org/10.3847/1538-3881/ae070a)
- Pont, F., Zucker, S., & Queloz, D. 2006, MNRAS, 373, 231. [doi:10.1111/j.1365-2966.2006.11012.x](https://doi.org/10.1111/j.1365-2966.2006.11012.x)
- Thompson, S. E., et al. 2018, ApJS, 235, 38. [doi:10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
