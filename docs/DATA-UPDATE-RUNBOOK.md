# Data update runbook

How to keep the Malaria vaccine impact tracker current. The goal of this
document is that a refresh takes **an afternoon**, not a reverse-engineering
session — for the next maintainer, or for you in a year.

The tracker's outputs are only as fresh as four moving inputs:

| Input | Lives in | Source | Cadence |
|---|---|---|---|
| Malaria **cases, deaths, population at risk** | `data/countries.json` | WHO **World Malaria Report**, Annex 3G (WMR 2026) | Annual (WMR drops ~December) |
| **Demographics** (under-5 population, births/year) | `data/countries.json` | UN **World Population Prospects** (via Our World in Data) | Per WPP revision |
| **Shipments** (doses delivered) | `data/shipments.json` | **UNICEF** Supply Division / Gavi shipment reports | Rolling (refresh whenever new reports appear) |
| **Pricing & policy** (dose prices, co-financing, Gavi target %) | `data/config.json` | Gavi / UNICEF / manufacturer announcements | Event-driven |

**Golden rule:** every number you change must be matched by (1) a note in
`data/sources.json` and (2) the user-visible "Data sources" / pricing text in the
About panel of `index.html` (and `allocator.html` where it repeats). Data and
provenance move together, or the tool lies about itself.

---

## A. The annual WMR refresh (the big one)

This is the cases/deaths/population-at-risk update — the inputs that drive every
burden, impact, and cost-effectiveness figure.

### 1. Get the source
- Download the **World Malaria Report** annexes from WHO. The relevant file is
  **Annex 3G** in WMR 2026 (it was Annex 4-H in WMR 2025, and the letter
  and number have moved before) — *"Population denominator for case incidence
  and mortality rate, and estimated malaria cases and deaths, 2000–YYYY"*
  (e.g. `wmr2026_annex_3g.xlsx`). Commit it to `sources/` for traceability.
- The first sheet is the human-readable layout (a `Long_Format` sheet also
  exists and is easier to script against). Each country has rows per year and
  columns **Population at risk · Cases (Lower/Point/Upper) · Deaths
  (Lower/Point/Upper)**.

### 2. Map the columns to JSON fields
For each of the 45 countries, take the **most recent year's Point estimate**:

| `countries.json` field | Annex column |
|---|---|
| `malariaCasesPerYear` | Cases → **Point** |
| `malariaDeathsPerYear` | Deaths → **Point** |
| `populationAtRisk` | Population at risk |

Leave all other fields (`gaviGroup`, `pmiFunding`, `populationUnderFive`,
`birthsPerYear`, `annualGrowthRate`) untouched — those come from other sources
(see §B). Watch the country-name mapping: the tracker uses short names
(`DRC`, `Congo-Brazzaville`, `The Gambia`, `Tanzania`,
`São Tomé and Príncipe`) that differ from the annex's names (WMR 2026:
`Democratic Republic of the Congo`, `Congo`, `Gambia`, `United Republic of
Tanzania`, `Sao Tome and Principe`).

### 3. Update provenance
- In `data/sources.json`, bump every WMR citation from the old cycle to the new
  one (e.g. `"World Malaria Report (2024), Annex 4 – F"` →
  `"... (2025), Annex 4 – H"`, `"cases per year (2023)"` → `"... (2024)"`).
- In `index.html` (and `allocator.html`), update the matching "Data sources"
  line and any "20XX baseline demographics" wording.

**Under-5s' shares.** `under5ShareOfDeaths`, `under5ShareOfCases` and
`under5ShareOfPopulation` drive the "Malaria risk: Under-5s" setting. After a WMR
refresh:
- Run `python3 scripts/fetch-who-under5-malaria.py YEAR` (the latest year WHO has).
- In `scripts/build-under5-risk.py`, set `YEAR` to match and update `CASE_GROUPS`
  from the report's subregional profiles (Annex 2 in WMR 2026). Then run it with
  `--write`.
- Check whether some countries still need the year before `YEAR` (the script's notes
  say why), and whether any share looks out of line with earlier years.
- Update the percentages in the About panel.

The default method is still the all-ages rate; changing it is a decision in `TODO.md`,
not part of a refresh. See `reports/age-specific-risk.md`.

