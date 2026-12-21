# TH8 landing pages (market test, stage 1)

- `src/` — generator: `python3 landing/src/build.py landing/site` rebuilds both pages from `page.html`, `icons.py` and the copy in `build.py`.
- `site/` — the built static site published on the `gh-pages` branch.
- Lead capture: set `FORM_ENDPOINT` in `src/page.html` (Google Apps Script web app or Formspree URL), rebuild, republish. Empty = leads stay in the visitor's browser only.
- Ad links: add `?utm_source=...&utm_campaign=...` so each lead records its niche and channel.
