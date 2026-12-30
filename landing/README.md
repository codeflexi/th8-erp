# TH8 landing pages (market test, stage 1)

- `src/` — generator: `python3 landing/src/build.py landing/site` rebuilds both pages from `page.html`, `icons.py` and the copy in `build.py`.
- `site/` — the built static site published on the `gh-pages` branch.
- Domain: `site/CNAME` holds the GitHub Pages custom domain; keep it when publishing. `BASE_URL` in `src/build.py` must match it.
- Lead capture: set `FORM_ENDPOINT` in `src/build.py` (Apps Script `/exec` URL, see `form/README.md`), rebuild, republish. Empty = the page asks for no contact details and points to the Facebook page.
- `src/privacy.html` — privacy notice; keep its retention period in step with `KEEP_MONTHS` in `form/Code.gs`.
- Ad links: add `?utm_source=...&utm_campaign=...` so each lead records its niche and channel.
- Home page is bilingual (TH/EN switch, or link with `?lang=en`). In `src/home.html` write text as `[[ไทย||English]]`; the layers, processes and THAILAND sections come from `src/overview.py`. The process analysis page is bilingual too; the rest are Thai only.
- `site/processes.html` — detailed analysis of nine processes, linked from the home page (`processes.html#o2c`). Text lives in `src/processes.txt`, layout in `src/processes.py` and `src/processes.html`, icons in `src/symbols.svg` (Material Symbols, Apache 2.0). Who-decides text is shared with the home page through `src/overview.py`.
- `site/engine.html` — clickable TH8 Engine architecture map, linked from section 03 of the home page. Boxes, links and the made-up deduction example live in `src/engine.py`, layout in `src/engine.html`.
- `site/engine-v2.html` — the Engine page the site links to since 2026-12-26 (`src/engine_v2.py`, `src/engine-v2.html`). The owner asked to keep the earlier `engine.html` unchanged; it is still served but nothing links to it.
- `site/pilot.html` — one invoice through a pilot and the full eleven-part architecture. Cases, rights and stages in `src/pilot.py`, the eleven parts in `src/pilot_parts.py`, layout in `src/pilot.html`. Link to one part with `pilot.html#part-7`.
- `site/teams.html` — new teams with AI (3 teams → 6 new roles → today's roles), linked from section 05 of the home page. Text in `src/teams.py`, layout in `src/teams.html`.
- `site/technical.html` — technical brief for partners and customer IT teams (TH/EN). Not in any menu and marked `noindex`; the only way in from the site is a quiet link in the home page footer. It is unlisted, not private. Text in `src/technical.py` and `src/technical.html`; API, events, tables and rules must match `docs/contract-layer/`. No prices on this page.