### 4. Mind these gotchas (all seen in the 2024→2025 cycle)
- **Baseline restatements.** WHO routinely *revises prior years* on new
  methodology (the 2023 global figure was restated +10M between WMR 2024 and
  2025). Compare the tracker's stored values against the **new report's current
  column**, not against last year's headline — otherwise you'll double-count a
  back-revision as real change.
- **Zero-death edge cases move.** A country with 0 estimated deaths produces an
  *undefined* "cost to save a life". This flag migrates between countries each
  cycle (in 2024→2025 it moved from São Tomé → Eswatini). Grep
  `sources.json` for any zero-deaths note and re-point it.
- **Population-at-risk can swing hard.** Ethiopia's was revised **down ~30%**
  while cases rose — doubling its per-capita incidence. Don't assume
  population-at-risk only drifts; sanity-check large movers.
- **Region mismatch is expected.** The 45-country total exceeds the WHO African
  Region figure because the tracker also includes Eastern-Mediterranean
  countries (Sudan, Somalia, Djibouti). Not a bug.

### 5. Write it up
Add a short comparison note under `reports/` (see
`reports/WMR-2025-data-comparison.md` for the template): aggregate deltas, the
biggest per-country movers, and anything the WHO narrative didn't call out.
This is the artefact that makes next year's refresh fast.

---

## B. Demographics refresh (under-5 population & births)

`populationUnderFive` and `birthsPerYear` come from **UN World Population
Prospects** (via Our World in Data), *not* from the WMR:

- `populationUnderFive`: OWID's population table, age group "Under 5 years"
  (WPP estimates, 1 July).
- `birthsPerYear`: OWID's births series (WPP estimates), fetched with
  `python3 scripts/fetch-owid-births.py YEAR --apply`. Until December 2026 this
  field was approximated as `populationUnderFive / 5`, which understated births
  by a median of about 8% (child deaths and growing cohorts mean five years of
  births exceed the under-5 population). Keep both fields on the same year.

These should be refreshed from the WPP revision that **matches the WMR burden
year**, so demographics and burden line up.

**Status:** burden is on 2025 (WMR 2026) but demographics are on 2023, so the
tool is mixed-vintage. As of December 2026 OWID still carries WPP 2024, whose
estimates stop at 2023 (its next update is due July 2027).

**Togo uses the UN's January 2026 revision.** On 19 January 2026 the UN
Population Division issued an interim update to WPP 2024 for Togo alone,
revising its population down (2023 total about 8.2 million, against 9.4
million in the July 2024 release). OWID applies it, so OWID's Togo figures
(under-5 1,134,787 and births 268,455 for 2023) are the revised ones. The
`PPgp/wpp2024` R package is not updated and still carries the original
figures, so don't take Togo from it. The tracker switched to the revised
under-5 figure on 20 December 2026; before that it held the original release's
1,342,219. WMR 2026's population at risk for Togo (9.7 million) follows the original
release, so it now exceeds the revised total population. Impact uses cases
and deaths per person at risk, both from the WMR, so it isn't affected.

**Source note / gotcha:** OWID (the cited source) only carries WPP through 2023,
because **2023 is WPP 2024's last *estimate* year — 2024 is a projection.** The
matching 2024 under-five figure is the WPP 2024 *medium-variant projection*. Use
`scripts/fetch-wpp-under5.py` (pulls the single-age tables from the
`PPgp/wpp2024` GitHub data package, sums ages 0–4 and converts to 1 July); `python3 scripts/fetch-wpp-under5.py
2024 --json out.json` writes the per-country figures. Re-cite the source as "WPP
2024 (medium variant), 2024" rather than OWID.

When you apply it, the full edit set is:

1. `data/countries.json` — for all 45 countries, update **`populationUnderFive`**
   and **`birthsPerYear`** to the new year's figures (`fetch-owid-births.py`
   for births; for a projection year, take births from WPP's medium variant).
2. `engine.js` — bump **`DEMOGRAPHIC_BASE_YEAR`** (currently `2023`) and
   re-check `DEMOGRAPHIC_MAX_YEAR` and the projection maths around it.
3. `index.html` — update the **"2023 baseline demographics"** wording in all
   four places (the Needs note, the Methodology line, `#projectionMeta`, and the
   coverage note) and the "UN World Population Prospects (20XX)" citation line.
4. `data/sources.json` — bump the under-5/births provenance notes to the new
   year.
