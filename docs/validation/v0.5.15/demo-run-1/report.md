# Refute demo: five synthetic scenarios

**Exploratory: a synthetic demonstration.** Each light curve below is made by Refute's own generator: four carry a known injected signal, and one (noise) carries none. Each is checked by the same code that checks real data. It is not a verdict on any real star, and it validates nothing: `method_status: not_validated`.

- Plan executed: `fast_plan_dict()` = `{"search": {"durations_hours": [1.0, 2.0, 3.0, 4.0], "period_max_days": 6.0}}`, the test suite's fast plan (not a v0.5-line battery).
- Seed: 3.
- Expectations (`expected.json`, seed 3): every class as expected.

## planet

- **Injected:** a transit-like dip: period 3.7 d, depth 2000 ppm, duration 2.5 h (PLANET).
- **The search found:** a periodic dip: period 3.7000 d, depth 1641 ppm, duration 2.10 h, SNR 77.4, 14 transits.
- **The tests attacked** (the candidate after its refit): a periodic dip: period 3.7000 d, depth 1888 ppm, duration 2.10 h, SNR 92.1, 14 transits.
- **Class:** SURVIVED (expected SURVIVED). every test passed

| test | status | severity | coverage |
|---|---|---|---|
| snr | PASS | gate | 14 transits with data |
| odd_even | PASS | fatal | 14 transits measured |
| secondary_eclipse | PASS | fatal | 14 phase-0.5 windows measured |
| plausibility | PASS | fatal | 1 TIC stellar parameter set |
| centroid_shift | PASS | fatal | 37440 pixel-file cadences |
| aperture_depth | PASS | fatal | 37440 pixel-file cadences |
| nearby_contamination | PASS | warning | 1 TIC cone queries examined |
| period_alias | PASS | fatal | 882 in-transit cadences |
| systematics | PASS | warning | 3 sub-checks run |
| holdout_by_year | PASS | fatal | 14 hidden-year windows measured in conclusive rounds |

![planet](planet/plots/odd_even.png)

## eb_secondary

- **Injected:** an eclipsing binary: period 2.9 d, primary depth 5000 ppm, duration 3 h, and a secondary eclipse of 1500 ppm at phase 0.5.
- **The search found:** a periodic dip: period 2.9000 d, depth 4697 ppm, duration 2.55 h, SNR 249.6, 17 transits.
- **The tests attacked** (the candidate after its refit): a periodic dip: period 2.9000 d, depth 4741 ppm, duration 2.55 h, SNR 264.8, 17 transits.
- **Class:** REFUTED (expected REFUTED). fatal failure in: secondary_eclipse

| test | status | severity | coverage |
|---|---|---|---|
| snr | PASS | gate | 17 transits with data |
| odd_even | PASS | fatal | 17 transits measured |
| secondary_eclipse | FAIL | fatal | 19 phase-0.5 windows measured |
| plausibility | PASS | fatal | 1 TIC stellar parameter set |
| centroid_shift | PASS | fatal | 37440 pixel-file cadences |
| aperture_depth | PASS | fatal | 37440 pixel-file cadences |
| nearby_contamination | PASS | warning | 1 TIC cone queries examined |
| period_alias | PASS | fatal | 1309 in-transit cadences |
| systematics | PASS | warning | 3 sub-checks run |
| holdout_by_year | PASS | fatal | 17 hidden-year windows measured in conclusive rounds |

![eb_secondary](eb_secondary/plots/odd_even.png)

## eb_odd_even

- **Injected:** an eclipsing binary: period 1.8 d, depth 6000 ppm, duration 2 h, odd eclipses at 0.75 of the even depth.
- **The search found:** a periodic dip: period 1.8000 d, depth 4978 ppm, duration 1.70 h, SNR 292.2, 28 transits.
- **The tests attacked** (the candidate after its refit): a periodic dip: period 1.8000 d, depth 4995 ppm, duration 1.70 h, SNR 307.4, 28 transits.
- **Class:** REFUTED (expected REFUTED). fatal failure in: odd_even

