## 1. Verdict

**`NOT_APPROVABLE` as drafts.** Table 1 matches the committed records, and all seven deposit files match their manifest. The blockers are the note’s description of the experiment, the scope and attribution of several claims, and the deposit’s licensing and provenance instructions. Approval remains the maintainer’s decision.

## 2. Blocking items

### 1. Correct the panel procedure

[f1-real-noise-note.md, lines 38–53](C:/Projetos/refute/docs/validation/v0.5.14/note/f1-real-noise-note.md:38) says the red control always raises the odd depth. Panel R alternates the deeper parity by slot. The F1 description also omits the absolute value, and the detrending description omits a recorded difference from the production pipeline. Panel R retained cadences the final upper clip would have removed. The reference noise was estimated from the same uninjected curve, independently of F1’s output. [Panel code](C:/Projetos/refute/docs/validation/v0.5.13/tools/s3_panel.py:325) · [F1 code](C:/Projetos/refute/src/refute/packs/tess/screen_d5.py:336)

**Replace lines 38–53 with:**

> The panel comprised 40 previously examined TESS targets (Ricker et al. 2015), with one SPOC 2-minute sector per star. Before F1 scoring, a binned-scatter statistic classified 20 stars as quiet and 20 as active. Each star had 50 planned slots. For each slot, I drew periods log-uniformly from 1 to 6 days and accepted the first geometry meeting the predeclared cadence-coverage rule. I used 2.5-hour boxes and target signal-to-noise ratios of 12.5, 22.5 and 45. I sized the depths using a reference noise estimate from the uninjected curve. The four paired arms shared the same background and geometry: equal depths, alternating depths, and two controls. The white control raised one parity’s depth by five white-noise contrast standard errors. The red control used five contrast standard errors with an estimated red-noise contribution. The deeper parity alternated by slot. Previously recorded transit windows were masked before injection.
>
> I injected the signals into normalized flux before detrending. Refute fitted robust local quadratics in 1-day windows at knots spaced 0.1 day apart, with the scheduled transit windows masked from the fit. It divided the flux and its errors by the trend at every retained cadence, including cadences flagged by the final upper clip. F1 divides the absolute difference of the inverse-variance-weighted odd and even in-transit means by the square root of the sum of their variances. Each variance combines a white term with a red term estimated from baseline bins and scaled by the effective number of epochs. F1 rejected a scored case when this statistic exceeded 3. Panel R ran once, on 2026 November 29, under a frozen, hash-checked manifest. The diagnostic and calibration were post hoc.

### 2. Bound the headline, diagnostic and literature claims