5. Re-run `scripts/validate-data.py` (it flags any country where five years of
   births fall outside 0.9–1.35× the under-5 population) and regenerate the
   snapshot.

---

## B2. US malaria spending and Gavi groups

- **`pmiFunding`** is US malaria spending in one complete US fiscal year
  (October to September), from ForeignAssistance.gov. Run
  `python3 scripts/fetch-us-malaria-funding.py --year YEAR` to check, then add
  `--write`. If the year changes, update "FY2025" in `app.js` and `index.html`,
  the "Data sources" line in `index.html`, and the note in `data/sources.json`.
  FY2026 ended in September 2026, but the September 2026 release only reached
  June.
- **`gaviGroup`**: check each January against Gavi's list for the year
  (https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy).

---

## C. Shipments refresh

`data/shipments.json` is a flat list of records:
`{ country, vaccine, financing, date, doses, status }`. Source is **UNICEF
Supply Division / Gavi** shipment reporting.

- Append new shipments; correct any previously estimated ones.
- Bump **`lastUpdated`** in `data/config.json` (format `YYYY-MM`). That single
  field drives the "data current as of …" text in both the About panel and the
  footer — `app.js` renders it into the `.js-asof` spans, so you no longer edit
  the HTML strings by hand.
- `status` may be `Delivered`, `Purchased`, or `Forecast`; the engine also
  treats any past-dated shipment as delivered (see `isDelivered()` in
  `engine.js`).

---

## D. Pricing & policy refresh (`config.json`)

Event-driven, not annual. Update when prices or Gavi policy change, and always
update the matching note in `sources.json` + the About panel pricing/co-financing
tables:

- `pricing.R21`, `pricing.RTS,S` — dose prices (USD).
- `gaviTargetPct` — Gavi's funded share of children in moderate/high-transmission
  areas (0.85 pre-2026; 0.70 under Gavi 6.0). See the year-aware draft in
  `drafts/gavi6-cost-model-draft.js` and the eligible-population draft in
  `drafts/map-target-population-draft.js`.
- `efficacy.*`, `completionRates.*` — only if new clinical/roll-out evidence
  lands.

---

## E. Ship it — verification checklist

After any data change:

- [ ] Bump `lastUpdated` in `data/config.json` (drives the "data current as of …"
      label).
- [ ] Run `python3 scripts/validate-data.py` — it must print `OK` (parse,
      country count, shipment cross-references, dates/doses, `lastUpdated`,
      demographic drift).
- [ ] Regenerate the golden snapshot **(only because the data changed
      intentionally)**: `node scripts/snapshot-test.js --update`, and eyeball
      the new Africa-total figures in `scripts/__snapshots__/impact-snapshot.json`
      for sanity. (On a *code* change, instead run it without `--update` — it
      must still pass.)
- [ ] All 45 countries still present in `countries.json`; numbers are **Point**
      estimates, not Lower/Upper.
- [ ] `data/sources.json` citations updated to the new cycle/year.
- [ ] About panel in `index.html` (+ `allocator.html`) updated: data-source
      lines, year wording, pricing/co-financing tables.
- [ ] Zero-deaths "undefined cost-to-save-a-life" note points at the right
      country for this cycle.
- [ ] Serve locally (`python3 -m http.server`) and click through: impact view,
      needs/coverage view, the allocator, and the JSON export.
- [ ] Bump the `?v=YYYYMMDDx` cache-busting suffix on the `engine.js`/`app.js`
      tags in `index.html` so visitors don't get a stale build.
- [ ] Commit the source `.xlsx` alongside the JSON change for traceability, and
      add/append a `reports/` note for a burden refresh.
- [ ] Confirm the deploy: the live site is GitHub Pages served from the
      **default branch (`main`)** — merge there for the update to go live, then
      check the Pages build actually rebuilt (the About panel should show the new
      vintage).

---

## Quick reference: source links

- WHO World Malaria Report (+ annexes): https://www.who.int/teams/global-malaria-programme/reports
- UN World Population Prospects (via OWID): https://ourworldindata.org/explorers/population-and-demography
- Gavi eligibility / co-financing: https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy
- US malaria spending: https://foreignassistance.gov/data
- Malaria Atlas Project (for the moderate/high-transmission eligible-population
  work, still outstanding): https://malariaatlas.org