| test | status | severity | coverage |
|---|---|---|---|
| snr | PASS | gate | 28 transits with data |
| odd_even | FAIL | fatal | 28 transits measured |
| secondary_eclipse | PASS | fatal | 30 phase-0.5 windows measured |
| plausibility | PASS | fatal | 1 TIC stellar parameter set |
| centroid_shift | PASS | fatal | 37440 pixel-file cadences |
| aperture_depth | PASS | fatal | 37440 pixel-file cadences |
| nearby_contamination | PASS | warning | 1 TIC cone queries examined |
| period_alias | PASS | fatal | 1428 in-transit cadences |
| systematics | PASS | warning | 3 sub-checks run |
| holdout_by_year | PASS | fatal | 28 hidden-year windows measured in conclusive rounds |

![eb_odd_even](eb_odd_even/plots/odd_even.png)

## blend

- **Injected:** no signal on the target; a neighbour 2 pixels away, at 0.3 of the target's flux, eclipses with period 2.3 d and depth 80000 ppm (BLEND_NEIGHBOR, BLEND_SCENE).
- **The search found:** a periodic dip: period 2.3000 d, depth 7317 ppm, duration 1.70 h, SNR 680.8, 24 transits.
- **The tests attacked** (the candidate after its refit): a periodic dip: period 2.3000 d, depth 7322 ppm, duration 1.70 h, SNR 712.3, 24 transits.
- **Class:** REFUTED (expected REFUTED). fatal failure in: centroid_shift, aperture_depth

| test | status | severity | coverage |
|---|---|---|---|
| snr | PASS | gate | 24 transits with data |
| odd_even | PASS | fatal | 24 transits measured |
| secondary_eclipse | PASS | fatal | 20 phase-0.5 windows measured |
| plausibility | PASS | fatal | 1 TIC stellar parameter set |
| centroid_shift | FAIL | fatal | 37440 pixel-file cadences |
| aperture_depth | FAIL | fatal | 37440 pixel-file cadences |
| nearby_contamination | PASS | warning | 1 TIC cone queries examined |
| period_alias | PASS | fatal | 1224 in-transit cadences |
| systematics | PASS | warning | 3 sub-checks run |
| holdout_by_year | PASS | fatal | 24 hidden-year windows measured in conclusive rounds |

![blend](blend/plots/odd_even.png)

## noise

- **Injected:** no signal: noise and a slow trend only.
- **The search found:** a periodic dip: period 5.4045 d, depth 213 ppm, duration 0.90 h, SNR 5.5, 9 transits.
- **The tests attacked** (the candidate after its refit): a periodic dip: period 5.4045 d, depth 224 ppm, duration 0.90 h, SNR 5.8, 9 transits.
- **Class:** INCONCLUSIVE (expected INCONCLUSIVE). gate test 'snr' is FAIL: no significant signal to attack

| test | status | severity | coverage |
|---|---|---|---|
| snr | FAIL | gate | 9 transits with data |
| odd_even | PASS | fatal | 9 transits measured |
| secondary_eclipse | PASS | fatal | 10 phase-0.5 windows measured |
| plausibility | PASS | fatal | 1 TIC stellar parameter set |
| centroid_shift | PASS | fatal | 37440 pixel-file cadences |
| aperture_depth | PASS | fatal | 37440 pixel-file cadences |
| nearby_contamination | PASS | warning | 1 TIC cone queries examined |
| period_alias | FAIL | fatal | 243 in-transit cadences |
| systematics | PASS | warning | 3 sub-checks run |
| holdout_by_year | INCONCLUSIVE | fatal | 0 hidden-year windows measured in conclusive rounds |

![noise](noise/plots/odd_even.png)

---

Synthetic demonstration; exploratory; `method_status: not_validated`. Not a verdict on any real star.
