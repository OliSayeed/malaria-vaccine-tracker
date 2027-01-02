# Draft policy modules

This folder is for **non-production modeling drafts**.

- `gavi6-cost-model-draft.js` is a standalone draft of a Gavi 6.0-oriented future-cost model.
- `map-target-population-draft.js` defines the schema, a ready-to-populate per-country skeleton, and the engine integration for a MAP/WHO-derived "moderate-to-high transmission eligible population" column — the narrower Gavi/WHO denominator that would sit alongside the existing maximalist national 6–60-month figure. Fractions are still `null`: estimates now exist (`../sources/transmission-area-shares.csv`) but are only solid for 20 countries; see `../reports/transmission-areas.md`.
- `allocator.html` is the Grant Allocator, retired in December 2026 and kept in case it is wanted again. It ranks countries by cost per death averted and splits a grant budget between them. It still runs, on the live `data/` files and `../engine.js`, but isn't maintained. Before reviving it, read `../reports/allocator-engine-refactor.md`: it calculates cost per death averted differently from the tracker (dividing by births, not population at risk), and it uses 2023 births. To restore it, move it back to the top folder, change `../engine.js` to `engine.js`, and remove the retirement notice and `noindex` tag.
- These are **not used by the live website** (`index.html` / `app.js` / `engine.js`) yet.
- Use it as a working area to iterate policy assumptions (country scope caps, phase transitions, and co-financing shares) before integration.
