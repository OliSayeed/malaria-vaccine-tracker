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
About panel of `index.html`. Data and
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
- In `index.html`, update the matching "Data sources"
  line and any "20XX baseline demographics" wording.

**Under-5s' shares.** `under5ShareOfDeaths`, `under5ShareOfCases` and
`under5ShareOfPopulation` give vaccinated children under-5s' own malaria risk
(`reports/age-specific-risk.md`). After a WMR refresh:
- Run `python3 scripts/fetch-who-under5-malaria.py YEAR` (the latest year WHO has).
- In `scripts/build-under5-risk.py`, set `YEAR` to match and update `CASE_GROUPS`
  from the report's subregional profiles (Annex 2 in WMR 2026). Then run it with
  `--write`.
- Check whether some countries still need the year before `YEAR` (the script's notes
  say why), and whether any share looks out of line with earlier years.
- Update the percentages in the About panel.

`fetch-owid-demographics.py --apply` keeps these fields, but if it changes 2023 under-5
population, run `build-under5-risk.py` again.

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

Under-5 population and births come from **UN World Population Prospects** (via
Our World in Data), *not* from the WMR. In `data/countries.json`:

- `populationUnderFive` (1 July) and `birthsPerYear`: 2023, WPP 2024's last
  *estimate* year. Only the retired
  allocator (`drafts/allocator.html`) still relies on the 2023 births.
- `demographics`: both figures for each year from 2023 to 2030, using WPP's
  medium-variant *projections* after 2023. Coverage and vaccination needs use
  the current year's row (`getDemographicYear()` in `engine.js`), so they move
  on each January without an edit. After 2030 the last row would be used.

`python3 scripts/fetch-owid-demographics.py` fetches everything; add `--apply`
to write it. Impact figures (cases averted, lives saved) don't use any of this.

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

**Cross-check.** `scripts/fetch-wpp-under5.py YEAR` gets under-5 population from
the UN's own data package. On 26 December 2026 it matched OWID for 2023 and 2026
in every country but Togo, which it skips.

When OWID moves to the next WPP revision (listed for July 2027):

1. In `scripts/fetch-owid-demographics.py`, set `BASE_YEAR` to the new last
   estimate year and extend `LAST_YEAR`; run it with `--apply`.
2. In `engine.js`, set `DEMOGRAPHIC_BASE_YEAR` to match. Update the years in
   `scripts/validate-data.py` too.
3. Update the "UN World Population Prospects" line in `index.html` and the notes
   in `data/sources.json`.
4. Run `scripts/validate-data.py`. It also flags any country where five years of
   births fall outside 0.9–1.35× the under-5 population.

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
- Within a plan year, the latest report replaces earlier ones. When a new plan year's
  report comes out, shipments still undelivered in the old year's last report may appear in
  both. `scripts/shipments/reconcile.py` applies the rule for these and lists any
  differences from `data/shipments.json`; the rule is in
  `reports/shipment-duplicates-proposal.md`. Add the new report to `LATEST` in the script.
- Bump **`lastUpdated`** in `data/config.json` (format `YYYY-MM`). That single
  field drives the "data current as of …" text in both the About panel and the
  footer — `app.js` renders it into the `.js-asof` spans, so you no longer edit
  the HTML strings by hand.
- A shipment planned for a year with no month is dated 31 December of that year,
  with `"yearOnly": true`. The site shows just the year.
- `status` may be `Delivered`, `Purchased`, or `Forecast`; the engine also
  treats any past-dated shipment as delivered (see `isDelivered()` in
  `engine.js`). The site shows "Delivered" or "Scheduled (forecast)" and
  "Scheduled (purchased)"; the CSV export also gives the stored label. What
  the labels mean, and how they come from UNICEF's reports:
  `docs/SHIPMENT-LABELS.md`.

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
  lands. Efficacy points are levels at a point in time. Trials report averages
  over periods instead, so the later levels are fitted to match those averages: change the
  targets in `scripts/fit-efficacy-curve.js` and run it with `--write`
  (`reports/efficacy-curve.md`). `cohort-test.js` checks the curve against the trial.
  Update the efficacy table and note in `index.html` too.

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
- [ ] About panel in `index.html` updated: data-source
      lines, year wording, pricing/co-financing tables.
- [ ] Zero-deaths "undefined cost-to-save-a-life" note points at the right
      country for this cycle.
- [ ] Serve locally (`python3 -m http.server`) and click through: impact view,
      needs/coverage view, and the JSON export.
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
