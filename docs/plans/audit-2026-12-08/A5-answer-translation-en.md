# General audit of 2026-12-08, A5 (site): the answer, English translation

Translated by the agent from [`A5-answer.md`](A5-answer.md) (Brazilian Portuguese, stored unchanged,
SHA-256 `b67d9fb923d7e0b19003362ff9c5a8a3fac0b3e5080a853f967b4e4109f62306`). The original
prevails. Findings are inputs, not decisions (DECISIONS-2026-12-08, #218 comment 7505499448,
item 1); not a verdict of Refute, not a rerun. Numbers, paths, links and code are copied as written;
decimal commas become decimal points and the thousands separator "." becomes ",". The two lines of
proposed public text in Brazilian Portuguese (improvement 3) are kept as written; their English
counterparts are the lines just before them in the original.

---

VERDICT: the site is technically sound, but it has stood still since 26/11: today it states
something false about the state of the project, it does not pass the 30-second test for a layperson
and it does not show the demo.

## Findings

**P0 — The live status page is wrong.**
- `https://refute.science/status/` says "State on 24 November 2026" and ends with "No phase is open
  now", at the v0.5.12 entry.
- `ROADMAP.md` (section "Current phase") records v0.5.21 open since 2026-12-06T11:35:07Z.
- Nine phases are missing (v0.5.13 to v0.5.21). Among them are the `REFUTED` gates of v0.5.13, 15,
  16, 18 and 19 and the pause of #224.
- The `as_of: 2026-11-24` of `content/status/status.yaml` is earlier than the close of v0.5.12
  (26/11), which the page itself describes.
- It matters because the site is the "Homepage" of PyPI and GitHub, and the brand of the project is
  publishing failures. Precisely the most recent ones are not there.

**P1 — Structural cause: the site only knows three releases.**
- `releases/registry.json` lists v0.1.0, v0.2.0 and v0.4.0. On GitHub there are v0.5.0 (20/11),
  v0.5.12 (27/11) and v0.5.20 (06/12).
- That is why thirteen phases say "results appear on this site once its release is registered
  here", and no report is linked.
- Each phase requires manual text, approval, merge and deploy. That pace does not keep up with a
  project that closes one phase a day.

**P1 — The home page does not pass the 30-second test.**
- The first screen is the motto plus "attacks scientific claims… Software agents propose"
  (`src/i18n/en.ts`, `home.lead`).
- The live home page contains no occurrence of "validated": the `not_validated` notice does not
  appear.
- The button "See what we found" leads to a page titled "What we found", which is the v0.2
  calibration with result `FAIL`. A layperson reads "found" as a discovery.
- The showcase is Refute v0.2.0, from October. There is no demo, `pip install`, PyPI, DOI or the
  v0.5.6 part B result, which the README highlights.
- "Software agents propose" (site) and "AI agents propose" (GitHub description) say more than the
  README ("An agent may propose") and than the demo ("no AI agent runs", README line ~246).

**P1 — There is no sharing or search metadata.**
- The HTML of the home page has zero `og:`, zero `twitter:`, no JSON-LD, no `theme-color` and no PNG
  icon.
- `/robots.txt` and `/sitemap-index.xml` answer 404.
- A link pasted into a social network or chat appears without a title, description or image.

**P1 — The main README contradicts the ROADMAP.**
- `README.md` lines 20–22 say "No phase is open… The last phase, v0.5.19". Commit `2c5b0051` added
  the demo section without updating that block.
- `docs/STATUS.md` line 3 says "Status on 2026-11-26… no phase is open", and the last paragraph of
  the same file says that v0.5.21 is the current phase.
- The README has no link to refute.science.

**P1 — The visual demo only exists for whoever installs.**
- The README's path asks for a terminal, uv, a ZIP and about 100 packages.
- PyPI 0.5.20 does not have the four pages (README lines 268–270).
- The site, which requires no installation, does not show them.

**P2 — Minor items.**
- The manual accessibility review has been waived since 20/10 and was never done
  (`docs/accessibility-review.md`). The automatic tests exist (axe, keyboard, contrast, reflow at
  320 px, reduced motion).
- Hosting: the shared VPS is temporary and the checklist forbids a "large announcement" before the
  migration. The one-year HSTS has been pending since 03/12.
- "Get involved" only talks about the v0.2.0 dossiers. The v0.3 results are still off the site,
  although the authors' reply period ended on 20/11.
- PyPI: the "Status, honestly" block is in the JSON of the description, but did not appear in the
  rendered page I read. It may be an effect of the reader; check by eye. The macOS classifier is also
  missing, although the README gives instructions for Mac.
- GitHub: there are no issue templates (community profile at 85%), and the topic `citizen-science`
  is premature.
- pt-BR page of the demo: scene 6 shows the classes in English (STOPPT-V0521, item 1).
- Zenodo is coherent: record 24882631 matches `.zenodo.json`, and 24697706 carries the limits label.

## Improvements designed

**1. Immediate correction of the status (1 agent block, plus approval and deploy).**
- In `content/status/status.yaml`: `as_of` updated and entries `v0_5_13` to `v0_5_21`, with the
  sentences already approved in `docs/STATUS.md`.
- In `en.ts` and `pt-br.ts`: remove "No phase is open" from v0.5.12 and mark v0.5.21 as "in
  progress".
- New approval in `approval.json`.

**2. End of the phase-by-phase transcription (1–2 blocks).**
- The status page gets three parts: summarized lines (v0.1 to v0.4, v0.5 line, v0.5.x line), one
  approved "current phase" sentence and a link to `docs/STATUS.md` at a fixed commit.
- New test `status:fresh` next to `verify:remote`: it reads "Current phase" from the ROADMAP on
  `main` and blocks `check:launch` if the site is behind.