[f1-real-noise-note.md, lines 6, 12–20, 34, 64–67 and 94–106](C:/Projetos/refute/docs/validation/v0.5.14/note/f1-real-noise-note.md:6) and [metadata.json, line 20](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/metadata.json:20). The headline leaves the panel and implementation implicit. “Places the excess scatter” and “what the records show about why” give the post hoc diagnostic more force than it has. The discussion also implies that LEO-Vetter tuned its odd–even threshold on injected signals and simulated false alarms. Kunimoto et al. §5.6 and Table 1 say that the odd–even thresholds were fixed based on tests with manually identified eclipsing binaries. [Kunimoto et al., published paper](https://iopscience.iop.org/article/10.3847/1538-3881/ae070a/pdf)

**Replace the title**, including its quotation in the [deposit README, line 11](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:11), with:

> Refute’s 3σ odd–even rule rejected 5.1% and 7.9% of planned equal-depth slots on a 40-star TESS panel

**Replace the abstract with:**

> I tested how often Refute’s odd–even transit-depth test rejects equal-depth signals injected into TESS 2-minute light curves. I used the form of the published OE_box statistic with Refute’s noise estimates and a fixed threshold of 3. On a panel of 40 previously examined stars, Refute rejected 51 of 1,000 planned quiet-star slots and 79 of 1,000 planned active-star slots. It assessed 998 and 979 slots, respectively. The Gaussian reference gives a two-sided tail of 0.27%. A post hoc diagnostic found higher median reduced chi-square for in-transit epoch means than for baseline bins. No setting on the post hoc variance-inflation grid met the calibration limits. These results describe this panel and Refute’s implementation and detrending. I did not run LEO-Vetter’s code.

**Replace line 34 and the diagnostic paragraph, respectively, with:**

> I report the panel outcome and the results of the post hoc diagnostic.

> The post hoc diagnostic found a median reduced chi-square of 1.65 for in-transit epoch means and 0.77 for baseline bins in the quiet class. Of the 51 quiet null slots rejected by F1, 50 had an absolute white-noise-standardized odd–even contrast above 3 after detrending, and 5 did on the undetrended curves. The undetrended active curves also showed substantial scatter in this contrast.

**Replace the discussion paragraphs at lines 94–106 with:**

> Among scored equal-depth slots, Refute rejected about 19 times the Gaussian reference fraction in the quiet class and about 30 times in the active class. The post hoc comparison motivates the hypothesis that trend-estimation error inside masked windows adds epoch-to-epoch variance that the baseline estimate misses. The comparison does not establish that mechanism. These are descriptive results for 40 previously examined stars, with one sector per star and repeated slots on each star. Refute used the form of Equation 11 of Kunimoto et al. (2025) with its own noise estimates and detrending. Refute never ran LEO-Vetter’s code.

### 3. State the Stage A exclusions wherever the grid result is summarized

[f1-real-noise-note.md, lines 69–71](C:/Projetos/refute/docs/validation/v0.5.14/note/f1-real-noise-note.md:69), [deposit README, line 25](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:25), and [metadata.json, line 20](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/metadata.json:20). The denominators are correct, but the drafts omit the **calibration-only exception** for the 23 non-evaluable pairs. That exception is part of the approved scope and explains why the Stage A coverage gate differs from Panel R’s. [Stage A record note](C:/Projetos/refute/docs/validation/v0.5.13/step3/c4a/note-2026-11-30-stage-a-exit-1.md:24)

**Replace the note’s Stage A paragraph and the README’s Stage A summary with:**

> Stage A evaluated a fixed grid of variance inflations based on shrunken per-epoch scatter. Its calibration-only exception excluded 23 non-evaluable star-slot pairs from the null and red-control gates, leaving 998 quiet and 979 active slots per gated arm. Quiet null rejections ranged from 6 to 24 and quiet red-control rejections from 848 to 949. No recorded grid value met every calibration limit in both classes. The Panel R decision stands.

**Replace the results paragraph in the metadata description with:**

> Refute’s fixed threshold of 3 rejected 51 of 1,000 planned equal-depth slots in the quiet class and 79 of 1,000 in the active class. It assessed 998 and 979 slots, respectively. A post hoc diagnostic found higher median reduced chi-square for in-transit epoch means than for baseline bins. Stage A excluded 23 non-evaluable star-slot pairs under its calibration-only rule. No recorded grid value met all Stage A limits in both classes. The results apply to this panel and Refute’s implementation and detrending. Refute never ran LEO-Vetter’s code.

### 4. Correct the publication and archive status

- [f1-real-noise-note.md, line 128](C:/Projetos/refute/docs/validation/v0.5.14/note/f1-real-noise-note.md:128), [deposit README, line 14](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:14), [metadata.json, line 35](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/metadata.json:35), and [sources record, line 25](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/sources/sources-2026-11-30.md:25). LEO-Vetter was published on 2025 October 24. Use `Kunimoto, M., Bryson, S., Jaffee, D., et al. 2025, AJ, 170, 280` in the note, `Kunimoto et al. 2025, AJ, 170, 280` in the README, and `10.3847/1538-3881/ae070a` in the metadata. Replace B1’s source entry with the publisher URL `https://iopscience.iop.org/article/10.3847/1538-3881/ae070a` and the finding `Published 2025 October 24, AJ 170, 280, DOI 10.3847/1538-3881/ae070a`. [Publisher record](https://iopscience.iop.org/article/10.3847/1538-3881/ae070a)
- [f1-real-noise-note.md, lines 108–110](C:/Projetos/refute/docs/validation/v0.5.14/note/f1-real-noise-note.md:108). Choice Z authorizes preparation of the files. The reviewed checkout supplies no evidence of an existing Zenodo archive. Replace the paragraph with:  
  > **Data availability.** The records, Table 1 script and SHA-256 manifest are available in the Refute repository (https://github.com/klucilla/refute). A Zenodo deposit is in preparation. Refute labels the results exploratory and the method status not validated.

### 5. Align the license fields and record their sources

[metadata.json, lines 5 and 20](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/metadata.json:5) gives the record a single CC BY license and states that it applies already. The [deposit README, lines 46–48](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:46) treats CC BY as proposed and assigns Apache-2.0 to the script. The adjacent [sources record](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/sources/sources-2026-11-30.md:32) covers the underlying MAST terms but omits the sources for the two deposit licenses. Zenodo’s browser form supports mixed licenses. [Zenodo license guidance](https://help.zenodo.org/docs/deposit/describe-records/licenses/)

**Replace the single license field with** `"rights": [{"id": "cc-by-4.0"}, {"id": "apache-2.0"}]` **and use this wording in the README and metadata description:**

> Proposed dataset license, pending the maintainer’s approval: CC BY 4.0 for the three Refute result records and `table1.csv`. The bundled `make_table.py` is covered by the Refute repository’s Apache License 2.0. See the included `LICENSE` and the dated sources record.

**Add these entries to the adjacent sources record**, with the date the sources were checked:

- `Creative Commons, https://creativecommons.org/licenses/by/4.0/ (2026-11-30). Excerpt: “Attribution 4.0 International.” Identifies the proposed dataset license.`
- `Apache Software Foundation, https://www.apache.org/licenses/LICENSE-2.0 (2026-11-30). Excerpt: “Apache License, Version 2.0.” The bundled script comes from the Refute repository, whose root LICENSE supplies the applicable text.`
- `Zenodo Help, https://help.zenodo.org/docs/deposit/describe-records/licenses/ (2026-11-30). Excerpt: “In such cases you can declare all the licenses.” Supports selecting both licenses in the browser form.`

Keep the existing **unconfirmed** qualifications for the TIC and product-specific SPOC terms. At [deposit README, line 7](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:7), also remove the prohibited term and end the paragraph with `The records describe Refute’s test on the selected panel.`

### 6. Make the provenance and reproduction instructions accurate

- [Note README, line 13](C:/Projetos/refute/docs/validation/v0.5.14/note/README.md:13). The charter lists Manifest R among the sources for the note. Add this row after Panel R:  
  `| [Panel R frozen input manifest](../../v0.5.13/manifests/s3-manifest-r.json) | fc0affe14f512f22e4a440c0b92cfc01f0562ec26ef02b96b8f27b1baf15d391 |`
- [Deposit README, line 27](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/deposit/README.md:27) and [metadata.json, line 20](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/metadata.json:20). The bundled script resolves a Refute checkout and reads committed blobs with `git show`. Running the downloaded copy beside the downloaded JSONs will not regenerate the table. Replace the script description with:  
  > The bundled script is a copy of `docs/validation/v0.5.14/note/make_table.py`. To regenerate Table 1, use the script at that path in a Refute checkout of the reviewed commit and run `python docs/validation/v0.5.14/note/make_table.py <reviewed-commit> <new-output-folder-under-checkout>` from the repository root. The script reads the three committed result records and uses formatting and direct arithmetic.
- [MANIFEST-sha256.json, lines 53–57](C:/Projetos/refute/docs/validation/v0.5.14/zenodo/MANIFEST-sha256.json:53). Regenerate the manifest from the commit containing the revised deposit README so its source commit, byte count and SHA-256 describe the revised bytes. The existing metadata `COMMIT` placeholder is appropriate until stop 2.

## 3. Non-blocking items

- **Numerical faithfulness passed.** The planned fractions are 5.10% and 7.90%. The scored fractions are 5.11% and 8.07%, or 18.9× and 29.9× the recorded Gaussian reference. Both red-control rejection counts clear 937, and both classes miss the required coverage. The cluster intervals, diagnostic medians, quiet raw and detrended counts of 5 and 50, and Stage A ranges agree with their records. `make_table.py` formats values, divides recorded counts or rates, and takes extrema across the recorded grid.
- **Form passed on the current text.** The helper counted **1,159 words**, including a **134-word abstract**, and found one table. The note uses first person singular, names the AI tools and their roles, and uses the MAST TESS acknowledgement. The maintainer still needs to verify the disclosure against their actual use and supervision. The helper reports the abstract length but its exit status does not enforce the 150-word limit. [RNAAS preparation guidelines](https://journals.aas.org/research-note-preparation-guidelines) · [AAS author AI guidelines](https://journals.aas.org/author-llm-guidelines) · [MAST acknowledgement](https://archive.stsci.edu/publishing/mission-acknowledgements)
- **All six references are real.** Apart from the LEO-Vetter publication status, the citations identify the intended papers. Pont’s publisher gives pages **231–242**, so the note’s `373, 231` is correct. Close the open check in B2 with the publisher DOI `10.1111/j.1365-2966.2006.11012.x`. Ricker’s 2015 issue citation follows ADS. SPIE displays the October 2014 online publication date for the same DOI.
- **The three deposited JSONs contain Refute results and provenance.** I found no raw light curves, catalogue rows, or copied period, epoch, duration, or stellar-parameter fields. BM includes `d_mask`, a Refute-computed distance from an injected epoch to a mask edge. Manifest R, which holds the underlying ephemerides, is excluded, and its cited hash matches. I found no negative result about a third-party paper in the payload.

## 4. What I checked and did not check

I verified `main` at `d09c168fbeb3d6ec9e4898dbd24b62605a5cc247`, the seven source hashes listed in the note README, the separately cited Manifest R hash, and all seven deposit files against the manifest and its named Git sources. I regenerated the CSV and Markdown table **in memory** and compared their bytes with both committed tables and the inline table. I read the governing charters, panel, detrending and F1 code, and checked the relevant public guidance and publisher records.

I reviewed the local Zenodo package. Zenodo account state, browser-form acceptance and DOI assignment remain unverified. I did not inspect light curves, rerun or rescore the experiment, run LEO-Vetter, or perform the separate stop-2 gate. The working tree had a pre-existing modification to `docs/validation/v0.5.14/run-log.jsonl`. I used its committed version and changed nothing.

