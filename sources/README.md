# Source files

Reference material the tracker's `data/*.json` is derived from. **Not loaded by
the site**: these live here only for traceability and reproducibility.

## Malaria burden (WHO World Malaria Report)

- `wmr2026_annex_3g.xlsx`: WMR 2026, Annex 3-G (2025 point estimates for
  cases, deaths and population at risk). **Current source** for
  `malariaCasesPerYear`, `malariaDeathsPerYear` and `populationAtRisk`. The
  annex was numbered 4-H in WMR 2025. See
  `reports/WMR-2026-data-comparison.md`.
- `wmr2025_annex_4h.xlsx`: WMR 2025, Annex 4-H (2024 estimates). The previous
  source, kept for comparison. See `reports/WMR-2025-data-comparison.md`.
- `9789240117822-eng.pdf`: WMR 2025 narrative report.
- `who-under5-malaria-deaths.csv`: WHO's estimates of malaria deaths in
  under-5s, 2023 and 2024 (Global Health Observatory, indicator MORT_100). Blank where WHO
  doesn't publish the country. Made by `scripts/fetch-who-under5-malaria.py`. Used
  by `scripts/build-under5-risk.py`.
- `under5-risk-shares.csv`: under-5s' share of malaria deaths, cases and the
  population, by country, and whether each share of deaths is WHO's or derived. The working
  behind those fields in `data/countries.json`.

## Shipments (UNICEF Supply Division / Gavi)

The shipment reports behind `data/shipments.json`, checked line by line in
`reports/shipments-reconciliation-all-reports.md`. The latest report wins.

- `Gavi-shipments-August-2026.pdf`: **latest**
- `Gavi-shipments-May-2026.pdf`
- `Gavi-shipments-April-2026.pdf`
- `Gavi-shipments-August-2025.pdf`
- `Gavi-shipments-January-2025.pdf`
- `Gavi-shipments-2024.pdf`
- `Gavi-shipments-2023.pdf`

## US malaria spending (ForeignAssistance.gov)

- `us-malaria-disbursements.csv`: US malaria disbursements by country and US
  fiscal year, from the release of 2 September 2026. Source for `pmiFunding`,
  which shows 2025. Fiscal 2026 is incomplete (to June). Made by
  `scripts/fetch-us-malaria-funding.py`; the full file is about 4 GB, so it
  isn't kept here.

## Other

- `Malaria vaccine impact by country.xlsx`: the original working spreadsheet
  behind the per-country model (the precursor to `data/countries.json`). Its
  under-5 population figures are the ones still in use.
- `Seasonality_Dataset_Revised.xlsx`: malaria seasonality reference data. Not
  used by the model, which doesn't model seasonality (see the limitations list
  in the About panel, and the seasonality item in `TODO.md`).

Demographics (under-5 population and births) come from UN World Population
Prospects via Our World in Data and aren't stored here:
`scripts/fetch-owid-demographics.py` fetches them, and
`scripts/fetch-wpp-under5.py` cross-checks the under-5 figures
(runbook §B).

When refreshing data, commit the source file you worked from alongside the JSON
change (see [`../docs/DATA-UPDATE-RUNBOOK.md`](../docs/DATA-UPDATE-RUNBOOK.md)).
Keep large source binaries (annex spreadsheets, report PDFs) here rather than at
the repo root.