- Register v0.5.0, v0.5.12 and v0.5.20 with `npm run fetch`, which frees the links to the reports.

**3. New home page (2 blocks, plus approval of the text).**
- Title (EN): "Refute tries to break a scientific claim before anyone believes it."
- First paragraph (EN): "It is open-source software. A claim, such as 'this star has a planet', is
  written down and locked; then fixed, repeatable tests try to explain it away. What is left standing
  is a candidate, never a discovery. Today it works on signals from NASA's TESS telescope. None of
  its methods is validated yet: its first two tests of itself failed, and we publish that."
- Title (pt-BR): "O Refute tenta derrubar uma afirmação científica antes que alguém acredite nela."
- First paragraph (pt-BR): "É um software de código aberto. Uma afirmação, como 'esta estrela tem
  um planeta', é escrita e trancada; depois, testes fixos e repetíveis tentam explicá-la de outro
  jeito. O que fica de pé é um candidato, nunca uma descoberta. Hoje ele trabalha com sinais do
  telescópio TESS, da NASA. Nenhum método seu está validado: os dois primeiros testes que fez de si
  mesmo falharam, e isso está publicado."
- Sections, in this order:
  1. Hero with two buttons: "Watch the demo (synthetic stars)" and "Where the project stands".
  2. "Is / Is not" table, taken from the README.
  3. The demo.
  4. "We failed first" (v0.2 table).
  5. A result with limits (v0.5.6 part B, once registered).
  6. How to try it (`pip install refute`).
  7. Status.
- Rename "What we found" to "Results" and the button to "See the results, failures included".
- Replace "Software agents propose" with the README's sentence.

**4. Pages `/demo/` and `/pt-br/demo/` (2 blocks).**
- Only after v0.5.21 closes and after a 0.5.21 release. The charter, §12, excludes the site and the
  release from the phase, and all public text is a stop.
- The four HTML files and `run.json` go in byte for byte from the release into `releases/v0.5.21/`,
  with a SHA-256 manifest checked at build time.
- The site's page carries the frame and the labels: synthetic, `exploratory`, `not_validated`, "fast
  plan, not the v0.5 battery".
- The animation goes in a same-origin `<iframe>`, with `title` and `loading="lazy"`. Below, links
  "open full screen", "full report" and `run.json`.
- The home page gets only a card with a link, because it already uses 76% of the weight budget.
- Tests: axe and keyboard inside the iframe, reduced motion (`pages.py` lines 486 and 495 already
  handle it), weight budget and the server's inline-script policy.

**5. Metadata (half a block).**
- In `Base.astro`: `og:title`, `og:description`, `og:url`, `og:image` (PNG 1200×630 generated from
  the banner), `og:locale`, `twitter:card`, JSON-LD `SoftwareSourceCode` and `theme-color`.
- `public/robots.txt` and `@astrojs/sitemap`, which is a dependency change and follows the 14-day
  rule.
- A build test that fails if any page has no `og:image`.

**6. README (1 hour; `guarded` change).**
- Correct the status block, align line 3 of `docs/STATUS.md` and add the link to refute.science.

## Next steps

1. **Week 1:** correction of the status (item 1) and of the README (item 6), together with the close
   of v0.5.21. Metadata (item 5). Check PyPI by eye.
2. **Week 2:** register the v0.5.x releases and create the `status:fresh` test (item 2). Text of the
   new home page approved in both languages (item 3).
3. **Week 3:** release 0.5.21 and `/demo/` pages (item 4). "Get involved" gets "Try it in 1 minute".
4. **Week 4:** manual accessibility review with a person (it may be the same one as for criterion
   4), on a real phone and with a screen reader. Hosting decision and HSTS. Only then any
   announcement.

## What I did not verify

- Live HTTP headers (CSP, HSTS, cache, compression): the proxy blocked `curl`.
- Real appearance, contrast and phone in a browser. I read the code and the test documents; I did not
  run the tests (there is no `node_modules`).
- The four generated demo pages: there is no `.venv`, and `uv sync` would download packages. I only
  read `src/refute/demo/pages.py`; the weight of each page is unknown.
- Numbers of `/results/v0.4/` one by one, and the pt-BR pages beyond the home page.
- Whether the site's `main` has commits after `446e965` (the clone is shallow). The live text
  corresponds to 26/11.
- The Zenodo records 23898648, 23874043 and 24595367.
- The rendering of the status block on PyPI.

## Sources

Repositories:
- `/home/claude/refute` at `71b0a1a2`: `ROADMAP.md`, `README.md`, `docs/STATUS.md`,
  `docs/plans/v0.5.21-charter.md` (§8, §12), `src/refute/demo/pages.py`, `pyproject.toml`,
  `CITATION.cff`, `.zenodo.json`.
- `/home/claude/refute-site` at `446e965`: `content/status/status.yaml`,
  `content/status/approval.json`, `releases/registry.json`, `src/layouts/Base.astro`,
  `src/views/Home.astro`, `src/i18n/en.ts`, `docs/launch-checklist.md`,
  `docs/accessibility-review.md`, `docs/measurements.md`, `CLAUDE.md`, `README.md`.
- #218, comments 7456706960, 7458339152, 7462122416 and 7462633014; REST API
  `repos/klucilla/refute` and `/releases`.

URLs, all read on 2026-12-08:
- https://refute.science/
- https://refute.science/status/
- https://refute.science/results/
- https://refute.science/get-involved/
- https://refute.science/pt-br/
- https://refute.science/robots.txt (404)
- https://refute.science/sitemap-index.xml (404)
- https://pypi.org/project/refute/
- https://pypi.org/pypi/refute/json
- https://zenodo.org/api/records/24882631
- https://zenodo.org/api/records/24697706
