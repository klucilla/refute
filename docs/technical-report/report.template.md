# No pass without the power to fail

**What a locked, deterministic vetting battery could and could not decide about TESS transit signals**

Klauber Lucilla ([ORCID 0009-0002-4519-5457](https://orcid.org/0009-0002-4519-5457)). Technical
report of the open-source project [Refute](../../README.md). Version 1.5, December 2026 ([what
changed](#13-corrections)).

> **Read this first.** This is a self-published report. It has had no peer review, and no astronomer
> has reviewed the method yet. Refute's method is not validated (`method_status: not_validated`).
> The battery of sections 4 to 6 failed four of the targets set for it in advance, and its results
> carry the label `WEAKENED; does not meet D1, D2, D4, T2a` ([what it
> means](#the-targets-fixed-in-advance)). Nothing here is a statement about any single star or
> planet candidate. The claims of section 3, the targets of section 4 and the locked run of section 5 were
> fixed in advance; every other result is exploratory. A program writes most of the measured values
> into this text from the project's committed records ([how](#11-check-it-yourself)).

## Abstract

Automated vetting separates planet candidates from false alarms by asking a signal to pass a list
of tests. A test can also be passed for a poor reason: the data were too weak for it to fail. We
report what happened when an open-source vetting pipeline for TESS light curves was made to state,
for each passed test that measures an effect, whether it could have failed, and to answer
"undecided" when it could not. Several tests changed at the same time, so the figures are for the
whole change. On the same synthetic signals, survivors among noise, stellar variability made of
sine waves, and instrumental effects went from [[false_old_survived]] to [[false_new_survived]] of [[false_count]],
and full survivors among eclipsing binaries from [[EB_old_survived_share]] to
[[EB_new_survived_share]]. The price was high: among the signals that the search found, the share
of synthetic planets kept fell from [[P_old_kept]] to [[P_new_kept]], and of transits injected into
real light curves from [[REAL_old_kept]] to [[REAL_new_kept]]. **A recount made for this report,
after the results were known, compares this with simply asking for a stronger signal.** At the same
number of planets kept, the older battery with a higher threshold lets through about as many
binaries ([[cut_old]] against [[cut_new]] of [[EB_count]]) and no noise signal either; the newer
one is ahead only among full survivors ([[cut_full_new]] against [[cut_full_old]]). Part of the
reason is arithmetic: when the effect to catch is a fixed fraction of the depth, a rule on power is
itself a threshold on signal-to-noise. We then locked one claim, drew 300 TESS Objects of Interest
with a public random beacon, and ran once: the battery rejected the catalogued signal of
[[fp_events]] of [[fp_drawn]] objects dispositioned as false positives and of [[planet_events]] of
[[planet_drawn]] matched to known planets (one-sided Fisher exact p = [[fisher]]). That is
agreement with existing dispositions, not independent detection, and most objects ended undecided.
In an exploratory comparison planned afterwards, we ranked the same 300 objects by four numbers of the
catalogue. The ranking learned from their labels, but each object was scored by a fit that did not see
it. With each cut placed after the fact so that no planet was lost, it caught [[rank_four_0]] of the
[[fp_drawn]] false positives, and depth alone caught [[rank_depth_0]]. This does not say which is
better, a ranking or the battery (end of section 5).
Two further results may help other groups. When we repeated the runs with the fit started from the
catalogued ephemeris, [[stable_changed]] of [[stable_decided]] decided outcomes came out different
by the rule fixed in advance ([[stable_ran]] of [[stable_done]] among the runs that finished). And
our own version of a published odd-even depth test, which met its limits on synthetic correlated
noise (with the limits given in section 7), wrongly rejected [[quiet_null]] of 1,000 equal-depth
transits injected into quiet real stars and [[active_null]] of 1,000 in active ones, where Gaussian
noise would give about 3. In a check made afterwards, pure white noise passed through our
detrending already gave [[white_after_rate]].

## 1. The question

TESS (Ricker et al. 2015) has produced thousands of transit-like signals (Guerrero et al. 2021).
Eclipsing binaries, light from neighbouring stars, instrumental effects and correlated noise all
imitate planets. Published tools already vet such signals, and several have measured performance:
the Kepler Robovetter (Thompson et al. 2018), DAVE (Kostov et al. 2019), TRICERATOPS (Giacalone et
al. 2021), LEO-Vetter (Kunimoto et al. 2025), RAVEN (Hadjigeorghiou et al. 2026) and exoVetter
(Dallas et al. 2026). Refute is not a better one; section 9 says where those tools are ahead.

This report is about a narrower question, which any vetting pipeline faces: **when a signal passes
a test, how often is that because the test could not have failed?** It also reports, with the same
weight, what went wrong.

## 2. How Refute works

1. **The claim is written first.** The hypothesis, the targets or the rule that draws them, the
   tests, the thresholds and the pass/fail criteria go into one file.
2. **The claim and the code are locked.** Both are hashed (SHA-256) and published before the data
   that decide are read. If any value in the claim, or any line of the code, changes later,
   verification reports it. One gap is known and [not fixed
   yet](../backlog/triage-2026-12.md#r11-high-priority-a-merged-key-and-a-written-key-one-name-after-nfc):
   a YAML merge that holds one key in two Unicode spellings. No claim of this project uses a merge.
3. **Fixed tests attack the signal.** They are versioned, deterministic code. AI agents wrote much
   of that code, but no language-model output sets the outcome of a claim.
4. **There are four outcomes.** `SURVIVED`: every required test was decided and none failed.
   `WEAKENED`: a warning test failed. `REFUTED`: a fatal test failed. `INCONCLUSIVE`: the signal was
   too weak, or a required test could not be decided. No outcome means "true", and `SURVIVED` does
   not mean "planet".

We call the set of tests a *battery*. A signal is *kept* when it ends `SURVIVED` or `WEAKENED`, and
a *full survivor* when it ends `SURVIVED`.

Pre-registration (Nosek et al. 2018) and blind analysis (Klein & Roodman 2005; MacCoun &
Perlmutter 2015) are established ideas, and astronomers have used blinding before (Conley et al.
2006; Muir et al. 2020). Refute puts three mechanical pieces together: a public lock over claim and
code, targets drawn by a public random beacon, and a record of failures that is kept in place. We do
not claim that any of them is new.

The search is a box least-squares search (Kovács et al. 2002) on two-minute light curves from the
SPOC pipeline (Jenkins et al. 2016). The tests are described one by one, with thresholds, in the
[methods page](../methods-tess.md).

## 3. Two claims about ourselves, and both failed

Before attacking anyone else's signals, Refute locked a claim about its own accuracy, twice, on
bright and easy targets: single planets with periods of 0.5 to 10 days and depths of at least
1,000 ppm, around stars of TESS magnitude 12 or brighter.

| Criterion | First claim (v0.1): needed | Obtained | Second claim (v0.2): needed | Obtained |
|---|---|---|---|---|
| Known planets whose period was recovered | [[v01_recovered_need]] | [[v01_recovered]] | [[v02_recovered_need]] | [[v02_recovered]] |
| Known false positives flagged | [[v01_flagged_need]] | **[[v01_flagged]]** | [[v02_flagged_need]] | [[v02_flagged]] |
| Known planets wrongly refuted | [[v01_refuted_need]] | [[v01_refuted]] | [[v02_refuted_need]] | **[[v02_refuted]]** |

The two failures are opposite. The first battery flagged no false positive: two survived, and one
could not be decided. The second flagged most of them, but two of its seven flags are doubtful: one
attacked a different signal, and one came only from the hidden-year test described below. Without
them, five of ten would remain, below the six required. The second battery also refuted four real
planets: [[v02_by_holdout]] through a test that hides one year of data and predicts it, and
[[v02_by_catalog]] because our rule trusted a listing in the TESS Eclipsing Binary catalogue (Prša
et al. 2022) without checking it against the data.

The hidden-year test had no check of its own power. For one planet, a single year gave a
signal-to-noise ratio of 4.97 against a threshold of 5.0, while the other four years passed, and
that was enough to refute it. **Not seeing a signal counts against it only if the test could have
seen it.** The samples are small and the targets easy, so these are failures of a claim, not
measured error rates. The [first](../../calibration/POSTMORTEM.md) and
[second](../../calibration/v0.2/POSTMORTEM.md) post-mortems give every case.

## 4. A pass must have been able to fail

### The rule

The idea is not new. In statistics, a missing effect counts as evidence only if the test could have
found it (Altman & Bland 1995; Mayo & Spanos 2006). In transit vetting, the last Kepler catalogue
stopped giving weak signals the benefit of the doubt, and tuned its thresholds on simulated planets
and false alarms (Thompson et al. 2018). What we tried is to ask the question of each test, on each
star.

From version 0.5 on, a test that looks for an effect declares how large that effect would be under
the alternative explanation. The code then asks whether, with the errors measured on that light
curve, the test would detect it with a probability of at least 0.95. (One test needs 45 of 50
simulations.) If not, a pass becomes `INCONCLUSIVE`. A failure is never changed. The 0.95 is a
convention, fixed before the code was written.

**The promise is weaker than it sounds.** For the odd-even test, the effect is a difference as large
as the whole folded depth. The binaries of the second family below, designed to be found at half
their period, differ by only 11 to 67 % of it, and in the first family the two depths can be equal,
so such a binary can pass a test that had the required power. Checks that are bounds or look-ups,
such as the companion's radius, have no power requirement at all.

### The comparison

Two complete batteries attacked the same signals: v0.4, where every pass counts, and v0.5, which
applies the rule. The synthetic stars came from 13 families with a design frozen in advance, with
random seeds taken from a public beacon after the code was locked, and the run was made once. The
expected signal-to-noise ratio of the planets and the binaries was uniform between 7.1 and 30 (10 to
30 for planets with a pixel artifact). The real light curves are of 87 stars in which the search had
found no signal above its threshold. Ten transits were injected into each, and judged by the first
stage of the batteries, the light-curve tests. (Another 130 injections went into 13 stars that carry
a signal of their own. The record keeps them apart, because the star's own signal competes with the
injected one, and so do we.)

**The comparison does not isolate the rule.** v0.5 also gives the odd-even test a new error bar, which
counts correlated noise. It has three new tests (sinusoid, duty cycle, edge events) and a two-sided
check for secondary eclipses that only warns, and it no longer lets the centroid test decide. The
figure shows the effect of the whole change.

![Outcomes of the two batteries on the same signals, by family](figures/fig1-power-to-fail.svg)

*Figure 1. Outcomes on the same signals under the two batteries. The binaries marked "for P/2" were
designed to be found at half their period. In brackets, the number of signals attacked: those that
the search found and, for planets, matched to the injected one. Transits injected into real stars
met the light-curve tests only, not the pixel tests. White noise is left out: only
[[white_eligible]] of 200 such stars gave a signal to attack.*

**What improved.** Among correlated noise, two kinds of stellar variability, single-event
systematics and ramps at orbit edges, [[false_old_survived]] of [[false_count]] signals (2 %)
survived before and [[false_new_survived]] after; all of them became undecided. Full survivors among
synthetic eclipsing binaries fell from [[EB_old_survived]] to [[EB_new_survived]] of [[EB_count]]
([[EB_old_survived_share]] to [[EB_new_survived_share]]). On the real light curves of 100 stars
(these 87, and 13 that carry a signal) turned upside down, detections kept fell from
[[inverted_old]] to [[inverted_new]], and on curves shifted in time from [[rotated_old]] to
[[rotated_new]] in [[rotated_count]]. These last two are not false-alarm rates, because we have not
shown that such curves behave like noise.

**The variable stars were simple ones.** One kind had a single sine wave, and the other the sum of
three with close periods. About half of them also had a slow trend, itself a sine wave ([the
design](../plans/v0.5-acceptance.md)). No synthetic star had a wave of another shape, so the result
does not cover such stars, and some may be kept. Only one fatal test models a smooth wave
([`period_alias`](../methods-tess.md#4-blind-spots)). It compares the signal with a wave of two
harmonics at the period found. The battery has no test that compares the signal with several periods
at once ([open issue](https://github.com/klucilla/refute/issues/182)).

**What it cost.** Of 200 synthetic planets, the search found [[P_count]]. The share of those that
was kept fell from [[P_old_kept]] to [[P_new_kept]] (95 % interval [[P_new_kept_ci]]), and full
survivors fell from [[P_old_survived_share]] to [[P_new_survived_share]], almost as fast as among
binaries. Of the [[REAL_attempted]] transits injected into the light curves of those 87 stars, the
search found [[REAL_count]]; the share of those that was kept fell from [[REAL_old_kept]] to
[[REAL_new_kept]] ([[REAL_new_kept_ci]]; injections in one star are not independent, so the true
uncertainty is larger). Counting the transits that were not found, [[REAL_new_kept_of_all]] of those
[[REAL_attempted]] were kept. Almost no planet was refuted: they became undecided.

**What it did not solve.** Counted as the planets are, [[EB1_new_kept_count]] of [[EB1_count]]
binaries with a secondary eclipse and [[EB2_new_kept_count]] of [[EB2_count]] designed to be found
at half their period were kept, [[EB_new_kept_share]] in all, against [[P_new_kept]] of the planets.
(The design did not always work: the search found [[EB2_half]] of those [[EB2_count]] at the half.
Of the [[EB2_half]], [[half_survivors_EB2]] survived in full and [[EB2_half_kept]] were kept.) In
the first family the older battery kept [[EB1_old_kept_count]], so by that count little changed.
Fewer of them were refuted than before ([[EB1_new_refuted]] against [[EB1_old_refuted]]), mainly
because a secondary eclipse now only raises a warning: [[EB1_refuted_to_weakened]] went from
`REFUTED` to `WEAKENED`.

**Nearly every binary that survived had been found at half its period.** That is
[[half_survivors_EB1]] of the [[EB1_new_survived]] full survivors of the first family and
[[half_survivors_EB2]] of the [[EB2_new_survived]] of the second. Both eclipses then fall on phase 0,
a test at phase 0.5 has nothing to see, and only the odd-even test, or a depth too large for a planet,
can catch the binary. In these
[[half_survivors]] the two depths differed by [[half_difference_low]] to [[half_difference_high]] % of
the folded depth (median [[half_difference]] %). The rule had only asked whether the test could see a
difference of 100 %.

### Which test left the planets undecided

[[undecided_planets]] of the [[P_count]] synthetic planets ended undecided. The comparison of depths
in different apertures was undecided in [[undecided_aperture_depth]] of them, and the only reason in
[[undecided_only_aperture_depth]]. The test for a smooth wave was undecided in
[[undecided_sinusoid]], and the only reason in [[undecided_only_sinusoid]]. The odd-even test was
undecided in [[undecided_odd_even]], and the only reason in [[undecided_only_odd_even]]. The test for
momentum dumps, background and flux correction was undecided in [[undecided_systematics]], but the
only reason in [[undecided_only_systematics]].

Not all of this is lack of power. The wave test is not defined for periods of 10 days or more, and an
undecided test is enough to leave a signal undecided, so [[slow_undecided]] of the [[slow_planets]]
planets found at such periods had no chance. We built that gap into the battery and did not see its
size until this recount. Without it, [[gap_planets]] more planets would have been kept
([[gap_kept]] of [[P_count]], [[gap_kept_share]]), and [[gap_strong]] of the strong ones would have
been undecided, inside the limit of 30 % in the table of targets below. The target stays failed:
this is a recount made after the results.

### Would a plain higher threshold do the same?

It is the first question to ask of any stricter battery, and we had not asked it. For this report we
took the older battery and raised the threshold on the signal-to-noise ratio of the search, which is
7.1, until it kept as many planets as the newer one.

![Planets kept against false signals kept, for a rising threshold and for the newer battery](figures/fig2-plain-threshold.svg)

*Figure 2. The older battery with a rising threshold on signal-to-noise (line, with the threshold at
each dot) and the newer battery (diamond). Lower and further to the right is better. "Kept" is
`SURVIVED` or `WEAKENED`. A recount made after the results were known.*

| The same number of planets kept by both | Threshold needed | Binaries that get through: older battery with that threshold | Newer battery | Difference, 95 % interval |
|---|---|---|---|---|
| [[cut_planets]] of [[P_count]] kept | [[cut_at]] | [[cut_old]] of [[EB_count]] | [[cut_new]] | [[cut_ci]] |
| [[cut_full_planets]] of [[P_count]], full survivors only | [[cut_full_at]] | [[cut_full_old]] of [[EB_count]] | [[cut_full_new]] | [[cut_full_ci]] |

The threshold is inclusive: a signal at that value is kept. Each difference is the newer battery
minus the older one. The intervals come from 4,000 resamplings of the signals, with the threshold
chosen again each time. The planets are the plain family of 200 only, not the three difficult ones.

- **Against binaries it is close to a draw.** The newer battery is ahead only if a warning counts as
  a catch.
- **Against noise it is a draw at the same number of planets.** At the first threshold of the table
  the older battery keeps [[cut_noise_old]] of the [[false_count]] false signals, and the newer one
  keeps [[cut_noise_new]]. If noise were the only worry, a lower threshold would do. The older
  battery kept [[noise_kept_old]] of them, the strongest at a ratio of [[noise_top]]. Just above
  that it still keeps [[noise_clean_planets]] of the [[P_count]] planets ([[noise_clean_share]]),
  but also [[noise_clean_binaries]] of the [[EB_count]] binaries.
- **A better signal-to-noise ratio favours the plain threshold.** The ratio of the search ignores
  correlated noise. Each injection was planned with a ratio that counts it. We used that planned
  ratio as a stand-in. It was not measured again at the period found: for binaries of the first
  family found at half their period we rescaled it, and the others keep the planned value. With it,
  the first row of the table becomes [[ideal_old]] against [[ideal_new]] ([[ideal_ci]]) and the
  second [[ideal_full_old]] against [[ideal_full_new]] ([[ideal_full_ci]]). About half of our
  synthetic stars had correlated noise. There, among the planets and the first family of binaries,
  the ratio of the search was typically [[snr_red]] times the planned one, against [[snr_plain]] on
  the others.

**Part of the reason is arithmetic.** Suppose that a test compares two depths. The error of their
difference is `k` times the error of the signal's depth, and the test must be able to see a
difference of a fraction `f` of that depth. With a limit of 3 sigma and a probability of 0.95, a
pass can count only if the signal-to-noise ratio is at least 4.65 `k` / `f`. Our odd-even rule has
`f` = 1 and, when odd and even transits weigh the same, `k` = 2, so its floor is [[floor_odd_even]].
Our aperture rule has `f` = 0.5 and, for two apertures with the same noise, `k` = 1.41, so its floor
is [[floor_aperture]], and higher when the larger aperture is noisier. (That rule has a second
condition, a ratio of depths of at least 1.2, and the code gets its power from a simulation, so this
is a simplification.) These are illustrations, for Gaussian errors that are equal as described and
in units of the error that each test measures. They are not cut-offs on the ratio of the search, and
they are not the whole explanation. Of the [[undecided_aperture_depth]] planets that the aperture
test left undecided, [[aperture_above]] had a search ratio above [[floor_aperture]]
([[aperture_above_injected]] by the ratio that counts correlated noise), and the plain threshold
that matches the newer battery is [[cut_at]]. **Anyone who plans a rule like ours can work out such
a floor before running anything.** The real one has to be measured with injections.

The thresholds were chosen with the answers in view, which favours them, and the result depends on
the signals we injected. Still, **most of what the stricter battery gained on these signals could
have been had by asking for a stronger signal.** What the rule adds is an explanation: it says which
test could not decide, on which star. That may be useful. We have not shown that it is better
vetting.

### The targets fixed in advance

| Target | Limit | Result | Met |
|---|---|---|---|
| Eclipsing binaries injected with a secondary eclipse, found at any period: few full survivors (D1) | upper end of the 95 % interval at most 10 % | [[EB1_new_survived]] of [[EB1_count]]; upper end [[EB1_upper]] | **no** |
| Eclipsing binaries designed to be found at half the period (D1) | the same | [[EB2_new_survived]] of [[EB2_count]]; upper end [[EB2_upper]] | **no** |
| Correlated noise, variability (sine waves only) and systematics, five families (D1) | the same | [[false_new_survived]] of [[false_count]]; highest upper end [[D1_quiet_upper]] | yes |
| Synthetic planets kept (D2) | at least [[P_need]], which is v0.4 minus 10 points | [[P_new_kept]] of [[P_count]] | **no** |
| Grazing planets, and planets on a variable star (sine waves only) or with a pixel artifact, refuted: three families (D3) | at most 10 % | at most [[D3_most]] | yes |
| Synthetic planets with an expected signal-to-noise ratio of 15 or more left undecided (D4) | at most 30 % | [[strong_undecided]] of [[strong_count]] | **no** |
| Eclipses of a neighbouring star 1.5 to 3 pixels away refuted; closer ones were not tested (D5) | at least 80 % | [[px_new_refuted]] of [[px_count]] ([[PX_refuted_share]]) | yes |
| Transits injected into real stars kept (T2a) | at least [[REAL_need]], which is v0.4 minus 10 points | [[REAL_new_kept]] of [[REAL_count]] | **no** |

Below a ratio of 15, [[weak_undecided]] of [[weak_count]] planets were left undecided. Three targets
had a second condition, and all of those were met: no more full survivors than v0.4 in any family
(D1); at most 5 % of the planets refuted, with an upper end of at most 10 % (D2:
[[P_new_refuted_share]], upper end [[P_new_refuted_upper]]); and an upper end of at most 20 % (D3:
[[D3_upper]]). Left out of the table: white noise (D1), which could not be decided with
[[white_eligible]] signals; the turned and shifted curves (T2b) and the original curves (T2c), which
were met; and a small test on real controls (T3), which was also met: [[T3a_refuted]] of 8 known
planets were refuted, and [[T3b_survived]] of 8 known false positives survived ([[T3b_weakened]]
weakened, [[T3b_refuted]] refuted, [[T3b_undecided]] undecided). Counted as kept, that is [[T3a_kept]]
of 8 planets and [[T3b_kept]] of 8 false positives, all of them eclipsing binaries, so this test does
not show that the battery separates the two.

No limit was relaxed. Three later rounds of corrections did not repair the failures, and every
result of this battery carries the four names as a label: "does not meet D1, D2, D4, T2a".

## 5. One locked claim on 300 real objects

An exploratory look at 240 TESS Objects of Interest (TOIs) suggested a pattern, so it could not be
tested on the same objects. We wrote it as a claim about targets not yet drawn: the battery refutes
**the TOI's own signal** more often among TOIs dispositioned as false positives by the TESS
Follow-up Observing Program Working Group (TFOPWG) than among TOIs matched to confirmed planets that
TESS discovered ("known planets" in this report), and it does so for at most 5 % of the planets
(with the upper end of the interval at most 10 %).

| Step | Time (UTC) |
|---|---|
| Claim, code and the number of a future beacon round locked and public | [[t_lock]] |
| The beacon publishes round [[round]] | [[t_beacon]] |
| 300 targets drawn from that round and recorded | [[t_draw]] |
| The single run starts | [[t_run]] |
| The single run ends, after [[cpu]] CPU-hours | [[t_end]] |

The beacon is [drand](https://docs.drand.love/docs/specification/), a network that publishes signed
random values on a fixed schedule (for the general idea see Syta et al. 2017). Unless enough of its
operators had worked together to compute the value early, nobody, the author included, could know
the targets when the claim was locked. Both groups were drawn from one half of a fixed list, a half
that the exploratory look had not used. Stars that the project had already seen were left out first,
and they are not a random part of either group. So the rates describe what remained of that half,
not all TOIs.

![Rates of refuted catalogued signals, and all outcomes](figures/fig3-locked-run.svg)

*Figure 3. Left: how often the battery refuted the catalogued signal, with 95 % Wilson intervals.
Right: every outcome of the 300 objects.*

The claim survived: [[fp_events]] of [[fp_drawn]] false positives ([[fp_rate]], [[fp_ci]]) against
[[planet_events]] of [[planet_drawn]] planets ([[planet_rate]], [[planet_ci]]), one-sided Fisher
exact p = [[fisher]]. Another [[fp_errors]] false positives and [[planet_errors]] planets ended in a
software error; by the locked rule they stay in the count as not refuted. The first fatal failure
was the depth in different apertures in [[first_aperture_depth]] cases, the odd-even depths in
[[first_odd_even]], and a smooth wave at the same period in [[first_period_alias]].

The search found the TOI's own signal in only [[fp_own]] of the false positives and [[planet_own]] of
the planets; the others could not count as events, whatever the tests did. Of those signals,
[[fp_own_decided]] and [[planet_own_decided]] were decided. Among the false positives,
[[fp_events]] were refuted and [[fp_own_kept]] kept. Among the planets, [[planet_events]] was refuted
and [[planet_own_kept]] kept.

For at least [[planet_unreachable]] planets and [[fp_unreachable]] false positives, the missing
signal was to be expected: their catalogued period is longer than 20 days, the end of the range that
our search was set to try.

What this result does **not** show:

- **Independent detection.** TFOPWG dispositions rest in part on the same TESS photometry. TOI
  vetting also uses odd-even and aperture-depth checks (Guerrero et al. 2021), the two kinds of test
  that gave nearly all of our refutations. Known planets have already passed such checks, so
  [[planet_events]] of [[planet_drawn]] is not the rate to expect on new candidates.
- **A clean contrast.** The two groups differ: median depth [[fp_depth]] ppm for the false positives
  against [[planet_depth]] ppm, and median period [[fp_period]] against [[planet_period]] days. The
  claim does not adjust for that. A comparison made later looks at it, at the end of this section.
- **Usefulness as a classifier.** [[planet_inconclusive]] of the planets
  ([[planet_undecided_share]]) and [[fp_inconclusive]] of the false positives
  ([[fp_undecided_share]]) ended undecided. We have not compared the battery with a cut on
  the odd-even difference, or with another tool, on these objects.
- **A low rate of wrong refutations overall.** [[planet_refuted]] planets ended `REFUTED`
  ([[planet_plain]], [[planet_plain_ci]]). In [[planet_refuted_other]] of them, the signal attacked
  did not match the catalogued one, because the battery attacks the strongest signal it finds.

**In five of those planets, our search had found a fraction of the catalogued period.** This is a
recount made after the results, and it shows an association, not a cause. In [[planet_fraction]] of
the [[planet_refuted]], the period found was a half, a quarter or two thirds of the catalogued one,
and its predicted times included catalogued transits (all of them at a half or a quarter, every
second one at two thirds). The odd-even test failed in [[planet_fraction_odd_even]] of
[[planet_fraction]]. Our reading is that some of the predicted transits were empty, so that odd and
even depths differed. We have not checked it: the records of that run do not give the depth of each
transit. (At a half or a quarter of the period, the real transits would all fall on odd ones or all
on even ones. At two thirds, the ones that fall on a predicted time would fall on both alike, so the
reading does not explain that case by itself.) If it is right, the test did its job, it showed that
the period was wrong, and our mistake was to refute the signal at that point.

**What we would try, and have not tested: after an odd-even failure, first measure each predicted
transit by itself.** Call one empty only if its error was small enough to show the full depth. If
some are empty, the period was wrong: find the spacing of the real ones, and test again there,
secondary eclipse included. If none is empty, the failure stands. If the real ones fit no period,
the signal is not periodic. If single transits are too weak to judge, the answer is "undecided".
Folding at twice the period is enough only when the search found a half. In [[planet_fraction_long]]
of the [[planet_fraction]] the catalogued period is longer than 20 days, beyond the range that our
search was set to try.

**Long periods could not survive here either.** The search found [[long_found]] signals with periods
of 10 days or more: [[long_undecided]] ended undecided, [[long_refuted]] refuted, and [[long_kept]]
was kept, for the reason given in section 4.

### Added later: what the catalogue's own numbers would have done

**We planned this comparison after the results above were known. It is exploratory and post hoc, it is
not part of the locked claim, and it changes no outcome.** Its [plan](catalogue-ranking/PLAN.md), with
one fixed sentence for each possible answer, was [public before the
run](https://github.com/klucilla/refute/issues/218#issuecomment-8123276314), and it ran once. It reads
two records already published here. No light curve was read, and the battery was not run again.

We ranked the 300 objects by four numbers of the NASA Exoplanet Archive's TOI table, read on
2026-11-22: period, depth, duration and the star's brightness. The ranking is a logistic regression with squares and
products, fitted on these objects with their labels (objects that lacked a number: [[rank_lacking]]). We cut it
into five equal groups. Inside the groups, an exact test asks whether the battery refuted the
catalogued signal of false positives more often than that of planets. The answer was the first of the
four sentences, the one fixed for p at most 0.05:

> [[rank_sentence]]

One-sided p = [[rank_p]], when the smallest value within reach was [[rank_least]]. The 90 % interval
of the odds ratio is [[rank_odds]]: very wide, because only one planet was refuted. All five groups
hold a refuted signal, so the test uses all 300 objects, and [[rank_fp_share]] of them are false
positives. With ten groups instead of
five, p = [[rank_p_ten]].

| Group (1 is most like a planet) | Class | Objects | Refuted | Period (days) | Depth (ppm) | Duration (hours) | Brightness (TESS magnitude) |
|---|---|---|---|---|---|---|---|
[[rank_groups]]

The last four columns are medians.

**This is a hint, and it can be wrong.**

- **By chance or by shape.** On invented numbers with medians close to ours, batteries that never look
  at the class gave this same answer in [[rank_wrong_like]] of the rounds with totals like ours. Over all rounds it was
  [[rank_wrong_rest]] in most invented worlds, and [[rank_wrong_worst]] when the planets were of two kinds
  and the battery refuted what is both deep and of short period.
- **Ranked alike is not alike.** Group 4 holds [[rank_fourth]] of the [[fp_events]] refuted false
  positives. There the median depth is [[rank_fourth_fp_depth]] ppm for the false positives and
  [[rank_fourth_planet_depth]] ppm for the planets. Nor need the numbers mean the same: we expect the
  catalogued period of some false positives to be half the true one, and the depth of a blended
  eclipse to be diluted.
- **Another property could do it.** Crowding, or the length of the light curve, may also differ
  between the two classes. This does not show that the battery recognises false positives.

**The other half is not in our favour: the same four numbers also catch false positives by
themselves.** If a ranking may lose this many of the [[planet_drawn]] planets, it catches this many of the
[[fp_drawn]] false positives (in brackets, the middle 95 % when the objects are drawn again; for 0 and 1
planets that method gives too narrow a range, so none is shown):

| Planets lost | 0 | 1 | 2 | 5 | 7 |
|---|---|---|---|---|---|
[[rank_caught]]
| the battery, as published (not a cut on a ranking) | | [[fp_events]] | | | |

The column to read is the first. **With no planet lost, the four numbers catch [[rank_four_0]] false
positives, and depth alone catches [[rank_depth_0]].** Take both counts as rough: each hangs on the
one planet that the ranking puts highest. A cut placed after seeing these planets lets, on average, about
one more through among [[planet_drawn]] new ones.

The battery refuted the catalogued signal of [[fp_events]] false positives and of [[planet_events]]
planet, but that is not a cut on a ranking, so the table cannot say which is better. And
[[planet_refuted]] planets, not [[planet_events]], ended `REFUTED`, [[planet_refuted_other]] of them on
another signal. The ranking learned from the labels of these same 300 objects (each was scored by a fit
that did not see it), and the battery did not. In [[fp_not_found]] false positives and
[[planet_not_found]] planets the search did not find the catalogued signal, or the run ended in an
error, so they could never count. And the catalogue's numbers were themselves measured on
light curves.

A comparison with the odd and even depths, or with another tool, is still missing.

## 6. Repeatable is not the same as stable

The battery is deterministic: in a check on two objects, the same input gave the same output every
time. We asked another question on [[stable_all]] objects already used: what if the fit starts from
the catalogued ephemeris instead of from the search? This was an exploratory study, with its
counting rules fixed before the run. It compares two runs, not only two starting points: we could
show that the data files were identical for [[same_pairs]] of the [[stable_all]] objects.

![Outcome before and after changing the starting point of the fit](figures/fig4-stability.svg)

*Figure 4. Outcomes from the search (rows) and from the catalogued ephemeris (columns), for
[[stable_all]] TOIs whose attacked signal matched the catalogued one: all 107 that had been decided,
and 60 drawn from the undecided ones.*

- In runs that finished, [[stable_ran]] of [[stable_done]] decided outcomes changed
  ([[stable_done_rate]], [[stable_done_ci]]), and [[stable_to_undecided]] of the [[stable_ran]]
  became undecided. None moved from `SURVIVED` or `WEAKENED` to `REFUTED`. By the rule fixed in
  advance, two reruns that did not finish (one crashed, one ran out of time) also count as changes,
  which gives [[stable_changed]] of [[stable_decided]] ([[stable_ci]]).
- **Most changes did not start close to a threshold.** Of the 80 changes in the status of a single
  test, in runs that finished, only 11 had been close to a threshold the first time. We did not
  count how often unchanged tests were that close, so we cannot say whether closeness raises the
  risk.
- Of the [[fp_events]] events of section 5, [[events_stay]] stayed `REFUTED`.
- In [[stable_left]] of the [[stable_finished]] runs that finished, the final fit left the catalogued
  ephemeris: by our rule, its transits must stay within half a transit duration of the catalogued
  ones. In [[left_far]] of them they were [[left_far_hours]] hours away, which is
  [[left_far_durations]] durations; in the other, [[left_near_hours]] hour, just over the limit. Two of
  the [[stable_left]] are among the [[stable_ran]] changes ([correction of the
  record](../reports/v0.5.8-report-correction-2026-11-23.md)).
- Among the objects with files shown to be identical, the picture was the same: [[same_ran]] of
  [[same_done]] decided outcomes changed in runs that finished. We do not attribute the changes to
  one cause.

A single deterministic run says nothing about this kind of fragility. Reporting how an outcome
moves under a small change of the fit costs one more run.

## 7. An odd-even test that held on synthetic noise and failed on real light curves

If a "planet" is really an eclipsing binary seen at half its period, odd and even transits have
different depths. We implemented one of the three depth comparisons that LEO-Vetter uses, the box
form (Kunimoto et al. 2025, equation 11). In LEO-Vetter's public code its error bar allows for
correlated noise; Pont et al. (2006) explain why that matters. We used our own noise estimate and our
own detrending, so what follows is a result about our version, not about LEO-Vetter.

**This is a later test, not the one of sections 4 and 5.** That one takes the larger of a red-noise
error and the scatter between transits. Of the [[REAL_count]] transits injected into real light curves
and found in section 4, only [[REAL_new_refuted]] ended `REFUTED`, by any test. The stars and the
injections differ, so the two rates cannot be compared directly, but the false alarm rates below
should not be carried over to section 5.

An earlier form failed in six of ten synthetic settings of correlated noise. After a third
correction of its specification it met its limits in all ten, with 7 to 13 false rejections in 3,000,
where at most 19 were allowed. The synthetic curves had no trend to remove, so they were not
detrended.

The [record of that success](../validation/v0.5.13/step3/s2-decision.md) asks that four limits go
with it wherever it is cited:

1. in one of the ten settings, the noise came in blocks that lined up with the blocks of our error
   estimate, and by the project's own reckoning one part of the estimate would then see 0.69 of the
   variance it needs;
2. the seven families with white noise only were not measured again after the correction;
3. the weight of a single point in the estimate has a cap, and [the cap has limits of its
   own](../plans/v0.5.13-spec-correction-3-r4.md): with many capped points the error comes out too
   small and the test rejects too often; one capped point can still hold much of the weight when the
   baseline is short (17 % at 500 points); and nothing shows that the error is right with more than
   one capped point;
4. the error bar is not shown to be right for noise in blocks with another phase than those tried.

We then injected transits of **equal** depth into 40 real TESS light curves, 20 quiet and 20
active, 50 per star, before detrending. A rejection here is a false alarm. The limit fixed in
advance for real stars was stricter: 3 per 1,000.

![Distribution of the odd-even statistic, and variance inside and outside the transit windows](figures/fig5-odd-even.svg)

*Figure 5. Left: share of the assessed equal-depth injections whose statistic exceeds a given value;
above 3 it is [[quiet_above]] for quiet and [[active_above]] for active stars, against
[[gauss_above]] for a Gaussian. Right: one point per star, the variance of transit-window means
against the variance of baseline bins of the same width, both relative to white noise (reduced
chi-square). The black diamond is pure white noise passed through the same detrending. The right
panel and the diamond are post hoc diagnostics.*

| Per 1,000 planned injections | Limit | 20 quiet stars | 20 active stars |
|---|---|---|---|
| Equal depths rejected (false alarms) | at most 3 | **[[quiet_null]]** | **[[active_null]]** |
| 95 % interval of that share, resampling stars | | [[quiet_null_ci]] | [[active_null_ci]] |
| Depths that differ by 5 reference errors, measured before detrending, rejected (sensitivity) | at least 937 | [[quiet_red]] | [[active_red]] |
| Not assessed, in each of these two arms | 0 | [[quiet_lost]] | [[active_lost]] |
| *After a later correction, same stars:* equal depths rejected | at most 3 | [[quiet_null_c5]] | [[active_null_c5]] |
| *After a later correction, same stars:* different depths rejected | at least 937 | [[quiet_red_c5]] | [[active_red_c5]] |
| *After a later correction, same stars:* not assessed, in each arm | 0 | [[quiet_lost_c5]] | [[active_lost_c5]] |

The limits were fixed for the first four rows. The rows after the correction, and every diagnostic
below, were made after the results were known.

- **It is not a few bad stars.** [[quiet_stars_hit]] of 20 quiet and [[active_stars_hit]] of 20
  active stars had at least one false alarm.
- **In quiet stars most of it appears with the detrending.** Measured in white-noise errors,
  [[quiet_all_before]] of [[quiet_assessed]] equal-depth injections had an odd-even contrast above 3
  before the trend was removed, already several times the Gaussian share, and [[quiet_all_after]]
  after. Active stars are different. There, [[active_all_before]] of [[active_assessed]] injections
  had such a contrast before, because the star itself varies. Detrending cut that to
  [[active_all_after]], and all [[active_null]] false alarms are among them. We cannot say how much
  comes from what the detrending leaves and how much from what it adds.
- **Part of the cause is the detrending itself.** The trend is fitted to the baseline, so it follows
  some of the baseline's noise and removes it. Under a transit window the trend is not fitted but
  interpolated, so its error is added. Our error bar was taken from the baseline and contains
  neither effect. We checked this for the report with [[white_cases]] sectors of pure white noise,
  keeping every point after detrending, as with the real curves. Before detrending, the test
  rejected [[white_before]] equal-depth signals; after it, [[white_after]], or [[white_after_rate]]
  per 1,000. (Our battery also removes points far above the trend. With that step the number is the
  same, [[white_after_clip]].) The median variance of the baseline means (their reduced chi-square)
  fell to [[white_after_bins]] times that of white noise, and that of the window means rose to
  [[white_after_window]]. In the quiet stars the medians are [[quiet_bins]] and [[quiet_window]].
- **In white noise, the extra variance of the windows is about enough to give the number.** Their
  mean variance is [[white_window_mean]] times the expected one. If the test's error were the white
  one alone, and that mean held in every case, a limit of 3 sigma would act as one of
  [[white_limit]], which a Gaussian passes [[white_expected]] of the time. That agrees with what we
  saw, but it is an approximation: the real error has its own terms for odd and for even transits.
  The low baseline does harm in another way: real correlated noise must first fill that gap before
  our error bar grows at all.
- **It is not the whole cause.** White noise alone gives [[white_share]] of the rate seen in quiet
  stars (roughly [[white_share_ci]], given both uncertainties). The false alarms were also more
  frequent near gaps longer than half a day in quiet stars ([[quiet_orbit_near]] against
  [[quiet_orbit_far]] %), and near points far above the curve in active ones ([[active_flare_near]]
  against [[active_flare_far]] %). Those points look like flares, but we did not check what they
  are.
- **A wider error bar did not solve it.** We tried two. One widened the error with the scatter of
  the windows themselves, and it met the limits at no setting: in quiet stars, 6 to 24 false alarms
  and 848 to 949 detections in 998. The one in the table takes the covariance of the noise into
  account. It cut the false alarms, lost sensitivity in quiet stars and left a few more injections
  without an answer. It was designed with these stars in view, so this is not independent evidence,
  and it met the limits in neither group. The test on new stars was never run.
- **Our first limit was too tight for one run.** A perfect 3-sigma test gives 2.7 false alarms per
  1,000, so it would break that limit in [[perfect_breaks]] of runs. The second limit was within
  reach in a typical case. The depth difference was five times a reference error measured before
  detrending, and in quiet stars the measured contrast has a typical spread of [[ref_spread]] of
  those errors. With Gaussian noise, a 3-sigma test with a correct error bar would then catch about
  [[real_power]]. The real tails are much wider (standard deviation [[ref_sd]]), so the true figure
  is lower. We have not shown why our correction caught only [[quiet_red_c5]].

**The lesson is about our test plan.** The synthetic acceptance skipped the detrending, and that
step alone is enough to break the error bar. A run of white noise through the same detrending takes
about a minute on our computer and would have shown the problem before any real star was read.

The 40 stars were already known to the project and are not a random sample, so this is not a
population rate. It says nothing about other tools that use a similar statistic: we did not run
them. The data are public (doi:[10.5281/zenodo.24697706](https://doi.org/10.5281/zenodo.24697706)).

## 8. What we would tell another pipeline

Some of this is already normal practice. The Kepler Robovetter and LEO-Vetter measure their losses
with injected transits and their false alarms with scrambled data (Thompson et al. 2018; Kunimoto et
al. 2025). We list what we learned by getting it wrong.

1. **Compare any stricter rule with a plain higher threshold**, at the same number of planets kept.
   It is a short recount, and it changed how we read our own result. Do the same with the numbers that
   the catalogue already gives (end of section 5).
2. **Report power beside every pass, with the effect it refers to.** Use the effect that a real
   false positive would show, not the largest one possible. Work out first, roughly, the
   signal-to-noise floor that the rule implies (section 4).
3. **Pass synthetic tests through the whole pipeline**, detrending included. Start with white noise.
4. **Check the error bar of a masked window on masked windows.** Put empty windows away from the
   transits, mask them in the same way, and compare their scatter with the error bar. This shows the
   problem. It is not yet a cure: neither of our two corrections met our limits.
5. **After an odd-even failure, check the period before refuting anything.** Measure each predicted
   transit by itself. If some are empty, and could have shown the depth, correct the period and test
   again. This is a proposal: we have not tested it (section 5).
6. **Look at the odd-even test on its own.** Injections usually measure the whole pipeline. Count
   also how often this one test rejects equal depths, and count the uncertainty by star, not by
   injection.
7. **Rerun with another starting ephemeris**, and report how outcomes move.
8. **Fix a limit on wrong refutations of known planets in advance.** Ours is what exposed the
   failure of the second claim, which had passed its other two criteria.

## 9. Where other tools are ahead

- **LEO-Vetter** reports 91 % completeness, on transits injected into real TESS light curves, and
  97 % reliability against noise and systematics. It was run on about 200,000 M dwarfs (172,486 with
  data) and, in a second test, on 300,000 FGK dwarfs, where the reliability was 88 % (Kunimoto et al.
  2025). Refute has no comparable figures. Our closest one is the [[REAL_new_kept]] of section 4, also
  on real light curves, but the samples and the meaning of "kept" differ.
- **exoVetter** was tested on the events found in 324,530 TESS light curves of stars that Kepler also
  observed, with the Kepler results as the reference. For signals with a signal-to-noise ratio above 7
  and periods up to 12 days it kept 89 % of the known events and rejected 99.9 % of the control events,
  and 81 % of what remained was a known event (Dallas et al. 2026). The paper notes that the thresholds were chosen and measured on the same
  sample.
- **RAVEN** gives a candidate a probability of being a planet against each of eight false-positive
  scenarios, for periods of 0.5 to 16 days and depths above 300 ppm. It learned mostly from synthetic
  signals injected into TESS light curves. Its code is public, and it also runs as an online
  application (Hadjigeorghiou et al. 2026). It was tested on 1,361 TESS Objects of Interest that
  already had a disposition. With the cut at a probability of 0.5, the accuracy was 87.1 %. With a
  stricter cut, at 0.9, the precision was 97 % and the recall 60 %. Without the objects larger than 16
  Earth radii, which are outside the range it was made for, the same three figures were 91 %, 97 % and
  66 %. (These details are from the preprint. Of the published paper we read only the abstract, which
  gives the last three figures, so its details may differ.)
- **TRICERATOPS** gives a false positive probability, with scenarios for nearby stars (Giacalone et
  al. 2021). Refute computes no probability.
- **DAVE** has a published benchmark on 772 K2 candidates (Kostov et al. 2019).
- **WATSON** produces reports made for an astronomer's eye and has a neural-network classifier with
  reported precision and recall (Dévora-Pajares et al. 2025, preprint).
- **tess-vetter** ([repository](https://github.com/bittr-ai/tess-vetter)) is the closest library we
  know: it has structured output, is documented for use by AI agents, and has more checks than
  Refute.

Two other projects also fix their goals and their files in advance. Their papers were deposited on
Zenodo in December 2026. Like this report, each has one author and, as far as we know, no peer
review. What follows is what the papers say. We did not check their results.

- **astro_hunt** (Viridis 2026) sorts TESS Objects of Interest into probable planet, likely false
  positive, and needs human review. The goals, the thresholds and the SHA-256 of 22 files were written
  down before the eighth blind set was selected: 30 objects not used before, half of them planets.
  None of the 15 planets was rejected. The count fixed in advance is stricter, because it also looks at
  the period, and by that count 14 of the 15 pass. Of the 15 false positives, 12 were rejected, which
  is exactly the goal. Three of the four goals were met. The one missed was to have no false positive
  among the probable planets: there was one, a binary star that, according to the paper, TESS
  photometry alone cannot tell from a planet. The author published this result and did not adjust the
  thresholds after it.
- **transitsieve** (Lee 2026) tests a transit search, and a language model that ranks what the search
  finds. The preregistration fixed the questions, the decision rule and the SHA-256 of the two method
  files, and was signed before the field of stars was drawn. The last sector of every star was held
  back for a later check. The search, with the settings used for Kepler data, recovered 241 of the 280
  injected transits that the data could show. The first 20 signals of each of seven batches make 140
  places: the model filled 131 of them with injected transits or known planets, and the search's own
  detection statistic 81. Every condition set in advance was met. According to the paper, the gap
  between 131 and 81 is closely associated with eclipsing binaries, of which its sample has more than a
  random one would. The paper compares the model only with that simple statistic, not with a trained
  classifier, a vetting program or an expert. It lists four deviations from its plan, and says that it
  does not show that a language model is needed.

Refute's contribution, if any, is procedural: it puts together a public lock, a beacon draw and a
public record of its own failures. Fixing the plan and the files before the test, and publishing what
went wrong, are not specific to it, as these two projects show. Several of the tools in the first
list also publish their losses and limits. Outside astronomy, POPPER (Huang et al. 2025) uses
language-model agents to design falsification experiments with a controlled error rate. In Refute the
agents write code, and fixed code decides.

## 10. Limits

- **Scope.** One mission, one data product (two-minute light curves), a search set to periods from
  0.5 to 20 days, one signal per star, no radial velocities. A neighbour within 21 arcseconds, about
  one pixel, can only be flagged; between about 1 and 1.5 pixels it may not even be flagged.
  Eclipses away from phase 0.5 are not searched for. The [methods
  page](../methods-tess.md#4-blind-spots) lists the blind spots of each test.
- **No entry for a user's own candidate.** Refute vets the signal that its search finds. There is no
  supported way yet to give it a star with a period and an epoch.
- **No comparison** with another tool on the same objects. The comparison with a plain threshold is
  post hoc and on synthetic signals only. The one with the catalogue's numbers (end of section 5) is
  post hoc too.
- **Small or reused samples**, as stated in each section. The stars of section 7 and the real curves
  of section 4 had been used in the project before.
- **The hidden-year test took no part in section 5.** The locked claim lists it as a diagnostic, but
  the program that ran the 300 objects never called it. Where it does run, it is not perfectly
  blind: the whole hidden year goes through detrending before the predicted windows are read, and
  that step is not logged ([details](../gauntlet-tess-v0.2.1.md)).

## 11. Check it yourself

- **The figures and most measured values of this page:**
  `uv run python docs/technical-report/build.py` (with `--check`, it only says whether the text
  still matches the records). The program reads the files listed in [sources.json](sources.json),
  with their SHA-256, and writes the values into this text ([numbers.json](numbers.json)). A few
  values are typed by hand from the linked records: those of the two post-mortems, the synthetic
  odd-even runs, the single tests of section 6 and the design values and limits, which come from the
  [targets of section 4](../plans/v0.5-acceptance.md), [rules for the real light
  curves](../../calibration/v0.5/PROTOCOL.md), [the locked claim of section
  5](../../calibration/v0.5.6/claim.yaml), [section 6](../reports/v0.5.8-report.md) with its
  [correction](../reports/v0.5.8-report-correction-2026-11-23.md), and section 7: the [first
  synthetic runs](../validation/v0.5.13/step3/s3-result-s.json), the [ones that
  passed](../validation/v0.5.13/step3/s2-decision.md), the [real
  stars](../validation/v0.5.14/note/f1-real-noise-note.md) and the [later
  correction](../reports/v0.5.18-report-correction-2026-12-02.md).
- **The synthetic stars of section 4, one line each:** [signals.csv](signals.csv). The program
  recounts from it the published totals of the planets, the binaries and the five false-signal
  families, and stops if they differ. It is copied from the archived record of the locked run by
  [signals_table.py](signals_table.py).
- **The white-noise check of section 7:** `uv run python docs/technical-report/white_noise_check.py`
  (about a minute on our computer, with 8 processes).
- **The comparison at the end of section 5:** the [plan](catalogue-ranking/PLAN.md), the
  [program](catalogue-ranking/compare.py) and its [result](catalogue-ranking/result.json). The program
  never writes over a result. To repeat it, copy `compare.py` and `PLAN.md` to an empty folder and run
  `uv run python <that folder>/compare.py run .` from the root of this repository. The error rates on
  invented numbers come from [worlds.py](catalogue-ranking/worlds.py) ([its
  output](catalogue-ranking/worlds.json), about two minutes on our computer, with 7 processes).
- **The lock and the draw of section 5:** the commands are in [the page of that
  result](../showcase/v0.5.6.md#check-it-yourself).
- **A first look at Refute, offline, in under a minute:** `uv run refute demo` attacks five
  synthetic stars and compares the outcomes with answers written in advance. It uses an earlier,
  faster set of tests, without the rule of section 4, and it locks nothing.

If you find an error, please [open an issue](https://github.com/klucilla/refute/issues). A
well-founded attack on this report is as welcome as a feature.

## 12. Authorship, use of AI, data and thanks

**Author.** Klauber Lucilla set the questions and the rules, took the decisions and answers for the
content.

**Use of AI.** AI agents (Anthropic's Claude, mostly the Opus 5.5 and Opus 5.6 models) wrote most of
the code, the programs that make the numbers and the figures, and this text, under the author's
direction. A second model family (OpenAI's Codex) reviewed plans and code. The project's internal
reviews were made by separate AI sessions, not by human referees. AI tools are not authors. No
language-model output sets the outcome of a claim: outcomes come from versioned, deterministic code.

**Data.** This research has made use of the NASA Exoplanet Archive (Christiansen et al. 2025), which
is operated by the California Institute of Technology, under contract with the National Aeronautics
and Space Administration under the Exoplanet Exploration Program. This research has made use of the
Exoplanet Follow-up Observation Program (ExoFOP; DOI: 10.26134/ExoFOP5) website, which is operated by
the California Institute of Technology, under contract with the National Aeronautics and Space
Administration under the Exoplanet Exploration Program. The plan of the comparison at the end of section 5
quotes an answer of the NASA Exoplanet Science Institute (NExScI) on the use of the dispositions
([record](../plans/sources/v0.5.6-nexsci-answer-2026-11-22.md), received on 22 November 2026). This report
includes data collected with the
TESS mission, obtained from the MAST data archive at the Space Telescope Science Institute (STScI).
Funding for US Institutions for the TESS mission is provided by the NASA Explorer Program. STScI is
operated by the Association of Universities for Research in Astronomy, Inc., under NASA contract
NAS5-26555. Star parameters come from the TESS Input Catalog (Stassun et al. 2019). This research
made use of Lightkurve (Lightkurve Collaboration 2018), Astropy (Astropy Collaboration 2013, 2018,
2022) and Astroquery (Ginsburg et al. 2019).

## 13. Corrections

**Version 1.5** adds a comparison to the end of section 5, planned after the results of that section
were known. No number that was in the text changed.

- **Section 5.** The earlier versions said that the two groups differ in depth and period, and did not
  look further. The new part does, with four numbers of the catalogue, and gives both halves of what came
  out. The abstract and the front page give only the half that is not in our favour.
- **How the plan was made.** Fresh AI sessions attacked it before the run. The first version was thrown
  away, and the second was corrected twice.
- **A slip in the plan.** It says that the search did not find the catalogued signal in 63 false positives
  and 50 planets. Five of those runs ended in an error, so nobody knows. The plan stays as it was posted,
  and section 5 has the right words.
- **Small changes of wording.** The note at the top says "the locked run of section 5", and section 5 no
  longer says that a cut on depth was never compared.

**Version 1.4** states a limit that the earlier versions left out. No number changed.

- **Variable stars (abstract and section 4).** Two of the five families of false signals are variable
  stars. The report did not say that both were simulated with sine waves only, so the result looked
  wider than it is. The same was true of the planets on variable stars in the table of targets. The
  front page and the methods page did not say it either.

**Version 1.3** names works that the earlier versions left out. A search of the literature on 26
December 2026 found them. No number of ours changed.

- **RAVEN (sections 1 and 9).** A published tool with measured performance. The lists of tools in
  both sections and on the front page had left it out. It is recent, so section 1 now says published
  tools, not mature ones, and the front page says published, not established.
- **astro_hunt and transitsieve (section 9).** Two projects that also fix goals and files in advance.
  Section 9 and the front page now say that this part of the procedure is not specific to Refute. Both
  called tess-vetter the closest neighbour we know. That was about the software and not about the
  procedure, so both now say the closest library.
- **Section 9.** It said that the tools listed there publish their losses and limits. We had not
  checked that for every one of them, so it now says several.

We read the two Zenodo papers and the preprint of RAVEN in full, and only the abstract of the
published RAVEN paper. We did not open their code or their data. The search was not a systematic
review, so other works may be missing.

**Version 1.2** answers the review of version 1.1 by the same AI model (24 December 2026), and a
reading of that answer by a fresh AI session. No number that was in the text changed. What version
1.1 got wrong:

- **An interpretation in place of the numbers (section 6).** It said that four final fits "no longer
  described the same signal". The text now says how far they went ([the
  record](../validation/v0.5.8/stability-records.json)). For the one that went just over the limit,
  the old sentence was too strong.
- **A limit without its content (section 7).** It said that the cap in the error estimate has limits,
  and did not say which.
- **Values that ignored a step (the white-noise check).** For the run without the clipped points, the
  program also wrote three summaries of variance made with every point. The report never used them,
  and they are gone. The numbers of rejections were right.

The methods page said, wrongly, that the scatter between transits counts in the odd-even error only
with three or more transits of each kind: it counts for each kind on its own. It also did not say
that the edge-event test passes at once when fewer than half of the events are near an edge.

**Version 1.1** answers an internal review of version 1 (24 December 2026), made by an AI model of
another family (OpenAI's Codex), and a second reading of the corrected text by two fresh AI
sessions. No count of a recorded result changed. What version 1 got wrong:

- **Binaries found at half their period (section 4).** It said that all [[EB2_count]] of the second
  family had been. They were designed to be; [[EB2_half]] were. The front page repeated this.
- **Thresholds (section 4).** It rounded them to 25.5 and 26.1. With 25.5, two planets fewer are
  kept than the table says.
- **A cause that is only our reading (section 5).** It gave empty transits as the cause of five
  wrong refutations, and so did the methods page. We have not checked that.
- **A success without its limits (section 7).** It gave the success on synthetic noise without the
  four limits that its record asks for. The front page and the methods page did the same.
- **Words that were too strong.** It called the 20 days of the search a hard limit (section 5), the
  floors of 9.3 and 13.1 the lowest possible (section 4), and the scatter of the windows the whole
  explanation in white noise (section 7). It also said, with no source, that one refutation was
  right about the signal attacked, the eclipse of the binary star that the planet orbits; that
  sentence is gone.
- **Units (section 7).** It called ratios of variance "scatter".
- **Results made after the others were known.** It did not say so at once for the comparison with a
  plain threshold and the white-noise check (abstract), nor for the five planets of section 5.
- **What it left out:** the known gap in the lock (section 2); the 130 injections reported apart,
  and where the simulated neighbours were placed (section 4); the five runs that ended in an error
  (section 5, only in the figure); the four fits that no longer matched the catalogue (section 6); the
  count of changes by the rule fixed in advance (abstract); and the injections not assessed after
  the later correction (section 7).

The front page did not carry the label of the battery, and the methods page gave some conditions of
the tests incompletely.

## References

- Altman, D. G., & Bland, J. M. 1995, BMJ, 311, 485. [doi:10.1136/bmj.311.7003.485](https://doi.org/10.1136/bmj.311.7003.485)
- Astropy Collaboration 2013, A&A, 558, A33. [doi:10.1051/0004-6361/201322068](https://doi.org/10.1051/0004-6361/201322068)
- Astropy Collaboration 2018, AJ, 156, 123. [doi:10.3847/1538-3881/aabc4f](https://doi.org/10.3847/1538-3881/aabc4f)
- Astropy Collaboration 2022, ApJ, 935, 167. [doi:10.3847/1538-4357/ac7c74](https://doi.org/10.3847/1538-4357/ac7c74)
- Christiansen, J. L., et al. 2025, PSJ, 6, 186. [doi:10.3847/PSJ/ade3c2](https://doi.org/10.3847/PSJ/ade3c2)
- Conley, A., et al. 2006, ApJ, 644, 1. [doi:10.1086/503533](https://doi.org/10.1086/503533)
- Dallas, M. M., et al. 2026, PASP, 138, 104504. [doi:10.1088/1538-3873/aeab34](https://doi.org/10.1088/1538-3873/aeab34)
- Dévora-Pajares, M., et al. 2025, preprint. [arXiv:2511.08768](https://arxiv.org/abs/2511.08768)
- Giacalone, S., et al. 2021, AJ, 161, 24. [doi:10.3847/1538-3881/abc6af](https://doi.org/10.3847/1538-3881/abc6af)
- Ginsburg, A., et al. 2019, AJ, 157, 98. [doi:10.3847/1538-3881/aafc33](https://doi.org/10.3847/1538-3881/aafc33)
- Guerrero, N. M., et al. 2021, ApJS, 254, 39. [doi:10.3847/1538-4365/abefe1](https://doi.org/10.3847/1538-4365/abefe1)
- Hadjigeorghiou, A., et al. 2026, RASTI, 5, rzag080. [doi:10.1093/rasti/rzag080](https://doi.org/10.1093/rasti/rzag080). Preprint, version 1: [arXiv:2509.17645v1](https://arxiv.org/abs/2509.17645v1)
- Huang, K., et al. 2025, Proceedings of ICML 2025, PMLR 267, 25372. [arXiv:2502.09858](https://arxiv.org/abs/2502.09858)
- Jenkins, J. M., et al. 2016, Proc. SPIE, 9913, 99133E. [doi:10.1117/12.2233418](https://doi.org/10.1117/12.2233418)
- Klein, J. R., & Roodman, A. 2005, Annu. Rev. Nucl. Part. Sci., 55, 141. [doi:10.1146/annurev.nucl.55.090704.151521](https://doi.org/10.1146/annurev.nucl.55.090704.151521)
- Kostov, V. B., et al. 2019, AJ, 157, 124. [doi:10.3847/1538-3881/ab0110](https://doi.org/10.3847/1538-3881/ab0110)
- Kovács, G., Zucker, S., & Mazeh, T. 2002, A&A, 391, 369. [doi:10.1051/0004-6361:20020802](https://doi.org/10.1051/0004-6361:20020802)
- Kunimoto, M., et al. 2025, AJ, 170, 280. [doi:10.3847/1538-3881/ae070a](https://doi.org/10.3847/1538-3881/ae070a)
- Lee, J. 2026, Zenodo, preprint. [doi:10.5281/zenodo.25536880](https://doi.org/10.5281/zenodo.25536880)
- Lightkurve Collaboration 2018, Astrophysics Source Code Library. [ascl:1812.013](https://ascl.net/1812.013)
- MacCoun, R., & Perlmutter, S. 2015, Nature, 526, 187. [doi:10.1038/526187a](https://doi.org/10.1038/526187a)
- Mayo, D. G., & Spanos, A. 2006, Br. J. Philos. Sci., 57, 323. [doi:10.1093/bjps/axl003](https://doi.org/10.1093/bjps/axl003)
- Muir, J., et al. 2020, MNRAS, 494, 4454. [doi:10.1093/mnras/staa965](https://doi.org/10.1093/mnras/staa965)
- Nosek, B. A., et al. 2018, PNAS, 115, 2600. [doi:10.1073/pnas.1708274114](https://doi.org/10.1073/pnas.1708274114)
- Pont, F., Zucker, S., & Queloz, D. 2006, MNRAS, 373, 231. [doi:10.1111/j.1365-2966.2006.11012.x](https://doi.org/10.1111/j.1365-2966.2006.11012.x)
- Prša, A., et al. 2022, ApJS, 258, 16. [doi:10.3847/1538-4365/ac324a](https://doi.org/10.3847/1538-4365/ac324a)
- Ricker, G. R., et al. 2015, JATIS, 1, 014003. [doi:10.1117/1.JATIS.1.1.014003](https://doi.org/10.1117/1.JATIS.1.1.014003)
- Stassun, K. G., et al. 2019, AJ, 158, 138. [doi:10.3847/1538-3881/ab3467](https://doi.org/10.3847/1538-3881/ab3467)
- Syta, E., et al. 2017, IEEE Symposium on Security and Privacy, 444. [doi:10.1109/SP.2017.45](https://doi.org/10.1109/SP.2017.45)
- Thompson, S. E., et al. 2018, ApJS, 235, 38. [doi:10.3847/1538-4365/aab4f9](https://doi.org/10.3847/1538-4365/aab4f9)
- Viridis, E. 2026, Zenodo, working paper and code. [doi:10.5281/zenodo.25393015](https://doi.org/10.5281/zenodo.25393015)
