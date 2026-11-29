# BJ1 (#218): where MAST redirects a product download (exploratory diagnostic, logged before it runs)

Labels: `exploratory`, `method_status: not_validated`. This is a new diagnostic (Process diet 2, item 4). It yields a quantity no recorded run yielded: the redirect chain of a MAST `Download/file` request. It replaces and re-scores nothing. It is reported beside BI2's record as exploratory and post hoc.

**The question.** In BI2, every request `https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/<file>` was answered with an HTTP redirect, which the screening tool refused. For such a request, which status does MAST answer? Which host does each redirect point to, and which status ends the chain?

**The products.** These are public products of the MAST tutorials, not in the frozen lists. The tool checks this before any request: their TIC 25155310 is in neither the DEV-H nor the DEV-T list of the screening manifest, nor in `step3/pools-r3.json`.
- `tess2018206045859-s0001-0000000025155310-0120-s_lc.fits`
- `tess2018292075959-s0004-0000000025155310-0124-s_lc.fits`

**The procedure.** The tool is `tools/mast_redirect_probe.py`, through the unit `mast-redirect-probe` and `launch_v9.py`, once. For each product:
1. It makes the same request as `s3_screen` (GET, the same URL) without following redirects.
2. It records the status and the `Location` header: its scheme, host and path. The query string is reduced to its parameter names, so that no signed token is stored.
3. It follows the chain one hop at a time, without reading any body, only to `https` targets. It stops at a status that is not a redirect, or after 5 hops.

No product byte is read or stored: each response is closed after its headers.

**The output:** `step3/redirect/bj1-redirect-diagnostic.json`, labelled exploratory.

**Background, an external fact.** Public TESS data are also hosted in STScI's AWS open-data bucket (`stpubdata`), and astroquery can prefer it when cloud access is enabled. Source: https://docs.astropy.org/projects/astroquery/en/latest/mast/mast_obsquery.html, read 2026-11-29.
