# Web-refresh outreach toolkit

Daily pipeline (run by the "Straga web-refresh outreach" scheduled task):

1. **Scout** — Google Maps in the browser: `https://www.google.com/maps/search/<category>+<town>+NJ`, scroll the
   results feed, pull `{name, website, rating, reviews, category, phone}` with javascript_tool (see `scout.js`).
   Prefer listings whose website is `http://`, an odd domain, or a builder host; skip chains/franchises and
   anything already in `contacted.json`.
2. **Probe** — open each candidate site in the browser and run `probe.js` with javascript_tool. It returns an
   object `{score, reasons, name, tagline, about, services, phone, email, address, city, state, hours, photos,
   social, ...}`. Score ≥ 35 = dated enough to pitch (0 = modern, 100 = painful).
3. **Clean** — rewrite the extracted copy into clean content JSON (short real about paragraph, 4–8 services with
   one-line descs, correct name/city/phone, 1–6 usable photo URLs, category from Maps). Never invent facts;
   leave unknown fields empty.
4. **Build** — `python3 tools/outreach/run.py content.json --rating 4.7 --reviews 66` → `previews/<slug>/index.html`
   (+ `source.json`). Photos are hot-linked from the old site (fallback to a gradient if they fail to load).
   Preview URL: `https://derekhybrid.github.io/straga-previews/previews/<slug>/`.
5. **Publish** — `python3 tools/outreach/make_index.py`, commit `previews/` + `tools/outreach/contacted.json`, push to
   `main`. GitHub Pages deploys in 2–10 min; verify with `gh api repos/derekhybrid/straga-previews/actions/runs?per_page=1`.
6. **Message** — short DM on Instagram or Facebook (built-in browser only, signed in as Derek), text from
   `run.py` output (`message`). Record every send in `contacted.json` and on the outreach board.

Files: `probe.js` (browser-side scoring + extraction), `scout.js` (Maps feed scraper), `gen3.py` (site generator,
five design families), `run.py` (JSON → preview), `make_index.py` (review gallery at `previews/`),
`contacted.json` (ledger: one row per business ever built/contacted — check before scouting to avoid repeats).
